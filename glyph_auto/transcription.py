"""Optional local faster-whisper provider; no upload and no implicit model download."""
import hashlib, json, os, pathlib, sys, time,dataclasses
from .captions import Word,Caption,validate,group_words, to_json, from_json, CaptionError

# Hinglish style hint: Hindi stays Devanagari, English words stay English, with punctuation.
HINGLISH_PROMPT='देखो, ये software free है। Comment करो, download करो, install करो। Technical editing: DaVinci Resolve, Premiere Pro, After Effects, Fusion, plugin, keyframe, typography, transcript, codec, timeline, animation.'
GAP_RECOVERY_MODEL='large-v3'
_CUDA_DLL_HANDLES = {}
_CUDA_LIBRARIES = {}

def repair_words(raw, after=0.0):
    """ASR sometimes gives a word zero duration. Keep every measured time; only that word is placed
    between its measured neighbours (never outside them)."""
    out=[];repaired=0
    for i,w in enumerate(raw):
        text=w.word.strip()
        if not text:continue
        start=max(float(w.start),out[-1].end if out else after);end=float(w.end)
        moved=start>float(w.start)
        if end<=start:
            nxt=next((float(x.start) for x in raw[i+1:] if float(x.end)>float(x.start)),None)
            end=nxt if nxt is not None and nxt>start else start+0.08
            moved=True
        repaired+=moved
        out.append(Word(text,start,end))
    return out,repaired

def segment_words(segments, progress=lambda _: None, cancelled=lambda: False, confidence=None):
    """Measured word timing for every segment; zero-duration words are repaired between neighbours."""
    words=[];warnings=[]
    for segment in segments:
        if cancelled():raise InterruptedError('Transcription cancelled')
        raw = list(segment.words or [])
        fixed,repaired=repair_words(raw, after=words[-1].end if words else 0.0)
        if confidence is not None:
            for word, measured in zip(fixed, (entry for entry in raw if entry.word.strip())):
                probability = getattr(measured, 'probability', None)
                if probability is not None and 0 <= probability < .55:
                    confidence[(word.text, word.end)] = round(float(probability), 3)
        if repaired:
            warnings.append({'type':'word_timing_repaired','start':float(segment.start),'end':float(segment.end),'words':repaired,
                             'reason':'ASR returned overlapping or zero-duration words; repaired the affected word intervals'})
        words.extend(fixed)
        progress(f'Processed {segment.end:.1f} seconds')
    return words,warnings

def segment_captions(segments,progress=lambda _:None,cancelled=lambda:False):
    words,warnings=segment_words(segments,progress,cancelled)
    if not words:return [],warnings
    caps=group_words(words)
    return validate([dataclasses.replace(c,id=f'cap_{index+1:05d}') for index,c in enumerate(caps)]),warnings

def speech_gaps(audio,words,rate=16000,min_gap=1.2):
    """Voice-active stretches (Silero VAD) where recognition returned no words: speech that may have been dropped."""
    from faster_whisper.vad import get_speech_timestamps,VadOptions
    gaps=[]
    for region in get_speech_timestamps(audio,VadOptions(min_silence_duration_ms=400)):
        a,b=region['start']/rate,region['end']/rate;cursor=a
        for w in words:
            if w.end<=a or w.start>=b:continue
            if w.start-cursor>=min_gap:gaps.append((cursor,w.start))
            cursor=max(cursor,w.end)
        if b-cursor>=min_gap:gaps.append((cursor,b))
    return gaps

def merge_words(words,extra):
    merged=sorted(words+extra,key=lambda w:w.start);out=[]
    for w in merged:
        if out and w.start<out[-1].end:
            if w.end<=out[-1].end:continue
            w=Word(w.text,out[-1].end,w.end)
        out.append(w)
    return out

def _add_cuda_dll_dirs():
    """pip's nvidia-cublas / nvidia-cudnn wheels and a PyInstaller bundle keep their DLLs in
    unusual folders; make them findable before the first CUDA call (Windows only)."""
    if os.name != 'nt' or not hasattr(os, 'add_dll_directory'): return
    roots=list(dict.fromkeys(pathlib.Path(p)/'Lib'/'site-packages'/'nvidia' for p in (sys.prefix, sys.base_prefix)))
    bundle=getattr(sys,'_MEIPASS',None)
    if bundle: roots+=[pathlib.Path(bundle)/'nvidia',pathlib.Path(bundle)]
    # 28 Nov 2026: the frozen app never saw cuBLAS (it lives only in a normal CPython's
    # site-packages). Optional GPU pack folder, CUDA toolkit and installed CPython 3.10 wheels.
    from .runtime import DATA
    roots.append(DATA/'gpu-runtime'/'nvidia')
    for env in ('CUDA_PATH','CUDA_PATH_V12_4','CUDA_PATH_V12_6','CUDA_PATH_V12_8'):
        if os.environ.get(env):roots.append(pathlib.Path(os.environ[env])/'bin')
    if bundle:
        local=pathlib.Path(os.environ.get('LOCALAPPDATA',''))/'Programs/Python/Python310'
        roots.append(local/'Lib'/'site-packages'/'nvidia')
        try:
            import winreg
            for hive in (winreg.HKEY_CURRENT_USER,winreg.HKEY_LOCAL_MACHINE):
                try:
                    with winreg.OpenKey(hive,r'Software\Python\PythonCore\3.10\InstallPath') as k:
                        roots.append(pathlib.Path(winreg.QueryValue(k,None))/'Lib'/'site-packages'/'nvidia')
                except OSError:pass
        except ImportError:pass
    roots=list(dict.fromkeys(roots))
    for root in roots:
        for folder in ([root] if root.name!='nvidia' else list(root.glob('*/bin'))):
            if folder.is_dir() and str(folder) not in _CUDA_DLL_HANDLES:
                try: _CUDA_DLL_HANDLES[str(folder)] = os.add_dll_directory(str(folder))
                except OSError: pass


# 28 Nov 2026: a clean machine has no cached model and every load is local_files_only, so Create
# failed with a library error. The GUI now asks once and downloads with progress.
MODEL_SIZE_GB = {'small': 0.5, 'large-v3-turbo': 1.6, 'large-v3': 3.1, 'swift-hinglish': 0.08}

# Models that ship inside the app (no download). 'swift-hinglish' is Whisper-small fine-tuned to write Roman Hinglish;
# it is driven through the English language token and needs no Devanagari prompt.
BUNDLED_MODELS = {'swift-hinglish': ('assets/models/swift-hinglish-ct2', 'en')}


def bundled_path(name):
    entry = BUNDLED_MODELS.get(name)
    if not entry:
        return None
    from .runtime import ROOT
    path = ROOT / entry[0]
    return path if (path / 'model.bin').is_file() else None


def model_ready(name):
    """True when the speech model is already on this computer (no network access)."""
    if name in BUNDLED_MODELS:
        return bundled_path(name) is not None
    try:
        from faster_whisper.utils import download_model
        download_model(name, local_files_only=True)
        return True
    except Exception:
        return False


def fetch_model(name, progress=lambda _: None):
    """One-time download of a speech model into the normal Hugging Face cache. Only on the user's yes."""
    if name in BUNDLED_MODELS:
        progress('This speech model is included with the app.')
        return str(bundled_path(name))
    from faster_whisper.utils import download_model
    progress(f'Downloading speech model {name} (about {MODEL_SIZE_GB.get(name, 1)} GB, one time only)...')
    path = download_model(name)
    progress('Speech model ready.')
    return path


def gpu_diagnostics():
    """Explain the selected device without downloading/loading a speech model."""
    result = {'usable': False, 'selected_device': 'cpu', 'libraries': {}, 'errors': []}
    try:
        import ctranslate2
        result['ctranslate2_version'] = ctranslate2.__version__
        result['device_count'] = ctranslate2.get_cuda_device_count()
    except Exception as exc:
        result['errors'].append(str(exc))
        return result
    if os.name == 'nt':
        import ctypes
        _add_cuda_dll_dirs()
        for dll in ('cublas64_12.dll', 'cudnn64_9.dll'):
            try:
                if dll not in _CUDA_LIBRARIES:
                    _CUDA_LIBRARIES[dll] = ctypes.WinDLL(dll)
                result['libraries'][dll] = True
            except OSError as exc:
                result['libraries'][dll] = False
                result['errors'].append(dll + ': ' + str(exc))
    result['usable'] = result['device_count'] > 0 and all(result['libraries'].values())
    result['selected_device'] = 'cuda' if result['usable'] else 'cpu'
    return result

def cuda_usable():
    """True only when a CUDA device exists AND the runtime libraries faster-whisper needs load.
    Never raises: a missing DLL must mean CPU, not a crash."""
    try:
        import ctranslate2
        if ctranslate2.get_cuda_device_count()<1: return False
    except Exception: return False
    if os.name=='nt':
        _add_cuda_dll_dirs()
        import ctypes
        for dll in ('cublas64_12.dll','cudnn64_9.dll'):
            try:
                if dll not in _CUDA_LIBRARIES:
                    _CUDA_LIBRARIES[dll] = ctypes.WinDLL(dll)
            except OSError: return False
    return True

def pick_device(requested='auto'):
    if requested == 'cuda':
        # Preload with Python's DLL-directory-aware loader: CTranslate2's native
        # LoadLibrary call may not use the directories registered above.
        cuda_usable()
        return requested
    if requested == 'cpu': return requested
    return 'cuda' if cuda_usable() else 'cpu'

def transcribe(path, model='large-v3-turbo', language=None, device='auto', cache_dir=None,
               allow_download=False, progress=lambda _:None, cancelled=lambda:False,vocabulary=()):
    from faster_whisper import WhisperModel
    from faster_whisper.audio import decode_audio
    source=pathlib.Path(path)
    if not source.is_file(): raise FileNotFoundError(source)
    # The cache key comes from the decoded sound, not the file bytes: Resolve writes a few changing header bytes
    # (a few bytes of 10 MB) into every exported WAV, which made every run a cache miss (7 Dec 2026).
    started=time.perf_counter()
    audio=decode_audio(str(source),sampling_rate=16000)
    decoded=time.perf_counter()
    digest=hashlib.sha256()
    try: digest.update(audio.tobytes())
    except (AttributeError,TypeError):          # decoder returned something that is not a sample array: fall back to the file
        with source.open('rb') as f:
            for block in iter(lambda:f.read(1024*1024),b''): digest.update(block)
    bundled=bundled_path(model) if model in BUNDLED_MODELS else None
    if model in BUNDLED_MODELS and bundled is None: raise FileNotFoundError('Bundled speech model is missing: '+model)
    engine_model=str(bundled) if bundled else model
    if model in BUNDLED_MODELS: language=BUNDLED_MODELS[model][1]
    terms=', '.join(str(t).strip() for t in vocabulary if str(t).strip())[:800]
    prompt=(HINGLISH_PROMPT if language=='hi' else '')
    if terms:prompt+=' Terms: '+terms+'.'
    prompt=prompt or None
    key=hashlib.sha256((digest.hexdigest()+str(model)+str(language)+'gma-v7'+str(prompt)).encode()).hexdigest()
    cache=pathlib.Path(cache_dir) if cache_dir else None
    target=cache/(key+'.json') if cache else None
    if cancelled(): raise InterruptedError('Cancelled before transcription')
    if target and target.exists():
        try:
            result=json.loads(target.read_text(encoding='utf-8'))
            from_json(result)
            metadata=result.get('transcription', {})
            if not isinstance(metadata, dict): raise ValueError('Invalid cached metrics')
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            progress('Saved speech timing could not be read. Rebuilding it from audio.')
        else:
            return {**result, 'transcription': {**metadata, 'cache_hit': True}}
    progress('Loading local speech model')
    device=pick_device(device); fallback=''
    def attempt(dev):
        comp='int8' if dev=='cpu' else 'float16'
        rec=WhisperModel(engine_model,device=dev,compute_type=comp,local_files_only=not allow_download)
        segs,inf=rec.transcribe(audio,language=language,word_timestamps=True,initial_prompt=prompt,
                                vad_filter=True,condition_on_previous_text=False,beam_size=5)
        confidence = {}
        found,warn=segment_words(segs,progress,cancelled,confidence)
        return rec,inf,found,warn,comp,confidence
    try: recognizer,info,words,warnings,compute,confidence=attempt(device)
    except InterruptedError: raise
    except Exception as exc:
        if device!='cuda': raise
        fallback=str(exc)[:160]; device='cpu'   # GPU failed at run time: finish on the CPU instead of failing the job
        progress('GPU speech could not start, continuing on the CPU')
        recognizer,info,words,warnings,compute,confidence=attempt(device)
    # Automatic recovery: speech the fast model skipped is re-read by the accurate model, only there.
    recognized=time.perf_counter()
    gaps=speech_gaps(audio,words) if model!=GAP_RECOVERY_MODEL and not bundled else []
    recovered=0
    if gaps:
        progress(f'Re-reading {len(gaps)} unclear part(s) with the accurate model')
        try:
            accurate=WhisperModel(GAP_RECOVERY_MODEL,device=device,compute_type=compute,local_files_only=not allow_download)
            clips=[t for g in gaps for t in (max(0.0,g[0]-0.2),g[1]+0.2)]
            extra_segments,_=accurate.transcribe(audio,language=info.language,word_timestamps=True,initial_prompt=prompt,
                                                 clip_timestamps=clips,condition_on_previous_text=False,beam_size=5)
            extra_confidence = {}
            extra,_=segment_words(extra_segments,progress,cancelled,extra_confidence)
            extra=[w for w in extra if any(g[0]-0.3<=w.start and w.end<=g[1]+0.3 for g in gaps)]
            words=merge_words(words,extra);recovered=len(extra)
            confidence.update(extra_confidence)
        except InterruptedError:
            raise
        except Exception as exc:
            warnings.append({'type':'gap_recovery_failed','reason':str(exc)[:200]})
        warnings.append({'type':'speech_gaps','gaps':[[round(a,2),round(b,2)] for a,b in gaps],'recovered_words':recovered})
    recovered_at=time.perf_counter()
    if bundled and words:
        from .textops import fix_product_names
        words=fix_product_names(words,vocabulary)   # the small model mishears product names ('Division Resolve')
    if cancelled(): raise InterruptedError('Cancelled after speech recognition')
    caps=validate([dataclasses.replace(c,id=f'cap_{index+1:05d}') for index,c in enumerate(group_words(words))]) if words else []
    result=to_json(caps)
    result['warnings']=warnings
    result['low_confidence_words'] = [
        {**dataclasses.asdict(word), 'probability': confidence[(word.text, word.end)]}
        for word in words if (word.text, word.end) in confidence
    ]
    result['transcription']={'engine':'faster-whisper','model':str(model),'language':info.language,
                            'device':device,'device_fallback':fallback,'elapsed_seconds':round(time.perf_counter()-started,3),'prompt':bool(prompt),
                            'gap_recovery':{'gaps':len(gaps),'words':recovered,'model':GAP_RECOVERY_MODEL},
                            'source_sha256':digest.hexdigest(),'audio_seconds':round(float(info.duration),2),
                            'timing_source':'ASR word timestamps; not forced alignment',
                            'cache_hit':False,
                            'stages_seconds':{'decode':round(decoded-started,3),
                                              'model_and_recognition':round(recognized-decoded,3),
                                              'gap_recovery':round(recovered_at-recognized,3)}}
    if target:
        import tempfile
        cache.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=cache,suffix='.tmp',delete=False) as handle:
            tmp=pathlib.Path(handle.name)
            try:
                json.dump(result,handle,ensure_ascii=False,indent=2)
            except BaseException:
                handle.close()
                tmp.unlink(missing_ok=True)
                raise
        try:
            tmp.replace(target)
        finally:
            tmp.unlink(missing_ok=True)
    return result
