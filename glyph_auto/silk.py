"""Silk Light: how its one reel is built, line by line. His real room, a little darker at its edges. Fine serif letters beside tall narrow ones, white, rose and green; every letter comes out of a golden haze.
A ribbon of rose light winds round the words on his chest; on white pages his running shot is a rounded card that slides from place to place."""
import math
from . import amber, podcast, props, space as s
from .amber import BOTTOM, EDGE, TOP, faults                                    # one free area and one face check for every style
from .brush import Flat
from .paper import VIDEO, frames

# ribbon: a block on his chest with light winding round it. quiet: two fine rows, a green line under them. tag: the strong word in a rose bar. arc: a white arc of light under a rose word. close: he is near and left, a small stack right of his face, a rose picture on top
# middle, bar, corner: white pages; his card in the middle, at the left edge with a rose bar, at the right edge with a black box and a huge word
HELD = True                                                                    # lines inside one shot share its camera
PARTS = {'ribbon': ('low', .84, .50, .400), 'quiet': ('low', .84, .50, .430), 'tag': ('low', .84, .50, .430), 'arc': ('low', .84, .50, .430), 'close': ('side', 1.9, .22, .42), 'middle': ('page', .84, .50, .470), 'bar': ('page', .84, .50, .470), 'corner': ('page', .84, .50, .470)}
PAGES = ('middle', 'bar', 'corner')
EXACT = {'close': .215}
# the camera of the reel, measured: half a head as a share of the frame's height
REACH = {'ribbon': .115, 'quiet': .165, 'tag': .125, 'arc': .125}
LOUD_PARTS = ('ribbon', 'tag', 'arc', *PAGES)
NEEDS_WORD = LOUD_PARTS
CENTRED = ('ribbon', 'quiet', 'tag', 'arc')
STEADY = ALONE = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, ('bar',), (), LOUD_PARTS
SOUNDS = {'ribbon': 'loud', 'tag': 'prop', 'arc': 'loud', 'close': 'roll', 'middle': 'cover', 'bar': 'loud', 'corner': 'loud'}
FINE, TOWER = dict(font='didone', track=-.055), dict(font='label', track=-.006)
HIGH = .70                                                                      # how high a tall letter is, in em


def plain(w): return w.strip('.,!?').lower()


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins. Quiet lines, then a strong one; now and then two or three lines run on white pages."""
    result, recent, calm, order = [], [], 9, ['ribbon', 'middle', 'close', 'tag', 'arc']; shows = [any(not v.get('logo') for v in w.get('pictures', ())) for w in wishes]; logo = [any(v.get('logo') for v in w.get('pictures', ())) for w in wishes]; count = len(lines)
    for i, words in enumerate(lines):
        has = keys[i] is not None and len(plain(words[keys[i]])) >= 3; last = recent[-1] if recent else ''; run = len(recent) - next((n + 1 for n in range(len(recent) - 1, -1, -1) if recent[n] not in PAGES), 0); since = next((n for n, p in enumerate(recent[::-1]) if p in PAGES), 99)
        ahead = any(shows[i + 1:i + 3]) or feels[i] != 'bad' and any(f == 'bad' for f in feels[i + 1:i + 3])          # keep the white page for the line that needs it
        if logo[i]: part = 'close'
        elif shows[i]: part = 'middle'
        elif not i: part = 'ribbon'
        elif feels[i] == 'bad' and has: part = 'bar' if last in PAGES or since > 4 else 'tag'
        elif feels[i] == 'good' and has: part = 'arc' if last != 'arc' else 'ribbon'
        elif run and run < 3 and has: part = 'corner' if 'corner' not in recent[-run:] else 'bar' if 'bar' not in recent[-run:] else 'quiet'
        elif has and calm >= 2:
            part = next((p for p in order if p not in recent[-3:] and not (p == 'middle' and (since < 7 or ahead or i > count - 3)) and not (p == 'close' and len(words) < 2)), 'tag'); order.remove(part); order.append(part)
        else: part = 'quiet'
        part = wishes[i].get('part') or part; new = not i or part != 'quiet' or last != 'quiet' or wishes[i].get('scene', False)
        calm = 0 if part != 'quiet' else calm + 1; result.append((part, bool(new))); recent.append(part)
    return result


def line_of(words): return (' '.join(w[0] for w in words), *words[0][1:])


def put(L, word, x, y, em, z, style, fill='white', **light):
    """One word out of the golden haze; light: shade, aura, glow, sound."""
    p = L.text(word, x, y, em, z, 'gild', fill=fill, **style); p.update(light); return p


def spread(L, words, middle, y, em, z=.05, **more):
    """Fine words in one row, each when it is said."""
    space = .20 * em; wide = [s.width(w[0], **FINE) * em for w in words]; x = middle - (sum(wide) + space * (len(words) - 1)) / 2; done = []
    for w, long in zip(words, wide): p = put(L, w, x + long / 2, y, em, z, FINE, sound='tick', **more); done.append(p); x += long + space
    return done


def row_fit(L, words, wide, most): return min(most, wide / (sum(s.width(w[0], **FINE) for w in words) + .20 * (len(words) - 1)))


def split(words):
    """One or two rows of about the same length."""
    if len(' '.join(w[0] for w in words)) < 15 or len(words) < 2: return [words]
    k = min(range(1, len(words)), key=lambda n: abs(len(' '.join(w[0] for w in words[:n])) - len(' '.join(w[0] for w in words[n:])))); return [words[:k], words[k:]]


def tall(L, word, x, base, em, z=.05, **more): return put(L, (word[0].upper(), *word[1:]), x, base, em, z, TOWER, sound='thud', **more)


def block(L, words, chief, most, fill='white', gap=.020):
    """Fine words, the tall one, fine words, on his chest. Returns the box of the tall word (left, top, right, foot) and the foot of all."""
    r = L.ratio; at = words.index(chief); before, after = words[:at], words[at + 1:]; top = max(L.chin + .022, .515); foot = BOTTOM - .030; text = chief[0].upper(); beside = len(after) == 1 and len(after[0][0]) < 7
    em = min(most, (.70 - (.20 if beside else 0)) / s.width(text, **TOWER)); eb = row_fit(L, before, .74, .088) if before else 0; ea = row_fit(L, after, .19 if beside else .72, .070 if beside else .088) if after else 0
    rows = [.62 * eb + gap if before else 0, HIGH * em, gap + .62 * ea if after and not beside else 0]; k = min(1, (foot - top) * r / sum(rows)); em, eb = em * k, eb * k; ea = ea if beside else ea * k; rows = [v * k for v in rows]
    y = top + ((foot - top) - sum(rows) / r) * .35; half = s.width(text, **TOWER) * em / 2; x = .48 - (.10 if beside else 0); base = y + (rows[0] + rows[1]) / r
    if before: spread(L, before, .48, y + .62 * eb / r, eb, shade=.55, glow=.35)
    p = tall(L, chief, x, base, em, fill=fill)
    if after: spread(L, after, x + half + .035 + s.width(after[0][0], **FINE) * ea / 2 if beside else .48, base if beside else base + rows[2] / r, ea, shade=.55, glow=.35)
    return p, (x - half, y + rows[0] / r, x + half, base), y + sum(rows) / r


def stage(L, part, key, rest, tone, i, mates=()):
    words = L.words; r = L.ratio; big = [w for w in words if w not in rest]; chief = big[0] if big else max(words, key=lambda w: len(w[0]))
    if part in PAGES: L.add(dict(kind='hung', by='silk', mode=part, head=L.head, start=max(0, L.start - .03), end=L.until, spot=(0, 0, .5), files=[], told=[], behind=False, how='', words=words, big=chief, sound='spin')); return
    if part == 'quiet':
        rows = split(words); em = min(row_fit(L, row, .74, .084) for row in rows); y = max(L.chin + .070, .600)
        for n, row in enumerate(rows): spread(L, row, .48, y + n * .92 * em / r, em, shade=.6, glow=.35)
        wide = max(sum(s.width(w[0], **FINE) for w in row) * em for row in rows) / 2; low = y + ((len(rows) - 1) * .92 + .34) * em / r; pts = [L.at(.48 + (wide * 1.05) * (2 * k / 16 - 1), low + .006 * (2 * k / 16 - 1) ** 2, .05)[:2] for k in range(17)]; L.add(s.line_of(pts, words[-1][1] + .05, L.until, z=.05, wide=.0075, grow=.40, fill=(.08, .80, .55), glow=.7)); return
    if part == 'close':
        left = min(.60, L.x + 1.22 * L.rx); wide = .895 - left; file = props.thing([w[0] for w in words], [chief[0]]); y = max(TOP + .03, L.y - .75 * L.ry); size = min(.17, wide * .62)
        L.add(dict(kind='tinted', start=L.start, end=L.until, spot=L.at(left + wide / 2, y + size / 2 / r, .05), size=size * L.u(.05), file=file, logo='', behind=False, how='', sound='pop')); y += size / r + .012; line = []
        def add(group):
            nonlocal y
            em = row_fit(L, group, wide, .078); y += .70 * em / r; spread(L, group, left + wide / 2, y, em, shade=.75, glow=.25); y += .24 * em / r
        for w in words:
            if w is chief:
                if line: add(line); line = []
                em = min(.230, wide / s.width(w[0].upper(), **TOWER)); y += (HIGH * em + .008) / r; tall(L, w, left + wide / 2, y, em, shade=.7, aura=(1, .16, .40)); y += .010
            else:
                if line and len(' '.join(v[0] for v in line) + w[0]) > 9: add(line); line = []
                line.append(w)
        if line: add(line)
        over = y - (BOTTOM - .01)
        if over > 0:
            for p in L.pieces: x, v, z = p['spot']; p['spot'] = (x, v - over * r * L.u(z), z)
        return
    if part == 'tag':
        p, (x0, y0, x1, y1), low = block(L, words, chief, .200, gap=.052); p.update(sound='click'); c = L.at((x0 + x1) / 2, (y0 + y1) / 2, .045); u = L.u(.045); L.add(dict(kind='rosebar', start=chief[1] - .03, end=L.until, spot=c, box=((x1 - x0 + .09) * u, ((y1 - y0) * r + .036) * u), behind=False, how='', sound='spin')); return
    if part == 'arc':
        p, (x0, y0, x1, y1), low = block(L, words, chief, .215, 'rose', .034); p.update(aura=(1, .10, .36), shade=.45); u = L.u(.045); L.add(dict(kind='swoosh', start=chief[1] - .04, end=L.until, spot=L.at((x0 + x1) / 2, (y0 + y1) / 2, .045), box=((x1 - x0) * u, (y1 - y0) * r * u), behind=False, how='', sound='spin')); return
    p, (x0, y0, x1, y1), low = block(L, words, chief, .290); p.update(aura=(1, .08, .34), glow=.45); u = L.u(.04); top = y0 - .004; L.add(dict(kind='helix', start=words[0][1] + .10, end=L.until, spot=L.at(.48, (top + low) / 2, .04), box=(.37 * u, ((low - top) * r + .05) * u), grow=max(.55, min(1.2, words[-1][1] - words[0][1] + .25)), behind=False, how='', sound='rise'))


def told(scene, page):
    """The words of a white page round his card: `card` = where it stands (left, top, right, foot; top and foot in widths)."""
    L = Flat(scene, page, page.pop('words')); r = L.ratio; big = page.pop('big'); words = L.words; n = words.index(big); before, after = words[:n], words[n + 1:]; done = []; mode = page['mode']; dark = dict(fill='soot', flat=True)
    def fine(row, x, y, em, align=0):
        wide = sum(s.width(w[0], **FINE) for w in row) * em + .20 * em * (len(row) - 1); made = spread(L, row, x + wide / 2 if align else x, y, em, fill='soot')
        for p in made: p['flat'] = True
        done.extend(made); return wide
    def high(word, x, y, em, fill, align=0): wide = s.width(word[0].upper(), **TOWER) * em; p = tall(L, word, x + wide / 2 if align > 0 else x - wide / 2 if align < 0 else x, y, em, 0, fill=fill); p['flat'] = True; done.append(p); return wide
    if mode == 'middle':
        page['card'] = (.165, .145 * r, .835, .535 * r) if not page['files'] else (.065, .150 * r, .935, .525 * r); y = .555
        for row in split(before) if before else (): em = row_fit(L, row, .72, .092); y += .70 * em / r; fine(row, .5, y, em); y += .24 * em / r
        em = min(.235, .72 / s.width(big[0].upper(), **TOWER), (.735 - y - (.055 if after else 0)) * r / HIGH); y += HIGH * em / r + .010; high(big, .5, y, em, 'jade' if page['tone'] != 'bad' else 'rose')
        if after: em = row_fit(L, after, .72, .080); fine(after, .5, y + .012 + .70 * em / r, em)
    elif mode == 'bar':
        page['card'] = (-.20, .200 * r, .425, .570 * r); em = min(.250, .60 / s.width(big[0].upper(), **TOWER)); y = .522; wide = s.width(big[0].upper(), **TOWER) * em; x = min(.250, .875 - wide); page['bar'] = (x - .035, y * r - HIGH * em - .012, x + wide + .035, y * r + .012, big[1] - .06); p_ = high(big, x, y, em, 'white', 1); done[-1]['aura'] = (1, .35, .55)
        yb = .265
        for row in split(before) if before else (): em = row_fit(L, row, .41, .090); fine(row, .460, yb, em, 1); yb += .95 * em / r
        if after:
            rows = split(after); y = .612
            for row in rows:
                word = line_of(row); em = min(.200, .70 / s.width(word[0].upper(), **TOWER), (.750 - .612) * r / len(rows) / .80); y += (HIGH * em + .012) / r; x = .5 - s.width(word[0].upper(), **TOWER) * em / 2
                for w in row: x += high(w, x, y, em, 'rose', 1) + .20 * em
                y += .010
    else:
        page['card'] = (.370, .145 * r, 1.14, .530 * r); y = .430; rows = split(before) if before else []
        for k, row in enumerate(rows):
            em = row_fit(L, row, .62, .100); x = .060 + .05 * k; wide = fine(row, x, y, em, 1)
            if k == len(rows) - 1:                                              # the last fine row before the strong word lies in a black box
                page['box'] = (x - .022, y * r - .74 * em, x + wide + .022, y * r + .26 * em, row[0][1] - .04)
                for p in done[-len(row):]: p['fill'] = 'white'
            y += 1.08 * em / r
        em = min(.330, .78 / s.width(big[0].upper(), **TOWER), (.745 - (.055 if after else 0) - max(y - .02, .540)) * r / HIGH); y = max(y - .02, .540) + HIGH * em / r + .004; high(big, .485, y, em, 'rose')
        if after: em = row_fit(L, after, .72, .082); fine(after, .485, y + .014 + .70 * em / r, em)
    page.update(told=done, hit=big[1])


def finish(scene, clips, end):
    """The card on the next white page starts where it stood on the page before; a page opens out of the full picture and ends in white light."""
    pieces, keys = scene['pieces'], scene['keys']; scene.update(grade='silk', push=.030, arrive=.50, bad=[], flash=[], white=[]); past = None
    for n, (at, view, hard) in enumerate(keys):
        if not hard and n: keys[n] = (at, keys[n - 1][1], False)
        elif n and 'close' not in (clips[n]['part'], clips[n - 1]['part']) and not {clips[n]['part'], clips[n - 1]['part']} & set(PAGES): keys[n] = (at, view, False)          # the camera flies from one distance to the next
    for clip, page in zip([c for c in clips if c['part'] in PAGES], [p for p in pieces if p['kind'] == 'hung']):
        group = [p for p in pieces if p['kind'] == 'card' and page['start'] - .1 <= p['start'] < page['end']]; pieces[:] = [p for p in pieces if not any(p is g for g in group)]; page['files'] = [frames(p['file'])[0] if str(p['file']).lower().endswith(VIDEO) else p['file'] for p in group][:3]; page['tone'] = clip['feel']; told(scene, page); near = past is not None and abs(past['end'] - page['start']) < .06
        page['from'] = past['card'] if near else None
        if near: page['past'] = past['told']; page['shift'] = page['card'][0] - past['card'][0]
        elif past is not None: scene['flash'].append(past['end'])
        past = page
    if past is not None and past['end'] < end - .2: scene['flash'].append(past['end'])
    for thing in [p for p in pieces if p['kind'] == 'tinted']:
        group = [p for p in pieces if p['kind'] == 'card' and thing['start'] - .1 <= p['start'] < thing['end']]; pieces[:] = [p for p in pieces if not any(p is g for g in group)]
        if group: thing.update(file=frames(group[0]['file'])[0] if str(group[0]['file']).lower().endswith(VIDEO) else group[0]['file'], logo='yes')
    pieces[:] = [p for p in pieces if p['kind'] != 'tinted' or p['file']]


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
