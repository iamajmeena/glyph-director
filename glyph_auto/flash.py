"""Pink Flash: how its one reel is built, line by line. It opens on a flash of pink. Behind a strong word the room is a dark crimson studio with one lamp from above; in between his own room is seen, only touched with red.
The strong word stands behind his head, white with a lemon light in its middle, its letters slide out of each other; a dotted line or a white box over it, four corner squares, a hand-drawn ring."""
from . import amber, space as s
from .reading import put as sentence
from .amber import BOTTOM, EDGE, TOP, WALL, faults                              # one free area and one face check for every style
from .brush import Flat
from .paper import VIDEO, frames

# hero: strong word behind his head. single: one large word after the other above it. curve: the line runs round his body. snap: a picture in a red frame above him, its word on a red tag. page: a dark crimson page without him. wall: he, cut out, before a red poster and pictures on white, words in orange boxes
HELD = True                                                                    # lines inside one shot share its camera
PARTS = {'hero': ('top', .84, .50, .470), 'single': ('low', .84, .50, .470), 'curve': ('low', .84, .50, .470), 'snap': ('top', .84, .50, .470), 'page': ('page', .84, .50, .470), 'wall': ('page', .84, .50, .470)}
PAGES = ('page', 'wall')
LOUD_PARTS = ('hero', 'snap', *PAGES)
NEEDS_WORD = ('hero', *PAGES)
CENTRED = tuple(PARTS)
STEADY = ALONE = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, ('hero', 'page'), ('hero',), LOUD_PARTS
SOUNDS = {'hero': 'back', 'snap': 'prop', 'page': 'cover', 'wall': 'cover'}
SET, FINE = dict(font='tightbold', track=-.050), dict(font='tight', track=-.045)
CHIEF = .88                                                                     # widest a strong word may be


def plain(w): return w.strip('.,!?').lower()


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins. One or two calm lines, then a strong one; bad news gets the page."""
    result, recent, calm = [], [], 9; shows = [any(not v.get('logo') for v in w.get('pictures', ())) for w in wishes]; logo = [any(v.get('logo') for v in w.get('pictures', ())) for w in wishes]
    for i, words in enumerate(lines):
        has = keys[i] is not None and len(plain(words[keys[i]])) >= 3; soon = not feels[i] and any(feels[i + 1:i + 2]) and calm < 3; last = recent[-1] if recent else ''
        if shows[i]: part = 'wall' if sum(not v.get('logo') for v in wishes[i]['pictures']) > 2 else 'snap'
        elif logo[i]: part = 'curve'
        elif not i: part = 'hero'
        elif has and feels[i] == 'bad' and calm + len(recent): part = 'page' if 'page' not in recent[-7:] else 'hero'
        elif has and not soon and calm >= (1 if feels[i] else 2): part = 'page' if 'page' not in recent[-7:] and len(words) > 2 and feels[i] != 'good' else 'hero'
        else: part = 'curve' if last != 'curve' and 1 < len(words) < 5 and 'curve' not in recent[-2:] else 'single'
        part = wishes[i].get('part') or part; new = not i or part in PAGES or last in PAGES or part in LOUD_PARTS or last == 'snap' or wishes[i].get('scene', False)
        calm = 0 if part in LOUD_PARTS else calm + 1; result.append((part, bool(new))); recent.append(part)
    return result


def line_of(words): return (' '.join(w[0] for w in words), *words[0][1:])


def boxed(L, words, x, y, em, z, behind=False, tone='white', turn=0):
    """Words in a filled box: red on white, or white on red. y: where the words stand."""
    word = line_of(words); wide = s.width(word[0], **SET) * em; u = L.u(z); c = L.at(x, y - .36 * em / L.ratio, z)
    L.add(dict(kind='case', start=word[1], end=L.until, spot=c, box=((wide + .46 * em) * u, 1.16 * em * u), turn=(0, 0, turn), tone=tone, behind=behind, how='', sound='click'))
    p = L.text(word, x, y, em, z + .001, 'fade', fill='wine' if tone == 'white' else 'white', behind=behind, turn=(0, 0, turn), **SET); p.update(flat=True, sound=None); return p


def round_body(L, words, y=None):
    """The words run round his body like a belt, each when it is said."""
    if not words: return
    from .reading import rows
    long = lambda v: sum(s.width(w[0], 'bold', -.045) for w in v) + .22 * (len(v) - 1); lines = rows(words, 1, 2) if len(words) > 3 and .80 / long(words) < .062 else [words]
    radius = .62; size = min(.125 if len(lines) == 1 else .085, .80 / max(long(v) for v in lines)); low = y or min(BOTTOM - .02, max(.655, L.chin + .15)); low = min(BOTTOM - .015, low + .025 * (len(lines) - 1))
    for n, line in enumerate(lines): L.circle(line, .5, low - (len(lines) - 1 - n) * 1.08 * size / L.ratio - radius / L.ratio, radius, 0, size, .10, how='glide', together=False, font='bold')          # a long line in two rows: one would be too thin to read
    for p in L.pieces:
        if p['kind'] == 'word' and p['circle']: p.update(shade=.55, sound='tick')


def stage(L, part, key, rest, tone, i, mates=()):
    words = L.words; r = L.ratio; big = [w for w in words if w not in rest]
    if part in PAGES: L.add(dict(kind='hung', by='flash', mode=part, start=max(0, L.start - .03), end=L.until, spot=(0, 0, .5), files=[], told=[], behind=False, how='', words=words, big=big or words[-1:], sound='spin')); return
    if part == 'single':
        sentence(L, words, max(TOP + .06, L.crown - .024), .110, .74, .04, 'cut', up=True, area=(TOP + .004, L.crown - .012), other=(L.chin + .012, BOTTOM - .008), **SET)
        return
    if part == 'curve':
        round_body(L, words); L.add(dict(kind='blocks', start=words[-1][1], end=L.until, spot=L.at(min(.80, L.x + 1.9 * L.rx), .62, -.10), size=.075 * L.u(-.10), seed=i, behind=True, how='')); return
    if part == 'snap': L.add(dict(kind='snap', start=max(0, L.start - .02), end=L.until, spot=L.at(.5, (L.crown + TOP) / 2 + .010, -.06), files=[], u=L.u(-.06), room=(L.crown + .055 - TOP) * r, words=words, big=big or words[:1], stage=L, behind=True, how='', sound='pop')); return
    chief = big[0] if big else max(words, key=lambda w: len(w[0])); at = words.index(chief); before, after = words[:at], words[at + 1:]; z = -.05; text = plain(chief[0]); text = text.upper() if len(text) < 5 else text.capitalize()
    foot = L.crown + .040; top = TOP + (.052 if before else .020); em = min(CHIEF / s.width(text, **SET), .44, (foot - top) * r / .76); half = s.width(text, **SET) * em / 2; roof = foot - .74 * em / r
    p = L.text((text, *chief[1:]), .5, foot, em, z, 'gather', fill='lamp' if tone == 'bad' else 'lemon', behind=True, **SET); p.update(grain=True, shade=.40)
    if before:
        if len(L.pieces) and i % 2: boxed(L, before, .5, roof - .010, L.fit(line_of(before)[0], 'tightbold', .62, .066, -.05), z + .002, True)
        else: e = L.fit(line_of(before)[0], 'tight', .56, .074); w = line_of(before); L.text(w, .5, roof - .008, e, z + .002, 'mist', behind=True, **FINE); L.add(dict(kind='trail', start=before[0][1], end=L.until, spot=L.at(.5, roof - .008 - .25 * e / r, z + .002), reach=(s.width(w[0], **FINE) * e / 2 + .05) * L.u(z), dot=.0105 * L.u(z), behind=True, how=''))
    x = min(.445, half + .028); a, b = L.at(.5 - x, roof - (.040 if before else .012), z + .003), L.at(.5 + x, foot + .012, z + .003); L.add(dict(kind='corners', start=chief[1] + .04, end=L.until, spot=(0, 0, z + .003), box=(*a[:2], *b[:2]), size=.021 * L.u(z), behind=True, how=''))
    L.add(dict(kind='wobble', start=chief[1] - .02, end=min(L.until, chief[1] + .75), spot=L.at(.5, (roof + foot) / 2 + .02, z - .01), size=.52 * L.u(z), behind=True, how='', sound='spin'))
    if tone == 'good': pts = [L.at(.5 - half * 1.15 + 2.5 * half * k / 24, foot + .012 + .010 * __import__('math').sin(k / 3.2), z + .004)[:2] for k in range(25)]; L.add(s.line_of(pts, chief[1] + .12, L.until, z=z + .004, wide=.016, grow=.55, fill=(.25, 1, .18), glow=.9, behind=True, gone=.40, profile='comet'))
    round_body(L, after)


def told(scene, page):
    """The words of a page without him, set as one block: every row fills the same width; one word in a white box, a progress pill beside the strong one."""
    L = Flat(scene, page, page.pop('words')); r = L.ratio; big = page.pop('big')[0]; words = L.words; n = words.index(big); before, after = words[:n], words[n + 1:]; x0, wide = .110, .77
    if page['mode'] == 'wall':                                                  # orange boxes above his head, the strong word large on his chest
        em = L.fit(big[0], 'black', .74, .170, -.05); p = L.text(big, .485, .735, em, 0, 'hop', font='black', track=-.05, fill='tangerine'); p.update(shade=.55, sound='thud'); done, extra, x, y = [p], [], .085, .245; small = [w for w in words if w is not big]; k = 1
        def rows_at(k):
            x, many = .085, 1
            for w in small:
                e = L.fit(w[0].upper(), 'black', .70, .092 * k, -.04); long = s.width(w[0].upper(), 'black', -.04) * e + .50 * e; x, many = (.085 + long + .014, many + 1) if x + long > .89 and x > .1 else (x + long + .014, many)
            return many
        while k > .62 and rows_at(k) > 2: k -= .04                             # a third row would stand behind his head
        for w in small:
            e = L.fit(w[0].upper(), 'black', .70, .092 * k, -.04); long = s.width(w[0].upper(), 'black', -.04) * e + .50 * e
            if x + long > .89 and x > .1: x, y = .085, y + 1.22 * e / r
            extra.append(dict(kind='box', start=w[1], spot=(x + long / 2, y * r - .36 * e), box=(long, 1.10 * e))); p = L.text((w[0].upper(), *w[1:]), x + long / 2, y, e, 0, 'cut', font='black', track=-.04, fill='soot'); p.update(flat=True, sound='click'); done.append(p); x += long + .014
        page.update(told=done, extra=extra, hit=big[1]); return
    rows = [before[k:k + 2] for k in range(0, len(before), 2)] + [[big]] + [after[k:k + 2] for k in range(0, len(after), 2)]
    plan, high = [], 0
    for k, row in enumerate(rows):
        strong = row[0] is big; style = SET if strong or k % 2 == 0 else FINE; text = [w[0].upper() if strong and len(w[0]) < 6 else w[0] for w in row]; long = [s.width(v, **style) for v in text]; em = min(.240 if strong else .132, wide / (sum(long) + (.60 if len(row) > 1 else 0))); step = (.80 if strong else 1.02) * em + .010; plan.append((row, text, long, em, style, strong, step)); high += step
    y = .455 - (high + .10) / 2 / r; done, extra = [], []
    for k, (row, text, long, em, style, strong, step) in enumerate(plan):
        y += step / r; x = x0
        for m, (w, v, l) in enumerate(zip(row, text, long)):
            last = m and m == len(row) - 1; box = last and k == 0; left = x0 + wide - l * em - (.14 * em if box else 0) if last else x; middle = left + l * em / 2
            if box: extra.append(dict(kind='case', start=w[1], spot=(middle, y * r - .35 * em), box=(l * em + .28 * em, 1.02 * em)))
            p = L.text((v, *w[1:]), middle, y, em, 0, 'gather' if strong else 'mist', fill='wine' if box else 'white', **style); p.update(flat=True, sound='thud' if strong else 'tick'); done.append(p)
        if strong and wide - long[0] * em > .20: a = x0 + long[0] * em + .035; extra.append(dict(kind='gauge', start=w[1] + .05, spot=(a, y * r - .70 * em), box=(x0 + wide - a, .66 * em)))
    extra.append(dict(kind='pulse', start=big[1], spot=(x0, y * r + .035), box=(wide, .075))); page.update(told=done, extra=extra, top=y - high / r)


def finish(scene, clips, end):
    """A flash of pink opens it; the scenes change through a short blur; a small white flower turns beside him."""
    pieces, keys = scene['pieces'], scene['keys']; scene.update(grade='flash', push=.010, bad=[], flash=[], haze=[k[0] for k in keys if k[2]])
    for n, (at, view, hard) in enumerate(keys):
        if not hard and n: keys[n] = (at, keys[n - 1][1], False)
    for page in [p for p in pieces if p['kind'] in ('hung', 'snap')]:
        group = [p for p in pieces if p['kind'] == 'card' and page['start'] - .1 <= p['start'] < page['end']]; files = [p['file'] for p in group][:4]; pieces[:] = [p for p in pieces if not any(p is g for g in group)]
        if page['kind'] == 'hung': page['files'] = [frames(f)[0] if str(f).lower().endswith(VIDEO) else f for f in files]; told(scene, page); continue
        files = files[:2]; page['files'] = frames(files[0]) if files and str(files[0]).lower().endswith(VIDEO) else files; L, words, big = page.pop('stage'), page.pop('words'), page.pop('big')[0]; u = page.pop('u'); shape = amber.card_shape(files[0]) if files else .6
        wide = min(.66, page.pop('room') / shape); page['box'] = (wide * u, wide * shape * u); before = len(L.pieces); y = L.crown + .055 - wide * shape / L.ratio; boxed(L, [big], .5 - .36 * wide, y + .012, .056, .02, tone='red', turn=-6); round_body(L, [w for w in words if w is not big]); pieces += L.pieces[before:]
    cards = [p for p in pieces if p['kind'] == 'card']                          # a logo above the head keeps that place for itself
    for p in pieces:
        if p['kind'] == 'word' and p['how'] == 'cut' and any(c['start'] - .1 <= p['start'] < c['end'] for c in cards): view = s.view_at(keys, p['start'] + .02); x, _, z = p['spot']; p['spot'] = (x, s.in_world(.5, .665, z, view, scene['ratio'])[1], z)
    for n, (at, view, hard) in enumerate(k for k in keys if k[2] or not k[0]):
        z = -.15; x, y = (.845, .115)[n % 2], (.50, .47)[n % 2]; stop = next((k[0] for k in keys if k[2] and k[0] > at), end + 1); pieces.append(dict(kind='flower', start=at, end=stop, spot=s.in_world(x, y, z, view, scene['ratio']), size=.040 * s.unit(z, view), behind=True, how=''))
    cuts = [k[0] for k in keys if k[2]]; strong = sorted((max((c for c in cuts if c <= p['start'] + .05), default=0), p['end'] + .10) for p in pieces if p['kind'] == 'corners'); scene['deep'] = [(0 if not n else a, b) for n, (a, b) in enumerate(strong)]          # his own room most of the time, the red studio only behind a strong word
    pieces += [dict(kind='lamplight', deep=scene['deep'], start=0, end=end + 9, spot=(0, 0, -.9), behind=True, how=''), dict(kind='halftone', start=.20, end=.66, spot=(0, 0, -.8), behind=True, how='', sound='glitch')]


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
