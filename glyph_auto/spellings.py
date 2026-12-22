"""My spellings: words the user corrected once are written that way in every later video. One word to one word."""
import json, re, threading

_LOCK = threading.Lock()
_EDGE = re.compile(r'^([^\w\u0900-\u0963\u0966-\u097f]*)(.*?)([^\w\u0900-\u0963\u0966-\u097f]*)$', re.S)
LIMIT = 2000


def _path():
    from .runtime import DATA
    return DATA / 'my-spellings.json'


def _parts(text):
    return _EDGE.match(str(text)).groups()


def _key(text):
    return _parts(text)[1].casefold()


def load():
    try:
        data = json.loads(_path().read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}
    return {str(k): v for k, v in data.items() if k and isinstance(v, str) and v} if isinstance(data, dict) else {}


def remember(pairs):
    """Save (heard, wanted) pairs. Returns the pairs that were kept."""
    from .runtime import write_json
    kept = []
    with _LOCK:
        table = load()
        for heard, wanted in pairs:
            key, value = _key(heard), _parts(wanted)[1]
            if not key or not value or len(value.split()) != 1 or len(key.split()) != 1 or _parts(heard)[1] == value:
                continue
            table[key] = value
            # A changed mind (a -> b, later b -> a) must not leave two rules that fight each other.
            back = table.get(value.casefold())
            if value.casefold() != key and back is not None:
                del table[value.casefold()]
            kept.append((key, value))
        if kept:
            write_json(_path(), dict(list(table.items())[-LIMIT:]))
    return kept


def forget(key):
    from .runtime import write_json
    with _LOCK:
        table = load()
        if table.pop(key, None) is not None:
            write_json(_path(), table)


def fixer(table=None):
    """word -> corrected word, or None when there is no saved spelling. Punctuation around the word is kept."""
    table = load() if table is None else table

    def fix(text):
        before, core, after = _parts(text)
        wanted = table.get(core.casefold())
        return None if wanted is None else before + wanted + after
    return fix


def changed_pairs(old, new):
    """Only clear one-word replacements in place. Added, removed or regrouped words teach nothing."""
    from difflib import SequenceMatcher
    old, new, pairs = list(old), list(new), []
    for op, a, b, c, d in SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if op == 'replace' and b - a == d - c:
            pairs += [(x, y) for x, y in zip(old[a:b], new[c:d]) if _parts(x)[1] != _parts(y)[1]]
    return pairs


class SpellingsWindow:
    def __init__(self, app):
        import tkinter as tk
        from tkinter import ttk
        from . import theme
        self.root = win = tk.Toplevel(app.root)
        win.title('Glyph Motions Auto - My spellings'); win.configure(bg=theme.BG); win.geometry('560x520'); win.transient(app.root)
        ttk.Label(win, text='MY SPELLINGS', style='Section.TLabel').pack(anchor='w', padx=20, pady=(16, 2))
        ttk.Label(win, text='When the app hears the first word, it writes the second one. Used for every new video.',
                  foreground=theme.MUTED, wraplength=510).pack(anchor='w', padx=20)
        form = ttk.Frame(win, padding=(20, 10)); form.pack(fill='x')
        self.heard, self.wanted = tk.StringVar(master=win), tk.StringVar(master=win)
        ttk.Entry(form, textvariable=self.heard, width=18).pack(side='left')
        ttk.Label(form, text='  →  ').pack(side='left')
        ttk.Entry(form, textvariable=self.wanted, width=18).pack(side='left')
        ttk.Button(form, text='Add', style='Apply.TButton', command=self.add).pack(side='left', padx=10)
        self.state = tk.StringVar(master=win)
        ttk.Label(win, textvariable=self.state, foreground=theme.AMBER, wraplength=510).pack(anchor='w', padx=20)
        bar = ttk.Frame(win, padding=(20, 12)); bar.pack(side='bottom', fill='x')
        ttk.Button(bar, text='Remove selected', command=self.remove).pack(side='left')
        ttk.Button(bar, text='Close', command=win.destroy).pack(side='right')
        self.tree = ttk.Treeview(win, columns=('heard', 'wanted'), show='headings')
        self.tree.heading('heard', text='Heard'); self.tree.heading('wanted', text='Written as')
        self.tree.pack(fill='both', expand=True, padx=20)
        self.show()

    def show(self):
        self.tree.delete(*self.tree.get_children())
        for heard, wanted in sorted(load().items()):
            self.tree.insert('', 'end', values=(heard, wanted))

    def add(self):
        if remember([(self.heard.get().strip(), self.wanted.get().strip())]):
            self.heard.set(''); self.wanted.set(''); self.state.set(''); self.show()
        else:
            self.state.set('Enter one word on each side, for example: glif → Glyph.')

    def remove(self):
        for item in self.tree.selection():
            forget(str(self.tree.item(item, 'values')[0]))
        self.show()
