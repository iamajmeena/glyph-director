"""Read a plain, unretimed single voice clip without using Resolve's Deliver APIs.

Complex mixes/effects stay on the existing rendered-mix path. This provider reads
the original voice, not a replacement for a mastered Fairlight export.
"""
import json,math,os
from pathlib import Path
from urllib.parse import urlparse,unquote
from urllib.request import url2pathname


def seconds(value):
    rate=float(value['rate']);number=float(value['value'])
    if rate<=0 or not math.isfinite(rate) or not math.isfinite(number):raise ValueError('Invalid audio time')
    return number/rate


def plain_effects(effects):
    eq_off=any(e.get('metadata',{}).get('Resolve_OTIO',{}).get('Type')==64 and
               not e['metadata']['Resolve_OTIO'].get('Enabled',True) for e in effects)
    for effect in effects:
        if effect.get('OTIO_SCHEMA')!='Effect.1':return False
        meta=effect.get('metadata',{}).get('Resolve_OTIO',{})
        if not meta:return False
        if not meta.get('Enabled',True):continue
        if meta.get('Type') in (62,72,67) and not meta.get('Parameters'):continue
        if meta.get('Type')==63 and eq_off and all(p.get('Parameter ID')=='eq band index' for p in meta.get('Parameters',[])):continue
        return False
    return True


def inspect_otio(data):
    tracks=[t for t in data['tracks']['children'] if t.get('kind')=='Audio' and t.get('enabled',True)]
    if len(tracks)!=1:raise ValueError('Timeline has multiple or no enabled audio tracks')
    track=tracks[0]
    if track.get('effects') or track.get('source_range'):raise ValueError('Audio track effects or range need the timeline mix')
    cursor=0.;found=[]
    for child in track['children']:
        schema=child.get('OTIO_SCHEMA');span=child.get('source_range')
        if schema not in ('Gap.1','Clip.1','Clip.2') or not span:raise ValueError('Audio transition/nested clip needs the timeline mix')
        duration=seconds(span['duration'])
        if duration<=0:raise ValueError('Invalid audio duration')
        if schema.startswith('Clip'):
            if not child.get('enabled',True) or not plain_effects(child.get('effects',[])):
                raise ValueError('Audio effects or retiming need the timeline mix')
            refs=child.get('media_references',{})
            ref=refs.get(child.get('active_media_reference_key','DEFAULT_MEDIA'),child.get('media_reference',{}))
            available=ref.get('available_range')
            if ref.get('OTIO_SCHEMA')!='ExternalReference.1' or not available:raise ValueError('Audio source unavailable')
            if abs(seconds(span['start_time']))>1e-6 or abs(seconds(available['start_time']))>1e-6 or abs(seconds(available['duration'])-duration)>1e-6:
                raise ValueError('Trimmed audio needs the timeline mix')
            channels=child.get('metadata',{}).get('Resolve_OTIO',{}).get('Channels',[])
            if [(c.get('Source Track ID'),c.get('Source Channel ID')) for c in channels] not in ([(0,0)],[(0,0),(0,1)]):
                raise ValueError('Custom audio channel mapping needs the timeline mix')
            url=ref['target_url']
            path=Path(url2pathname(unquote(urlparse(url).path))) if url.lower().startswith('file:') else Path(url)
            if not path.is_absolute() or not path.is_file():raise ValueError('Original voice file is not locally available')
            found.append({'path':str(path),'offset_seconds':cursor,'duration_seconds':duration})
        cursor+=duration
    if len(found)!=1:raise ValueError('Multiple audio clips need the timeline mix')
    return found[0]


def prepare(resolve,project,timeline,directory):
    from .resolve_adapter import context
    page_before=resolve.GetCurrentPage()
    ctx=context(project,timeline)
    if project.IsRenderingInProgress():return {'eligible':False,'reason':'Resolve is rendering','context':ctx}
    folder=Path(directory);folder.mkdir(parents=True,exist_ok=True)
    path=folder/'voice-source.otio'
    try:
        if not timeline.Export(str(path.resolve()),resolve.EXPORT_OTIO):raise ValueError('Timeline voice export unavailable')
        source=inspect_otio(json.loads(path.read_text(encoding='utf-8')))
        items=[]
        for n in range(1,timeline.GetTrackCount('audio')+1):
            if timeline.GetIsTrackEnabled('audio',n):items.extend((n,item) for item in timeline.GetItemListInTrack('audio',n) or [])
        if len(items)!=1:raise ValueError('Native audio structure differs from exported voice')
        n,item=items[0];media=item.GetMediaPoolItem()
        if not item.GetClipEnabled() or not media:raise ValueError('Voice clip is disabled or offline')
        if int(media.GetClipProperty('Audio Ch')) not in (1,2):raise ValueError('Multichannel voice needs the timeline mix')
        mapping=json.loads(media.GetAudioMapping())
        mapped=list(mapping.get('track_mapping',{}).values())
        if mapping.get('linked_audio') or len(mapped)!=1 or mapped[0].get('mute') or mapped[0].get('channel_idx') not in ([1],[1,2]):
            raise ValueError('Linked/remapped/muted source audio needs the timeline mix')
        rate=float(ctx['fps']) if '/' not in ctx['fps'] else float(__import__('fractions').Fraction(ctx['fps']))
        if abs(float(media.GetClipProperty('FPS'))-rate)>1e-6:raise ValueError('Mixed source rate needs the timeline mix')
        if abs((item.GetStart()-ctx['timeline_start'])/rate-source['offset_seconds'])>1e-5:
            raise ValueError('Native voice placement differs from the interchange')
        if Path(media.GetClipProperty('File Path')).resolve()!=Path(source['path']).resolve():
            raise ValueError('Native voice media differs from the interchange')
        if (abs(item.GetSourceStartTime())>1e-6 or abs(item.GetSourceEndTime()-source['duration_seconds'])>1e-5 or
            abs(item.GetDuration()/rate-source['duration_seconds'])>1e-5 or abs(item.GetLeftOffset(True))>1e-6):
            raise ValueError('Native audio timing is not a plain full clip')
        if any(v and v.get('isEnabled') for v in (item.GetVoiceIsolationState(),timeline.GetVoiceIsolationState(n))):
            raise ValueError('Voice isolation needs the timeline mix')
        return {'eligible':True,'engine':'direct_original_voice','context':ctx,
                'page_before':page_before,'page_after':resolve.GetCurrentPage(),**source}
    except Exception as exc:
        return {'eligible':False,'reason':str(exc),'context':ctx}


def ffmpeg_exe():
    """Bundled LGPL ffmpeg (media-bin) first, then PATH. None when unavailable."""
    import shutil
    from .runtime import ROOT
    bundled=ROOT/'media-bin'/('ffmpeg.exe' if os.name=='nt' else 'ffmpeg')
    return str(bundled) if bundled.is_file() else shutil.which('ffmpeg')


def decode_voice(path,rate=16000):
    """Audio-only decode. PyAV's decode_audio walks every video packet of a 4K file
    (28 Nov 2026: 17.7 s vs 0.26 s with ffmpeg -vn on a 455 MB 4K mov). Falls back to PyAV."""
    import subprocess,numpy as np
    exe=ffmpeg_exe()
    probe=exe and str(Path(exe).with_name('ffprobe.exe' if exe.lower().endswith('.exe') else 'ffprobe'))
    if exe and probe and Path(probe).is_file():
        try:
            kwargs={'creationflags':subprocess.CREATE_NO_WINDOW} if hasattr(subprocess,'CREATE_NO_WINDOW') else {}
            info=subprocess.run([probe,'-v','error','-select_streams','a:0','-show_entries','stream=channels',
                                 '-of','csv=p=0',str(path)],capture_output=True,text=True,timeout=60,**kwargs)
            channels=int(info.stdout.strip().splitlines()[0]) if info.returncode==0 and info.stdout.strip() else 0
            if channels in (1,2):
                # Native channels, then a plain mean = PyAV's downmix (max diff 1.5e-5 on stereo and mono).
                # ffmpeg's -ac 1 is 3 dB louder, and -ac 2 upmixes an unknown-layout mono 3 dB quieter.
                out=subprocess.run([exe,'-nostdin','-v','error','-i',str(path),'-vn','-sn','-dn','-map','0:a:0',
                                    '-ar',str(rate),'-f','f32le','-'],capture_output=True,timeout=600,**kwargs)
                if out.returncode==0 and out.stdout and len(out.stdout)%(4*channels)==0:
                    data=np.frombuffer(out.stdout,np.float32)
                    return data.reshape(-1,channels).mean(axis=1).astype(np.float32) if channels==2 else data.copy()
        except (OSError,ValueError,IndexError,subprocess.SubprocessError):pass
    from faster_whisper.audio import decode_audio
    return decode_audio(str(path),sampling_rate=rate)


def write_wave(source,directory):
    import wave,numpy as np
    from fractions import Fraction
    rate=16000;ctx=source['context'];fps=float(Fraction(ctx['fps']))
    audio=decode_voice(source['path'],rate)
    wanted=round(source['duration_seconds']*rate)
    if abs(len(audio)-wanted)>rate*.05:raise ValueError('Decoded source duration differs from the plain voice clip')
    total=round((ctx['content_end']-ctx['timeline_start'])/fps*rate)
    start=round(source['offset_seconds']*rate)
    if start<0 or total<=start:raise ValueError('Voice is outside the source footage')
    count=min(len(audio),wanted,total-start)
    result=np.zeros(total,dtype=np.float32);result[start:start+count]=audio[:count]
    path=Path(directory)/'direct-voice.wav';path.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(path),'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate)
        f.writeframes(np.rint(np.clip(result,-1,32767/32768)*32768).astype('<i2').tobytes())
    return {'audio_path':str(path),'context':ctx,'engine':'direct_original_voice','original_voice_effects_baked':False}
