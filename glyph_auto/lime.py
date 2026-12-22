"""Lime Street: how its one reel is built, line by line. Poster words behind the speaker, white and green, a white
sticker on them; a green or blue light on the room; numbers that count; a glowing underline; a frosted strip; a big star rolls over some cuts."""
import math
from . import amber, space as s
from .amber import BOTTOM, EDGE, TOP, WALL, faults                             # one free area and one face check for every style
from .lime_paint import COBALT, LIME

PARTS = {'poster': ('top', .82, .50, .50), 'combo': ('low', .92, .50, .36), 'count': ('low', .92, .50, .36), 'label': ('low', .92, .50, .38), 'glass': ('low', 1.0, .50, .38), 'duo': ('low', .96, .50, .38), 'close': ('side', 1.7, .24, .42)}
NEEDS_WORD = ('poster', 'combo', 'count')
CENTRED = ('poster', 'combo', 'count', 'label', 'glass', 'duo')
EXACT = {'close': .200}
STEADY = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'cobalt', '': 'lime'}, ('poster',), ('poster',), ('poster', 'combo', 'count')
SOUNDS = {'poster': 'back', 'combo': 'loud', 'count': 'loud', 'label': 'prop', 'close': 'roll'}
FONT, TRACK = 'tall', .012


def longest_ago(parts, recent): return min(parts, key=lambda p: max((n for n, r in enumerate(recent, 1) if r == p), default=0))


def number_in(words): return next((n for n, w in enumerate(words) if w.strip('.,!?%+₹$').isdigit() and len(w) < 7), None)


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins."""
    order = ['poster', 'duo', '|', 'close', '|', 'label', 'poster', '|', 'combo', '|', 'poster', 'glass', '|', 'duo', '|', 'glass', '|', 'combo', '|', 'close', '|']
    result, at, fresh, taken, recent = [], 0, True, set(), []; shows = [bool(w.get('pictures')) for w in wishes]
    fits = {'combo': lambda n: 2 <= n <= 6, 'duo': lambda n: 2 <= n <= 6, 'glass': lambda n: n <= 6, 'close': lambda n: 2 <= n <= 5, 'label': lambda n: n <= 4}
    for i, words in enumerate(lines):
        while order[at % len(order)] == '|': fresh = True; at += 1
        part, count = order[at % len(order)], len(words); has = keys[i] is not None and 3 <= len(words[keys[i]]) <= 11; digit = number_in(words)
        if (feels[i] or shows[i]) and has: part = 'poster'
        if any(.75 < amber.card_shape(v['file']) < 1.34 for v in wishes[i].get('pictures', ())) and count <= 5: part = 'label'          # a logo: the bar is made for it
        elif digit is not None and digit <= 3 and words[digit].strip('.,!?') != '0' and not feels[i] and not shows[i]: part = 'count'
        low = [p for p in fits if fits[p](count) and p not in recent[-1:] and (has or p != 'combo')] or ['glass']
        if part == 'poster' and not has or part in fits and (not fits[part](count) or part in recent[-1:] or part == 'combo' and not has) and not (part == 'label' and shows[i]): part = longest_ago(low, recent)
        said = [w.get('words') for w in wishes[max(0, i - 1):i + 1]]
        if i and recent[-1] == 'poster' and not feels[i] and not shows[i] and not shows[i - 1] and part != 'count' and all(said) and said[1][0][1] - said[0][keys[i - 1] or 0][1] < 1.4: part = part if part in fits and part != 'close' else longest_ago([p for p in low if p != 'close'] or ['glass'], recent); fresh = False          # the poster needs time to be read: the next line joins it on the chest
        part = wishes[i].get('part') or part; zone = {PARTS[part][0]}; new = wishes[i].get('scene', fresh) or not i or shows[i] or part in ('poster', 'close') or recent[-1:] == ['close'] or bool(zone & taken)
        taken = zone if new else taken | zone; result.append((part, bool(new))); recent.append(part); fresh = False; at += 1
    return result


def heavy(L, w, x, foot, em, tall, z, fill, behind=False, text=None):
    p = L.text((text or w[0].upper(), *w[1:]), x, foot, em, z, 'hop', font=FONT, track=TRACK, tall=tall, fill=fill, behind=behind); p['shade'] = .55; p['grain'] = behind; p['poster'] = True; return p


def heavy_row(L, words, x0, x1, foot, high, z, fill, behind, most=3.0, least=.66):
    """Poster words that fill x0..x1 and stand `high` tall (share of the frame's height); each lands when it is said. Returns the height really used."""
    gap = .16; long = sum(s.width(w[0].upper(), FONT, TRACK) for w in words) + gap * (len(words) - 1); em = (x1 - x0) / long; tall = min(most, high * L.ratio / (em * s.cap(FONT)))
    if tall < least: em *= tall / least; tall = least
    x = (x0 + x1) / 2 - long * em / 2
    for w in words: wide = s.width(w[0].upper(), FONT, TRACK) * em; heavy(L, w, x + wide / 2, foot, em, tall, z, fill, behind); x += wide + gap * em
    return em * tall * s.cap(FONT) / L.ratio


def sticker(L, words, x, y, em, z, tone, angle=11, wide=.40, behind=False):
    """A white tag, a little askew, with one or more words; x, y: its middle."""
    if not words: return
    font, track, gap = 'geo', -.02, .28; long = sum(s.width(w[0].upper(), font, track) for w in words) + gap * (len(words) - 1); em = min(em, wide / (long + .7)); c, up = L.at(x, y, z), math.radians(angle); u = L.u(z); e = em * u; at = -long * e / 2; high = s.cap(font) * e
    tag = L.add(dict(kind='tag', told=[], start=words[0][1], end=L.until, spot=(c[0], c[1], z - .001), turn=(0, 0, angle), box=(-(long / 2 + .35) * e, -high / 2 - .24 * e, (long / 2 + .35) * e, high / 2 + .24 * e), behind=behind, how=''))
    for w in words:
        half = s.width(w[0].upper(), font, track) * e / 2; along = at + half; at += 2 * half + gap * e; tag['told'].append((w[1], along + half + .35 * e))
        p = L.add(s.word(w[0].upper(), w[1], L.until, (c[0] + along * math.cos(up) - high / 2 * math.sin(up), c[1] + along * math.sin(up) + high / 2 * math.cos(up), z), e, font=font, track=track, fill='tag_' + tone, how='hop', turn=(0, 0, angle), behind=behind)); p['flat'] = True


def small_row(L, words, x, y, em, z, tone='lime', line=True, wide=1 - 2 * EDGE, key=None, font='geo', behind=False):
    """A small white row, word by word; a glowing green line is drawn under it."""
    if not words: return
    gap = .30; long = sum(s.width(w[0], font, -.02) for w in words) + gap * (len(words) - 1)
    if wide / long < min(em, .056) and len(words) > 3 and line and not behind:              # two readable rows instead of one tiny one
        from .reading import rows as even
        first, second = even(words, 1, 2); em = min(em, .064, *(wide / (sum(s.width(w[0], font, -.02) for w in v) + gap * (len(v) - 1)) for v in (first, second))); small_row(L, first, x, y, em, z, tone, False, wide, key, font); small_row(L, second, x, y + 1.10 * em / L.ratio, em, z, tone, line, wide, key, font); return
    em = min(em, wide / long); at = x - long * em / 2; x0 = at
    for w in words: half = s.width(w[0], font, -.02) * em / 2; p = L.text(w, at + half, y, em, z, 'hop', font=font, track=-.02, fill=tone if w is key else 'white', behind=behind); p['shade'] = .5; at += 2 * half + gap * em
    if line:
        a, b = L.at(x0 - .02, y + .36 * em / L.ratio, z - .002), L.at(x0 + long * em + .02, y + .36 * em / L.ratio, z - .002); hue = (LIME if tone == 'lime' else COBALT)[1]
        L.add({**s.line_of([a[:2], b[:2]], max(L.start, words[0][1] - .08), L.until, z=z - .002, wide=.0075, grow=max(.5, words[-1][1] - words[0][1] + .3), fill=hue, glow=.85, profile='even'), 'halo': hue})


def crescent(L, at, behind=True):
    """A white arc of light swings round him from below to the upper right."""
    z = -.02; rx, ry = L.rx * 1.9, L.ry * 1.75; points = [L.at(L.x + rx * math.sin(math.radians(v)), L.y + .02 - ry * math.cos(math.radians(v)), z)[:2] for v in range(170, 8, -6)]
    L.add({**s.line_of(points, at, min(L.until, at + 1.3), z=z, wide=.034, grow=.62, fill=(1, 1, 1), glow=1, gone=.26, profile='comet', behind=behind), 'halo': (.93, 1, .86), 'least': .10})


def stage(L, part, key, rest, tone, i, mates=()):
    words, r = L.words, L.ratio; big = [w for w in words if w not in rest]; before = [w for w in rest if big and w[1] < big[0][1]]; after = [w for w in rest if w not in before]; strong = big[0] if big else None; hue = LIME if tone == 'lime' else COBALT
    if part == 'poster':
        z = -.12; foot = L.crown + .058; top = max(TOP + .012, foot - .33); room = foot - top; full = no_chest = L.shows or any(PARTS[m][0] == 'low' for m in mates); second = []
        if not before and after and len(' '.join(w[0] for w in after[:2])) <= 13 and not full: second = after[:2] if len(after) > 1 and len(after[0][0]) < 4 else after[:1]; after = after[len(second):]
        white = before or second; x0, x1 = WALL + .005, 1 - WALL - .005
        if white:
            first, last = (before, big) if before else (big, second); share = .37 if before else .52
            used = heavy_row(L, last, x0, x1, foot, room * (1 - share) - .010, z, tone if last is big else 'white', True); heavy_row(L, first, x0, x1, foot - used - .012, min(room * share, room - used - .012), z - .002, 'white' if last is big else tone, True)
        else: used = heavy_row(L, big, x0, x1, foot, min(room, .23), z, tone, True)
        tag = after if no_chest else after[:1]; side = x1 - (L.x + L.rx) - .01
        if tag:                                                                 # beside his head when there is room for readable letters, else over the upper corner of the green word
            long = s.width(' '.join(w[0] for w in tag).upper(), 'geo', -.02) + .7; beside = side / long > .044; wide = side if beside else .82; em = min(.066, wide / long)
            sticker(L, tag, .895 - em * long / 2, foot - .010 if beside else foot - used + .004, em, z + .03, tone, 9, wide=wide, behind=True)
        if not no_chest: small_row(L, after[1:], .5, min(BOTTOM - .04, L.chin + .175), .070, .06, tone)
        crescent(L, strong[1] + .12)
    elif part in ('combo', 'count'):
        z = .07; count = part == 'count'; n = words.index(strong); high = .150 if count else .115
        if count: tag, pair, under = words[:n], [strong], words[n + 1:]
        else:
            lead = words[:3] if len(words) > 2 else words; green = strong if strong in lead else lead[-1]; tag = [w for w in lead if w is not green][:1] if len(lead) > 2 else []; strong = green; pair = [w for w in lead if w not in tag]; under = words[len(lead):]
        foot = min(BOTTOM - (.060 if under else .015), L.chin + .070 + high); wide = 1 - 2 * EDGE; sizes = [1 if w is strong else .74 for w in pair]; long = sum(s.width(w[0].upper(), FONT, TRACK) * k for w, k in zip(pair, sizes)) + .05 * (len(pair) - 1); tall = 1.75; em = min(high * r / (tall * s.cap(FONT)), wide / long); high = em * tall * s.cap(FONT) / r; x = .5 - long * em / 2; left = x
        for w, k in zip(pair, sizes):
            half = s.width(w[0].upper(), FONT, TRACK) * em * k / 2; p = heavy(L, w, x + half, foot, em * k, tall, z + (.02 if w is strong else 0), tone if w is strong else 'white'); x += 2 * half + .05 * em
            if count: value = int(w[0].strip('.,!?%+₹$')); p['count'] = (max(9, 10 ** (len(str(value)))) - 1 if value == 0 else 0, value, .85)
        lead = pair[0]; low = high * (1 if lead is strong else .74); sticker(L, tag, .5 if count else min(.5, left + .13), foot - low - .010, .062, z + .05, tone, 11, wide=.82 if count else .34)
        small_row(L, under, .5, foot + .040, .068, z + .02, tone)
    elif part == 'label':
        z = .08; y = min(BOTTOM - .06, L.chin + .13); wide, high = .74, .115; shown = L.slot if isinstance(L.slot, dict) else None; c = L.at(.5, y, z); u = L.u(z)
        L.add(dict(kind='label', start=L.start, end=L.until, spot=(c[0], c[1], z - .002), box=(wide * u, high * u), icon=(shown or {}).get('file'), hue=hue, behind=False, how='')); x0, x1 = .5 - wide / 2 + .085, .5 + wide / 2 - (.135 if shown else .04)
        fonts = ['geo' if w is strong else 'light' for w in words]; long = sum(s.width(w[0], f, -.02) for w, f in zip(words, fonts)) + .28 * (len(words) - 1); em = min(.066, (x1 - x0) / long); x = x0
        for w, f in zip(words, fonts): half = s.width(w[0], f, -.02) * em / 2; L.text(w, x + half, y + .36 * em / r, em, z, 'hop', font=f, track=-.02, fill='ink')['flat'] = True; x += 2 * half + .28 * em
    elif part == 'glass':
        from .reading import rows as even
        face = lambda w: 'geo' if w is strong else 'caps'; long_ = lambda v: sum(s.width(w[0].upper(), face(w), 0) for w in v) + .32 * (len(v) - 1); lines = even(words, 1, 2) if .72 / long_(words) < .050 and len(words) > 3 else [words]; em = min(.060, *(.72 / long_(v) for v in lines)); high = .105 if len(lines) == 1 else 2.62 * em + .040
        z = .06; y = min(BOTTOM - .05, L.chin + .12); c = L.at(.5, y, z); u = L.u(z); L.add(dict(kind='glass', start=max(0, L.start - .02), end=L.until, spot=(c[0], c[1], z - .002), box=(.80 * u, high * u), behind=False, how='')); middle = y
        for n, w, f, x, y in [(n, w, face(w), .5 - long_(v) * em / 2 + (long_(v[:v.index(w)]) + .32 if v.index(w) else 0) * em, middle + (n - .5 * (len(lines) - 1)) * 1.24 * em / r) for n, v in enumerate(lines) for w in v]: half = s.width(w[0].upper(), f, 0) * em / 2; L.text((w[0].upper(), *w[1:]), x + half, y + .36 * em / r, em, z, 'hop', font=f, track=0, fill=tone if w is strong else 'white'); x += 2 * half + .32 * em
    elif part == 'duo':                                                         # the strong words green and larger, the others in a white row close to them
        z = .07; main = [strong] if strong else words[-1:]; others = [w for w in words if w not in main]; head = [w for w in others if w[1] < main[0][1]]; tail = [w for w in others if w not in head]; em = min(.150, (1 - 2 * EDGE) / s.width(main[0][0], 'geo', -.03)); y = min(BOTTOM - .055, L.chin + .100 + (.03 if head else 0) + .72 * em / r)
        p = L.text(main[0], .5, y, em, z, 'hop', font='geo', track=-.03, fill=tone); p['shade'] = .5; small_row(L, head, .5, y - .80 * em / r - .010, .068, z + .01, tone, line=False); small_row(L, tail, .5, y + .046, .068, z + .01, tone)
    elif part == 'close':                                                       # he is near and at the left, a small poster stands beside him
        x0, x1 = min(.60, L.x + 1.10 * L.rx + .02), .895; z = -.02; wide = x1 - x0; strong = strong or max(words, key=lambda w: len(w[0])); n = words.index(strong); rows = [v for v in (words[:n], [strong]) if v]; y = L.y - .09; extra = words[n + 1:]
        for row in rows: green = row[0] is strong; high = .125 if green else .070; long = sum(s.width(w[0].upper(), FONT, TRACK) for w in row) + .16 * (len(row) - 1); em = min(high * r / (1.5 * s.cap(FONT)), wide / long); tall = min(2.7, high * r / (em * s.cap(FONT))); y += em * tall * s.cap(FONT) / r + .012; x = x0; _ = [(heavy(L, w, x + s.width(w[0].upper(), FONT, TRACK) * em / 2, y, em, tall, z, tone if green else 'white')) and (x := x + (s.width(w[0].upper(), FONT, TRACK) + .16) * em) for w in row]
        if extra: sticker(L, extra[:2], x0 + .5 * min(wide, .30), y + .030, .046, z + .02, tone, 8, wide=min(wide, .30)); small_row(L, extra[2:], x0 + wide / 2, y + .082, .050, z + .02, tone, wide=wide)


def finish(scene, clips, end):
    """Green light on the room of the poster scenes, blue where a line speaks of trouble, every third one as filmed; a star rolls over every second cut, the camera races into some others."""
    keys, pieces = scene['keys'], scene['pieces']; cuts = [k[0] for k in keys if k[2]]; edges = [0, *cuts, end + 1]; scene['grade'] = 'lime'; scene['bad'], scene['flash'], scene['tint'], scene['rush'] = [], [], [], []; scene['push'] = .012; plain = 0
    for a, b in zip(edges, edges[1:]):
        inside = [c for c, k in zip(clips, keys) if a <= k[0] < b - .001]
        if not any(c['part'] in ('poster', 'close') for c in inside): continue
        bad = any(c['feel'] == 'bad' for c in inside); plain += not bad
        if bad or plain % 3: scene['tint'].append((a, b, 'cobalt' if bad else 'lime'))
    last, turn = -9, 0
    for before, at in zip(edges, cuts):                                        # a star may only cover words that have been read
        if at - last < 2.6 or at > end - 1 or at - before < 1.4: continue
        if turn % 3 != 2: pieces.append(dict(kind='star', start=at - .30, end=at + .30, spot=(0, 0, .4), behind=False, how=''))
        else: scene['rush'].append(at)
        last = at; turn += 1
    posters = [p for p in pieces if p.get('poster')]
    for p in posters:                                                          # every heavy word that lands shakes the ones that stand there already
        p['knocks'] = [q['start'] for q in posters if p['start'] + .15 < q['start'] < p['end'] and q['behind'] == p['behind']]
    for p in pieces:
        if p['kind'] == 'card' and p.get('rim') and not p['behind']: p['kind'] = 'hill'; p['spot'] = (p['spot'][0], p['spot'][1] + .125, p['spot'][2])          # below his chin


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
