"""Process/resource boundaries for the desktop app and command line."""
import importlib.util, json, os, pathlib, platform, subprocess, sys, time

ROOT=pathlib.Path(__file__).resolve().parents[1]
if getattr(sys,'frozen',False): ROOT=pathlib.Path(sys._MEIPASS)
if sys.platform=='darwin': DATA=pathlib.Path.home()/'Library/Application Support/Glyph Motions Auto'
else: DATA=pathlib.Path(os.environ.get('LOCALAPPDATA',pathlib.Path.home()/'.local/share'))/'Glyph Motions Auto'

from contextlib import contextmanager
@contextmanager
def resolve_lock(filename='resolve-worker.lock',data=None):
    """OS-owned lock is released even if a worker crashes; no stale PID bypass."""
    if filename not in ('resolve-worker.lock','automatic.lock'):raise ValueError('Unknown operation lock')
    folder=pathlib.Path(data) if data is not None else DATA
    folder.mkdir(parents=True,exist_ok=True)
    with (folder/filename).open('a+b') as handle:
        handle.seek(0); handle.write(b'1'); handle.flush(); handle.seek(0)
        try:
            if os.name=='nt':
                import msvcrt
                msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError as exc:
            message='Motion Text is already running in another Auto window. Wait for it to finish.' if filename=='automatic.lock' else 'Another GMA Resolve operation is running'
            raise RuntimeError(message) from exc
        try: yield
        finally:
            handle.seek(0)
            if os.name=='nt': msvcrt.locking(handle.fileno(),msvcrt.LK_UNLCK,1)
            else: fcntl.flock(handle.fileno(),fcntl.LOCK_UN)

def write_json(path,value):
    path=pathlib.Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8'); tmp.replace(path)

def doctor():
    import shutil
    from . import __version__
    from .transcription import gpu_diagnostics
    return {'app':'Glyph Motions Auto','version':__version__,'platform':platform.platform(),
            'python':sys.version.split()[0],'python_path':sys.executable,
            'speech_available':bool(importlib.util.find_spec('faster_whisper')),
            'speech_gpu':gpu_diagnostics(),
            'ffmpeg':shutil.which('ffmpeg'),'ffprobe':shutil.which('ffprobe'),
            'resolve_api':str(api_dir()),'resolve_api_available':(api_dir()/'Modules/DaVinciResolveScript.py').is_file(),
            'resource_root':str(ROOT),'seed_available':(ROOT/'fusion/GMA_Caption_Seed_v1.drb').is_file(),
            'model_cache':str(pathlib.Path.home()/'.cache/huggingface/hub')}

def api_dir():
    if os.name=='nt': return pathlib.Path(os.environ.get('PROGRAMDATA','C:/ProgramData'))/'Blackmagic Design/DaVinci Resolve/Support/Developer/Scripting'
    return pathlib.Path('/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting')

def worker_command(request_path):
    if getattr(sys,'frozen',False):
        return [str(resolve_python()),'-u','-m','glyph_auto.cli','worker',str(request_path)]
    return [sys.executable,'-u','-m','glyph_auto.cli','worker',str(request_path)]

def resolve_python():
    """The native Resolve bridge needs a normal CPython host, outside PyInstaller."""
    candidates=[]
    override=os.environ.get('GMA_RESOLVE_PYTHON')
    if override:candidates.append(pathlib.Path(override))
    candidates.append(ROOT/'resolve-python/python.exe')
    if os.name=='nt':
        import winreg
        for hive in (winreg.HKEY_CURRENT_USER,winreg.HKEY_LOCAL_MACHINE):
            try:
                with winreg.OpenKey(hive,r'Software\Python\PythonCore\3.10\InstallPath') as key:
                    candidates.append(pathlib.Path(winreg.QueryValue(key,None))/'python.exe')
            except OSError:pass
        candidates.append(pathlib.Path(os.environ.get('LOCALAPPDATA',''))/'Programs/Python/Python310/python.exe')
    else:
        # macOS: python.org framework, Homebrew (Apple silicon / Intel) and the Xcode tools Python.
        for text in ('/Library/Frameworks/Python.framework/Versions/3.10/bin/python3.10',
                     '/opt/homebrew/bin/python3.10','/usr/local/bin/python3.10','/usr/bin/python3'):
            candidates.append(pathlib.Path(text))
    for candidate in candidates:
        if candidate.is_file():return candidate.resolve()
    raise RuntimeError('Resolve connection needs CPython 3.10. Install it or set GMA_RESOLVE_PYTHON to its python executable. Standalone bridge runtime is not bundled yet.')


def worker_env():
    env=os.environ.copy()
    env['RESOLVE_SCRIPT_API']=str(api_dir())
    if os.name=='nt':
        env['RESOLVE_SCRIPT_LIB']='C:/Program Files/Blackmagic Design/DaVinci Resolve/fusionscript.dll'
        env['PYTHONHOME']=str(resolve_python().parent) if getattr(sys,'frozen',False) else sys.base_prefix
    else: env['RESOLVE_SCRIPT_LIB']='/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so'
    env['PYTHONPATH']=str(ROOT)+os.pathsep+str(api_dir()/'Modules')
    env['PYTHONIOENCODING']='utf-8'; env['PYTHONUNBUFFERED']='1';env['PYTHONUTF8']='1'
    return env

def run_worker(request,timeout=120,progress=lambda _:None,cancelled=lambda:False):
    import queue, threading, uuid
    from .progress import worker_progress
    folder=DATA/'jobs'/uuid.uuid4().hex; folder.mkdir(parents=True,exist_ok=True)
    request={**request,'result_path':str(folder/'result.json'),'cancel_path':str(folder/'cancel'),'progress_events':True}
    path=folder/'request.json'; write_json(path,request)
    kwargs={'creationflags':subprocess.CREATE_NO_WINDOW} if os.name=='nt' else {}
    proc=subprocess.Popen(worker_command(path),env=worker_env(),cwd=str(ROOT),stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',**kwargs)
    q=queue.Queue()
    def consume():
        with proc.stdout:
            for line in proc.stdout: q.put(line.rstrip())
        q.put(None)
    threading.Thread(target=consume,daemon=True).start()
    started=time.monotonic(); logs=[]
    while True:
        try:
            line=q.get(timeout=.1)
            if line is None:
                break
            update=worker_progress(line); logs.append(str(update)); progress(update)
        except queue.Empty: pass
        if cancelled(): (folder/'cancel').touch(exist_ok=True)
        if time.monotonic()-started>timeout:
            (folder/'cancel').touch(exist_ok=True)
            proc.terminate(); proc.wait(timeout=5)
            raise RuntimeError('Resolve worker timed out. A partial GMA track may need inspection; Resolve was left running.')
    # The pipe can close just before the result is committed and the worker exits.
    try:
        proc.wait(timeout=max(.1, timeout - (time.monotonic() - started)))
    except subprocess.TimeoutExpired:
        (folder/'cancel').touch(exist_ok=True)
        proc.terminate(); proc.wait(timeout=5)
        raise RuntimeError('Resolve worker timed out. A partial GMA track may need inspection; Resolve was left running.') from None
    (folder/'worker.log').write_text('\n'.join(logs),encoding='utf-8')
    result_path=folder/'result.json'
    result=json.loads(result_path.read_text(encoding='utf-8')) if result_path.exists() else {}
    if result.get('type') == 'InterruptedError':
        raise InterruptedError(result.get('error') or 'Resolve operation cancelled')
    if proc.returncode or result.get('error'):
        raise RuntimeError(result.get('error') or '\n'.join(logs[-8:]) or 'Resolve worker stopped without a result')
    return result
