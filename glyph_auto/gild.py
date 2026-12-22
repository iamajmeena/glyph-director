"""Gold Deal, a style of our own: for offers, money and results. Clean white rows, the strong word in polished gold with one light passing over it. Seldom more: a huge gold word behind his head, a gold coin that turns beside him,
a price that counts on a black card with a gold rim, a black page with gold dust. Bad news is dull steel: the gold is gone."""
from . import amber, space as s
from .amber import faults                                                      # one face check for every style
from .cast import block, put_row, split
from .minimal import Page, gather_
from .night import number, plain
from .paper import VIDEO, frames
from .reading import rows as even

MONEY = {plain(w) for w in 'paisa paise rupaye rupees rupay money price daam keemat kimat offer deal discount free muft profit munafa income salary sale cash loan karza invest investment budget bachat crore lakh hazaar'.split()}
PARTS = {**{p: ('low', 1.0, .50, .370) for p in ('fine', 'coin', 'steel')}, 'price': ('low', 1.12, .50, .330), 'vault': ('top', 1.0, .50, .400), **{p: ('page', 1.0, .50, .400) for p in ('dust', 'shot')}}
PAGES = ('dust', 'shot')
REACH = {p: .10 for p in PARTS}
LOUD_PARTS = tuple(p for p in PARTS if p != 'fine')
NEEDS_WORD = ('vault', 'steel', 'dust')
CENTRED = ('fine', 'coin', 'steel', 'price', 'vault')
STEADY = ALONE = FILMED = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, (), ('vault',), LOUD_PARTS
SOUNDS = {'vault': 'back', 'coin': 'picture', 'price': 'picture', 'steel': 'loud', 'dust': 'cover', 'shot': 'cover'}
ROW, GOLD, HUGE = dict(font='type', track=-.045), dict(font='bent', track=-.010), dict(font='black', track=-.055)
FOOT = .672


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)]. Gold is worth something only when it is rare: three seconds between two larger moments, nine between two of the same kind."""
    begin = [w['words'][0][1] if w.get('words') else 1.8 * i for i, w in enumerate(wishes)]; result, last, seen = [], -9, {}
    for i, words in enumerate(lines):
        has = keys[i] is not None and len(plain(words[keys[i]])) >= 3; at = begin[i]; part = 'fine'; free = lambda p: at - seen.get(p, -99) >= 9; figure = any(number(w) and plain(w) not in ('0', '1') for w in words)
        if wishes[i].get('pictures') and not all(v.get('logo') for v in wishes[i]['pictures']): part = 'shot'
        elif i and at - last >= 3.0:
            if figure: part = 'price'
            elif has and feels[i] == 'bad': part = 'steel'
            elif free('coin') and any(plain(w) in MONEY for w in words): part = 'coin'
            elif has and free('vault') and len(plain(words[keys[i]])) <= 9: part = 'vault'
            elif has and free('dust') and at > 6: part = 'dust'
        part = wishes[i].get('part') or part
        if part != 'fine': last = seen[part] = at
        result.append((part, True))
    return result


def stage(L, part, key, rest, tone, i, mates=()):
    words = L.words; r = L.ratio; big = [w for w in words if w not in rest]; chief = big[0] if big else max(words, key=lambda w: len(w[0])); chief = chief if len(plain(chief[0])) > 2 else max(words, key=lambda w: len(w[0])); low = max(L.chin + .022, .520); u = L.u(.03)
    if part in PAGES: L.add(dict(kind='hung', by='gild', mode=part, head=L.head, start=max(0, L.start - .03), end=L.until, spot=(0, 0, .5), files=[], told=[], behind=False, how='', words=words, big=chief, sound='spin')); return
    if part == 'price':
        figure = next((w for w in words if number(w[0])), chief); at = words.index(figure); high = .155; y = low - .004
        for row in split(words[:at], .60 / .066, ROW): y += .066 / r; put_row(L, row, .5, y, .066, ROW)
        mid = y + .022 + high / 2 / r; em = min(.120, .46 / s.width(figure[0], **HUGE)); wide = s.width(figure[0], **HUGE) * em + .12; L.add(dict(kind='gild_card', start=max(L.start, figure[1] - .10), end=L.until, spot=L.at(.5, mid, .02), box=(max(.34, wide) * u, high * u), behind=False, how='', sound='ping'))
        L.text(figure, .5, mid + s.cap('black') * em / 2 / r, em, .03, 'mist', fill='rich', **HUGE).update(sound='keys', count=.7); y = mid + (high / 2 + .014) / r
        for row in split(words[at + 1:], .60 / .066, ROW): y += .068 / r; put_row(L, row, .5, y, .066, ROW)
    elif part == 'vault':
        text = (chief[0].upper(), *chief[1:]); em = min(.91 / s.width(text[0], **HUGE), .42); high = s.cap('black') * em / r; y = max(.132 + high, min(L.crown + .42 * high, L.chin - .02)); L.text(text, .5, y, em, -.08, 'gild', fill='rich', behind=True, **HUGE).update(sound='thud', melt=True)
        others = [w for w in words if w is not chief]; y = low
        for row in even(others, 1, 2 if sum(len(w[0]) + 1 for w in others) > 19 else 1) if others else (): y += .070 / r; put_row(L, row, .5, y, .066, ROW)
    else:
        p, a, b, up, stand, em = block(L, words, chief, low, FOOT, GOLD, .175, .062, fill='steel' if part == 'steel' else 'rich', row=ROW, z=.03)
        if part == 'coin':
            side = .165; room = lambda x: abs(x - L.x) - L.rx - side / 2; x = .775 if room(.775) >= .015 or room(.775) >= room(.145) else .145
            if room(x) >= 0: L.add(dict(kind='gild_coin', start=min(chief[1], L.until - .9), end=L.until, spot=L.at(x, min(L.y + .02, L.chin - side / 2 / r), .02), side=side * u, behind=False, how='', sound='ping'))


def told(scene, page):
    """The words of a page."""
    L = Page(scene, page, page.pop('words')); words, chief = L.words, page.pop('big'); page['beats'] = [(page['start'] + .06, 'wipe')]
    if page['mode'] == 'shot': page['told'] = gather_(L, lambda: block(L, words, chief, .150, .335, GOLD, .165, .062, fill='rich', row=ROW, z=0)); return
    page['told'] = gather_(L, lambda: block(L, words, chief, .330, .600, GOLD, .230, .072, fill='rich', row=ROW, z=0))


def finish(scene, clips, end):
    pieces, keys = scene['pieces'], scene['keys']; scene.update(grade='clear', push=.008, bad=[], flash=[], haze=[], green=[])
    for n, (at, view, hard) in enumerate(keys): keys[n] = (at, view, bool(n))
    for page in sorted((p for p in pieces if p['kind'] == 'hung'), key=lambda p: p['start']):
        group = [p for p in pieces if p['kind'] == 'card' and page['start'] - .1 <= p['start'] < page['end']]; pieces[:] = [p for p in pieces if not any(p is g for g in group)]; page['files'] = (frames(group[0]['file']) if str(group[0]['file']).lower().endswith(VIDEO) else [group[0]['file']]) if group else []
        if page['mode'] == 'shot' and not page['files']: page['mode'] = 'dust'
        told(scene, page)


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
