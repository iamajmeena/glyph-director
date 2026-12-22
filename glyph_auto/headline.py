"""Bold Headline: how its one reel is built, line by line. Bright, clear room. Heavy round letters in blocks of three rows that lie over each other: small white, large in one strong colour, small white.
A block stands on his chest or, larger, behind his head; once both at the same time. A thing hangs down from the top edge behind the word. Between the blocks one white word at a time."""
from . import amber, podcast, props, space as s
from .amber import BOTTOM, EDGE, TOP, WALL, faults                              # one free area and one face check for every style
from .paper import VIDEO, frames

# chest: a block on his chest. head: a block behind his head. hang: the same with a thing or picture hanging behind the word. double: a block behind his head while the one on the chest stays. single, close: one word after the other from two distances
HELD = True                                                                    # lines inside one shot share its camera
PARTS = {'chest': ('low', .84, .50, .415), 'head': ('top', .84, .50, .470), 'hang': ('top', .84, .50, .470), 'double': ('top', .84, .50, .415), 'single': ('low', .84, .50, .470), 'close': ('low', 1.06, .50, .43)}
# the camera of the reel, measured: his head is small behind a block (far out), middle-sized with a block on the chest, large while single words run (close). Half a head as a share of the frame's height
REACH = {'chest': .118, 'head': .082, 'hang': .082, 'double': .118, 'single': .118, 'close': .178}
LOUD_PARTS = ('chest', 'head', 'hang', 'double')
NEEDS_WORD = LOUD_PARTS
CENTRED = tuple(PARTS)
STEADY = ALONE = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, ('head', 'hang', 'double'), ('head', 'hang', 'double'), LOUD_PARTS
SOUNDS = {'chest': 'loud', 'head': 'back', 'hang': 'back', 'double': 'back'}
HEAVY = dict(font='blocky', track=-.045)


def plain(w): return w.strip('.,!?').lower()


def ink(text): return .70 if any(c in 'bdfhklt' or c.isupper() or c.isdigit() or not c.isascii() for c in text) else .50          # how high its letters are


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins. One or two calm lines, then a block; the first and the last line are blocks."""
    result, recent, calm, held = [], [], 9, 0; count = len(lines)
    for i, words in enumerate(lines):
        has = keys[i] is not None and len(plain(words[keys[i]])) >= 3; soon = not feels[i] and any(feels[i + 1:i + 2]) and calm < 4; last = recent[-1] if recent else ''
        if wishes[i].get('pictures'): part = 'hang'
        elif not i or i == count - 1 and has and last != 'chest': part = 'chest'
        elif last == 'chest' and i > 1 and has and len(words) < 5 and 'double' not in recent[-8:]: part = 'double'
        elif has and not soon and calm >= (1 if feels[i] else 2):
            if props.thing(words, [words[keys[i]]]) and 'hang' not in recent[-4:]: part = 'hang'
            else: part = min(('head', 'chest'), key=lambda p: recent[::-1].index(p) * -1 if p in recent else -99)
        else: part = last if last in ('single', 'close') else 'close' if [p for p in recent if p in ('single', 'close')][-1:] == ['single'] else 'single'
        part = wishes[i].get('part') or part
        if part == 'double' and last != 'chest': part = 'head'
        new = not i or part != 'double' and ((part == 'close') != (last == 'close') or part in LOUD_PARTS and held >= 2 or last in BEHIND and part not in BEHIND or wishes[i].get('scene', False))
        held = 1 if new else held + 1; calm = 0 if part in LOUD_PARTS else calm + 1; result.append((part, bool(new))); recent.append(part)
    return result


def block(L, words, chief, colour, behind):
    """Up to three rows, each a little over the one before. Behind his head they end at his hair; what comes after the chief word stands beside the head or above it."""
    r = L.ratio; at = words.index(chief); before, after = words[:at], words[at + 1:]; text = plain(chief[0]) or chief[0]; z = -.05 if behind else .05; wide, most = (.85, .40) if behind else (.76, .310)
    low = after and behind; line = lambda some: ' '.join(w[0] for w in some); ea = eb = 0; beside = 0
    if low: room = 1 - EDGE - (L.x + 1.12 * L.rx); beside = L.fit(line(after), 'blocky', max(.01, room), .085, -.045); beside = beside if beside >= .056 else 0
    em = L.fit(text, 'blocky', wide, most); eb = L.fit(line(before), 'blocky', .64, min(.110 if behind else .105, .55 * em)) if before else 0; ea = beside or (L.fit(line(after), 'blocky', .64, min(.105 if behind else .100, .55 * em)) if after else 0)
    if behind: top, foot = TOP + .004, L.crown + (.044 if not after or beside else -.020)
    else: top = max(L.chin + .014, .500); foot = BOTTOM - .008
    rows = [ink(line(before)) * eb - .10 * eb if before else 0, ink(text) * em, (ink(line(after)) - .10) * ea if after and not beside else 0]; k = min(1, (foot - top) * r / sum(rows)); em, eb = em * k, eb * k; ea = ea if beside else ea * k; rows = [v * k for v in rows]
    y = foot - (rows[1] + rows[2]) / r if behind else top + rows[0] / r; half = s.width(text, **HEAVY) * em / 2; made = []; middle = .5 if behind else .48
    def put(some, x, base, size, n, **more): p = L.text((line(some) if n != 1 else text, *some[0][1:]), x, base, size, z + .004 * n, 'heave', behind=behind, **HEAVY, **more); p.update(shade=.50, grain=behind, side=1 if (n + len(words)) % 2 else -1, sound='thud' if n == 1 else 'spin'); made.append(p); return p
    base = y + rows[1] / r
    if before: w = s.width(line(before), **HEAVY) * eb / 2; put(before, min(1 - EDGE - w, max((.05 if behind else WALL + .03) + w, middle - half + w + .02)), y + .10 * eb / r, eb, 0)
    put([chief], middle, base, em, 1, fill=colour)['shine'] = chief[1] + .55
    if after:
        w = s.width(line(after), **HEAVY) * ea / 2
        if beside: p = put(after, 1 - EDGE - w, max(base + .55 * ea / r, L.crown + .070), ea, 2); p['grain'] = False
        else: put(after, max(WALL + .02 + w, min(1 - EDGE - w, middle + half - w - .01)), base + rows[2] / r, ea, 2)
    return y                                                                    # the upper edge of the chief word


def stage(L, part, key, rest, tone, i, mates=()):
    words = L.words
    if part in ('single', 'close'): podcast.singles(L, words, min(BOTTOM - .02, max(.600, L.chin + .075)), 'round'); return
    chief = next((w for w in words if w not in rest), max(words, key=lambda w: len(w[0]))); colour = 'azure' if not i else 'ruby' if tone == 'bad' else 'marigold'; top = block(L, words, chief, colour, part != 'chest')
    if part == 'hang':
        file = props.thing([w[0] for w in words], [chief[0]]); medal = 'medal' in (file or ''); wide = .60 if medal else .36; y = .150 if medal else max(.158, top + .010); L.add(dict(kind='hang', file=file, start=max(0, L.start - .02), end=L.until, spot=L.at(.5, y, -.09), size=wide * L.u(-.09), u=L.u(-.09), shine=chief[1] + .45, behind=True, how='', sound='pop'))
    if L.until - words[-1][1] > .55:
        for p in L.pieces: p['leave'] = 1


def finish(scene, clips, end):
    """Clear bright colours; the room goes grey once for the worst line; over-exposed cuts; a second block joins the first."""
    pieces, keys = scene['pieces'], scene['keys']; scene.update(grade='bold', push=.026, flash=[]); last = -9; greys = []
    for n, (at, view, hard) in enumerate(keys):
        stop = min([k[0] for k in keys[n + 1:n + 2]] or [end])
        if not hard and n: keys[n] = (at, keys[n - 1][1], False)
        elif n and clips[n]['part'] == 'close' and at - last > 3.5: scene['flash'].append(at); last = at          # a white cut into the close shot
        elif n: keys[n] = (at, view, False)                                     # everywhere else the camera flies: far out for a block behind him, in again for the words
        if clips[n]['feel'] == 'bad' and clips[n]['part'] in BEHIND and (not greys or at - greys[-1][1] > 8): greys.append((at, stop))
        if clips[n]['part'] == 'double' and n:
            for p in pieces:
                if keys[n - 1][0] - .01 <= p['start'] < at and p['end'] >= at - .12: p['end'] = stop; p.pop('leave', None)
    scene['bad'] = greys
    for hang in [p for p in pieces if p['kind'] == 'hang']:
        group = [p for p in pieces if p['kind'] == 'card' and hang['start'] - .1 <= p['start'] < hang['end']]; pieces[:] = [p for p in pieces if not any(p is g for g in group)]
        if group:
            file = group[0]['file']; hang['file'] = frames(file)[0] if str(file).lower().endswith(VIDEO) else file; shape = amber.card_shape(hang['file']); hang['size'] = hang['u'] * min(.62, .46 / shape)
    pieces[:] = [p for p in pieces if p['kind'] != 'hang' or p['file']]


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
