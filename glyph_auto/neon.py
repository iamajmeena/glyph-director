"""Neon Wall: how its one reel is built, line by line. A glowing word on the wall behind the speaker, built from
square pixels; a comet that swings to the next piece; a glass pill; a close-up with small glowing words and stars; typed lines. Nothing stands on a curve."""
import math
from . import amber, space as s
from .amber import BOTTOM, EDGE, LEFT, TOP, WALL, faults                       # one free area and one face check for every style

PARTS = {'sign': ('top', .82, .50, .50), 'pill': ('low', .88, .50, .39), 'type': ('low', .92, .50, .37), 'close': ('side', 1.9, .22, .42), 'band': ('low', 1.3, .50, .40)}
NEEDS_WORD = ('sign', 'pill')
CENTRED = ('sign', 'pill', 'type', 'band')
EXACT = {'close': .235, 'band': .20}                                           # close-ups: half the head is this much of the frame's height, whatever the footage looks like
STEADY = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, ('close', 'band'), ('sign',), ('sign', 'pill', 'band')
SOUNDS = {'sign': 'back', 'pill': 'prop', 'close': 'roll', 'band': 'loud'}
LIME, HOT = (.89, .97, .06), (.90, .0, .045)                                   # measured in the reel


def longest_ago(parts, recent): return min(parts, key=lambda p: max((n for n, r in enumerate(recent, 1) if r == p), default=0))


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins."""
    order = ['sign', 'pill', '|', 'close', 'band', '|', 'sign', 'type', 'type', '|', 'pill', '|', 'sign', 'type', '|', 'close', '|', 'type', 'type', '|']
    result, at, fresh, taken, recent = [], 0, True, set(), []; shows = [bool(w.get('pictures')) for w in wishes]
    for i, words in enumerate(lines):
        while order[at % len(order)] == '|': fresh = True; at += 1
        part, count = order[at % len(order)], len(words); has = keys[i] is not None and 3 <= len(words[keys[i]]) <= 11
        if feels[i] == 'bad': part = longest_ago(('sign', 'close') if has else ('close',), recent) if part != 'band' or not recent or recent[-1] != 'close' else part          # trouble: the red sign, or the close-up without colour
        elif feels[i] == 'good' and has: part = 'sign'
        if has and feels[i] != 'bad' and any(.75 < amber.card_shape(v['file']) < 1.34 for v in wishes[i].get('pictures', ())): part = 'pill'          # a logo: the bar is made for it
        if part in NEEDS_WORD and not has: part = 'type'
        if part == 'band' and (not recent or recent[-1] != 'close' or count > 4): part = 'type'
        if part == 'close' and count > 6: part = 'type'
        if part in recent[-1:] and part != 'type': part = 'sign' if has and part != 'sign' and feels[i] != 'bad' else 'type' if part != 'close' else 'band' if count < 5 else 'type'
        if recent[-3:] == ['type'] * 3 and part == 'type': part = 'pill' if has else 'close' if count < 7 else 'type'
        said = [w.get('words') for w in wishes[max(0, i - 1):i + 1]]
        if i and recent[-1] == 'sign' and not feels[i] and not shows[i - 1] and all(said) and said[1][0][1] - said[0][keys[i - 1] or 0][1] < 1.4: part = 'pill' if has and part == 'pill' else 'type'; fresh = False          # the sign needs time to be read: the next line joins it
        part = wishes[i].get('part') or part; zone = {PARTS[part][0]}; follows = part == 'type' and recent[-1:] == ['type'] and recent[-3:] != ['type'] * 3          # a typed line pushes the one before it up
        new = wishes[i].get('scene', fresh and not follows) or not i or shows[i] and not follows or part in ('sign', 'close') or recent[-1:] in (['close'], ['band']) and part != 'band' or bool(zone & taken) and not follows
        if new and part == 'band' and 'part' not in wishes[i]: part = 'type'; zone = {'low'}
        taken = zone if new else taken | zone; result.append((part, bool(new))); recent.append(part); fresh = False; at += 1
    return result


def stage(L, part, key, rest, tone, i, mates=()):
    words, r = L.words, L.ratio; big = [w for w in words if w not in rest]; before = [w for w in rest if w[1] < big[0][1]] if big else []; after = [w for w in rest if w not in before]; hue = HOT if tone == 'bad' else LIME
    joined = L.slot == 'follows'
    if part == 'sign':
        z = -.12; text = ' '.join(w[0] for w in big).upper(); font = 'heavy' if len(text) < 7 else 'cond'; wide = 1 - 2 * WALL; track = -.035 if font == 'heavy' else .012; em = wide / s.width(text, font, track)
        foot = L.crown + (.062 if rest else .05); top = max(TOP + .01, foot - .30); high = foot - top; tall = min(1.75 if font == 'heavy' else 1.35, high * r / (em * s.cap(font))); tall = max(.95, tall); em = min(em, high * r / (tall * s.cap(font)))
        at = big[0][1]; p = L.text((text, *big[0][1:]), .5, foot, em, z, 'spring', font=font, track=track, tall=tall, fill='neon', behind=True); p['hue'] = hue; p['grain'] = True
        half = s.width(text, font, track) * em / 2; a, b = L.at(.5 - half, foot, z), L.at(.5 + half, foot - em * tall * s.cap(font) / r, z)
        L.add(dict(kind='pixels', mode='run', start=max(0, at - .08), end=min(L.until, at + .75), spot=(0, 0, z + .002), box=(a[0], b[1], b[0], a[1]), hue=hue, behind=True, how=''))
        if rest: small(L, words, foot - em * tall * s.cap(font) / r - .020 if L.shows else min(BOTTOM - .055, L.chin + .165), hue, .062 if L.shows else .088)          # the whole sentence is typed; over the sign when a picture lies on the chest
    elif part == 'pill':
        z = .09; y = min(BOTTOM - .10, L.chin + .15); wide, high = .80, .115; shown = L.slot if isinstance(L.slot, dict) else None
        x0 = .5 - wide / 2 + (.195 if shown else .055); x1 = .5 + wide / 2 - .20; long = lambda v: s.width(' '.join(w[0] for w in v), 'thin', -.03); rows = []
        for v in (before, big, after):                                            # a long line breaks in two in a taller bar, small print is not read
            if v is not big and len(v) > 2 and (x1 - x0) / long(v) < .042: from .reading import rows as even; rows += even(v, 1, 2); high += .026
            elif v: rows.append(v)
        c = L.at(.5, y, z); u = L.u(z)
        L.add(dict(kind='pixels', mode='ring', start=L.start, end=L.until, spot=(c[0], c[1], z - .02), box=(0, 0, min(.36, (y - L.chin - .012) * r) * u, 0), hue=hue, behind=False, how=''))
        L.add(dict(kind='pill', start=L.start, end=L.until, spot=c, box=(wide * u, high * r * u), icon=(shown or {}).get('file'), press=big[0][1] + .42, hue=hue, behind=False, how=''))
        sizes = [.088 if v is big else .050 for v in rows]
        sizes = [min(e, (x1 - x0) / s.width(' '.join(w[0] for w in v), 'bold' if v is big else 'thin', -.03)) for e, v in zip(sizes, rows)]; total = sum(1.12 * e for e in sizes) / r; k = min(1, (high - .015) / total); at = y - total * k / 2
        for v, e in zip(rows, sizes):
            e *= k; font = 'bold' if v is big else 'thin'; at += 1.12 * e / r; x = x0
            for w in v: L.text((w[0][:1].upper() + w[0][1:] if v is big and w is v[0] else w[0], *w[1:]), x, at - .24 * e / r, e, z + .004, 'write', font=font, track=-.03, align=-1); x += s.width(w[0] + ' ', font, -.03) * e
    elif part == 'close':                                                       # small tall words in the dark half of a close-up
        x0, x1 = min(.58, L.x + 1.08 * L.rx + .03), .872; z = -.02; wide = x1 - x0; font = 'cond'; rows, row = [], []
        for w in words:
            if row and (len(row) > 2 or s.width(' '.join(v[0] for v in row + [w]).upper(), font, .01) * .078 > wide): rows.append(row); row = []
            row.append(w)
        rows.append(row); em = min(.098, *(wide / s.width(' '.join(w[0] for w in v).upper(), font, .01) for v in rows)); y = L.y - .02 - .5 * len(rows) * em * 1.22 / r; said = None
        for v in rows:
            text = ' '.join(w[0] for w in v).upper(); y += 1.22 * em / r; x = (x0 + x1) / 2 - s.width(text, font, .01) * em / 2
            for w in v: p = L.text((w[0].upper(), *w[1:]), x, y, em, z, 'write', font=font, track=.01, align=-1, fill='neon', glow=.30); p['hue'] = hue; p['cool'] = w[2] + .02; p['close'] = True; x += s.width(w[0].upper() + ' ', font, .01) * em
        a, b = L.at(x0 - .02, .12, z - .05), L.at(1.0, .66, z - .05); L.add(dict(kind='stars', start=L.start + .18, end=L.until, spot=(0, 0, z - .05), box=(*a[:2], *b[:2]), hue=hue, behind=True, how=''))
    elif part == 'band':                                                        # tall words from left to right right under the chin; a comet loops round them first
        text = ' '.join(w[0] for w in words).upper(); y = min(BOTTOM - .02, L.chin + .085); em = min(.135, .70 / s.width(text, 'cond', .01)); x = .5 - s.width(text, 'cond', .01) * em / 2; z = .05
        loop = [L.at(x - .03 + .075 * math.cos(q) * (1 + q / 12), y - .03 + .075 * math.sin(q) / r * 1.0, z)[:2] for q in (math.radians(v) for v in range(-60, 330, 12))]
        L.add({**s.line_of(loop, max(0, L.start - .10), L.until, z=z, wide=.013, grow=.5, fill=hue, glow=.9, gone=.40, profile='comet'), 'halo': hue})
        for w in words: p = L.text((w[0].upper(), *w[1:]), x, y, em, z, 'write', font='cond', track=.01, align=-1, fill='neon', glow=.30); p['hue'] = hue; p['cool'] = w[1] + .30; x += s.width(w[0].upper() + ' ', 'cond', .01) * em
    elif part == 'type': small(L, words, min(BOTTOM - .055, L.chin + .165), hue)
    if part in ('pill', 'type') and 'sign' in mates and not joined:             # the comet leaves the sign and swings to this piece
        z = .05; y = min(BOTTOM - .10, L.chin + .15); a, b, c, d = (.955, L.crown + .03), (.90, L.chin - .08), (.70, y - .015), (.42, y + .012)
        curve = [tuple((1 - q) ** 3 * a[k] + 3 * (1 - q) ** 2 * q * b[k] + 3 * (1 - q) * q * q * c[k] + q ** 3 * d[k] for k in (0, 1)) for q in (n / 24 for n in range(25))]
        L.add({**s.line_of([L.at(*p, z)[:2] for p in curve], max(0, L.start - .42), L.start + .22, z=z, wide=.012, grow=.40, fill=hue, glow=.9, gone=.14, profile='comet'), 'halo': hue, 'leaves': True})


def small(L, words, y, hue, most=.088):
    """A glowing upright bar and a line that is typed, wrong letters first, pixels ahead of it; the block stands in the middle."""
    from .reading import rows as even
    fits = lambda some: (1 - 2 * EDGE - .05) / s.width(' '.join(w[0] for w in some), 'type', -.01)
    if fits(words) < min(most, .062) and len(words) > 3:                       # too long for one readable line: the second one is typed under it and pushes the first one up, both stay bright
        first, second = even(words, 1, 2); most = min(most, .070, fits(first), fits(second)); before = len(L.pieces); small(L, first, y, hue, most); [p.update(keep=True) for p in L.pieces[before:] if p['kind'] == 'word']; small(L, second, y, hue, most); return
    r, z = L.ratio, .06; row = words[0][1]; text = ' '.join(w[0] for w in words); em = min(most, (1 - 2 * EDGE - .05) / s.width(text, 'type', -.01)); wide = s.width(text, 'type', -.01) * em; x = .5 - (wide - .045) / 2; c = L.at(x - .045, y - .30 * em / r, z)
    L.add(dict(kind='bar', start=max(0, words[0][1] - .06), end=L.until, spot=c, box=(.0085 * L.u(z), 1.12 * em * L.u(z)), long=(wide + .045) * L.u(z), hue=hue, behind=False, how='', typed=row, sentence=L.words[0][1]))
    a, b = L.at(x, y + .010, z), L.at(x + wide, y - .75 * em / r, z); stop = words[-1][2]
    L.add(dict(kind='pixels', mode='type', start=max(0, words[0][1] - .06), end=min(L.until, stop + .25), spot=(0, 0, z - .002), box=(a[0], b[1], b[0], a[1]), told=[(w[1], w[2]) for w in words], hue=hue, behind=False, how='', typed=row, sentence=L.words[0][1]))
    for w in words: p = L.text(w, x, y, em, z, 'type', font='type', track=-.01, align=-1); p['step'] = min(.045, max(.015, (w[2] - w[1]) / max(1, len(w[0])))); p['typed'] = row; p['sentence'] = L.words[0][1]; p['row'] = 1.18 * em * L.u(z); x += s.width(w[0] + ' ', 'type', -.01) * em


def finish(scene, clips, end):
    """The light of this style: the room steps back into the dark, a short blur at every beat; without colour only while a close-up speaks of trouble; white squares before the cut that ends such a scene."""
    keys = scene['keys']; cuts = [k[0] for k in keys if k[2]] + [end]; scene['grade'] = 'neon'; scene['rack'] = [(at, at + (.12 if cut else .08)) for at, _, cut in keys]; scene['bad'], scene['dark'] = [], []; scene['flash'] = []
    for clip, (at, _, _) in zip(clips, keys):
        if clip['part'] not in ('close', 'band'): continue
        stop = next(c for c in cuts if c > at + .01); (scene['bad'] if clip['feel'] == 'bad' else scene['dark']).append((at, stop))
    if len(scene['bad']) > 1: scene['bad'] = [(a, b) for n, (a, b) in enumerate(scene['bad']) if not n or a >= scene['bad'][n - 1][1] - .001]
    spans = sorted({b for a, b in scene['bad'] + scene['dark'] if b < end - .01 and b - a > 1.2})
    for b in spans: scene['pieces'].append(dict(kind='squares', start=b - .62, end=b, spot=(0, 0, .4), behind=False, how=''))
    pieces = scene['pieces']; hard = [k[0] for k in keys if k[2]]
    for p in pieces:                                                           # nothing of a scene shows before its cut
        p['start'] = next((c for c in hard if p['start'] < c <= p['start'] + .25 and p['end'] > c + .3 and p['kind'] in ('bar', 'pixels', 'line')), p['start'])
    rows = {}                                        # typed lines: the next one of the same scene pushes the last one up; a pill takes its place
    for p in pieces:
        if 'typed' in p: rows.setdefault(p['typed'], []).append(p)
    said = {i: rows[i][0].get('sentence', i) for i in rows}
    for i, group in rows.items():                                              # a sentence leaves when the next one begins: only its own two rows stand under each other
        after = min((v for v in said.values() if v > said[i] + .01), default=None)
        for p in group: p['end'] = min(p['end'], after - .06) if after else p['end']
    ids = sorted(rows); follows = {i: next((c for c in cuts if c > i + .08), end) for i in ids}
    for i, following in zip(ids, ids[1:] + [None]):
        for p in rows[i]: p['end'] = min(p['end'], follows[i])
        pill = min((p['start'] for p in pieces if p['kind'] == 'pill' and i < p['start'] < follows[i]), default=None)
        if pill: rows[i] = [p for p in rows[i] if p['start'] < pill]; [p.update(end=min(p['end'], pill)) for p in rows[i]]
        later = [j for j in ids if i < j < follows[i]]
        for p in rows[i]:
            if p['kind'] == 'word': p['pushed'] = [j - .05 for j in later[:2]]
            elif later: p['end'] = min(p['end'], later[0] - .06)
    scene['pieces'] = pieces = [p for p in pieces if p['end'] > p['start'] + .02]
    signs = sorted((p for p in pieces if p['kind'] == 'word' and p.get('grain')), key=lambda p: p['start'])
    for p in pieces:                                                           # a comet has the colour of the sign it leaves
        if p['kind'] == 'line' and p.get('leaves'): p['fill'] = p['halo'] = next((g['hue'] for g in reversed(signs) if g['start'] < p['start'] + .3), p['fill'])
    for clip, (at, _, _) in zip(clips, keys):                                  # the camera slides away from a close-up: its words are over
        after = next((k for k, _, cut in keys if k > at + .05), end)
        if clip['part'] == 'close': [p.update(end=min(p['end'], after)) for p in pieces if p.get('close') and at - .2 <= p['start'] < after]
    scene['white'] = [.033, .10, .167] if clips and clips[0]['line'] == 0 else []


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
