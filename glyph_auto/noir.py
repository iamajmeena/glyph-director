"""Spotlight Noir: how its one reel is built, line by line. A black studio, one lamp: rays or a round spot on the wall behind him, white and red heavy words.
Every line is another picture: tape strips beside the head, a red stack on the chest, burning or metal letters behind him, he in a golden frame, a paper star, a torn poster."""
from . import amber, space as s
from .reading import held
from .amber import BOTTOM, EDGE, LEFT, TOP, WALL, faults                       # one free area and one face check for every style
from .brush import QUIET, Flat
from .crimson import WEAK
from .paper import VIDEO, frames

PARTS = {'ring': ('top', .82, .50, .47), 'tape': ('side', .92, .66, .42), 'stack': ('low', 1.06, .50, .365), 'flame': ('top', .84, .50, .47), 'metal': ('top', .84, .50, .47), 'plain': ('low', .92, .50, .42),
         'frame': ('page', .9, .5, .42), 'wall': ('page', .9, .5, .42), 'star': ('page', .9, .5, .42), 'poster': ('page', .9, .5, .42), 'card': ('page', .9, .5, .42)}
PAGES = ('frame', 'wall', 'star', 'poster', 'card')
NEEDS_WORD = ('stack', 'flame', 'metal', 'wall', 'star', 'poster')
CENTRED = ('ring', 'stack', 'flame', 'metal', 'plain')
STEADY = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, ('flame', 'metal', 'stack', 'wall'), ('flame', 'metal'), ('flame', 'metal', 'wall', 'star')
SOUNDS = {'ring': 'roll', 'tape': 'loud', 'stack': 'back', 'flame': 'back', 'metal': 'back', 'wall': 'back', 'star': 'prop', 'poster': 'cover', 'frame': 'cover', 'card': 'cover'}
HEAVY = dict(font='black', track=-.045)


def weak(w): w = w.strip('.,!?').lower(); return w in WEAK or w in QUIET or len(w) < 4


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins. A scene of its own for nearly every line, never the same picture twice within four lines."""
    result, recent = [], []; shows = [any(not v.get('logo') for v in w.get('pictures', ())) for w in wishes]; logo = [any(v.get('logo') for v in w.get('pictures', ())) for w in wishes]
    for i, words in enumerate(lines):
        has = keys[i] is not None and len(words[keys[i]].strip('.,!?')) > 2; long = len(words[keys[i]]) if has else 0; talk = sum(not weak(w) for w in words)
        if wishes[i].get('part'): pool = [wishes[i]['part']]
        elif shows[i]: pool = ['card']
        elif not i: pool = ['ring']
        elif logo[i]: pool = ['plain']                                         # the logo stands above his head
        elif has and feels[i] == 'bad': pool = ['wall', 'metal', 'stack']
        elif has and feels[i] == 'good': pool = ['star', 'flame', 'stack'] if long < 10 else ['flame', 'stack']
        elif has and talk: pool = ['stack', 'flame', 'metal', 'tape', 'poster', 'frame'] if long < 10 else ['stack', 'metal', 'poster', 'frame']
        else: pool = ['tape', 'plain', 'frame']
        if len(words) < 2: pool = [p for p in pool if p not in ('tape', 'frame', 'poster')] or ['plain']
        if len(recent) and recent[-1] in PAGES: pool = [p for p in pool if p not in PAGES] or pool            # after a scene on black he comes back
        age = {p: next((n for n, r in enumerate(reversed(recent)) if r == p), 99) for p in pool}; part = pool[0] if len(pool) == 1 or age[pool[0]] >= 4 else max(pool, key=lambda p: min(age[p], 6))
        new = wishes[i].get('scene', not (part in ('stack', 'plain') and recent and recent[-1] in ('flame', 'metal', 'ring') and not logo[i])) or not i; result.append((part, bool(new))); recent.append(part)
    return result


def heap(L, words, red, x, top, wide, foot, z=0, most=.215):
    """Rows under each other on one left edge: small words white and small, strong ones heavy and red, the last the largest. Returns the pieces."""
    rows = []
    for w in words:
        strong_ = not weak(w[0]) or w in red
        if rows and not strong_ and not rows[-1][0] and len(' '.join(v[0] for v in rows[-1][1])) < 13: rows[-1][1].append(w)
        else: rows.append([strong_, [w]])
    while len(rows) > 4:                                                       # too many rows for the chest: two short neighbours of one kind share one
        n = min(range(len(rows) - 1), key=lambda n: (rows[n][0] != rows[n + 1][0], sum(len(w[0]) for w in rows[n][1] + rows[n + 1][1]))); rows[n:n + 2] = [[rows[n][0] or rows[n + 1][0], rows[n][1] + rows[n + 1][1]]]
    last = max((n for n, r in enumerate(rows) if r[0]), default=-1); text = lambda r: [w[0].upper() if r[0] else w[0] for w in r[1]]; long = lambda r: sum(s.width(w, **HEAVY) for w in text(r)) + .22 * (len(r[1]) - 1)
    ems = [min(most if n == last else .62 * most, wide / long(r)) if r[0] else min(.066, wide / long(r)) for n, r in enumerate(rows)]; step = [e * (.80 if r[0] else .92) for e, r in zip(ems, rows)]; k = min(1, (foot - top) * L.ratio / sum(step)); ems, step = [e * k for e in ems], [v * k for v in step]; block = max(e * long(r) for e, r in zip(ems, rows)); left = x - block / 2; y, done = top, []
    for r, e, high in zip(rows, ems, step):
        y += high / L.ratio; at = left
        for w, said in zip(text(r), r[1]):
            half = s.width(w, **HEAVY) * e / 2; p = L.text((w, *said[1:]), at + half, y - .03 * e / L.ratio, e, z, 'mist', fill='lamp' if r[0] else 'white', **HEAVY); p.update(shade=.55, sound='thud' if r[0] else 'tick'); done.append(p); at += 2 * half + .22 * e
    return done


def tapes(L, words):
    """Two or three white strips fan out from behind his head to the left."""
    count = len(words); rows = [words] if count < 2 else [words[:1], words[1:]] if count < 3 else [words[:count // 3], words[count // 3:2 * count // 3], words[2 * count // 3:]]; r = L.ratio; right = L.x - 1.05 * L.rx; room = right - LEFT - .015; leans = {1: (4,), 2: (5, -12), 3: (5, -11, -30)}[len(rows)]; z = -.02; u = L.u(z)
    long = [sum(s.width(w[0].upper(), **HEAVY) for w in row) + .24 * (len(row) - 1) + .85 for row in rows]; em = min(.098, room / max(long)); y = L.y - .60 * L.ry
    for n, (row, wide, lean) in enumerate(zip(rows, long, leans)):
        e = em * (1.12 if n == 0 and len(rows) > 1 and len(row[0][0]) < 6 else 1); L.add(dict(kind='tape', start=row[0][1], end=L.until, spot=L.at(right, y, z + .002 * n), turn=(0, 0, lean), box=(wide * e * u, 1.12 * e * u, e * u), told=[(w[0].upper(), w[1]) for w in row], behind=True, how='', sound='paper' if n else None)); y += (1.28 * em + (.04 if n else 0)) / r


def behind(L, words, how, fill, top, foot, font='tall'):
    """One or two words behind his head, edge to edge."""
    z = -.06; wide = 1 - 2 * WALL - .01; gap = .010; high = (foot - top - gap * (len(words) - 1)) / len(words)
    for n, w in enumerate(words):
        if font == 'tall': p, _ = L.gold([w], .5, top + n * (high + gap), wide, high, z + .004 * n, how, 'white', behind=True); p.update(fill=fill)
        else:
            em = min(wide / s.width(w[0].upper(), **HEAVY), high * L.ratio / s.cap('black')); p = L.text((w[0].upper(), *w[1:]), .5, top + n * (high + gap) + (high + em * s.cap('black') / L.ratio) / 2, em, z + .004 * n, how, fill=fill if n == len(words) - 1 else 'chrome', behind=True, turn=(0, 0, (-3, 2)[n % 2]), **HEAVY)
        p.update(flat=fill == 'flame', sound='thud')


def stage(L, part, key, rest, tone, i, mates=()):
    words = L.words; big = [w for w in words if w not in rest]
    if part in PAGES:
        cx, cy, rx, ry = L.head; L.add(dict(kind='hung', mode=part, start=max(0, L.start - .03), end=L.until, spot=(0, 0, .5), head=(cx, cy, rx, ry), files=[], told=[], behind=False, how='', words=words, big=big, bad=tone == 'bad', sound={'poster': 'paper', 'star': 'paper'}.get(part, 'spin'), lean=-9 if i % 2 else 8)); return
    fresh = not any(m in ('flame', 'metal', 'ring') for m in mates); under = L.chin + .022
    if part != 'plain' or fresh:                                               # the lamp on the wall
        if fresh or part in ('flame', 'metal', 'ring'): sun = part in ('stack', 'metal') and part != 'ring'; c = L.at(L.x + (0 if sun or part == 'ring' else .16), L.y - (.02 if sun else .05), -.25); L.add(dict(kind='beam', mode='sun' if sun else 'disc', start=0 if not i else L.start - .03, end=L.until, spot=(0, 0, -.25), round=(c[0], c[1], (1.05 * L.rx + .06 if sun else .40) * L.u(-.25)), seed=4 + i, behind=True, how=''))
    if part == 'ring':
        n = words.index(big[0]) if big else max(range(len(words)), key=lambda n: (not weak(words[n][0]), words[n][0].lower() not in ('main', 'mein'), len(words[n][0]))); radius = max(L.rx * 1.45, L.ry * L.ratio * 1.12); text = ' '.join(w[0] for w in words); size = min(.088, 2.5 * radius / s.width(text.upper(), 'black', -.01)); run = [(w[0].upper(), *w[1:]) for w in words]
        L.circle(run, L.x, L.y, radius, 0, size, -.02, under=False, how='glide', together=False, fills={k: 'lamp' if k == n else 'white' for k in range(len(words))}, font='black', behind=True)
    elif part == 'tape': tapes(L, words)
    elif part == 'stack': heap(L, words, big, .5, max(under, .50), .76, BOTTOM - .008, .06)
    elif part in ('flame', 'metal'):
        strong_ = [w for w in words if not weak(w[0]) or w in big]; two = part == 'metal' and len(strong_) > 1; at = strong_.index(big[0]) if big and big[0] in strong_ else 0; pick = strong_[max(0, at - 1):max(0, at - 1) + 2] if two else big or strong_[:1]
        behind(L, pick, 'sprout' if part == 'flame' else 'drop', 'flame' if part == 'flame' else 'redchrome', TOP + .012, L.crown + (.045 if part == 'flame' else .030), 'tall' if part == 'flame' else 'black'); small = [w for w in words if w not in pick]
        if small: heap(L, small, [], .5, max(under + .03, .60), .60, BOTTOM - .02, .06, .12)
    else: single(L, words, big)
    for p in L.pieces:
        if p['kind'] == 'word' and not p['behind']: p['line'] = i


def single(L, words, big, y=None):
    """A short row in the middle of the chest; the important word in the colour."""
    y = y or min(BOTTOM - .02, max(.660, L.chin + .10)); done = []
    for group, begin, end in held(words, getattr(L, 'stop', L.until), 18):
        wide = [s.width(w[0], 'black', -.045) for w in group]; em = min(.098, .78 / (sum(wide) + .24 * (len(group) - 1))); at = .5 - em * (sum(wide) + .24 * (len(group) - 1)) / 2
        for n, (w, v) in enumerate(zip(group, wide)): p = L.text(w, at + v * em / 2, y, em, .06, 'mist', fill='signal' if w in big else 'white', **HEAVY); p.update(sound='tick', start=begin + .07 * n, end=end); done.append(p); at += (v + .24) * em
    return done


def told(scene, page):
    """The words of a full-screen scene."""
    L = Flat(scene, page, page.pop('words')); words, big, mode = L.words, page.pop('big'), page['mode']; r = L.ratio; done = []
    if mode == 'frame':                                                        # along the lower right corner of the picture, on the curve
        rows = [words] if len(words) < 5 else [words[:len(words) // 2], words[len(words) // 2:]]; middle = 30 if page['lean'] < 0 else -30
        for n, row in enumerate(rows):
            radius = .335 + .078 * n; wide = [s.width(w[0], **HEAVY) for w in row]; total = sum(wide) + .22 * (len(row) - 1); size = min(.072, 1.75 * radius / total); at = -total * size / 2
            for w, long in zip(row, wide):
                angle = middle + amber.math.degrees((at + long * size / 2) / radius); at += (long + .22) * size; p = s.word(w[0], w[1], L.until, (.5, .465 * r - .03, 0), size, how='mist', circle=(radius, angle, True), fill='lamp' if w in big or n else 'white', **HEAVY); p.update(shade=.8); done.append(p)
    elif mode == 'wall': done = heap(L, words, big, .5, .545, .80, .748, 0, .30); page['hit'] = big[0][1] if big else None
    elif mode == 'star':
        hero = big[0]; em = L.fit(hero[0].upper(), 'black', .78, .24, -.02); y = .46 + .36 * em / r; p = L.text((hero[0].upper(), *hero[1:]), .5, y, em, 0, 'hop', font='black', track=-.02, fill='lamp', turn=(0, 0, -4)); page['hit'] = hero[1] - .05; p.update(rim=.055, sound='pop'); done = [p]; small = [w for w in words if w not in big]; before = [w for w in small if w[1] < hero[1]]; after = [w for w in small if w[1] > hero[1]]
        for some, at in ((before, .235), (after, .712)):
            if some: em = min(.066, .70 / sum(s.width(w[0], **HEAVY) + .24 for w in some)); x = .5 - em * (sum(s.width(w[0], **HEAVY) for w in some) + .24 * (len(some) - 1)) / 2
            for w in some: half = s.width(w[0], **HEAVY) * em / 2; done.append(L.text(w, x + half, at, em, 0, 'mist', **HEAVY)); x += 2 * half + .24 * em
    elif mode == 'poster': done = heap(L, words, big, .44, .612, .72, .756, 0, .16); [p.update(fill='soot', shade=0, flat=True) for p in done]
    else: done = heap(L, words, big, .47, .40, .70, .60, 0, .19)
    page['told'] = done


def finish(scene, clips, end):
    """A black studio; scenes open as a small picture on black that grows to the edges, at the start slower."""
    pieces, keys = scene['pieces'], scene['keys']; scene.update(grade='noir', push=.016, flash=[]); cuts = [k[0] for k in keys if k[2]]; pages = [p for p in pieces if p['kind'] == 'hung']
    low = [p for p in pieces if 'line' in p]
    for p in low: p['end'] = min([p['end']] + [q['start'] for q in low if q['line'] > p['line']])          # the next words on the chest take the place of the last ones
    for page in pages:
        group = [p for p in pieces if p['kind'] == 'card' and page['start'] - .1 <= p['start'] < page['end']]; files = [p['file'] for p in group][:1] if page['mode'] == 'card' else []; pieces[:] = [p for p in pieces if not any(p is g for g in group)]; page['files'] = frames(files[0]) if files and str(files[0]).lower().endswith(VIDEO) else files; told(scene, page)
    pieces.append(dict(kind='window', start=0, end=.62, long=.62, high=.20, spot=(0, 0, 1), behind=False, how='', sound=None)); last = 0
    for c in cuts:
        if c - last > 4.5 and not any(p['start'] - .1 <= c < p['end'] - .05 for p in pages) and end - c > 1.2: pieces.append(dict(kind='window', start=c, end=c + .34, long=.34, high=.32, spot=(0, 0, 1), behind=False, how='', sound='spin')); last = c


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
