"""Window: a reel file in, an edited reel file out. DaVinci Resolve is not needed."""
import os, sys, tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk
from . import theme
from .mixing import EDITS
from .sounds import folder as sound_folder

SAMPLE = 8   # seconds; samples are free like the timeline preview, a whole reel needs the trial or a licence


def open_file(path):
    if sys.platform == 'win32': os.startfile(path)
    else:
        import subprocess
        subprocess.Popen(['open', str(path)])


def free_name(path):
    """Never write over a file that is already there."""
    path, n = Path(path), 2
    while path.exists(): path = path.with_name(f'{path.stem.rsplit(" (", 1)[0]} ({n}){path.suffix}'); n += 1
    return path


def edit_file(video, styles, language, whole, progress, cancelled):
    """Edited movies beside the video, one per style. Words are recognised once."""
    from . import licensing, reel
    if whole: licensing.require_entitlement('create_motion_text')
    video, made, cutouts = Path(video), [], {}
    edit = reel.plan(video, styles[0], language, progress=progress, cancelled=cancelled)
    for n, key in enumerate(styles, 1):
        name = EDITS[key]['name']; target = free_name(video.with_name(f'{video.stem} - {name}{"" if whole else " sample"}.mp4'))
        say = lambda x, n=n, name=name: progress(f'{name} ({n} of {len(styles)}): {getattr(x, "text", x)}')
        try: made.append(reel.render(edit, target, 1920 if whole else 720, None if n == 1 else key, None if whole else SAMPLE, say, cutouts, cancelled))
        except BaseException:
            target.unlink(missing_ok=True); [target.with_name(target.stem + end).unlink(missing_ok=True) for end in (' SFX.wav', ' SFX cues.md')]; raise
    return made


class ReelWindow:
    def __init__(self, app):
        self.app, self.file = app, ''
        win = self.win = tk.Toplevel(app.root); win.title('Glyph Motions Auto - Edit a reel file'); win.configure(bg=theme.BG); win.geometry(f'660x{235 + 25 * len(EDITS)}'); win.minsize(600, 235 + 25 * len(EDITS))
        ttk.Label(win, text='EDIT A REEL FILE', style='Section.TLabel').pack(anchor='w', padx=20, pady=(16, 2))
        ttk.Label(win, text='Pick a video of one person talking and a style. You get a finished movie beside it: big words, highlights, zooms' + (', an opening and sounds' if sound_folder().is_dir() else ' and an opening') + '. DaVinci Resolve is not needed. Your video stays on this computer.',
                  wraplength=570, foreground=theme.MUTED).pack(anchor='w', padx=20)
        row = ttk.Frame(win); row.pack(fill='x', padx=20, pady=12)
        self.shown = tk.StringVar(value='No video chosen')
        ttk.Button(row, text='Choose video…', command=self.pick).pack(side='left'); ttk.Label(row, textvariable=self.shown).pack(side='left', padx=12)
        self.style = tk.StringVar(value=next(iter(EDITS)))
        for key, edit in EDITS.items():
            line = ttk.Frame(win); line.pack(fill='x', padx=20)
            ttk.Radiobutton(line, text=edit['name'], value=key, variable=self.style, width=18).pack(side='left'); ttk.Label(line, text=edit['about'], foreground=theme.MUTED).pack(side='left')
        buttons = ttk.Frame(win); buttons.pack(fill='x', padx=20, pady=16)
        for n, (text, act) in enumerate(((f'{SAMPLE} second sample', lambda: self.go([self.style.get()], False)), ('Samples of all styles', lambda: self.go(list(EDITS), False)), ('Make the whole reel', lambda: self.go([self.style.get()], True)))):
            buttons.columnconfigure(n, weight=1); ttk.Button(buttons, text=text, command=act).grid(row=0, column=n, sticky='ew', padx=4)
        ttk.Label(win, text='Works on up to 90 seconds. Rendering uses less of the computer while DaVinci Resolve is open.', foreground=theme.MUTED, wraplength=570).pack(anchor='w', padx=20)

    def pick(self):
        file = filedialog.askopenfilename(parent=self.win, title='Choose a reel', filetypes=[('Video', '*.mp4 *.mov *.mkv *.m4v'), ('All files', '*.*')])
        if file: self.file = file; self.shown.set(Path(file).name[:48])

    def go(self, styles, whole):
        app = self.app
        if app.busy: return
        if not self.file: self.pick()
        settings = app.checked_settings() if self.file else None
        if settings is None or app.model_missing(settings): return
        def done(files): app.status.set(f'Ready: {files[0].name}' if len(files) == 1 else f'Ready: {len(files)} movies beside your video.'); open_file(files[0] if len(files) == 1 else files[0].parent)
        app.work('Editing your reel...', app.with_model(settings, lambda: edit_file(self.file, styles, settings['language'], whole, app.progress, app.cancel.is_set)), done)
