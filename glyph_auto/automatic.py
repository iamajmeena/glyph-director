"""The product's one-click timeline-to-Glyph workflow; no assistant required.

Create Motion Text: current timeline audio -> words with timing (local speech model, Resolve's own
transcription, or the user's script aligned to the voice) -> scenes with a hero word -> real Glyph
presets measured into the safe zone -> one editable Fusion clip per scene on a new track.
"""
import dataclasses
import hashlib
import json
import time
from pathlib import Path
from .captions import CaptionError, Word, from_json
from .runtime import DATA, run_worker, write_json
from .transcription import transcribe

KEYS = ('project_id', 'timeline_id', 'fps', 'timeline_start', 'width', 'height')


def _same(a, b):
    return (
        all(a[k] == b[k] for k in KEYS)
        and all(a.get(k) == b.get(k) for k in ('content_start', 'content_end', 'source_signature'))
        and ('media_signature' not in a or a['media_signature'] == b.get('media_signature'))
    )


def shown_as(words, settings):
    """How a recognised word is written on screen (Roman, mixed, the user's own spellings), or None for unchanged."""
    from .textops import context_display, hinglish, mixed

    mode = settings.get('script', 'roman')
    display = {'roman': lambda w: hinglish(w.text), 'mixed': lambda w: mixed(w.text)}.get(mode)
    if display:
        display = context_display(words, display)
    if not (settings.get('script_text') or '').strip():   # a pasted script is already spelled the way the user wants
        from .spellings import fixer
        fix, base = fixer(), display or (lambda w: w.text)
        # The user may have corrected the recognised word (Devanagari) or the word shown on screen (Roman).
        display = lambda w: fix(w.text) or fix(base(w)) or base(w)
    return display


def _plan_preview(words, ctx, settings, audio):
    from .scenes import Options, plan_scenes
    display = shown_as(words, settings)
    fields = {field.name for field in dataclasses.fields(Options)}
    scene = settings.get('scene', {})
    options = Options(**{key: tuple(value) if isinstance(value, list) else value
                         for key, value in scene.items() if key in fields})
    return plan_scenes(words, ctx, options, audio_path=(audio or {}).get('audio_path'), display=display)


def _save_preview_words(session, words):
    revision = str(time.time_ns())
    write_json(session / 'preview-words.json', {
        'revision': revision, 'words': [dataclasses.asdict(word) for word in words],
    })
    return revision


def _vocabulary_path(project_id):
    project_key = hashlib.sha256(project_id.encode('utf-8')).hexdigest()
    return DATA / 'project-vocabulary' / f'{project_key}.json'


def save_project_vocabulary(terms, progress=lambda _: None, cancelled=lambda: False):
    from .runtime import resolve_lock

    with resolve_lock('automatic.lock', data=DATA):
        context = run_worker({'action': 'context'}, progress=progress, cancelled=cancelled)
        write_json(_vocabulary_path(context['project_id']), terms)
    return context['project_name']


def _project_terms(project_id):
    try:
        terms = json.loads(_vocabulary_path(project_id).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return []
    return [term for term in terms if isinstance(term, str)] if isinstance(terms, list) else []


def resume_preview(progress=lambda _: None, cancelled=lambda: False):
    """Reopen the newest compatible prepared preview without repeating ASR."""
    from .runtime import resolve_lock

    with resolve_lock('automatic.lock', data=DATA):
        current = run_worker({'action': 'context'}, progress=progress, cancelled=cancelled)
        prepared = _find_preview(current, cancelled)
        if prepared:
            return prepared
        raise CaptionError('No saved preview matches this timeline and source. Prepare a new preview.')


def _find_preview(current, cancelled):
    for session in sorted((DATA / 'sessions').glob('auto-*'), reverse=True):
        if cancelled():
            raise InterruptedError('Preview cancelled')
        try:
            status = json.loads((session / 'automatic.json').read_text(encoding='utf-8'))
            context = status['context']
            if status['state'] != 'prepared' or not _same(context, current):
                continue
            plan = json.loads((session / 'plan.json').read_text(encoding='utf-8'))
            saved = json.loads((session / 'preview-words.json').read_text(encoding='utf-8'))
            if plan.get('transcript_revision') != saved['revision']:
                continue
            words = [Word(**entry) for entry in saved['words']]
            source = 'resolve-transcript.json' if status['settings'].get('source') == 'resolve' else 'transcript.json'
            transcript = json.loads((session / source).read_text(encoding='utf-8'))
            audio_file = session / 'audio-input.json'
            audio = json.loads(audio_file.read_text(encoding='utf-8')) if audio_file.exists() else None
        except (OSError, ValueError, KeyError, TypeError):
            continue
        return {'context': context, 'plan': plan, 'words': words, 'transcript': transcript,
                'audio': audio, 'automatic_session': session, 'settings': status['settings']}
    return None


def _save_remapped_preview(prepared, words, context):
    session = DATA / 'sessions' / f'auto-{time.time_ns()}'
    settings = {**prepared['settings'], 'source': 'saved_speech'}
    plan = _plan_preview(words, context, settings, None)
    plan['transcript_revision'] = _save_preview_words(session, words)
    transcript = dict(prepared['transcript'])
    transcript.pop('low_confidence_words', None)
    write_json(session / 'transcript.json', transcript)
    write_json(session / 'plan.json', plan)
    write_json(session / 'automatic.json', {'state': 'prepared', 'context': context, 'settings': settings})
    return {'context': context, 'plan': plan, 'words': words, 'transcript': transcript,
            'audio': None, 'automatic_session': session, 'settings': settings}


def _correct_words(words, text):
    from difflib import SequenceMatcher

    revised = text.split()
    matcher = SequenceMatcher(None, [word.text for word in words], revised, autojunk=False)
    corrected = []
    for operation, old_start, old_end, new_start, new_end in matcher.get_opcodes():
        if operation == 'equal':
            corrected.extend(words[old_start:old_end])
        elif new_end > new_start:
            if old_end > old_start:
                left, right = words[old_start].start, words[old_end - 1].end
            else:
                left = words[old_start - 1].end if old_start else 0
                right = words[old_start].start if old_start < len(words) else left + .12
                # A contiguous boundary has no spare speech time. Share a sub-frame
                # interval without moving either already measured word.
                if right <= left:
                    right = left + .001
            step = (right - left) / (new_end - new_start)
            corrected.extend(Word(token, left + index * step, left + (index + 1) * step)
                             for index, token in enumerate(revised[new_start:new_end]))
    return corrected


def bound_words(words,ctx):
    """Keep ASR and padding inside source footage; old Auto titles are not footage."""
    from .captions import Word,fps_fraction
    rate=float(fps_fraction(ctx['fps']));origin=ctx['timeline_start']
    lo=(ctx.get('content_start',origin)-origin)/rate
    hi=(ctx['content_end']-origin)/rate if 'content_end' in ctx else float('inf')
    return [Word(w.text,max(lo,w.start),min(hi,w.end)) for w in words
            if min(hi,w.end)>max(lo,w.start)]


def timeline_words(audio_path, settings, progress, cancelled, session):
    """Words with measured timing for the whole timeline, by the chosen source."""
    from .scenes import words_of
    source = settings.get('source', 'speech')
    if source == 'resolve':
        data = run_worker({'action': 'resolve_transcribe', 'language': settings.get('language') or 'auto'},
                          timeout=900, progress=progress, cancelled=cancelled)
        write_json(session / 'resolve-transcript.json', data)
        words = words_of(from_json(data))
        transcript = data
    else:
        from .transcription import model_ready
        name = settings.get('model', 'large-v3-turbo')
        if not settings.get('allow_download') and not model_ready(name):
            raise CaptionError(f'Speech model "{name}" is not installed yet. Press Create Motion Text in the app and '
                               f'accept the one-time download, or run: GlyphMotionsAuto.exe setup-model {name}')
        transcript = transcribe(audio_path, settings.get('model', 'large-v3-turbo'), settings.get('language'),
                                cache_dir=DATA / 'transcription-cache', progress=progress, cancelled=cancelled,
                                vocabulary=settings.get('vocabulary',()))
        write_json(session / 'transcript.json', transcript)
        words = words_of(from_json(transcript))
    script = (settings.get('script_text') or '').strip()
    if script:
        from .textops import align_script
        words, report = align_script(script, words)
        write_json(session / 'script-alignment.json', report)
    return words, transcript


def create_motion_text(model='large-v3-turbo', language='hi', progress=lambda _: None, cancelled=lambda: False, settings=None):
    from .runtime import resolve_lock
    from . import licensing
    if not (settings or {}).get('preview_only'):
        licensing.require_entitlement('create_motion_text')  # preview stays free; creating work is licensed
    # Multiple app windows must not export/transcribe the same timeline concurrently.
    with resolve_lock('automatic.lock',data=DATA):
        return _create_motion_text(model,language,progress,cancelled,settings)


def _create_motion_text(model='large-v3-turbo', language='hi', progress=lambda _: None, cancelled=lambda: False, settings=None):
    from .preferences import DEFAULT_SETTINGS
    settings = {**DEFAULT_SETTINGS,'model': model, 'language': language, **(settings or {})}
    if settings['model'] == 'swift-hinglish' and settings.get('script', 'roman') != 'roman':
        raise CaptionError('Fast Hinglish writes Roman letters only. Set "Text letters" to Hinglish (all Roman letters), '
                           'or choose Recommended in Speech accuracy for Hindi letters.')
    session = DATA / 'sessions' / f'auto-{time.time_ns()}'
    session.mkdir(parents=True, exist_ok=True)
    status = {'state': 'running', 'stage': 'connect', 'session': str(session), 'settings': settings}

    started = time.monotonic()
    status['timings'] = []

    def stage(name):
        if cancelled():
            raise InterruptedError('Motion text cancelled')
        # Seconds since Create was pressed when each stage began; the last entry closes the run.
        status['timings'].append({'stage': name, 'at_seconds': round(time.monotonic() - started, 2)})
        status['stage'] = name
        write_json(session / 'automatic.json', status)
        from .progress import Progress
        progress(Progress(name))
    try:
        stage('Connecting to the current timeline')
        ctx = run_worker({'action': 'context'}, progress=progress, cancelled=cancelled)
        settings['vocabulary'] = list(dict.fromkeys(
            [*_project_terms(ctx['project_id']), *(settings.get('vocabulary') or ())]
        ))
        audio = None
        if settings.get('source', 'speech') != 'resolve':
            stage('Taking audio from this timeline')
            if settings.get('source')!='speech_mix':
                candidate=run_worker({'action':'prepare_voice_source','directory':str(session/'audio')},
                                     progress=progress,cancelled=cancelled)
                write_json(session/'voice-source-check.json',candidate)
                if candidate.get('eligible'):
                    try:
                        from .direct_voice import write_wave
                        audio=write_wave(candidate,session/'audio')
                    except Exception as exc:
                        progress('Original voice unavailable; using the timeline mix: '+str(exc)[:120])
            if audio is None:
                audio = run_worker({'action': 'export_audio', 'directory': str(session / 'audio')}, timeout=650,
                                   progress=progress, cancelled=cancelled)
                audio['engine']='resolve_timeline_mix'
            write_json(session/'audio-input.json',audio)
            if not _same(audio['context'], ctx):
                raise CaptionError('Timeline changed before audio extraction. No motion text was added.')
        stage('Recognizing speech locally')
        if settings.get('script_text'):
            from .textops import extract_accents
            clean_script, accents = extract_accents(settings['script_text'])
            if accents:   # *word* in the script = highlight word
                scene = dict(settings.get('scene', {}))
                scene['hero_words'] = list(dict.fromkeys([*scene.get('hero_words', []), *accents]))
                settings = {**settings, 'script_text': clean_script, 'scene': scene}
        words, transcript = timeline_words(audio and audio['audio_path'], settings, progress, cancelled, session)
        words=bound_words(words,ctx)
        if not words:
            raise CaptionError('No speech found. No motion text was added.')
        stage('Designing scenes with real Glyph presets')
        current = run_worker({'action': 'context'}, progress=progress, cancelled=cancelled)
        if not _same(current, ctx):
            raise CaptionError('Timeline changed during speech recognition. No motion text was added.')
        if (settings.get('scene') or {}).get('mix') and not settings['scene'].get('face'):
            try:
                from .face import look_at_video
                settings = {**settings, 'scene': {**settings['scene'], 'face': look_at_video(progress)['face']}}
            except Exception:   # no picture to read: Reel Mix then uses its standard places
                progress('No picture found for the face check; using standard places.')
        plan = _plan_preview(words, ctx, settings, audio)
        if settings.get('preview_only'):
            plan['transcript_revision'] = _save_preview_words(session, words)
        if settings.get('sound_effects'):
            plan['sound_effects'] = True
            plan['sound_folder'] = settings.get('sound_folder') or ''
        write_json(session / 'plan.json', plan)
        if settings.get('preview_only'):
            status.update(state='prepared', stage='Layout preview ready', context=ctx, settings=settings)
            write_json(session / 'automatic.json', status)
            return {'context': ctx, 'plan': plan, 'words': words, 'transcript': transcript,
                    'audio': audio, 'automatic_session': session, 'settings': settings}
        stage('Building editable Glyph motion text in Resolve')
        result = run_worker({'action': 'generate', 'plan': plan, 'session_dir': str(session / 'generation'),
                             'replace_previous': settings.get('replace_previous', True)},
                            timeout=1800, progress=progress, cancelled=cancelled)
        status['replaced'] = result.get('replaced', [])
        if result.get('sound_warning'):
            progress('Captions are ready, but the sound effects were not added: ' + result['sound_warning'])
        status['audio_engine']=audio.get('engine') if audio else 'resolve_transcription'
        status['timings'].append({'stage': 'done', 'at_seconds': round(time.monotonic() - started, 2)})
        status.update(state='complete', stage='Motion text ready', context=ctx, generation_id=plan['generation_id'],
                      count=len(result['items']), track=result['track'], warnings=transcript.get('warnings', []))
        write_json(session / 'automatic.json', status)
        return {'context': ctx, 'plan': plan, 'result': result, 'words': words,
                'session': session / 'generation', 'automatic_session': session, 'transcript': transcript,'audio':audio}
    except BaseException as exc:
        status.update(state='cancelled' if isinstance(exc, InterruptedError) else 'failed', error=str(exc))
        write_json(session / 'automatic.json', status)
        raise


def replan_preview(prepared, scene_settings, progress=lambda _: None, cancelled=lambda: False, transcript_text=None):
    """Change design or correct the transcript using the saved speech timing."""
    from .runtime import resolve_lock
    with resolve_lock('automatic.lock',data=DATA):
        session=Path(prepared['automatic_session'])
        status=json.loads((session/'automatic.json').read_text(encoding='utf-8'))
        if status.get('state')!='prepared':raise CaptionError('Prepare a new preview before changing its design.')
        if cancelled():raise InterruptedError('Preview cancelled')
        current=run_worker({'action':'context'},progress=progress,cancelled=cancelled)
        if not _same(prepared['context'], current):raise CaptionError('Timeline changed since preview. Prepare a new preview.')
        previous=json.loads((session/'plan.json').read_text(encoding='utf-8'))
        if previous!=json.loads(json.dumps(prepared['plan'])):raise CaptionError('Another preview revision is newer. Prepare a new preview.')
        settings={**prepared['settings'],'scene':{**prepared['settings'].get('scene',{}),**scene_settings}}
        words = prepared['words']
        if transcript_text is not None:
            if not transcript_text.strip():
                raise CaptionError('Enter at least one word in the corrected transcript.')
            words = bound_words(_correct_words(words, transcript_text), prepared['context'])
        progress('Updating the Glyph layout from saved word timings...')
        plan = _plan_preview(words, prepared['context'], settings, prepared.get('audio'))
        if cancelled():raise InterruptedError('Preview cancelled')
        if words != prepared['words']:
            plan['transcript_revision'] = _save_preview_words(session, words)
        elif 'transcript_revision' in previous:
            plan['transcript_revision'] = previous['transcript_revision']
        write_json(session/'plan.json',plan)
        status['settings']=settings;write_json(session/'automatic.json',status)
        return {**prepared,'plan':plan,'settings':settings,'words':words}


def insert_preview(prepared, progress=lambda _: None, cancelled=lambda: False):
    from . import licensing
    licensing.require_entitlement('insert_preview')
    """Insert a saved prepared plan once, after checking the current source again. No ASR."""
    from pathlib import Path
    from .runtime import resolve_lock
    with resolve_lock('automatic.lock', data=DATA):
        session = Path(prepared['automatic_session'])
        import json
        status = json.loads((session / 'automatic.json').read_text(encoding='utf-8'))
        if status.get('state') != 'prepared':
            raise CaptionError('This preview was already used or interrupted. Prepare a new preview.')
        ctx = prepared['context']
        if cancelled():
            raise InterruptedError('Motion text cancelled')
        current = run_worker({'action': 'context'}, progress=progress, cancelled=cancelled)
        if not _same(current, ctx):
            raise CaptionError('Timeline changed since preview. Prepare a new preview before creating text.')
        plan = prepared['plan']
        # The persisted plan is the reviewed plan, not a mutable GUI value.
        saved_plan = json.loads((session / 'plan.json').read_text(encoding='utf-8'))
        if json.loads(json.dumps(plan)) != saved_plan:
            raise CaptionError('Preview plan changed. Prepare a new preview.')
        status.update(state='inserting', stage='Building preview in Resolve')
        write_json(session / 'automatic.json', status)
        try:
            result = run_worker({'action': 'generate', 'plan': saved_plan,
                                 'session_dir': str(session / 'generation'),
                                 'replace_previous': prepared['settings'].get('replace_previous', True)},
                                timeout=1800, progress=progress, cancelled=cancelled)
            status.update(state='complete', stage='Motion text ready', count=len(result['items']),
                          generation_id=plan['generation_id'], track=result['track'])
            write_json(session / 'automatic.json', status)
            return {**prepared, 'result': result, 'session': session / 'generation'}
        except BaseException as exc:
            status.update(state='cancelled' if isinstance(exc, InterruptedError) else 'failed', error=str(exc))
            write_json(session / 'automatic.json', status)
            raise
