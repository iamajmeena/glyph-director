"""Crimson Room: how its one reel is built, line by line. The whole room is one red, he keeps his colours; a very tall
steel word stands behind his head, a thin slanted line over it, a signature under it; slanted labels race in over the chest; glass pages and cards."""
import math
from . import amber, space as s
from .amber import BOTTOM, EDGE, TOP, WALL, faults                             # one free area and one face check for every style
from .crimson_paint import BOX

PARTS = {'tower': ('top', .84, .50, .425), 'labels': ('low', .84, .50, .425), 'lens': ('low', .84, .50, .425), 'meter': ('top', .84, .50, .425), 'page': ('page', .90, .50, .42)}
NEEDS_WORD = ('tower', 'page')
CENTRED = ('tower', 'labels', 'lens', 'meter')
STEADY = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, ('tower', 'meter'), ('tower', 'meter'), ('tower', 'labels', 'meter')
SOUNDS = {'tower': 'back', 'labels': 'loud', 'lens': 'prop', 'meter': 'dots', 'page': 'cover'}
WEAK = set('ka ke ki ko se mein me ne to hai hain ho kar bhi hi par pe ye yeh woh wo jo is isme iska iske us ek aur a an the of to in on at is are it and or for tha thi the'.split())
BLACK, WHITE = (.02, .015, .015), (1, 1, 1)


def longest_ago(parts, recent): return min(parts, key=lambda p: max((n for n, r in enumerate(recent, 1) if r == p), default=0))


def number_in(words): return next((n for n, w in enumerate(words) if w.strip('.,!?%+₹$').replace(',', '').isdigit() and len(w) < 10), None)


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins."""
    order = ['tower', 'labels', '|', 'tower', 'labels', '|', 'lens', '|', 'tower', 'labels', '|', 'page', 'page', '|']
    result, at, fresh, taken, recent = [], 0, True, set(), []
    pictures = [[v for v in w.get('pictures', ()) if not v.get('logo')] for w in wishes]; shows = [bool(w.get('pictures')) for w in wishes]
    def small(i, count):                                                         # a line without a strong word opens a scene on the chest; the tall word of the next line then rises behind him
        ready = i + 1 < len(lines) and keys[i + 1] is not None and not shows[i + 1]; return longest_ago(('labels', 'lens') if 2 <= count <= 5 else ('labels',), recent) if ready else 'page'
    for i, words in enumerate(lines):
        while order[at % len(order)] == '|': fresh = True; at += 1
        part, count = order[at % len(order)], len(words); has = keys[i] is not None and 3 <= len(words[keys[i]]) <= 12 and words[keys[i]].lower() not in WEAK; digit = number_in(words); opens = fresh
        if part == 'page' and (i + 1 >= len(lines) and recent[-1:] != ['page'] or feels[i]) or recent[-2:] == ['page', 'page'] and part == 'page': part = 'tower'
        if part == 'lens' and (has or not 2 <= count <= 5): part = 'tower'
        if feels[i] and has: part = 'tower'
        if digit is not None and not feels[i]: part = 'meter'
        if shows[i]: part = 'page' if len(pictures[i]) in (1, 2) else 'labels'
        if part == 'tower' and not has: part = 'labels' if recent[-1:] in (['tower'], ['meter']) or not i else small(i, count)
        said = [w.get('words') for w in wishes[max(0, i - 1):i + 1]]
        if i and recent[-1] in ('tower', 'meter') and not shows[i] and not shows[i - 1] and not feels[i] and part != 'meter' and all(said) and said[1][0][1] - said[0][keys[i - 1] or 0][1] < 1.4: part = 'labels'; opens = False          # the tall word needs time to be read: the next line joins it on the chest
        if part == 'labels' and recent[-1:] in (['tower'], ['meter']) and not shows[i]: opens = False
        elif part == 'labels' and not shows[i]: part = 'tower' if has else small(i, count)
        part = wishes[i].get('part') or part; zone = {PARTS[part][0]}; under = part == 'tower' and result and result[-1][1] and recent[-1] in ('labels', 'lens') and not shows[i] and not shows[i - 1]; opens = opens and not under; join = part == 'page' and recent[-1:] == ['page'] and recent[-2:] != ['page', 'page'] and not shows[i] and not shows[i - 1]
        new = wishes[i].get('scene', opens and not join) or not i or shows[i] or shows[i - 1] or part in ('tower', 'meter', 'lens') and not under or (part == 'page') != (recent[-1:] == ['page']) or bool(zone & taken) and not join
        taken = zone if new else taken | zone; result.append((part, bool(new))); recent.append(part); fresh = False; at += 1
    return result


def calm(L): return L.until - L.words[-1][1] > .40                           # the last word has been read: the scene may leave with a movement


def tower(L, words, x0, x1, foot, high, z):
    """Very tall steel letters that fill x0..x1, each word when it is said; they stand on `foot`. Returns the height really used."""
    gap = .13; texts = [w[0].upper() for w in words]; long = sum(s.width(v, 'steel', .012) for v in texts) + gap * (len(texts) - 1); em = (x1 - x0) / long; tall = high * L.ratio / (em * s.cap('steel'))
    if tall < .48: em *= tall / .48; tall = .48
    if tall > 1.25: tall = 1.25                                                  # a long word stays lower: its letters never get thinner than in the reel
    x = .5 * (x0 + x1) - long * em / 2
    for n, (w, text) in enumerate(zip(words, texts)):
        wide = s.width(text, 'steel', .012) * em; p = L.text((text, *w[1:]), x + wide / 2, foot, em, z, 'sprout', font='steel', track=.012, tall=tall, fill='steel', behind=True); p['bloom'] = calm(L); p['grain'] = True; x += wide + gap * em
    return em * tall * s.cap('steel') / L.ratio


def slim(L, words, x, y, em, z, wide, behind=False):
    """The thin slanted line."""
    if not words: return
    gap = .26; long = sum(s.width(w[0], 'light2', -.045) for w in words) + gap * (len(words) - 1); em = min(em, wide / long); at = x - long * em / 2
    for w in words: half = s.width(w[0], 'light2', -.045) * em / 2; p = L.text(w, at + half, y, em, z, 'mist', font='light2', track=-.045, slant=11, behind=behind); p['bloom'] = behind and calm(L); p['shade'] = .35 if behind else .60; at += 2 * half + gap * em


def signature(L, words, y, z, x0=None):
    """Written under the right end of the tall word, beside his head. More than fits goes into a second row."""
    if not words: return
    right = .880; left = max(.50, x0 or L.x + L.rx * 1.06); wide = right - left; long = lambda row: sum(s.width(w[0], 'sign', 0) for w in row) + .20 * (len(row) - 1)
    rows = min(([words[:n], words[n:]] if n < len(words) else [words] for n in range(1, len(words) + 1)), key=lambda rows: max(long(r) for r in rows) * (1 if len(rows) > 1 else .85)); em = min(.150, wide / max(long(r) for r in rows))
    for n, row in enumerate(rows):
        x = right - long(row) * em
        for w in row: half = s.width(w[0], 'sign', 0) * em / 2; p = L.text(w, x + half, y + (n * .62 * em + .10 * em) / L.ratio, em, z, 'mist', font='sign', track=0); p['bloom'] = calm(L); p['bold'] = .020; p['shade'] = .45; x += 2 * half + .20 * em


def labels(L, words):
    """One to three slanted boxes: small white, large black, red at the right end; each races in from the other side."""
    count = len(words); cut = {1: (0, 0), 2: (0, 1), 3: (0, 2), 4: (1, 3), 5: (2, 4), 6: (2, 4)}.get(count, (count // 3, 2 * count // 3)); rows = [(k, r) for k, r in (('white', words[:cut[0]]), ('black', words[cut[0]:cut[1]]), ('red', words[cut[1]:])) if r]
    r, z, lean, gap = L.ratio, .07, -7.5, .20; high = s.cap('label'); long = lambda row: sum(s.width(w[0].upper(), 'label', .01) for w in row) + gap * (len(row) - 1); size = {'white': .76, 'black': 1, 'red': .92}; pad = .17
    widest = 1 - 2 * EDGE - .03; tilt = math.tan(math.radians(-lean)); em = min(.150, *(widest / ((long(row) + 2 * pad) * size[k]) for k, row in rows)); top = L.chin + .022; step = high + 2 * .13
    total = lambda e: (sum(size[k] * step for k, _ in rows) * e + tilt * max((long(row) + 2 * pad) * size[k] for k, row in rows) * e) / r; em = min(em, em * (BOTTOM - .005 - top) / total(em)); main = max((long(row) + 2 * pad) * size[k] * em for k, row in rows); u = L.u(z)
    middle = min(BOTTOM - total(em) / 2 - .006, top + total(em) / 2 + .012); c = L.at(.5, middle, z); up = math.radians(lean); y = -sum(size[k] * step for k, _ in rows) * em / 2
    for n, (k, row) in enumerate(rows):
        e = em * size[k]; wide = (long(row) + 2 * pad) * e; tall = step * e; x = -main / 2 + (.02 if k == 'white' else 0) if k != 'red' else main / 2 - wide
        if len(rows) == 1: x = -wide / 2
        race = ('dash-', 'dash', 'dash')[n % 3] if k != 'red' else 'dash'; leave = (-1, 1, -1)[n % 3] if L.until - words[-1][1] > .42 else 0; line = y + tall / 2 + high * e / 2; y += tall
        def spot(px, py, depth): return (c[0] + (px * math.cos(up) - py * math.sin(up)) * u, c[1] + (px * math.sin(up) + py * math.cos(up)) * u, depth)
        box = L.add(dict(kind='slab', start=row[0][1], end=L.until, spot=spot(0, 0, z - .001 + .0004 * n), turn=(0, 0, lean), box=(x * u, (line - high * e - .13 * e) * u, 0, (line + .13 * e) * u), told=[], fill={'white': WHITE, 'black': BLACK, 'red': BOX}[k], race=race, leave=leave, behind=False, how=race, sound='spin')); at = x + pad * e
        for m, w in enumerate(row):
            half = s.width(w[0].upper(), 'label', .01) * e / 2; box['told'].append((w[1], (at + 2 * half + pad * e) * u)); p = L.add(s.word(w[0].upper(), w[1], L.until, spot(at + half, line, z + .0004 * n), e * u, font='label', track=.01, how=race if not m else 'write', fill='black' if k == 'white' else 'white', turn=(0, 0, lean))); p['flat'] = True; p['leave'] = leave; at += 2 * half + gap * e


def stage(L, part, key, rest, tone, i, mates=()):
    words, r = L.words, L.ratio; big = [w for w in words if w not in rest]; mate = L.shows
    if part == 'page': L.add(dict(kind='page', start=max(0, L.start - .03), end=L.until, spot=(0, 0, .5), words=[(w[0], w[1], w in big) for w in words], behind=False, how='', sound='spin')); return
    if part == 'tower':
        z = -.12; n = words.index(big[0]); strong = lambda w: len(w[0]) > 3 and w[0].lower() not in WEAK
        if len(big) == 1 and len(big[0][0]) < 8:                                 # two strong words side by side, as REAL ESTATE
            if n + 1 < len(words) and strong(words[n + 1]) and len(big[0][0]) + len(words[n + 1][0]) < 13: big = words[n:n + 2]
            elif n and strong(words[n - 1]) and len(big[0][0]) + len(words[n - 1][0]) < 13: big = words[n - 1:n + 1]
        first, last = words.index(big[0]), words.index(big[-1]); before, after = words[:first], words[last + 1:]; foot = L.crown + .062; top = max(TOP + (.050 if before else .015), foot - .29); used = tower(L, big, WALL + .005, 1 - WALL - .005, foot, foot - top, z)
        slim(L, before, .5, foot - used - .013, .075, z + .01, .80, True); own = after[len(after[0][0]) > 3 and after[0][0].lower() not in WEAK:] if len(after) > 2 and not mate else []; signature(L, after[:len(after) - len(own)], foot + .012, .02)
        if own:
            old = len(L.pieces); labels(L, own)
            for p in L.pieces[old:]: p['end'] = min(p['end'], getattr(L, 'stop', p['end']))          # the next line may bring its own boxes
        if tone == 'good': c = L.at(max(.135, L.x - L.rx - .15), L.crown + .075, z + .04); L.add(dict(kind='shield', start=big[0][1] + .10, end=L.until, spot=c, size=.105 * L.u(z + .04), behind=True, how='', sound='ping'))
    elif part == 'meter':
        n = number_in([w[0] for w in words]); n = len(words) - 1 if n is None else n; w = words[n]; text = w[0].strip('.,!?'); digits = ''.join(c for c in text if c.isdigit()); value = int(digits or 0); label = words[n - 1] if n else None; z = -.08; wide, high = .66, .185; y = max(TOP + .02 + high / 2, L.crown + .03 - high / 2); c = L.at(.5, y, z); u = L.u(z)
        L.add(dict(kind='meter', start=max(0, (label or w)[1] - .10), end=L.until, spot=c, box=(wide * u, high * r * u), label=label[0].capitalize() if label else '', said=label[1] if label else 0, tell=w[1], before=text[:next((k for k, ch in enumerate(text) if ch.isdigit()), 0)], after=text[len(text.rstrip('%+')):], value=value, low=100 if not value else 0, behind=True, how='', sound='pour', told=[v for v in (label, w) if v]))
        others = [v for v in words if v is not w and v is not label]
        if others and 'labels' not in mates: labels(L, others)
        elif others: slim(L, others, .5, y - high / 2 - .012, .070, z + .01, .80, True)
    elif part == 'labels': labels(L, words)
    elif part == 'lens':
        z = .06; half = max(1, (len(words) + 1) // 2); rows = [v for v in (words[:half], words[half:]) if v]; em = .112; y = L.chin + .072
        for n, row in enumerate(rows): slim(L, row, .5 + (.02, -.02)[n % 2], y + n * .92 * em / r, em, z, .74)
        c = L.at(.60, y + .30 * em / r, z + .02); L.add(dict(kind='lens', start=L.start, end=L.until, spot=c, size=.155 * L.u(z + .02), behind=False, how='', sound='pop'))


def finish(scene, clips, end):
    """One red light for the whole reel; it opens on his white shape and a red circle; over-exposed cuts, one with warm light in it."""
    pieces, keys = scene['pieces'], scene['keys']; scene['grade'] = 'crimson'; scene['push'] = .012; scene['white'], scene['iris'] = [0], (.09, .42); cuts = [k[0] for k in keys if k[2]]; scene['flash'], scene['leak'] = [], []
    pages = sorted((p for p in pieces if p['kind'] == 'page'), key=lambda p: p['start']); kept = []
    for p in pages:
        if kept and not any(kept[-1]['start'] + .05 < c <= p['start'] + .05 for c in cuts): kept[-1]['words'] += p['words']; kept[-1]['end'] = max(kept[-1]['end'], p['end'])
        else: kept.append(p)
    for n, p in enumerate(kept): p['slab'] = n % 2 == 1
    cards = {}
    for p in pieces:
        if p['kind'] == 'card': cards.setdefault(round(p['start'], 2), []).append(p)
    drop = set()
    for start, group in cards.items():
        page = next((p for p in kept if p['start'] - .05 <= start < p['end']), None)
        if page: page['file'] = group[0]['file']; drop |= {id(p) for p in group}
        elif len(group) > 2: first = group[0]; first.update(kind='fan', files=[p['file'] for p in group], radius=.62, size=.235, spot=(first['spot'][0], first['spot'][1] + .56, first['spot'][2]), sound='wipe'); drop |= {id(p) for p in group[1:]}
    scene['pieces'] = [p for p in pieces if p['kind'] != 'page' and id(p) not in drop] + kept; last = 0
    for n, at in enumerate(cuts):                                              # light over some cuts, never two close together
        if at - last < 3.4 or at > end - 1: continue
        scene['leak' if len(scene['flash']) == 2 and not scene['leak'] else 'flash'].append(at); last = at
    for clip, (begin, _, _) in zip(clips, keys):
        if any(abs(begin - at) < .05 for at in scene['flash'] + scene['leak']): clip['small_extra'] = [(begin - .08, 'wipe')]


def build(edit, touches=lambda a, b: {}):
    scene, clips = amber.build(edit, touches, __import__(__name__, fromlist=['x']))
    for clip in clips: clip['small'] += clip.pop('small_extra', [])
    return scene, clips
