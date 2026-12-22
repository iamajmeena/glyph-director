"""Blue Orbit: how its one reel is built, line by line. Every word races in the moment it is said, straight or
along a circle, and is sharp at once; small words are white, the word that matters is blue and heavy. The camera never stands still."""
import math
from . import amber, space as s
from .amber import BOTTOM, EDGE, TOP, WALL, faults                             # one free area and one face check for every style

PARTS = {'orbit': ('low', .82, .50, .42), 'wall': ('top', .82, .50, .50), 'pair': ('low', .98, .50, .37), 'stairs': ('low', .90, .50, .36), 'halo': ('top', 1.0, .50, .42), 'bow': ('low', .90, .50, .38)}
NEEDS_WORD = ('wall', 'halo')
CENTRED = tuple(PARTS)
STEADY = True
TONES, DEEP, BEHIND, LOUD = {'': 'sky'}, ('wall',), ('wall',), ('wall', 'pair')
SOUNDS = {'orbit': 'roll', 'wall': 'back', 'pair': 'loud', 'halo': 'roll', 'bow': 'draw'}
SKY = (.44, .714, .902)


def longest_ago(parts, recent): return min(parts, key=lambda p: max((n for n, r in enumerate(recent, 1) if r == p), default=0))


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins."""
    order = ['orbit', '|', 'wall', 'pair', '|', 'stairs', '|', 'halo', 'bow', '|', 'wall', 'orbit', '|', 'pair', '|', 'halo', 'stairs', '|', 'wall', 'bow', '|']
    result, at, fresh, taken, recent = [], 0, True, set(), []; shows = [bool(w.get('pictures')) for w in wishes]
    fits = {'orbit': lambda n: 2 <= n <= 5, 'pair': lambda n: n <= 4, 'stairs': lambda n: 2 <= n <= 3, 'bow': lambda n: n >= 2}
    for i, words in enumerate(lines):
        fits['pair'] = lambda n, end=words[-1]: n <= 4 and len(end) > 3           # its last word is the largest: never a filler
        while order[at % len(order)] == '|': fresh = True; at += 1
        part, count = order[at % len(order)], len(words); has = keys[i] is not None and 3 <= len(words[keys[i]]) <= 11
        if feels[i] and has or shows[i] and has: part = 'wall'                    # what matters stands large behind him
        if part in NEEDS_WORD and not has or part == 'halo' and (count > 5 or len(words[keys[i]]) > 9): part = longest_ago([p for p in fits if fits[p](count)] or ['bow'], recent)
        low = [p for p in fits if fits[p](count) and p not in recent[-1:]] or ['bow' if count > 1 else 'pair']
        if part in fits and (not fits[part](count) or part in recent[-1:]): part = longest_ago(low, recent)
        said = [w.get('words') for w in wishes[max(0, i - 1):i + 1]]
        if i and recent[-1] in NEEDS_WORD and not feels[i] and not shows[i] and not shows[i - 1] and result[-1][0] in NEEDS_WORD and all(said) and said[1][0][1] - said[0][keys[i - 1] or 0][1] < 1.4: part = part if part in fits else longest_ago(low, recent); fresh = False          # the large word needs time to be read: the next line joins it on the chest
        part = wishes[i].get('part') or part; zone = {PARTS[part][0]}; new = wishes[i].get('scene', fresh) or not i or shows[i] or part in NEEDS_WORD or bool(zone & taken)
        taken = zone if new else taken | zone; result.append((part, bool(new))); recent.append(part); fresh = False; at += 1
    return result


def put(L, w, x, y, em, z, how, blue=False, **more):
    return shaded(L.text((w[0].lower(), *w[1:]), x, y, em, z, how, font='black' if blue else 'bold', track=-.055, fill='sky' if blue else 'white', **more), blue)


def shaded(p, blue): p['shade'] = .30 if blue else .46; return p


def row(L, words, y, em, z, how='dash', key=None, wide=1 - 2 * EDGE, x=.5, **more):
    """Words side by side round x, each when it is said, from the left and from the right in turn; the strong one blue and a little larger."""
    if not words: return
    fonts = [('black', 1.22) if w is key else ('bold', 1) for w in words]; gap = .20; long = sum(s.width(w[0].lower(), f, -.055) * k for w, (f, k) in zip(words, fonts)) + gap * (len(words) - 1); em = min(em, wide / long); at = x - long * em / 2
    for n, (w, (f, k)) in enumerate(zip(words, fonts)):
        half = s.width(w[0].lower(), f, -.055) * k * em / 2; put(L, w, at + half, y, em * k, z, how if n % 2 == 0 else {'dash': 'dash-'}.get(how, how), w is key, **more); at += 2 * half + gap * em
    return em


def circle(L, words, x, y, r, middle, em, z, under=True, key=None, most=150, strong=1.35, behind=False, first=None):
    """Words one after the other on a circle, each races along it to its place. The strong one is larger, blue and stands a little further in."""
    size = [strong if w is key else 1 for w in words]; wide = [s.width(w[0].lower(), 'black' if w is key else 'bold', -.055) * k for w, k in zip(words, size)]; gap = .26; total = sum(wide) + gap * (len(words) - 1); em = min(em, math.radians(most) * r / total); at = -total * em / 2
    for n, (w, k, long) in enumerate(zip(words, size, wide)):
        angle = middle + math.degrees((at + long * em / 2) / r); at += (long + gap) * em; blue = w is key
        p = L.add(s.word(w[0].lower(), w[1], L.until, L.at(x, y, z), em * k * L.u(z), font='black' if blue else 'bold', track=-.055, fill='sky' if blue else 'white', how=first if first and not n else 'sweep' if under else 'sweep-', circle=(r * L.u(z), angle, under), behind=behind and blue)); shaded(p, blue)


def stage(L, part, key, rest, tone, i, mates=()):
    words, r = L.words, L.ratio; big = [w for w in words if w not in rest]; strong = big[0] if big and len(words) > 1 else None; before = [w for w in rest if big and w[1] < big[0][1]]; after = [w for w in rest if w not in before]; low_mate = any(PARTS[m][0] == 'low' for m in mates)
    if part == 'wall':
        z = -.12; text = ' '.join(w[0] for w in big).lower(); em = (1 - 2 * WALL) / s.width(text, 'black', -.055); above = rest if low_mate or L.shows else before; top = TOP + (.052 if above else .01); foot = max(L.crown + .060, top + .235); high = min(.27, foot - top)
        tall = max(1, min(1.45, high * r / (em * s.cap('black')))); em = min(em, high * r / (tall * s.cap('black'))); up = foot - em * tall * s.cap('black') / r
        p = shaded(L.text((text, *big[0][1:]), .5, foot, em, z, 'dash-', font='black', track=-.055, tall=tall, fill='sky', behind=True), True); p['grain'] = True
        row(L, above, max(TOP + .02, up - .014), .075, z + .02, behind=True)
        if not (low_mate or L.shows): row(L, after, min(BOTTOM - .025, L.chin + .135), .115, .07)
    elif part == 'halo':                                                        # the strong word bends over the hair, the others stand round the head
        radius = max(L.rx * 1.30, L.ry * r * 1.10); em = min(.135, math.radians(112) * radius / s.width(big[0][0].lower(), 'black', -.055)); half = math.degrees(s.width(big[0][0].lower(), 'black', -.055) * em / 2 / radius)
        circle(L, big, L.x, L.y, radius, 0, em, -.06, False, big[0], strong=1, most=112, behind=True); R = min(radius * 1.17, max(radius * 1.03, min(.885 - L.x, L.x - .05) - .045)); side = min(.060, *(math.radians(74) * R / max(.4, s.width(' '.join(w[0] for w in v).lower(), 'bold', -.04)) for v in (before, after) if v)) if rest else .06
        for v, sign in ((before, -1), (after, 1)):
            if v: long = math.degrees((sum(s.width(w[0].lower(), 'bold', -.055) for w in v) + .26 * (len(v) - 1)) * side / R); circle(L, v, L.x, L.y, R, sign * (half + 9 + long / 2), side, .02, False)
    elif part == 'orbit':
        radius = min(.40, .50 * (BOTTOM - L.y) * r + .08); y = BOTTOM - radius / r - .010; circle(L, words, .5, y, radius, 0, .120, .10, key=strong, most=142, first='fly' if not i else None)
    elif part == 'bow':
        rows = [words] if len(words) < 5 else [words[:len(words) // 2], words[len(words) // 2:]]; R = .62
        for n, v in enumerate(rows): low = min(BOTTOM - .015, L.chin + .150 + (.075 if len(rows) > 1 else .02)) - .075 * (len(rows) - 1 - n); circle(L, v, .5, low - R / r, R, 0, .115, .07 + .03 * n, key=strong, most=70, strong=1.3)
    elif part == 'pair':
        last = words[-1]; z = .09; em = min(.21, .66 / s.width(last[0].lower(), 'bold', -.055)); y = min(BOTTOM - .02, L.chin + .085 + .80 * em / r); put(L, last, .5 + (.03 if len(words) > 1 else 0), y, em, z, 'dash', last is strong)
        row(L, words[:-1], y - .80 * em / r - .008, .078, z - .02, x=.47, key=strong)
    elif part == 'stairs':                                                      # the newest word falls in on top and pushes the others down
        count = len(words); z = .08; top = L.chin + .066; em = min(.135, *(.60 / s.width(w[0].lower(), 'black' if w is strong else 'bold', -.055) for w in words), (BOTTOM - .012 - top) * r / max(1, count - 1) / .92)
        for n, w in enumerate(words): p = put(L, w, .5 + (0, .025, -.02, .015)[n % 4], top, em, z, 'drop', w is strong); p['pushed'] = [v[1] for v in words[n + 1:]]; p['row'] = -.92 * em * L.u(z); p['keep'] = True


def finish(scene, clips, end):
    """The camera keeps going in; at some cuts it races through the words; a thin arrow points at a picture."""
    keys, pieces = scene['keys'], scene['pieces']; scene['push'], scene['rush'], scene['flash'] = .030, [], []; cuts = [(n, k[0]) for n, k in enumerate(keys) if k[2]]; last = -9
    for n, at in cuts:
        if clips[n - 1]['part'] in ('orbit', 'halo', 'bow') and at - last > 7: scene['rush'].append(at); last = at
    for p in pieces:
        if p['kind'] == 'word' and not p['behind'] and not p.get('pushed') and p['how'] != 'drop': p['drift'] = .028
    for c in [p for p in pieces if p['kind'] == 'card' and not p['behind']]:
        x, y, z = c['spot']; wide = c['size']; high = wide * amber.card_shape(c['file']); a, b = (x + .40 * wide, y - high / 2 - .135), (x + .30 * wide, y - high / 2 - .016)
        pieces.append(dict(kind='arrow', start=c['start'] + .28, end=c['end'], spot=(0, 0, z + .004), points=[a, (a[0] + .075, a[1] + .055), b], behind=False, how=''))


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
