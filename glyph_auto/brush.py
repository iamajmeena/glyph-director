"""Brush Punch: how its one reel is built, line by line. Most of the talk runs as small white serif captions on the chest;
the strong words stand huge behind his head, without any entrance: block letters in yellow, a red brush word painted over them. Pictures fill the screen between two torn papers."""
from . import amber, space as s
from .reading import held, put as sentence
from .amber import BOTTOM, EDGE, TOP, WALL, faults                             # one free area and one face check for every style
from .crimson import WEAK
from .paper import VIDEO, frames

# quiet: only a caption. word: one word after the other. pile: rows on top of each other, the last one brushed over them. near: one brushed word, the camera jumps nearer. shot: a picture over the whole frame
HELD = True                                                                    # lines inside one shot share its camera
PARTS = {'quiet': ('low', .84, .50, .470), 'word': ('top', .84, .50, .470), 'pile': ('top', .84, .50, .470), 'near': ('top', .98, .50, .490), 'shot': ('page', .84, .50, .470)}
LOUD_PARTS = ('word', 'pile', 'near')
NEEDS_WORD = LOUD_PARTS
CENTRED = tuple(PARTS)
STEADY = ALONE = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, LOUD_PARTS, LOUD_PARTS, LOUD_PARTS
SOUNDS = {'word': 'back', 'pile': 'back', 'near': 'back', 'shot': 'cover'}
BLOCK, WIDE, HAND = dict(font='cond', track=.004), .84, dict(font='brush', track=-.030)


def strong(words, key=None):
    """Which words of a line are worth a place behind his head."""
    return [n for n, w in enumerate(words) if n == key or len(w.strip('.,!?')) > 3 and w.strip('.,!?').lower() not in WEAK and w.strip('.,!?').lower() not in QUIET]


QUIET = set('iska uska iske uske inka unka main mein aapko aapne aapki aapka humne maine mujhe karne karna kiye kiya diye diya gaya gaye gayi chuka chuki wali wale wala wahan yahan unhe jaise waise phir abhi basically actually lekin agar kyunki hoga hogi have been this that with from your they them what when were will would just about there their then than into'.split())


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins. Two or three quiet lines, then a loud one; the first line is loud."""
    result, recent, calm = [], [], 9; shows = [any(not v.get('logo') for v in w.get('pictures', ())) for w in wishes]
    for i, words in enumerate(lines):
        big = strong(words, keys[i]); has = keys[i] is not None and len(words[keys[i]]) >= 3; soon = i + 1 < len(lines) and feels[i + 1] and not feels[i] and calm < 4          # the line with the feeling gets the place
        loud = not i or has and (calm >= 2 and not soon or bool(feels[i]) and calm >= 1 or i == len(lines) - 1) or i == 1 and len(strong(words)) > 1 and not strong(lines[0])
        if shows[i]: part = 'shot'
        elif not loud: part = 'quiet'
        else:
            turn = [p for p in recent if p in LOUD_PARTS]; part = 'word' if not i and len(big) < 2 else 'pile' if len(big) > 1 and (turn[-1:] != ['pile'] or len(big) > 2) else 'word' if len(big) > 1 or turn[-1:] == ['near'] else 'near'
        part = wishes[i].get('part') or part; calm = 0 if part in LOUD_PARTS else calm + 1
        new = wishes[i].get('scene', False) or not i or 'shot' in (part, recent[-1]) or (part == 'near') != (recent[-1] == 'near'); result.append((part, bool(new))); recent.append(part)
    return result


def captions(L, words, y=None, z=.05, until=None):
    """What he says, white, with thick and thin strokes, in one to three rows; the next sentence takes its place."""
    y = y or min(BOTTOM - .012, max(.735, L.chin + .12)); return sentence(L, words, y, .076, .74, z, 'fade', 'dm', -.005, limit=20, up=True, until=until, area=(min(L.chin + .02, y - .12), max(BOTTOM - .006, y + .012)))


def block(L, words, foot, wide, high, z, fill, until=None):
    """A row of block letters that stands on `foot`, as large as wide x high allows. Each word is there at once when it is said. Returns its height."""
    gap = .20; em = min(wide / (sum(s.width(w[0].upper(), **BLOCK) for w in words) + gap * (len(words) - 1)), high * L.ratio / (s.cap('cond') * WIDE)); x = .5 - em * (sum(s.width(w[0].upper(), **BLOCK) for w in words) + gap * (len(words) - 1)) / 2
    for w in words:
        half = s.width(w[0].upper(), **BLOCK) * em / 2; p = L.text((w[0].upper(), *w[1:]), x + half, foot, em, z, 'cut', tall=WIDE, fill=fill, behind=True, **BLOCK); p.update(bold=.012, flat=True, grain=True, sound='tick'); x += 2 * half + gap * em
        if until: p['end'] = until
    return em * WIDE * s.cap('cond') / L.ratio


def brush(L, words, middle, wide, high, z, fill, until=None):
    """A row painted with a dry brush, its middle at `middle`."""
    gap = .24; long = sum(s.width(w[0].upper(), **HAND) for w in words) + gap * (len(words) - 1); em = min(wide / (long + .16), high * L.ratio / s.cap('brush')); x = .5 - em * long / 2; foot = middle + em * s.cap('brush') / L.ratio / 2
    for w in words:
        half = s.width(w[0].upper(), **HAND) * em / 2; p = L.text((w[0].upper(), *w[1:]), x + half, foot, em, z, 'cut', fill=fill, behind=True, slant=5, **HAND); p.update(dry=True, flat=True, grain=True, sound='spin'); x += 2 * half + gap * em
        if until: p['end'] = until


def stage(L, part, key, rest, tone, i, mates=()):
    words = L.words; z = -.05; n = len(L.pieces)
    if part == 'shot': L.add(dict(kind='shot', start=max(0, L.start - .03), end=L.until, spot=(0, 0, .5), files=[], told=[], behind=False, how='', words=words)); return
    if part == 'quiet': captions(L, words); return
    chief = next((w for w in words if w not in rest), None); big = [words[n] for n in strong([w[0] for w in words], words.index(chief) if chief else None)]
    if len(big) > 3: big = [w for w in big if w in big[:2] or w is chief] if chief not in big[:2] else big[:3]
    foot = L.crown + .040; room = foot - TOP - .004; wide = 1 - 2 * WALL - .02; tone_of = lambda w: 'paint' if tone == 'bad' and w is chief else 'sun'
    if part == 'near': big = [chief] if chief else big[-1:]; brush(L, big, foot - room / 2 - .012, wide, min(room, .15), z, 'paint')
    elif part == 'word' or len(big) == 1:
        for group, begin, end in held(big, getattr(L, 'stop', L.until), 9):
            before = len(L.pieces); block(L, group, foot - .016, wide, min(room - .016, .155), z, tone_of(chief if chief in group else group[0]), end)
            for p in L.pieces[before:]: p['start'] = max(p['start'], begin)
    else:                                                                      # block letters, a brushed word over their lower edge, a third word in block letters again, partly behind his head
        top = big[:2] if len(big) > 2 and big[2] is chief and len(big[0][0] + big[1][0]) < 15 else big[:1]; three = len(big) > 2 and len(top) == 1; high = room * (.32 if three else .44); middle = TOP + room * .46 if three else L.crown + .010 - high / 2; first = middle - high * (.10 if three else .16)
        block(L, top, first, wide - .02, first - TOP, z, tone_of(big[0]) if len(top) == 1 else 'sun'); over = big[len(top)]
        brush(L, [over], middle, wide - .06, high, z + .012, 'sun' if three and tone_of(big[2]) == 'paint' or len(top) == 1 and tone_of(big[0]) == 'paint' else 'paint')
        if three: block(L, big[2:], foot, wide - .12, room * .36, z + .004, tone_of(big[2]) if tone_of(big[2]) == 'paint' else 'white')
    runs = [[]]                                                                 # what stands large above is not written again below; a lone "ko" or "ka" between two large words says nothing
    for w in words: runs.append([]) if w in big else runs[-1].append(w)
    runs = [r for r in runs if len(r) > 1 or r and len(r[0][0]) > 3 and r[0][0].lower().strip('.,!?') not in QUIET]
    if runs: captions(L, [w for run in runs for w in run])


def finish(scene, clips, end):
    """It opens on a flickering negative; every line takes the place of the one before; coloured paper tears round every picture; at the very end his chair is empty."""
    pieces, keys = scene['pieces'], scene['keys']; scene.update(grade='brush', push=.010, flash=[]); cuts = [k[0] for k in keys if k[2]]
    for n, (at, view, hard) in enumerate(keys):                                # inside a scene the camera stands still
        if not hard and n: keys[n] = (at, keys[n - 1][1], False)
    shots = [p for p in pieces if p['kind'] == 'shot']; tears = []
    for shot in shots:
        group = [p for p in pieces if p['kind'] == 'card' and shot['start'] - .1 <= p['start'] < shot['end']]; files = [p['file'] for p in group][:1]; pieces[:] = [p for p in pieces if not any(p is g for g in group)]
        shot['files'] = frames(files[0]) if files and str(files[0]).lower().endswith(VIDEO) else files; shot['wide'] = bool(files) and amber.card_shape(files[0]) < 1.1
        stand = Flat(scene, shot, shot.pop('words')); shot['told'] = captions(stand, stand.words, .735, 0)
        tears += [t for t in (shot['start'], shot['end']) if .3 < t < end - .3]
    tears = [t for n, t in enumerate(sorted(tears)) if not n or t - sorted(tears)[n - 1] > .6]
    if not tears:                                                              # no picture at all: one torn cut in the middle keeps the element
        inner = [c for c in cuts if .3 * end < c < .8 * end]; tears = inner[:1]
    for n, t in enumerate(tears): pieces.append(dict(kind='tear', at=t, start=t - .09, end=t + .19, spot=(0, 0, 1), seed=3 + n, behind=False, how='', sound='paper'))
    step = .0417; scene['blink'] = [(0, step, 'gone'), (step, 2 * step, 'white'), (2 * step, 3 * step, 'gone'), (3 * step, 4 * step, 'grey'), (4 * step, 5 * step, 'gone'), (end - .09, end + 1, 'gone')]
    first = next((p for p in pieces if p.get('font') == 'cond' and p['start'] < .6), None)
    if first:                                                                  # the first word changes between block and brush while he flickers
        first['start'] = min(first['start'], step); hand = s.width(first['text'], **HAND); size = first['size'] * min(1.1, .92 * s.width(first['text'], **BLOCK) / hand)
        for a in (2 * step, 4 * step): pieces.append({**first, **HAND, 'start': a, 'end': a + step, 'fill': 'white', 'tall': 1, 'size': size, 'slant': 5, 'dry': True, 'bold': 0, 'instead': True, 'sound': None})
        first['hide'] = [(2 * step, 3 * step), (4 * step, 5 * step)]


class Flat:
    """The screen itself as a stage: captions on a full-screen picture."""
    def __init__(self, scene, shot, words): self.words, self.until, self.start, self.ratio, self.chin = words, shot['end'], shot['start'], scene['ratio'], .6
    def fit(self, text, font, wide, most, track=0): return min(most, wide / max(.05, s.width(text, font, track)))
    def text(self, word, x, y, size, z=0, how='box', **more): return s.word(word[0], word[1], self.until, (x, y * self.ratio, 0), size, how=how, **more)


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
