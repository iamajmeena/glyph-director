"""One family of sounds, few of them, and a real sound for the few words that have one. Files take turns inside the family; what would repeat too soon stays silent.
Names are files inside the user's own sound folder (nothing is shipped); what is missing there is skipped."""
import re

A, U, S1 = 'SaaS-sound-design/', 'UIWAVE/', 'vidxvisuals-SFX/Special (Saas)/'
D, I, H, K = 'vidxvisuals-SFX/Detail SFX/UI/', 'vidxvisuals-SFX/Detail SFX/IRL/', 'vidxvisuals-SFX/Detail SFX/Impact/', 'vidxvisuals-SFX/Detail SFX/Shutters/'
G = 'vidxvisuals-SFX/General Sfx/'; W, P, C, O, T, B, M = G + 'Swoosh/SWOOSH_', G + 'Paper Sound Effects/PAPER_SOUND_EFFECTS_', G + 'Clicks/CLICKS_', G + 'pop/POP_', G + 'Ui Sound/UI_SOUND_', G + 'Hits/Subdrop Low/SUBDROP_LOW_', 'vidxvisuals-SFX/Movement SFX/Whoosh/'

# only things that really make a sound: word -> its own sound. Ideas (smooth, storage, render) get none. A big word never gets one: there the user's favourites play alone
MEANS = {
    'money': ('paisa paise paison rupaye rupaya rupees rupee money dollar dollars kamai cash', (I + 'Cash Register', I + 'Kaching'), .22, .9),
    'cut': ('cut kaat kaato scissors', (I + 'Scissors',), .20, .4),
    'type': ('type typing likho likhna keyboard', (I + 'Keyboard Typing 2', I + 'Keyboard Typing 1'), .16, .7),
    'photo': ('photo photos camera screenshot', (K + 'Shutter 2', K + 'Shutter 4'), .20, .4),
    'phone': ('notification notifications message messages', (D + 'Apple Notification',), .17, .7),
    'time': ('clock ghadi timer deadline', (I + 'Clock Ticking',), .20, 1.0),
    'right': ('solution perfect sahi solved safe', (S1 + 'Positive',), .15, .8),
    'wrong': ('error galat wrong fail', (S1 + 'Negative',), .17, .6),
    'press': ('click button dabao', (S1 + 'Click 3',), .22, .3)}
THEME = {word: theme for theme, (words, *_) in MEANS.items() for word in words.split()}

# The user's order of packs. Layer 1 (UIWAVE, SaaS-sound-design): every big word and every impact, nothing else there. Layer 2 (Special (Saas)): the small movements. Layer 3, all other folders: at most 30% of a reel
FIRST, SECOND, OTHERS = (A, U), (S1,), .30
MAIN = {'open': (U + 'Shield Flicker', A + 'Warps'), 'back': (A + 'Impact, Bass', A + 'Hit', U + 'Worm Rise'), 'loud': (A + 'Swoosh, woosh', U + 'Sand Shift', A + 'Warps'), 'cover': (A + 'Swoosh, woosh', U + 'Sand Shift'), 'roll': (A + 'Swoosh, woosh', U + 'Sand Shift'),
        'prop': (A + 'Ripple Textures', A + 'Warps', A + 'Granular'), 'picture': (A + 'Granular', A + 'Ripple Textures'), 'mood': (A + 'Bass Dive', U + 'Storm Wall'), 'end': (U + 'Ground Pulse', A + 'Hit'), 'draw': (U + 'Sand Shift', A + 'Swoosh, woosh'), 'dots': (A + 'Granular', A + 'Ripple Textures'),
        'thud': (A + 'Hit', A + 'Impact, Bass', A + 'Granular')}
MORE = {'tick': (S1 + 'Click', S1 + '5. Click'), 'spin': (S1 + 'Whoosh Deep Short',), 'pop': (S1 + 'Select', S1 + 'Click 2'), 'click': (S1 + 'Click',)}
REST, MOST = 1.6, 5        # seconds before a file may be heard again; how often in half a minute. When all have been heard: silence, not another file
QUICK = {'tick', 'keys'}   # the very quiet clicks of the words may follow each other sooner


def theme_of(word):
    word = re.sub(r"[^\w-]", '', str(word)).lower()
    return THEME.get(word)


class Turns:
    """Hands out files: the first of the list as long as it is fresh, otherwise the one that has rested longest. None when every one of them would repeat too soon."""
    def __init__(self, find, seconds=30): self.find, self.heard, self.most = find, {}, max(MOST, round(MOST * seconds / 30))

    def rest(self, file, at): return min((abs(at - t) for t in self.heard.get(file.name, ())), default=1e9)

    def take(self, names, at, must=False, rest=REST):
        files = [f for f in map(self.find, dict.fromkeys(names)) if f]; fresh = [f for f in files if self.rest(f, at) >= rest and len(self.heard.get(f.name, ())) < self.most]
        if not fresh and not (must and files): return None
        file = min(fresh, key=lambda f: (len(self.heard.get(f.name, ())), files.index(f))) if fresh else max(files, key=lambda f: (-len(self.heard.get(f.name, ())), self.rest(f, at)))
        self.heard.setdefault(file.name, []).append(at); return file


def meanings(said, heroes=()):
    """[(seconds, theme, word)] of the words that have a sound of their own: the big words first, at most one in 3 s, the same meaning not again within 6 s."""
    heroes = {re.sub(r'[^\w-]', '', h).lower() for h in heroes if h}; found = [(w[1], theme_of(w[0]), w[0]) for w in said if theme_of(w[0])]; chosen = []
    for at, theme, word in sorted(found, key=lambda f: (re.sub(r'[^\w-]', '', f[2]).lower() not in heroes, f[0])):
        if all(abs(at - c[0]) >= (6 if c[1] == theme else 3) for c in chosen): chosen.append((at, theme, word))
    return sorted(chosen)


def layer(file):
    path = str(file).replace('\\', '/'); return 1 if any('/' + f in path for f in FIRST) else 2 if any('/' + f in path for f in SECOND) else 3


def balanced(picked):
    """At most 30% from the other folders: the quietest of those go first. The layers of a break belong together and stay."""
    keep = list(picked)
    while True:
        others = [p for p in keep if layer(p['file']) == 3]; spare = [p for p in others if not p['why'].startswith('crack')]
        if not spare or len(others) <= OTHERS * len(keep): return keep
        keep.remove(min(spare, key=lambda p: (p['peak'], -p['at'])))
