"""Silhouette: his shape is the picture. It opens on him as pure white light; for one strong thought he stands black on paper while a thick ribbon winds round him and a serif word stands behind his head.
In between: words bent round his head, a yellow typed word with a frame that follows his face, a block that settles on a dashed line."""
from . import amber, space as s
from .amber import faults                                                      # one face check for every style
from .cast import block, put_row, split
from .minimal import Page, gather_
from .night import number, plain
from .paper import VIDEO, frames
from .reading import rows as even

# rows: bold small words, the strong one as a leaning serif. arc: words bent round his head. mark: the strong word typed in yellow, a frame round his face. rest: a block that comes down to rest on a dashed corner
# paper: he is black on paper, ribbon round him. shot: a given picture on the whole screen
PARTS = {'rows': ('low', 1.0, .50, .370), 'rest': ('low', 1.0, .50, .370), 'arc': ('low', 1.12, .50, .46), 'mark': ('low', 1.12, .50, .46), 'paper': ('page', 1.0, .50, .400), 'shot': ('page', 1.0, .50, .400)}
PAGES = ('paper', 'shot')
REACH = {p: .10 for p in PARTS}
LOUD_PARTS = ('arc', 'mark', 'paper', 'shot')
NEEDS_WORD = ('mark', 'paper')
CENTRED = ('rows', 'rest', 'arc', 'mark')
STEADY = ALONE = FILMED = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, (), (), LOUD_PARTS
SOUNDS = {'rest': 'dots', 'arc': 'loud', 'mark': 'picture', 'paper': 'back', 'shot': 'cover'}
BOLD, SERIF, TYPED = dict(font='bold', track=-.045), dict(font='bent', track=-.010), dict(font='typewriter', track=-.02)
FOOT = .672


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)]. His black shape is the strongest picture of the style: at least nine seconds lie between two of them."""
    begin = [w['words'][0][1] if w.get('words') else 1.8 * i for i, w in enumerate(wishes)]; result, last, paper = [], -9, -6; order = ['arc', 'mark', 'rest']
    for i, words in enumerate(lines):
        has = keys[i] is not None and len(plain(words[keys[i]])) >= 3; at = begin[i]; part = 'rows'
        if wishes[i].get('pictures') and not all(v.get('logo') for v in wishes[i]['pictures']): part = 'shot'
        elif i and at - last >= 2.8:
            if has and at - paper >= 9 and i > 1: part = 'paper'
            elif any(number(w) for w in words): part = 'mark'
            elif has or order[0] != 'mark': part = order.pop(0); order.append(part)
        part = wishes[i].get('part') or part
        if part == 'paper': paper = at
        if part != 'rows': last = at
        result.append((part, True))
    return result


def bent(L, words, middle, y, radius, em, under=False):
    """Words on a circle round his head: over it, or under his chin when the wall above is too low."""
    wide = [s.width(w[0], **BOLD) * em for w in words]; gap = .26 * em; import math; total = sum(wide) + gap * (len(words) - 1); k = min(1, 2.05 * radius / total); at = -total * k / 2; u = L.u(.02)
    for w, long in zip(words, wide): p = L.add(s.word(w[0], w[1], L.until, L.at(middle, y, .02), em * k * u, how='mist', circle=(radius * u, math.degrees((at + long * k / 2) / radius), under), **BOLD)); p.update(sound='spin', melt=True); at += (long + gap) * k


def stage(L, part, key, rest, tone, i, mates=()):
    words = L.words; r = L.ratio; big = [w for w in words if w not in rest]; chief = big[0] if big else max(words, key=lambda w: len(w[0])); chief = chief if len(plain(chief[0])) > 2 or part == 'mark' else max(words, key=lambda w: len(w[0])); low = max(L.chin + .022, .520); u = L.u(.03)
    lift = (L.y - L.crown) * r + .030; high = L.y - lift / r - .058 / r
    under = high < .138
    if part in PAGES: L.add(dict(kind='hung', by='shade', mode=part, head=(L.x, L.y * r, L.rx, L.ry * r), view=L.view, start=max(0, L.start - .03), end=L.until, spot=(0, 0, .5), files=[], told=[], behind=False, how='', words=words, big=chief, sound='spin')); return
    if part == 'arc':
        cut = len(words); total = lambda n: sum(len(w[0]) + 1 for w in words[:n])
        while cut > 1 and total(cut) > 21: cut -= 1
        bent(L, words[:cut], min(.56, max(.44, L.x)), L.y, max((L.chin - L.y) * r + .115 if under else lift, .24), .080 if under else .074, under); y = L.y + max((L.chin - L.y) * r + .115, .24) / r + .022 if under else low + .01
        for row in even(words[cut:], 1, 1 if total(len(words)) - total(cut) < 18 else 2) if words[cut:] else (): y += .068 / r; put_row(L, row, .5, y, .066, BOLD)
    elif part == 'mark':
        figure = next((w for w in words if number(w[0])), chief); em = min(.200, .80 / s.width(figure[0], **TYPED)); room = (L.crown - .012 - .140) * r / s.cap('typewriter'); hid = room < .100; em = em if hid else min(em, room); y = max(.140 + s.cap('typewriter') * em / r, L.crown - .012); p = L.text(figure, .5, y, em, -.05 if hid else .02, 'type', fill='white', behind=hid, **TYPED); p.update(tint=(.98, .87, .16), step=.05, sound='keys'); L.add(dict(kind='shade_track', start=L.start + .05, end=L.until, spot=(0, 0, 0), head=L.head, behind=False, how='', sound='click'))
        others = [w for w in words if w is not figure]; y = low + .01
        for row in split(others, .70 / .070, BOLD): y += .072 / r; put_row(L, row, .5, y, .070, BOLD)
    else:
        before = len(L.pieces); p, a, b, up, stand, em = block(L, words, chief, low, FOOT - (.015 if part == 'rest' else 0), SERIF, .158, .062, row=BOLD, z=.03)
        if part == 'rest':
            made = L.pieces[before:]; foot = max(s.on_screen(w['spot'], L.view, r)[1] for w in made) + .016; right = max(s.on_screen(w['spot'], L.view, r)[0] + s.width(w['text'], w['font'], w['track']) * w['size'] / u / 2 for w in made) + .030; then = min(L.until - .5, words[-1][1] + .10)
            for w in made: w['settle'] = (then, w['spot'], w['size']); w['spot'] = (w['spot'][0], w['spot'][1] - .030 * r * u, w['spot'][2])
            L.add(dict(kind='shade_corner', start=L.start + .10, end=L.until, spot=L.at(right, foot, .029), box=(.60 * u, .42 * u), behind=False, how='', sound='draw'))


def told(scene, page):
    """The words of a page."""
    L = Page(scene, page, page.pop('words')); words, chief = L.words, page.pop('big'); r = L.ratio; x, y, rx, ry = page['head']; crown, chin = (y - 1.10 * ry) / r, (y + 1.05 * ry) / r; at = words.index(chief); before, after = words[:at], words[at + 1:]; page['beats'] = []
    if page['mode'] == 'shot': page['told'] = gather_(L, lambda: block(L, words, chief, .160, .335, SERIF, .158, .062, row=BOLD, z=0)); return
    em = min(.84 / s.width(chief[0], **SERIF), .270); high = s.cap('bent') * em / r; rows = split(before, .80 / .070, SERIF); top = .140; lead = .072 / r * len(rows); foot = top + lead + high + .010; down = max(0, foot - .40 * high - crown); crown += down; chin += down; z, vx, vy = page['view']; page['view'] = (z, vx, vy - down * r / z); page['head'] = (x, y + down * r, rx, ry)          # he steps down so that the word stands clear of his head
    foot = max(foot, crown + .40 * high); page['back'] = gather_(L, lambda: put_row(L, [chief], .5, foot, em, SERIF, fill='soot', z=0, room=.90, sound='thud')); n = len(rows); page['front'] = []
    for k, row in enumerate(rows): page['back'] += gather_(L, lambda: put_row(L, row, .5, max(top + .03, foot - high - .016) - (n - 1 - k) * .070 / r, .070, SERIF, fill='soot', z=0))
    line = max(chin + .075, .560)
    for row in split(after, .62 / .066, BOLD): page['front'] += gather_(L, lambda: put_row(L, row, min(.56, max(.44, x)), line, .066, BOLD, z=0, room=.70)); line += .068 / r          # white on his black shirt
    page['told'] = [*page['back'], *page['front']]; page['beats'] = [(page['start'] + .06, 'switch'), (page['start'] + .15, 'draw')]


def finish(scene, clips, end):
    pieces, keys = scene['pieces'], scene['keys']; scene.update(grade='clear', push=.006, bad=[], flash=[], haze=[], green=[])
    for n, (at, view, hard) in enumerate(keys): keys[n] = (at, view, bool(n))
    for page in sorted((p for p in pieces if p['kind'] == 'hung'), key=lambda p: p['start']):
        group = [p for p in pieces if p['kind'] == 'card' and page['start'] - .1 <= p['start'] < page['end']]; pieces[:] = [p for p in pieces if not any(p is g for g in group)]; page['files'] = (frames(group[0]['file']) if str(group[0]['file']).lower().endswith(VIDEO) else [group[0]['file']]) if group else []
        if page['mode'] == 'shot' and not page['files']: page['mode'] = 'paper'
        told(scene, page)
    if keys and keys[0][0] < .3 and not any(p['kind'] == 'hung' and p['start'] < .3 for p in pieces): pieces.append(dict(kind='hung', by='shade', mode='light', start=0, end=.22, spot=(0, 0, .5), files=[], told=[], view=keys[0][1], beats=[], behind=False, how='', sound='rise'))


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
