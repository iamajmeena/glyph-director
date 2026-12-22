"""Fresh Green: friendly round letters in white and fresh green, thrown in from the side; they arrive hot yellow and cool down to green. A small glass tile beside his head shows the thing he speaks of, a glass card counts a figure,
a given picture fills the screen, and seldom one bright white moment joins two shots."""
from . import amber, props, space as s
from .amber import faults                                                      # one face check for every style
from .cast import block, put_row, split
from .minimal import Page, gather_
from .night import number, plain
from .paper import VIDEO, frames

# stack: white small row, large green word, white row. lean: the same leaning, in capitals, a spark runs under it. tile: glass tile beside his head, the thing first as a green shape. count: a glass card with a running figure. warn: the strong word in red
# shot: a given picture on the whole screen
PARTS = {**{p: ('low', 1.0, .50, .370) for p in ('stack', 'warn')}, **{p: ('low', 1.12, .50, .330) for p in ('lean', 'count')}, 'tile': ('low', 1.0, .50, .370), 'shot': ('page', 1.0, .50, .400)}
PAGES = ('shot',)
REACH = {p: .10 for p in PARTS}
LOUD_PARTS = ('lean', 'tile', 'count', 'warn', 'shot')
NEEDS_WORD = ('lean', 'warn')
CENTRED = ('stack', 'lean', 'warn', 'tile', 'count')
STEADY = ALONE = FILMED = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, (), (), LOUD_PARTS
SOUNDS = {'lean': 'loud', 'tile': 'picture', 'count': 'picture', 'warn': 'back', 'shot': 'cover'}
ROW, WORD, LEAN = dict(font='pop', track=-.050), dict(font='popbold', track=-.055), dict(font='poplean', track=-.045)
FOOT = .672


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)]. What is larger than the plain stack comes at least 2.8 seconds after the last one, a tile only where the line names a thing."""
    begin = [w['words'][0][1] if w.get('words') else 1.8 * i for i, w in enumerate(wishes)]; result, last, tile = [], -9, -9
    for i, words in enumerate(lines):
        has = keys[i] is not None and len(plain(words[keys[i]])) >= 3; at = begin[i]; part = 'stack'; figure = next((w for w in words if number(w) and plain(w) not in ('0', '1')), None)
        if wishes[i].get('pictures') and not all(v.get('logo') for v in wishes[i]['pictures']): part = 'shot'
        elif i and at - last >= 2.8:
            if figure: part = 'count'
            elif has and feels[i] == 'bad': part = 'warn'
            elif at - tile >= 7 and props.thing(words, [words[keys[i]]] if has else []): part, tile = 'tile', at
            elif has: part = 'lean'
        part = wishes[i].get('part') or part
        if part != 'stack': last = at
        result.append((part, True))
    return result


def stage(L, part, key, rest, tone, i, mates=()):
    words = L.words; r = L.ratio; big = [w for w in words if w not in rest]; chief = big[0] if big else max(words, key=lambda w: len(w[0])); chief = chief if len(plain(chief[0])) > 2 else max(words, key=lambda w: len(w[0])); low = max(L.chin + .022, .520 if part != 'lean' else .47); u = L.u(.03); how = 'dash' if i % 2 else 'dash-'
    if part in PAGES: L.add(dict(kind='hung', by='fresh', mode=part, head=L.head, start=max(0, L.start - .03), end=L.until, spot=(0, 0, .5), files=[], told=[], behind=False, how='', words=words, big=chief, sound='spin')); return
    if part == 'count':
        figure = next((w for w in words if number(w[0])), None)
        if figure:
            at = words.index(figure); high = .150; mid = low + .030 + high / 2 / r; before, after = split(words[:at], .60 / .066, ROW), split(words[at + 1:], .60 / .066, ROW); y = low - .004
            for row in before: y += .066 / r; put_row(L, row, .5, y, .066, ROW, how=how)
            mid = y + .020 + high / 2 / r; L.add(dict(kind='fresh_card', start=max(L.start, figure[1] - .10), end=L.until, spot=L.at(.5, mid, .02), box=(.46 * u, high * u), text=figure[0], red=tone == 'bad', behind=False, how='', sound='ping')); y = mid + (high / 2 + .012) / r
            em = min(.112, .36 / s.width(figure[0], **WORD)); L.text(figure, .5, mid + s.cap('popbold') * em / 2 / r, em, .03, 'mist', fill='white', **WORD).update(sound='keys', count=.6)
            for row in after: y += .068 / r; put_row(L, row, .5, y, .066, ROW, how=how)
            return
    lean = part in ('lean', 'warn'); shown = [(w[0].upper() if lean else w[0], *w[1:]) for w in words]; first = shown[words.index(chief)]
    p, a, b, up, stand, em = block(L, shown, first, low, FOOT, LEAN if lean else WORD, min(.180, .74 / s.width(first[0], **LEAN)) if lean else .165, .064, fill='warn' if part == 'warn' else 'fresh', how=how, row=ROW, z=.03)
    if lean: L.add(dict(kind='fresh_spark', start=first[1] + .12, end=min(L.until, first[1] + .62), spot=L.at(.5, stand + .012, .03), wide=(b - a) * u, back=how == 'dash-', red=part == 'warn', behind=False, how='', sound='wipe'))
    if part == 'tile':
        file = props.thing([w[0] for w in words], [chief[0]]) or props.thing(['project']); side = .175; room = lambda x: abs(x - L.x) - L.rx - side / 2; x = .765 if room(.765) >= .015 or room(.765) >= room(.150) else .150
        if file and room(x) >= 0: L.add(dict(kind='fresh_tile', start=min(chief[1], L.until - .9), end=L.until, spot=L.at(x, min(L.y + .02, L.chin - side / 2 / r), .02), side=side * u, file=file, behind=False, how='', sound='pop'))


def told(scene, page):
    """The words on a given picture."""
    L = Page(scene, page, page.pop('words')); chief = page.pop('big'); shown = [(w[0].upper(), *w[1:]) for w in L.words]; page['beats'] = [(page['start'] + .06, 'wipe')]
    page['told'] = gather_(L, lambda: block(L, shown, shown[L.words.index(chief)], .150, .340, LEAN, .165, .064, fill='fresh', how='dash', row=ROW, z=0))


def finish(scene, clips, end):
    pieces, keys = scene['pieces'], scene['keys']; scene.update(grade='clear', push=.010, bad=[], flash=[], haze=[], green=[]); last = -3
    for n, (at, view, hard) in enumerate(keys):
        keys[n] = (at, view, bool(n))
        if n and at - last >= 6: scene['flash'].append(at); last = at          # one over-exposed moment, seldom
    for page in sorted((p for p in pieces if p['kind'] == 'hung'), key=lambda p: p['start']):
        group = [p for p in pieces if p['kind'] == 'card' and page['start'] - .1 <= p['start'] < page['end']]; pieces[:] = [p for p in pieces if not any(p is g for g in group)]; page['files'] = (frames(group[0]['file']) if str(group[0]['file']).lower().endswith(VIDEO) else [group[0]['file']]) if group else []; told(scene, page)


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
