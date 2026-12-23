"""Podcast Edit: one style out of four podcast reels. Words sit as one tight block on his chest: a small row, the strong word large right under it, a small row close to its end.
Seldom something larger: a huge red word behind his head, a tall word with a line of light round it, handwriting, mixed letters, a black page with one thing in a selection frame. It opens out of a thin slit and ends on a quiet blurred picture."""
from . import amber, props, space as s
from .amber import faults                                                      # one face check for every style
from .minimal import Page, gather_
from .night import plain
from .paper import VIDEO, frames
from .reading import rows as even

# block: small row, large word, small row, all close. behind: a huge red word behind his head. tall: high narrow letters, white to lilac, light runs round them. script: the strong word in handwriting. mixed: handwriting and leaning capitals under each other
# object: black page, one thing in a selection frame, giant pale letters behind it. shot: a given picture fills the screen. close: the last line on his own picture, out of focus
NEAR = ('tall', 'script', 'mixed')                                          # a cut nearer to him, his head higher: more chest for a larger word
PARTS = {**{p: ('low', 1.0, .50, .370) for p in ('block',)}, **{p: ('low', 1.17, .50, .300) for p in NEAR}, 'behind': ('top', 1.0, .50, .400), **{p: ('page', 1.0, .50, .400) for p in ('object', 'shot', 'close')}}
PAGES = ('object', 'shot', 'close')
REACH = {p: .10 for p in PARTS}
LOUD_PARTS = tuple(p for p in PARTS if p != 'block')
NEEDS_WORD = ('behind', 'tall', 'script', 'mixed')
CENTRED = tuple(p for p in PARTS if p not in PAGES)
STEADY = ALONE = FILMED = True                                                 # never further away than it was filmed
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, (), ('behind',), LOUD_PARTS
SOUNDS = {'behind': 'back', 'tall': 'loud', 'script': 'draw', 'mixed': 'dots', 'object': 'cover', 'shot': 'picture', 'close': 'cover'}
SMALL, LARGE, FOOT, ROOM = .060, .150, .672, .80
ROW, WORD, TALL, SCRIPT, LEAN = dict(font='type', track=-.045), dict(font='bold', track=-.060), dict(font='cond', track=.005), dict(font='monte', track=0), dict(font='lean', track=-.045)


def long_of(row, style=ROW, gap=.22): return sum(s.width(w[0], **style) for w in row) + gap * max(0, len(row) - 1)


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)]. Most lines are the calm block; whatever is larger needs calm before and after it. A wish of a person or an assistant wins."""
    count = len(lines); begin = [w['words'][0][1] if w.get('words') else 1.8 * i for i, w in enumerate(wishes)]; result, last, page, behind = [], -9, -5, -9; order = ['tall', 'script', 'mixed']
    for i, words in enumerate(lines):
        has = keys[i] is not None and len(plain(words[keys[i]])) >= 3; at = begin[i]; long = (begin[i + 1] if i + 1 < count else at + 1.8) - at; part = 'block'
        if wishes[i].get('pictures'): part = 'shot'
        elif i == count - 1 and count > 2: part = 'close'
        elif i and at - last >= 3.4 and has:
            if at - page >= 11 and long > 1.4 and props.thing(words, [words[keys[i]]]): part = 'object'
            elif at - behind >= 11 and (feels[i] or i > 1) and len(plain(words[keys[i]])) <= 9: part = 'behind'
            elif len(words) > 1: part = order.pop(0); order.append(part)
        part = wishes[i].get('part') or part
        if part in PAGES: page = at
        if part == 'behind': behind = at
        if part != 'block': last = at
        result.append((part, True))
    return result


def put_row(L, row, middle, y, em, style=ROW, gap=.22, fill='white', how='mist', z=.03, room=ROOM, **more):
    """One row round `middle`, every word when it is said."""
    if not row: return []
    em = min(em, room / max(.05, long_of(row, style, gap))); at = middle - long_of(row, style, gap) * em / 2; done = []
    for w in row: wide = s.width(w[0], **style) * em; p = L.text(w, at + wide / 2, y, em, z, how, fill=fill, **style); p.update({'sound': 'tick', 'melt': True, **more}); done.append(p); at += wide + gap * em
    return done


def split(row, most, style=ROW): return even(row, 1, 2) if len(row) > 1 and long_of(row, style) > most else [row] if row else []


def block(L, words, chief, top, foot, style=WORD, large=LARGE, small=SMALL, fill='white', how='mist', middle=.5, z=.03, tint='white', row=ROW, by='tick'):
    """The tight block between `top` and `foot`: (left, right, upper edge, line it stands on, em) of its large word."""
    r = L.ratio; at = next(n for n, w in enumerate(words) if w is chief); before, after = split(words[:at], .62 / small, row), split(words[at + 1:], .62 / small, row); high = s.cap(style['font'])
    big = min(large, ROOM / s.width(chief[0], **style)); need = lambda k: ((len(before) + len(after)) * .96 * small + (high + .10) * big + .16 * small) * k / r
    k = min(1, (foot - top) / need(1)); em, big = small * max(k, .80), big * k; half = s.width(chief[0], **style) * big / 2; y = top + max(0, (foot - top - need(k)) * .35)
    for line in before:
        wide = long_of(line, row) * em / 2; y += .90 * em / r; put_row(L, line, middle if wide >= half else middle - half + wide, y, em, row, z=z, fill=tint, how=how, sound=by)          # it starts where the large word starts
    y += (high * big + (.20 * em if before else 0)) / r; upper = y - high * big / r; p = put_row(L, [chief], middle, y, big, style, fill=fill, how=how, z=z + .005, sound='thud')[0]; stand = y; y += .10 * big / r
    for line in after: wide = long_of(line, row) * em / 2; y += .92 * em / r; put_row(L, line, middle if wide >= half else middle + half - wide, y, em, row, z=z, fill=tint, how=how, sound=by)          # and ends where it ends
    return p, middle - half, middle + half, upper, stand, big


def stage(L, part, key, rest, tone, i, mates=()):
    words = L.words; r = L.ratio; big = [w for w in words if w not in rest]; chief = big[0] if big else max(words, key=lambda w: len(w[0])); chief = chief if len(plain(chief[0])) > 2 else max(words, key=lambda w: len(w[0])); low = max(L.chin + .022, .47 if part in NEAR else .520); u = L.u(.03)
    if part in PAGES: L.add(dict(kind='hung', by='cast', mode=part, head=L.head, start=max(0, L.start - .03), end=L.until, spot=(0, 0, .5), files=[], told=[], behind=False, how='', words=words, big=chief, sound='spin')); return
    if i == 0 or i % 4 == 2 and part == 'block': L.add(dict(kind='cast_track', start=L.start + .10, end=L.start + 2.4 if i == 0 else min(L.until, L.start + 1.5), spot=(0, 0, 0), head=L.head, seed=i, words=(low * r - .02, (low + .19) * r), behind=False, how='', sound='tick'))
    if part == 'behind':
        text = (chief[0].upper(), *chief[1:]); wide = s.width(text[0], **TALL); em = min(.91 / wide, .62); high = s.cap('cond') * em / r; top = max(.128, L.crown - .60 * high); high = min(high, L.chin - .02 - top); em = min(em, high * r / s.cap('cond')); y = top + s.cap('cond') * em / r
        p = L.text(text, .5, y, em, -.08, 'mist', fill='scarlet', behind=True, **TALL); p.update(sound='thud', melt=True); q = L.text(text, .5, y, em, -.075, 'cut', fill='hollow', behind=True, **TALL); q.update(sound=None, melt=True)
        others = [w for w in words if w is not chief]; y = low
        for row in even(others, 1, 1 if long_of(others) * SMALL * 1.1 < .72 else 2) if others else (): y += 1.0 * SMALL * 1.1 / r; put_row(L, row, .5, y, SMALL * 1.1)
    elif part == 'tall':
        text = (chief[0].upper(), *chief[1:]); words = [text if w is chief else w for w in words]; p, a, b, up, stand, em = block(L, words, text, low, FOOT, TALL, .20, fill='lilac'); x, y, z = L.at(.5, (up + stand) / 2, .03); L.add(dict(kind='cast_orbit', start=chief[1] + .10, end=min(L.until, chief[1] + 1.6), spot=(x, y, z), box=((b - a + .10) * u, ((stand - up) * r + .07) * u), behind=False, how='', sound='spin'))
    elif part == 'script': block(L, words, chief, low, FOOT, SCRIPT, .25, fill='sheen')
    elif part == 'mixed':
        text = (chief[0].upper(), *chief[1:]); words = [text if w is chief else w for w in words]; block(L, words, text, low, FOOT, LEAN, .132, how='mist')[0]['scatter'] = True
    else: block(L, words, chief, low, FOOT)


def told(scene, page):
    """The words of a page."""
    L = Page(scene, page, page.pop('words')); words, chief = L.words, page.pop('big'); r = L.ratio; mode = page['mode']; page['beats'] = []
    if mode == 'object':
        page['file'] = page['files'][0] if page['files'] else props.thing([w[0] for w in words], [chief[0]]) or props.things([], 1)[0]; page['ghost'] = plain(chief[0]).upper(); made = gather_(L, lambda: block(L, words, chief, .160, .335, z=0)); page['frame'] = page['start'] + .62; page['beats'] = [(page['start'] + .05, 'thud'), (page['frame'], 'click'), (page['frame'] + .22, 'tick')]
    elif mode == 'shot': made = gather_(L, lambda: block(L, words, chief, .160, .335, z=0))
    else: made = gather_(L, lambda: block(L, words, chief, .330, .520, z=0))
    page['told'] = made


def finish(scene, clips, end):
    """Pages open as a grid of dots; between him and him the camera only cuts."""
    pieces, keys = scene['pieces'], scene['keys']; scene.update(grade='clear', push=.006, bad=[], flash=[], haze=[], green=[])
    for n, (at, view, hard) in enumerate(keys): keys[n] = (at, view, bool(n))
    for page in sorted((p for p in pieces if p['kind'] == 'hung'), key=lambda p: p['start']):
        group = [p for p in pieces if p['kind'] == 'card' and page['start'] - .1 <= p['start'] < page['end']]; pieces[:] = [p for p in pieces if not any(p is g for g in group)]; page['files'] = (frames(group[0]['file']) if str(group[0]['file']).lower().endswith(VIDEO) else [group[0]['file']]) if group else []
        from .cards import opaque
        if page['mode'] == 'shot' and not (page['files'] and opaque(page['files'][0])): page['mode'] = 'object'          # a logo is a thing, not a full picture
        told(scene, page)
    first = keys[0][0] if keys else 0
    if pieces and first < .5 and not any(p['kind'] == 'hung' and p['start'] < .2 for p in pieces): pieces.append(dict(kind='cast_slit', start=0, end=1.7, spot=(0, 0, .6), behind=False, how='', sound='rise'))


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
