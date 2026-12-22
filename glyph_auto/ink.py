"""Ink Story: how its one reel is built, line by line. An old black-and-white film with one ink: yellow; red only for danger. Now and then, never twice within three seconds, a shot begins nearer to him and draws calmly back; the lines between belong to one quiet shot.
His words run one by one through a small white box; over it stand worn poster letters, a torn strip, a newspaper, an old monitor, a sheet of paper."""
from . import amber, props, space as s
from .reading import held, joined
from .amber import TOP, faults                                                 # one free area and one face check for every style
from .brush import Flat
from .night import named, number, split
from .paper import VIDEO, frames

# smoke: the opening, bent yellow letters come out of smoke. title: worn yellow and white rows above and behind his head. strip: the next line on torn black paper while the title stays. alarm: bad news, a red lamp, the last row red. olive: good news, he alone has colour. box: only the white box. last: the shot blurs, a white label
# paper: one bent word at a time on a white sheet, then yellow on black. typed: a number, typed on the sheet. crowd: the things of the reel in two rows. news: a newspaper whose headline is the line. screen: a given picture on an old monitor
PARTS = {'smoke': ('low', .84, .50, .400), 'title': ('top', .84, .50, .490), 'strip': ('top', .84, .50, .490), 'alarm': ('top', .84, .50, .490), 'olive': ('top', .84, .50, .490), 'box': ('top', .84, .50, .490), 'last': ('low', .84, .50, .400),
         'paper': ('page', .84, .50, .470), 'typed': ('page', .84, .50, .470), 'crowd': ('page', .84, .50, .470), 'news': ('page', .84, .50, .470), 'screen': ('page', .84, .50, .470)}
PAGES = ('paper', 'typed', 'crowd', 'news', 'screen')
REACH = {'smoke': .100, 'title': .082, 'strip': .082, 'alarm': .082, 'olive': .082, 'box': .082, 'last': .100}          # measured: far back his head takes 11 % of the height, right after the cut up to 36 %
QUIET = ('box', 'strip')
LOUD_PARTS = tuple(p for p in PARTS if p not in QUIET)
NEEDS_WORD = ('smoke', 'title', 'alarm', 'olive', 'paper', 'last')
CENTRED = tuple(p for p in PARTS if p not in PAGES)
STEADY = ALONE = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, ('alarm',), ('title', 'alarm', 'olive'), LOUD_PARTS
SOUNDS = {'smoke': 'loud', 'title': 'back', 'alarm': 'back', 'olive': 'back', 'paper': 'cover', 'typed': 'cover', 'crowd': 'cover', 'news': 'picture', 'screen': 'picture', 'last': 'loud'}
WORN, BENT = dict(font='cond', track=.004), dict(font='bent', track=-.025)
BOX = .697                                                                     # where the white box stands, as a share of the height


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins."""
    result, recent, calm, order = [], [], 9, ['title', 'paper', 'news', 'title']; count = len(lines); plenty = len(named([' '.join(w) for w in lines], 9)) >= 4; shown = 0
    shows = [bool(w.get('pictures')) for w in wishes]
    for i, words in enumerate(lines):
        has = keys[i] is not None and len(words[keys[i]].strip('.,!?')) >= 3; last = recent[-1] if recent else ''; near = any(shows[max(0, i - 1):i + 2]); paged = last in PAGES
        if shows[i]: shown += 1; part = 'news' if shown % 2 == 0 and len(words) >= 4 and not any(v.get('logo') for v in wishes[i]['pictures']) else 'screen'
        elif any(number(w) for w in words): part = 'typed'
        elif not i: part = 'smoke'
        elif i == count - 1 and count > 3 and has: part = 'last'
        elif feels[i] == 'bad' and has and last != 'alarm': part = 'alarm'
        elif feels[i] == 'good' and has and last != 'olive': part = 'olive'
        elif plenty and 'crowd' not in recent and not near and not paged and 1 < i < count * .5: part = 'crowd'
        elif last == 'title' and len(words) <= 5: part = 'strip'
        elif has and calm >= 1 and not near:
            fits = [p for p in order if p != last and not (p in PAGES and paged) and (p != 'news' or 3 < len(words) and 'news' not in recent) and (p != 'paper' or len(words) > 2)]; part = fits[0] if fits else 'box'
            if fits: order.remove(part); order.append(part)
        else: part = 'box'
        part = wishes[i].get('part') or part
        if part == 'strip' and last != 'title': part = 'box'
        calm = 0 if part not in QUIET else calm + 1; result.append((part, part != 'strip' or bool(wishes[i].get('scene')))); recent.append(part)
    return result


def long_of(words, style, gap=.24): return sum(s.width(w[0], **style) for w in words) + gap * (len(words) - 1)
def capital(words): return [(w[0].upper(), *w[1:]) for w in words]


def talk(L):
    """The words of the line in the white box."""
    for w in joined(L.words, getattr(L, 'stop', L.until), 32):
        L.add(dict(kind='ink_box', text=w[0], start=w[1], end=w[2], spot=(0, 0, .4), behind=False, how='', sound='tick'))


def poster(L, rows, tones, start, side=None):
    """Worn poster letters behind and above his head: each row as wide as the free part allows, all rows together end at his eyes."""
    r = L.ratio; cap = s.cap('cond'); top = TOP; foot = max(top + .16, L.crown + .035); need = [min(.150, 1.5 * cap * .80 / long_of(v, WORN) / r) for v in rows]; k = min(1, (foot - top - .012 * (len(rows) - 1)) / sum(need))
    for row, high, tone in zip(rows, need, tones):
        high *= k; em = min(.80 / long_of(row, WORN), high * r / cap); tall = max(1, high * r / (em * cap)); x = .5 - long_of(row, WORN) * em / 2; y = top + high
        for w in row:
            wide = s.width(w[0], **WORN) * em; p = L.add(s.word(w[0], w[1], L.until, L.at(x + wide / 2, y, -.06), em * L.u(-.06), how='fade', fill=tone, tall=tall, behind=True, **WORN)); p.update(grain=True, flat=True, worn=True, sound='thud' if tone != 'white' else 'tick'); x += wide + .24 * em
        top = y + .012
    return top


def stage(L, part, key, rest, tone, i, mates=()):
    words = capital(L.words); r = L.ratio; big = [w for w in L.words if w not in rest]; chief = big[0] if big else max(L.words, key=lambda w: len(w[0])); at = L.words.index(chief); low = max(L.chin + .035, .560) if part != 'smoke' else max(L.chin + .015, .525)
    if part in PAGES: L.add(dict(kind='hung', by='ink', mode=part, head=L.head, start=max(0, L.start - .03), end=L.until, spot=(0, 0, .5), files=[], told=[], behind=False, how='', words=L.words, big=chief, sound='spin')); return
    if part == 'smoke':                                                        # yellow bent letters, a thin small row, white bent letters
        L.add(dict(kind='ink_smoke', start=0, end=max(.45, min(1.45, .75 * L.until)), spot=(0, 0, .5), behind=False, how='', sound=None)); a, b, c = ([chief], L.words[at + 1:-1], L.words[at + 1:][-1:]) if not at else (L.words[:at], [], [chief]) if at == len(L.words) - 1 else (L.words[:at], [chief], L.words[at + 1:]); y = low + .030; x = .20; sets = [(g, tone_, dict(font='light2', track=-.05) if tone_ == 'thin' else BENT, most) for g, tone_, most in ((a, 'ink_yellow', .130), (b, 'thin', .066), (c, 'white', .108)) if g]; sizes = [min(most, .60 / long_of(g, style)) for g, _, style, most in sets]; k = min(1, (.745 - y) * r / sum(1.0 * em for em in sizes))
        for (group, tone_, style, _), em in zip(sets, sizes):
            em *= k; y += (.74 if tone_ != 'thin' else .85) * em / r; left = x
            for w in group: wide = s.width(w[0], **style) * em; p = L.text(w, left + wide / 2, y, em, .05, 'mist', fill='white' if tone_ == 'thin' else tone_, **style); p.update(sound='tick', shade=.6, **({'aura': (.80, .86, .02), 'aura_by': .7} if tone_ == 'ink_yellow' else {})); left += wide + .24 * em
            y += .18 * em / r; x -= .035
        return
    if part == 'last':
        front, back = L.words[at:], L.words[:at]; first, second = (back, front) if back else (front, []); y = low + .055; ec = min(.082, .60 / long_of(first, dict(font='tight', track=-.05))); wide = long_of(first, dict(font='tight', track=-.05)) * ec + .060; u = L.u(.04)
        L.add(dict(kind='ink_label', start=first[0][1] - .06, end=L.until, spot=L.at(.48, y, .04), box=(wide * u, 1.55 * ec * u), behind=False, how='', sound='wipe')); x = .48 - wide / 2 + .030
        for w in first: long = s.width(w[0], 'tight', -.05) * ec; p = L.text(w, x + long / 2, y + .36 * ec / r, ec, .05, 'fade', font='tight', track=-.05, fill='ink'); p.update(flat=True, sound='tick'); x += long + .24 * ec
        if second:
            second = capital(second); em = min(.090, .66 / long_of(second, dict(font='tight', track=-.05))); y += (.80 * ec + 1.05 * em) / r; x = .48 - long_of(second, dict(font='tight', track=-.05)) * em / 2
            for w in second: long = s.width(w[0], 'tight', -.05) * em; p = L.text(w, x + long / 2, y, em, .05, 'mist', font='tight', track=-.05); p.update(shade=.6, sound='tick'); x += long + .24 * em
        return
    talk(L)
    if part == 'strip':
        whole = len(' '.join(w[0] for w in L.words)) <= 20; chief = chief if len(chief[0]) >= 4 else max(L.words, key=lambda w: len(w[0])); text = ' '.join(w[0] for w in (L.words if whole else [chief])).strip('.,!?'); em = min(.056, .50 / s.width(text, 'typewriter', 0)); wide = s.width(text, 'typewriter', 0) * em + .110; u = L.u(.08); L.add(dict(kind='ink_strip', start=(L.start if whole else chief[1]) - .05, end=L.until, text=text, size=em * u, spot=L.at(.030 + wide / 2, .605, .08), box=(wide * u, .100 * u), behind=False, how='', sound='wipe')); return
    if part == 'box': return
    L.add(dict(kind='ink_lamp', start=L.start - .03, end=L.until, spot=L.at(.5 if part != 'olive' else .16, .045, -.10), size=.060 * L.u(-.10), red=part == 'alarm', behind=True, how='', sound=None))
    if part == 'alarm':
        groups = [words[:at], [words[at]], words[at + 1:]]; rows = [v for v in groups if v]
        if len(rows[0]) > 2: rows = [rows[0][:len(rows[0]) // 2], rows[0][len(rows[0]) // 2:], *rows[1:]]
        poster(L, rows[-3:] if len(rows) > 3 else rows, ['ink_red' if words[at] in v else 'white' for v in (rows[-3:] if len(rows) > 3 else rows)], L.start); return
    near = words[at - 1:at] if at and len(words[at - 1][0]) >= 4 else [w for w in words[at + 1:at + 2] if len(w[0]) >= 4]; pair = sorted([*near, words[at]], key=lambda w: w[1]); poster(L, [[w] for w in pair], ['ink_yellow' if w is words[at] or w == words[at] else 'white' for w in pair], L.start)


def told(scene, page, things):
    """The words of a full page."""
    L = Flat(scene, page, page.pop('words')); r = L.ratio; big = page.pop('big'); words = L.words; mode = page['mode']; done = []; page['boxes'] = []; ends = [*(w[1] for w in words[1:]), L.until]
    if mode in ('paper', 'crowd'):
        turn = words.index(big) or len(words) - 1; dark = words[turn][1] if mode == 'paper' and turn else None          # the sheet turns black for the strong word; when that comes first, for the last one
        for group, begin, end in held(words, getattr(L, 'stop', L.until), 14):                      # a few words at a time; the sheet comes to rest while he speaks
            w = (' '.join(v[0] for v in group), begin, end); em = min(.150 if mode == 'paper' else .110, .78 / s.width(w[0], **BENT)); late = dark is not None and words[turn] in group; dark = begin if late else dark; p = L.text(w, .48, .5 + .010, em, 0, 'cut', fill='ink_yellow' if late else 'ink', **BENT); p.update(end=end, flat=not late, sound='tick', **({'aura': (.80, .80, .02), 'aura_by': .8} if late else {'shade': .16})); done.append(p)
        page.update(dark=dark, things=things if mode == 'crowd' else [])
    elif mode == 'typed':
        rows = split(capital(words), 18); y = .47
        for row in rows:
            em = min(.125, .74 / long_of(row, dict(font='label', track=.0))); y += .74 * em / r; x = .48 - long_of(row, dict(font='label', track=.0)) * em / 2
            for w in row: wide = s.width(w[0], 'label', 0) * em; p = L.text((w[0], w[1]), x + wide / 2, y, em, 0, 'type', font='label', track=0, fill='ink', step=min(.06, .8 * (w[2] - w[1]) / max(1, len(w[0])))); p.update(flat=True, sound='keys', ); done.append(p); x += wide + .24 * em; page.setdefault('cursor', []).append((w[1], x - .20 * em, y * r, em, p['step'], len(w[0]), wide))
            y += .30 * em / r
    else:
        page['boxes'] = [(w[0], w[1], end) for w, end in zip(words, ends)]
        if mode == 'news': page['line'] = [(w[0].upper(), w[1]) for w in words]
    page.update(told=done, hit=big[1])


def finish(scene, clips, end):
    """Pages are cuts through a short blur. Of the other lines only a strong one every few seconds begins nearer and draws back; the rest go on in the same shot. He is grey under the big words, in soft colour while he only talks and in full colour with good news."""
    pieces, keys = scene['pieces'], scene['keys']; scene.update(grade='ink', push=.008, draw=.42, draw_long=1.5, bad=[], flash=[], white=[], haze=[], green=[], skin=[], red_rim=[], rack=[]); things = named([c['text'] for c in clips], 9); starts = [k[0] for k in keys]; paged = [c['part'] in PAGES for c in clips]; scene['draws'] = s.seldom([at for n, at in enumerate(starts) if not paged[n] and (not n or paged[n - 1] or clips[n]['part'] in ('title', 'alarm', 'olive'))])
    for n, (at, view, hard) in enumerate(keys):
        until = starts[n + 1] if n + 1 < len(starts) else end; part = clips[n]['part']
        if part != 'strip' and n:
            cut = paged[n] or paged[n - 1] or at in scene['draws']; keys[n] = (at, view, cut)
            if cut: scene['haze'].append(at)
        if part == 'strip':
            keys[n] = (at, keys[n - 1][1], False)
            for p in pieces:
                if (p['behind'] or p['kind'] == 'ink_lamp') and starts[n - 1] - .1 <= p['start'] < at: p['end'] = until
        if part == 'olive': scene['green'].append((at, until))
        scene['skin'].append((at if n else -1, until, 1 if part == 'olive' else .62 if part in ('box', 'smoke', 'last') else 0))
        if part in ('title', 'strip', 'alarm'): scene['red_rim'].append((at, until))
        if part == 'last': scene['rack'].append((at, until + 9))
    for page in [p for p in pieces if p['kind'] == 'hung']:
        group = [p for p in pieces if p['kind'] == 'card' and page['start'] - .1 <= p['start'] < page['end']]; pieces[:] = [p for p in pieces if not any(p is g for g in group)]; page['files'] = [frames(p['file'])[0] if str(p['file']).lower().endswith(VIDEO) else p['file'] for p in group][:2]; told(scene, page, things)


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
