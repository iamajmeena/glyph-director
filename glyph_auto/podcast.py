"""Quiet Podcast: how its one reel is built, line by line. The talk stays as it was filmed; one white word at a time stands in the middle, without any entrance.
Now and then a whole sentence races in from the left, row over row, and its chief word is pink glass. Hard cuts between two distances; pictures fill the frame."""
from . import amber, space as s
from .reading import put as sentence
from .amber import BOTTOM, faults                                              # one free area and one face check for every style
from .brush import Flat, strong
from .paper import VIDEO, frames

# single: one word after the other. close: the same, camera nearer. stack: rows over each other, the chief word pink. pink: a short line, all of it pink glass with its light. shot: a picture over the whole frame
HELD = True                                                                    # lines inside one shot share its camera
PARTS = {'single': ('low', 1.0, .50, .36), 'close': ('low', 1.24, .50, .37), 'stack': ('low', 1.0, .50, .36), 'pink': ('low', 1.0, .50, .36), 'shot': ('page', 1.0, .50, .36)}
LOUD_PARTS = ('stack', 'pink')
NEEDS_WORD = LOUD_PARTS
CENTRED = tuple(PARTS)
STEADY = ALONE = FILMED = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, LOUD_PARTS, (), LOUD_PARTS
SOUNDS = {'stack': 'loud', 'pink': 'prop', 'shot': 'cover'}
MIDDLE = .535


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins. The first line is a stack, then calm: a stack at most every fourth line, sooner for a line with a feeling."""
    result, recent, calm, held = [], [], 9, 0; shows = [any(not v.get('logo') for v in w.get('pictures', ())) for w in wishes]
    for i, words in enumerate(lines):
        has = keys[i] is not None and len(words[keys[i]].strip('.,!?')) >= 3; soon = not feels[i] and any(feels[i + 1:i + 3]) and calm < 5          # the line with the feeling gets the place
        loud = not i or has and not soon and calm >= (2 if feels[i] else 3); last = recent[-1] if recent else ''
        if shows[i]: part = 'shot'
        elif loud: part = 'pink' if i and len(words) < 3 else 'stack'
        else:                                                                  # two or three lines from one distance, then the camera jumps
            part = last if last in ('single', 'close') else 'single'
            if held >= 2 and last in ('single', 'close'): part = 'close' if last == 'single' else 'single'
        part = wishes[i].get('part') or part; near = lambda p: p == 'close'; new = not i or 'shot' in (part, last) or near(part) != near(last) or wishes[i].get('scene', False)
        held = 1 if new else held + 1; calm = 0 if part in LOUD_PARTS else calm + 1; result.append((part, bool(new))); recent.append(part)
    return result


LOOK = {'pink': ('black', .235, .80, -.040), 'large': ('bold', .170, .80, -.050), 'small': ('bold', .080, .66, -.030)}


def singles(L, words, y, font='thin'):
    """A sentence on one spot, in one to three rows."""
    return sentence(L, words, y, .096, .74, .05, 'cut', font, -.020, area=(getattr(L, 'chin', 0) + .026 if getattr(L, 'chin', 0) < .6 else .10, max(BOTTOM - .022, y + .02)))


def rows_of(words, chief):
    """[(kind, words)]: the chief word pink, other strong ones large and white, what stands between them small. At most five rows."""
    big = strong([w[0] for w in words], words.index(chief)); rows = []
    for n, w in enumerate(words):
        kind = 'pink' if w is chief else 'large' if n in big else 'small'
        if rows and kind == 'small' == rows[-1][0] and len(' '.join(v[0] for v in rows[-1][1]) + w[0]) < 17: rows[-1][1].append(w)
        else: rows.append((kind, [w]))
    while sum(k == 'large' for k, _ in rows) > 1 or len(rows) > 5:              # one large white row is enough: the shorter ones go small, small neighbours share a row
        large = [n for n, r in enumerate(rows) if r[0] == 'large']
        if len(large) > 1 or large and len(rows) > 5: n = min(large, key=lambda n: len(rows[n][1][0][0])); rows[n] = ('small', rows[n][1])
        joined = []
        for r in rows:
            if joined and joined[-1][0] == r[0] == 'small': joined[-1] = ('small', joined[-1][1] + r[1])
            else: joined.append(r)
        if joined == rows and not any(k == 'large' for k, _ in rows): break
        rows = joined
    return rows


def stack(L, words, chief, top=None, look=LOOK, fill='glass', slant=10):
    """The rows race in from the left when their first word is said, lie a little over each other and leave to the right together."""
    rows = rows_of(words, chief); made = []
    for kind, some in rows:
        font, most, wide, track = look[kind]; text = ' '.join(w[0] for w in some); made.append([kind, text, some, font, track, L.fit(text.lower() if kind == 'pink' else text, font, min(wide, .76 if slant and kind == 'pink' else wide), most, track)])
    pitch = [0] + [(.60 if b[0] != 'small' else .80) * b[5] + (.10 if a[0] == 'pink' else .02) * a[5] for a, b in zip(made, made[1:])]; first = made[0][5] * s.cap(made[0][3]); high = (first + sum(pitch)) / L.ratio; top = top or max(L.chin + .025, MIDDLE - high * .5); k = min(1, (BOTTOM - .01 - top) / high); y = top + k * first / L.ratio
    swing = iter((-.075, .070, -.050, .060, -.04))
    for n, (kind, text, some, font, track, em) in enumerate(made):
        em *= k; y += k * pitch[n] / L.ratio; half = s.width(text, font, track) * em / 2; x = .49 if half > .33 else min(.88 - half, max(.07 + half, .48 + (next(swing) if kind == 'small' else 0)))
        p = L.text((text.lower() if kind == 'pink' else text, *some[0][1:]), x, y, em, .05 + (.012 if kind == 'pink' else .002 * n), 'dash', font=font, track=track, fill=fill if kind == 'pink' else 'white', slant=slant if kind == 'pink' else 0); p.update(shade=.40, sound='spin')
        if kind == 'pink': p['long'] = s.width(text.lower(), font, track)
    return made


def smear(L, y, start, wide): L.add(dict(kind='smear', start=start, end=L.until, spot=L.at(.5, y, .03), box=(wide * L.u(.03), .085 * L.u(.03)), behind=False, how='', sound=None))


def stage(L, part, key, rest, tone, i, mates=()):
    words = L.words; y = min(BOTTOM - .02, max(MIDDLE, L.chin + .062))
    if part == 'shot': L.add(dict(kind='shot', start=max(0, L.start - .03), end=L.until, spot=(0, 0, .5), files=[], told=[], behind=False, how='', plain=True, words=words)); return
    if part in ('single', 'close'): singles(L, words, y); return
    chief = next((w for w in words if w not in rest), max(words, key=lambda w: len(w[0])))
    if part == 'pink' and len(' '.join(w[0] for w in words)) < 15:
        em = L.fit(' '.join(w[0] for w in words), 'black', .74, .200, -.040); x = .5 - em * (sum(s.width(w[0], 'black', -.040) for w in words) + .24 * (len(words) - 1)) / 2; smear(L, y - .02, words[0][1], .56)
        for n, w in enumerate(words): half = s.width(w[0], 'black', -.040) * em / 2; p = L.text(w, x + half, y + .006 * n, em, .05, 'dash', font='black', track=-.040, fill='glass', turn=(0, 0, 1.5)); p.update(shade=.40, sound='spin'); x += 2 * half + .24 * em
    else:
        if not i or tone: smear(L, max(MIDDLE, L.chin + .08), chief[1], .60)
        stack(L, words, chief)
    if L.until - words[-1][1] > .55:                                           # time enough: it leaves the way it came, to the right
        for p in L.pieces:
            if p['kind'] == 'word': p['leave'] = 1


def finish(scene, clips, end):
    """Clear colours, no shade at the edges; inside a scene the camera only drifts nearer."""
    pieces, keys = scene['pieces'], scene['keys']; scene.update(grade='clear', push=.008, flash=[], bad=[])
    for n, (at, view, hard) in enumerate(keys):
        if not hard and n: keys[n] = (at, keys[n - 1][1], False)
    for shot in [p for p in pieces if p['kind'] == 'shot']:
        group = [p for p in pieces if p['kind'] == 'card' and shot['start'] - .1 <= p['start'] < shot['end']]; files = [p['file'] for p in group][:1]; pieces[:] = [p for p in pieces if not any(p is g for g in group)]
        shot['files'] = frames(files[0]) if files and str(files[0]).lower().endswith(VIDEO) else files; shot['wide'] = bool(files) and amber.card_shape(files[0]) < 1.1
        stand = Flat(scene, shot, shot.pop('words')); shot['told'] = singles(stand, stand.words, .70 if shot['wide'] else MIDDLE)
    for p in pieces:
        if p.get('leave'): p['leave'] = 1 if p['end'] - p['start'] > .5 else 0


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
