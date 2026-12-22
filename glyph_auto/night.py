"""Night Signal: how its one reel is built, line by line. A dark, cool room whose foot sinks into black. Very tall narrow words stand twice behind his head, small wide ones on his chest; they arrive as teal light and cool down to white.
Now and then the whole picture shrinks: into a circle with things turning round it, into a clip page, into a video call; once a phone writes the line."""
import math
from . import amber, props, space as s
from .amber import BOTTOM, TOP, faults                                         # one free area and one face check for every style
from .brush import Flat
from .paper import VIDEO, frames

# duo: a white and a blue row on his chest. echo: the strong word twice behind him, the rest in a blue label. pixel: the same out of pixel blocks, the rest as bars with green corners. under: a calm line on his chest while the word behind him stays
# stop: bad news, up to three red rows behind him that turn white. count: a white card whose number runs. rows, script: calm lines. ring, phone, clips, call: the whole picture changes
PARTS = {'duo': ('low', .84, .50, .400), 'echo': ('top', .84, .50, .430), 'pixel': ('top', .84, .50, .430), 'under': ('low', .84, .50, .430), 'stop': ('top', .84, .50, .430), 'count': ('low', .84, .50, .400), 'rows': ('low', .84, .50, .410), 'script': ('low', .84, .50, .410),
         'ring': ('page', .84, .50, .470), 'phone': ('page', .84, .50, .470), 'clips': ('page', .84, .50, .470), 'call': ('page', .84, .50, .470)}
PAGES = ('ring', 'phone', 'clips', 'call')
# measured: his head stays at nearly one size (24-28 % of the height) and creeps nearer; what moves is the picture itself
REACH = {'duo': .125, 'echo': .105, 'pixel': .105, 'under': .105, 'stop': .105, 'count': .125, 'rows': .130, 'script': .130}
QUIET = ('rows', 'script', 'under')
LOUD_PARTS = tuple(p for p in PARTS if p not in QUIET)
NEEDS_WORD = ('duo', 'echo', 'pixel', 'stop', 'count', 'script', 'clips')
CENTRED = tuple(p for p in PARTS if p not in PAGES)
STEADY = ALONE = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, ('stop',), ('echo', 'pixel', 'stop'), LOUD_PARTS
SOUNDS = {'duo': 'loud', 'echo': 'back', 'pixel': 'back', 'stop': 'back', 'count': 'dots', 'ring': 'cover', 'phone': 'picture', 'clips': 'cover', 'call': 'cover'}
WIDE, NARROW = dict(font='heavy', track=-.035), dict(font='cond', track=-.012)
CHAT = set('message messages dm chat whatsapp comment comments reply client baat text sms email'.split())
TEAL = (.31, .88, .88)


def plain(w): return w.strip('.,!?').lower()
def number(w): w = plain(w).replace(',', '').strip('$₹%+-'); return int(w) if w.isdigit() and int(w) >= 10 else None


def named(texts, count=6):
    """[(picture, word)] of the different things he talks about in this reel."""
    result = []
    for text in texts:
        for w in text.split():
            file = props.thing([w])
            if file and file not in [f for f, _ in result]: result.append((file, plain(w)))
    return result[:count]


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins. Calm lines between strong ones, and only a few whole-picture moments."""
    result, recent, calm, order = [], [], 9, ['echo', 'pixel', 'duo']; count = len(lines); plenty = len(named([' '.join(w) for w in lines])) >= 4
    shows = [any(not v.get('logo') for v in w.get('pictures', ())) for w in wishes]; logo = [any(v.get('logo') for v in w.get('pictures', ())) for w in wishes]
    for i, words in enumerate(lines):
        has = keys[i] is not None and len(plain(words[keys[i]])) >= 3; last = recent[-1] if recent else ''; near = any(shows[max(0, i - 2):i + 3]) or any(logo[max(0, i - 2):i + 3]); talk = any(plain(w) in CHAT for w in words)
        if logo[i]: part = 'call'
        elif shows[i]: part = 'clips'
        elif any(number(w) for w in words): part = 'count'
        elif not i: part = 'duo'
        elif feels[i] == 'bad' and has: part = 'stop' if last != 'stop' else 'duo'
        elif 'phone' not in recent and len(words) >= 3 and not feels[i] and (talk or not near and i > count * .45 and calm >= 1 and i < count - 3): part = 'phone'
        elif feels[i] == 'good' and has: part = 'pixel' if last not in BEHIND else 'duo'
        elif plenty and 'ring' not in recent and not near and 1 < i < count * .5 and calm >= 1: part = 'ring'
        elif last in ('echo', 'pixel'): part = 'under'
        elif has and calm >= 1: part = next(p for p in order if p != last); order.remove(part); order.append(part)
        else: part = 'script' if has and 'script' not in recent[-5:] and len(words) > 1 else 'rows'
        part = wishes[i].get('part') or part
        if part == 'under' and last not in ('echo', 'pixel'): part = 'rows'
        calm = 0 if part not in QUIET else calm + 1; result.append((part, part != 'under' or bool(wishes[i].get('scene')))); recent.append(part)
    return result


def put(L, word, x, y, em, z, style, fill='white', how='toss', **light):
    """One word in capitals. Unless told otherwise it falls from its own height, still full of teal light."""
    p = L.text((word[0].upper(), *word[1:]), x, y, em, z, how, fill=fill, **style); p.update({'side': 1, 'chill': fill in ('white', 'cyan'), 'sound': 'tick', **light}); return p


def long_of(words, style, gap=.24): return sum(s.width(w[0].upper(), **style) for w in words) + gap * (len(words) - 1)


def spread(L, words, middle, y, em, z=.05, style=WIDE, gap=.24, left=None, **more):
    """Words in one row, each when it is said."""
    x = middle - long_of(words, style, gap) * em / 2 if left is None else left; done = []
    for n, w in enumerate(words): wide = s.width(w[0].upper(), **style) * em; done.append(put(L, w, x + wide / 2, y, em, z, style, **{'side': -1 if n % 2 else 1, **more})); x += wide + gap * em
    return done


def fit(words, wide, most, style=WIDE): return min(most, wide / long_of(words, style)) if words else 0


def split(words, most=15):
    if len(' '.join(w[0] for w in words)) <= most or len(words) < 2: return [words]
    k = min(range(1, len(words)), key=lambda n: abs(len(' '.join(w[0] for w in words[:n])) - len(' '.join(w[0] for w in words[n:])))); return [words[:k], words[k:]]


def giant(L, text, start, top, high, how, fill='white', wide=.87, x=.5, **more):
    """A very tall narrow word behind him, as wide as the frame allows."""
    r = L.ratio; cap = s.cap('cond'); em = min(wide / s.width(text, **NARROW), high * r / cap); tall = min(2.3, max(1, high * r / (em * cap))); y = top + em * tall * cap / r
    p = L.add(s.word(text, start, L.until, L.at(x, y, -.08), em * L.u(-.08), how=how, fill=fill, tall=tall, behind=True, **NARROW)); p.update({'grain': True, 'flat': True, 'chill': fill == 'white', 'sound': 'spin', **more}); return p, y


def picture(L, file, x, y, size, start, turn=0, z=.07, behind=False): L.add(dict(kind='night_thing', file=file, start=start, end=L.until, spot=L.at(x, y, z), size=size * L.u(z), turn=turn, behind=behind, how='', sound='pop'))


def plates(L, words, y, bars=False, file=None):
    """The other words on his chest: one blue frosted label with corner marks, or bars with green corner points under each other. Returns their foot."""
    r = L.ratio; rows = split(words, 13) if bars else split(words, 18); em = min(.062 if bars else .066, *(fit(row, .56, .066) for row in rows)); tall = 1.55 * em / r
    for row in rows:
        room = 1.25 * em if file else 0; wide = long_of(row, WIDE) * em + .075 + room; c = y + tall / 2; u = L.u(.04)
        L.add(dict(kind='night_plate', start=row[0][1] - .05, end=L.until, spot=L.at(.48, c, .04), box=(wide * u, tall * r * u), points=bars, behind=False, how='', sound='click' if bars else 'pop'))
        if file: picture(L, file, .48 - wide / 2 + .035 + .5 * em, c, 1.05 * em, row[0][1] - .02); file = None
        spread(L, row, .48, c + .36 * em / r, em, .05, how='fade', left=.48 - wide / 2 + .0375 + room, chill=False, flat=True); y += tall + .012
    return y


def stage(L, part, key, rest, tone, i, mates=()):
    words = L.words; r = L.ratio; big = [w for w in words if w not in rest]; chief = big[0] if big else max(words, key=lambda w: len(w[0])); at = words.index(chief); before, after = words[:at], words[at + 1:]; file = props.thing([w[0] for w in words], [chief[0]]); low = max(L.chin + .030, .555)
    if part in PAGES: L.add(dict(kind='hung', by='night', mode=part, head=L.head, start=max(0, L.start - .03), end=L.until, spot=(0, 0, .5), files=[], told=[], behind=False, how='', words=words, big=chief, sound='spin')); return
    if part in ('echo', 'pixel'):
        top = .135
        if before: em = fit(before, .80, .058); spread(L, before, .5, .150, em, -.07, behind=True); top = .163
        each = min(.180, (L.chin - .015 - top - .010) / 2); text = chief[0].upper()
        for n in range(2): _, y = giant(L, text, chief[1] + .05 * n, top, each, 'pixels' if part == 'pixel' else ('dash', 'dash-')[n]); top = y + .010
        if after: plates(L, after, low, part == 'pixel', None if part == 'pixel' else file)
        elif file: picture(L, file, .17, .245, .17, chief[1] + .12, -10, -.05, True)
        return
    if part == 'stop':
        rows = [before, [chief], after]; rows = [v for v in rows if v]; rows, low_ = (rows[:2], rows[2]) if len(rows) == 3 else (rows, []); top = .130; foot = L.chin; cap = s.cap('cond'); need = [min(.150, 2.2 * cap * .87 / long_of(v, NARROW, .20) / r) for v in rows]; k = min(1, (foot - top - .010 * len(rows)) / sum(need))
        for row, high in zip(rows, need):
            high *= k; em = min(.87 / long_of(row, NARROW, .20), high * r / cap); tall = max(1, high * r / (em * cap)); x = .5 - long_of(row, NARROW, .20) * em / 2; y = top + high
            for w in row:
                wide = s.width(w[0].upper(), **NARROW) * em; p = L.add(s.word(w[0].upper(), w[1], L.until, L.at(x + wide / 2, y, -.08), em * L.u(-.08), how='fade', fill='alarm', tall=tall, behind=True, **NARROW)); p.update(grain=True, flat=True, sound='thud' if w is chief else 'tick'); x += wide + .20 * em
            top = y + .010
        if low_: plates(L, low_, low)                                           # a third row would be hidden behind him
        picture(L, file or props.thing(['wrong']), .845, L.y - .055, .15, chief[1] + .15, 12); return
    if part == 'count':
        figure = next((w for w in words if number(w[0])), chief); value = number(figure[0]); others = [w for w in words if w is not figure]; em = fit(others, .56, .050); text = figure[0].upper(); large = min(.150, .56 / max(.1, s.width(text, **WIDE))); high = (1.05 * large + (1.5 * em if others else 0) + .050) / r; y = low + .02; u = L.u(.04)
        L.add(dict(kind='night_card', start=L.start - .03, end=L.until, spot=L.at(.48, y + high / 2, .04), box=(.66 * u, high * r * u), behind=False, how='', sound='pop'))
        if others: spread(L, others, .48, y + (.030 + .72 * em) / r, em, fill='soot', how='fade', flat=True)
        p = put(L, figure, .48, y + high - .034 / r, large, .05, WIDE, 'loss' if tone == 'bad' else 'cyan', 'fade', flat=True, chill=False)
        if value and text.isdigit(): p['count'] = (round(value * .35), value, .9)
        return
    if part == 'duo':
        upper, lower = (before, [chief]) if before else ([chief], after); em = fit(upper, .70, .092); eb = fit(lower, .78, .180); y = low + .045
        spread(L, upper, .48, y, em, fill='white' if before or lower else 'cyan', glow=.3)
        if lower: y += (.72 * eb + .010) / r; spread(L, lower, .48, y, eb, .045, fill='cyan', sound='thud')
        rest_ = after if before else []
        if rest_:                                                              # a small white chip lies askew over the blue row, as on a desk
            ec = fit(rest_, .40, .048); wide = long_of(rest_, WIDE) * ec + .050 + (1.3 * ec if file else 0); x, c, u = .48 - .16, y + .045, L.u(.06); L.add(dict(kind='night_chip', start=rest_[0][1] - .05, end=L.until, spot=L.at(x, c, .06), box=(wide * u, 1.7 * ec * u), turn=-5, light=True, behind=False, how='', sound='pop'))
            if file: picture(L, file, x - wide / 2 + .020 + .55 * ec, c + .002, 1.1 * ec, rest_[0][1] - .03, -5, .065)
            for p in spread(L, rest_, x, c + .36 * ec / r, ec, .066, fill='soot', how='fade', flat=True, left=x - wide / 2 + .025 + (1.3 * ec if file else 0)): p['turn'] = (0, 0, -5); p['spot'] = (p['spot'][0], p['spot'][1] - math.tan(math.radians(5)) * (p['spot'][0] - L.at(x, c, .066)[0]), p['spot'][2])
        return
    if part == 'script' and at:
        em = fit(before, .60, .092); y = low + .040; text = ' '.join(w[0] for w in before); x = .48 - long_of(before, WIDE) * em / 2; swap = max(chief[1], before[-1][1] + .55)
        for w in before:                                                       # teal handwriting first, then plain white capitals
            wide = s.width(w[0].upper(), **WIDE) * em; odd = ''.join(c.upper() if n % 2 == 0 else c.lower() for n, c in enumerate(w[0])); p = L.text((odd, *w[1:]), x + wide / 2, y, min(1.12 * em, wide * 1.12 / max(.1, s.width(odd, 'dm', -.02))), .05, 'fade', font='dm', track=-.02, slant=12, fill='neon'); p.update(hue=TEAL, end=min(p['end'], swap), sound='tick'); q = put(L, w, x + wide / 2, y, em, .05, WIDE, how='fade', glow=.3); q.update(start=swap, sound=None); x += wide + .24 * em
        tail = words[at:]; ec = fit(tail, .56, .064); wide = long_of(tail, WIDE) * ec + .070 + (1.35 * ec if file else 0); c = y + .058; u = L.u(.04); start = max(L.start, tail[0][1] - .26)
        L.add(dict(kind='night_chip', start=start, end=L.until, spot=L.at(.48, c, .04), box=(wide * u, 1.9 * ec * u), turn=0, light=False, pulled=True, behind=False, how='', sound='spin'))
        if file: picture(L, file, .48 - wide / 2 + .032 + .5 * ec, c, 1.1 * ec, tail[0][1] + .10, 0, .05)
        spread(L, tail, .48, c + .36 * ec / r, ec, how='fade', flat=True, chill=False, left=.48 - wide / 2 + .035 + (1.35 * ec if file else 0)); return
    rows = split(words, 14); y = low + (.020 if part == 'under' else .035)          # calm: a narrow tall row, a wide one under it
    for n, row in enumerate(rows):
        style = NARROW if not n and part != 'under' else WIDE; em = fit(row, .72, .130 if style is NARROW else .084, style); y += s.cap(style['font']) * em / r; spread(L, row, .48, y, em, style=style, glow=.3); y += .012
    if part == 'rows' and file and len(rows) > 1: picture(L, file, .48 - .33, y - .030, .105, words[-1][1] + .05, -8)


def told(scene, page, things):
    """The words of a whole-picture moment, and where his running shot stands: `card` = (left, top, right, foot), top and foot in widths; `corner` its roundness."""
    L = Flat(scene, page, page.pop('words')); r = L.ratio; big = page.pop('big'); words = L.words; mode = page['mode']; done = []
    def row(group, x, y, em, fill, style=WIDE, **more): done.extend(spread(L, group, x, y, em, 0, style, fill=fill, flat=True, **more))
    if mode == 'ring':
        page.update(card=(.335, .475 * r - .145, .625, .475 * r + .145), corner=.145, things=things); rows = split(words, 14); y = .150
        for n, group in enumerate(rows): em = fit(group, .72, .068 if not n and len(rows) > 1 else .092); y += .72 * em / r; row(group, .48, y, em, 'slate'); y += .008
    elif mode == 'phone':
        half = split(words, 1) if len(words) > 2 else [words]; page.update(card=None, bubbles=[]); y = .375
        for n, group in enumerate(half):
            lines, em = split([w for w in group], 16), .058
            tone = dict(font='type', track=-.03); wide = max(sum(s.width(w[0], **tone) for w in v) + .28 * (len(v) - 1) for v in lines) * em; k = min(1, .42 / wide); em *= k; wide *= k; left = .205 if not n else .755 - wide; top = y
            for v in lines:
                y += 1.25 * em / r; x = left
                for w in v: w_ = s.width(w[0], **tone) * em; p = L.text(w, x + w_ / 2, y, em, 0, 'fade', **tone); p.update(flat=True, sound='keys'); done.append(p); x += w_ + .28 * em
            y += .55 * em / r; page['bubbles'].append((left - .026, top * r, left + wide + .026, y * r, group[0][1] - .06, bool(n))); y += .016
    elif mode == 'clips':
        n = len(page['files']); panels = min(3, max(2, n)); at = words.index(big); groups = [words[:at + 1], words[at + 1:]] if panels == 2 else [words[:at], [big], words[at + 1:]]; groups = groups + [[]] * (panels - len(groups)); y = .128; each = (.752 - .128) / panels; page['panels'] = []
        for k, group in enumerate(groups):
            em = fit(group, .70, .066); foot = y + each - .012; head = .046
            if group: row(group, .48, y + .036, em, 'title')
            page['panels'].append((.10, (y + (head if group or k else 0)) * r, .86, foot * r, group[0][1] - .05 if group else L.start + .12 * k)); y += each
        page.update(card=page['panels'][-1][:4] if n < panels else None, corner=.012)
    else:
        page.update(card=(.16, .440 * r, .80, .712 * r), corner=.040, other=(.16, .140 * r, .80, .424 * r)); rows = split(words, 20); em = min(fit(g, .62, .064) for g in rows); y = .432 + (.36 * em - .55 * em * (len(rows) - 1)) / r
        for group in rows: row(group, .48, y, em, 'white', shade=.9, glow=.0); y += 1.1 * em / r
    page.update(told=done, hit=big[1])


def finish(scene, clips, end):
    """Pages open out of the full picture; the room comes back through scan lines. After bad news the picture turns for a moment into a blue negative."""
    pieces, keys = scene['pieces'], scene['keys']; scene.update(grade='night', fade=True, push=.030, bad=[], flash=[], white=[], negative=[], scan=[]); things = named([c['text'] for c in clips]); starts = [k[0] for k in keys]
    for n, (at, view, hard) in enumerate(keys):
        if n and not {clips[n]['part'], clips[n - 1]['part']} & set(PAGES): keys[n] = (at, view, clips[n - 1]['part'] == 'stop')
        if n and clips[n - 1]['part'] == 'stop': scene['negative'].append(at)
        elif n and clips[n - 1]['part'] in PAGES and clips[n]['part'] not in PAGES: scene['scan'].append(at)
        if clips[n]['part'] == 'under':                                        # the word behind him stays while the next line runs
            until = starts[n + 1] if n + 1 < len(starts) else end
            for p in pieces:
                if p['behind'] and p['start'] >= starts[n - 1] - .1 and p['start'] < at: p['end'] = until
    for page in [p for p in pieces if p['kind'] == 'hung']:
        group = [p for p in pieces if p['kind'] == 'card' and page['start'] - .1 <= p['start'] < page['end']]; pieces[:] = [p for p in pieces if not any(p is g for g in group)]; page['files'] = [frames(p['file'])[0] if str(p['file']).lower().endswith(VIDEO) else p['file'] for p in group][:3]; told(scene, page, things)


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
