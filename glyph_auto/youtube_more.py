"""More pictures of YouTube Edit, measured in the same long video. plan() gives every thing its place and time, PAGE and TOP draw it. All sizes are shares of the frame's width.
On the footage   bar: a field rises from below and the words are typed into it. foot: one quiet line at the foot with an arrow. stack: small cards beside him, ticked one by one. panel: a list beside him. button: the subscribe card.
Pages            half: he keeps the left part, things stand on white beside him. window: a text whose spoken line is marked. check: a row of names that get ticked, the current one large below. flow: numbered windows with dashed arrows.
                 deck: dark tall cards, brackets below, a large number. rules: two large cards. track: a cutting table. files: folders that open. versions: v1, notes, v2, notes, v3. phones: up to three phones. clock: a number that runs. gallery: a sentence over a row of pictures. drop: his shot becomes a selected card, a hand on the mouse takes things out of it and lets them go in a window."""
import math, re
from . import space as s
from . import youtube_paint as y

TOPS, PAGES = ('bar', 'foot', 'stack', 'panel', 'button'), ('half', 'window', 'check', 'flow', 'deck', 'rules', 'track', 'files', 'versions', 'phones', 'clock', 'gallery', 'drop')
MOST = {'stack': 3, 'panel': 5, 'half': 3, 'window': 6, 'check': 5, 'flow': 4, 'deck': 6, 'rules': 2, 'track': 6, 'files': 4, 'versions': 3, 'phones': 3, 'gallery': 5, 'drop': 3}
SOUNDS = {**{p: 'cover' for p in PAGES}, 'bar': 'picture', 'foot': 'picture', 'stack': 'picture', 'panel': 'picture', 'button': 'picture'}
RED, OK, NIGHT = (.88, .22, .20), (.13, .60, .33), (.035, .050, .080)


def fit(text, em, room, font='swiss'): return min(em, room / max(.01, s.width(text, font)))
def rows(text, em, room, font='swiss', most=9):
    done, now = [], ''
    for w in text.split():
        if now and s.width(f'{now} {w}', font) * em > room: done.append(now); now = ''
        now = f'{now} {w}'.strip()
    return [*done, now][:most] if now else done


def beside(head, wide, edge=.955):
    """The free side of him: (left, right) of a thing `wide` across."""
    x, _, rx, _ = head; right = 1 - x - rx >= x - rx; room = (x + rx + .045, edge) if right else (1 - edge, x - rx - .045); wide = min(wide, room[1] - room[0]); return (room[1] - wide, room[1]) if right else (room[0], room[0] + wide)


def plan(part, p, items, words, wish, start, end, r):
    items = items[:MOST.get(part, 6)]; n = len(items); title = wish.get('title') or ''; p.update(items=items, title=title, icon=wish.get('icon'), told=[]); full = wish.get('text') or ' '.join(w[0] for w in words); said = lambda v, d=.0: max(v['start'], start + d); hx, hy, hrx, hry = p['head']; low = (hy + hry) * r
    if part == 'bar':
        wide = .46 if len(full) < 60 else .60; p['rows'] = rows(full, .0175, wide - .06, most=4); high = .072 + .024 * len(p['rows']); foot = r - .030; p['box'] = (.5 - wide / 2, max(foot - high, low + .030), .5 + wide / 2, foot); p['type'] = (start + .30, min(end - .55, max(words[-1][2], start + 1.0))); p['label'] = title; p['tag'] = wish.get('tag', ''); p['boxes'] = [p['box']]; p['beats'] = [(start, 'spin'), *((start + .35 + .12 * k, 'keys') for k in range(int((p['type'][1] - start - .3) / .12))), (p['type'][1] + .12, 'click')]
    elif part == 'foot':
        text = full.split(); p['told'] = [(v, start + .05 * k) for k, v in enumerate(text)]; p['em'] = fit(full, .034, .72); p['arrow'] = wish.get('arrow', True); p['beats'] = [(start, 'tick')]; p['boxes'] = [(.5 - .36, .86 * r - .03, .5 + .36, .86 * r + .035)]
    elif part == 'stack':
        x0, x1 = beside(p['head'], .36); high, gap = .104, .016; top = max(.05, .47 * r - (n * high + (n - 1) * gap) / 2)
        for k, v in enumerate(items): v['box'] = (x0, top + k * (high + gap), x1, top + k * (high + gap) + high); v['start'] = said(v)
        p['boxes'] = [v['box'] for v in items]; p['beats'] = [b for v in items for b in ((v['start'], 'spin'), (v['start'] + .55, 'pop'))]
    elif part == 'panel':
        x0, x1 = beside(p['head'], .31); high = .072 + .047 * n; top = .48 * r - high / 2; p['box'] = (x0, top, x1, top + high); p['pick'] = wish.get('pick'); p['boxes'] = [p['box']]
        for k, v in enumerate(items): v['start'] = said(v, .25 + .06 * k)
        p['beats'] = [(start, 'spin')] + [(v['start'], 'tick') for v in items]
    elif part == 'button': p['name'] = title; p['label'] = wish.get('text') or 'Subscribe'; wide = .30 if title else .17; p['box'] = (.5 - wide / 2, r - .135, .5 + wide / 2, r - .060); p['press'] = min(end - .5, start + 1.05); p['boxes'] = [p['box']]; p['beats'] = [(start, 'spin'), (p['press'], 'click')]
    elif part == 'half':
        cut = .40; room = 1 - cut - .09; wide = min(.195, (room - .028 * (n - 1)) / max(1, n)); left = cut + (1 - cut) / 2 - (wide * n + .028 * (n - 1)) / 2; high = wide * (1.55 if n > 1 else 1.3); mid = .52 * r
        for k, v in enumerate(items): x = left + k * (wide + .028); v['box'] = (x, mid - high / 2, x + wide, mid + high / 2); v['start'] = said(v, .5 + .1 * k)
        p['cut'] = cut; p.update(result=wish.get('result', ''), wrong=wish.get('result_tone') == 'bad', shown=wish.get('result_at')); p['beats'] = [(start + .05, 'spin')] + [(v['start'], 'pop') for v in items] + [(v['mark'], 'click') for v in items if v.get('mark')] + [(p['shown'], 'pop')] * bool(p['shown'])
    elif part == 'window':
        em, room = .0205, .56; p['em'] = em; at = 0; p['lines'] = []
        for v in items: part_ = rows(v['full'], em, room, most=3); p['lines'].append((part_, at, v['start'])); at += len(part_) * 1.42 * em + .008
        high = at + .105; top = .54 * r - high / 2 + .012; p['box'] = (.18, max(.09, top), .82, max(.09, top) + high); p['beats'] = [(start, 'spin')] + [(v['start'], 'tick') for v in items[1:]]
    elif part == 'check':
        em = .0165; wide = [s.width(v['text'], 'swissbold') * em + .052 for v in items]; k = min(1, .86 / (sum(wide) + .014 * (n - 1))); x = .5 - k * (sum(wide) + .014 * (n - 1)) / 2; p['em'] = em * k
        for v, w in zip(items, wide): v['box'] = (x, .050, x + w * k, .050 + .036 * k); x += (w + .014) * k
        for k, v in enumerate(items): v['start'] = said(v, .3 if not k else .3 + .1 * k); v['until'] = items[k + 1]['start'] if k + 1 < n and items[k + 1]['start'] > v['start'] + .2 else end + 1
        p['beats'] = [(start, 'spin')] + [(v['start'] + .3, 'pop') for v in items]
    elif part == 'flow':
        gap = .055; wide = min(.255, (.90 - gap * (n - 1)) / n); left = .5 - (wide * n + gap * (n - 1)) / 2; high = min(.29, wide * 1.12); mid = .55 * r
        for k, v in enumerate(items): x = left + k * (wide + gap); v['box'] = (x, mid - high / 2, x + wide, mid + high / 2); v['start'] = said(v, .12 + .12 * k)
        p['beats'] = [b for k, v in enumerate(items) for b in ((v['start'], 'pop'), (v['start'] + .3, 'draw'))]
    elif part == 'deck':
        gap = .022; wide = min(.128 if wish.get('number') else .160, (.88 - gap * (n - 1)) / max(1, n)); high = wide * 2.05; left = .5 - (wide * n + gap * (n - 1)) / 2; number = str(wish.get('number', '')); groups = wish.get('groups') or ([[title, n]] if title else []); mid = (.36 if number else .44 if groups else .5) * r; p.update(number=number, note=wish.get('note', ''), done=bool(wish.get('done'))); k = 0; p['groups'] = []
        for i, v in enumerate(items): x = left + i * (wide + gap); v['box'] = (x, mid - high / 2, x + wide, mid + high / 2); v['start'] = said(v, .55 + .08 * i)
        last = items[-1]['start']
        for label, many in groups:
            many = max(1, min(int(many), n - k))
            if k < n: p['groups'].append((label, items[k]['box'][0], items[k + many - 1]['box'][2], min(end - .9, last + .35 + .35 * len(p['groups'])))); k += many
        p['beats'] = [(start + .07 * i, 'tick') for i in range(n)] + [(v['start'], 'pop') for v in items] + [(g[3], 'draw') for g in p['groups']]
    elif part == 'rules':
        wide = .425 if n > 1 else .56; left = .5 - (wide * n + .040 * (n - 1)) / 2; top = .105 if title else .075; foot = r - (.095 if wish.get('never') else .055)
        for k, v in enumerate(items): x = left + k * (wide + .040); v['box'] = (x, top, x + wide, foot); v['start'] = said(v, .15 + .2 * k)
        p['never'] = wish.get('never', ''); p['beats'] = [(v['start'], 'spin') for v in items] + ([(min(end - 1, items[-1]['start'] + 1.6), 'thud')] if p['never'] else [])
    elif part == 'track':
        for k, v in enumerate(items): v['start'] = said(v, .35 + .12 * k)
        p['box'] = (.09, .5 * r - .150, .91, .5 * r + .150); p['beats'] = [(start, 'spin')] + [(v['start'], 'tick') for v in items]
    elif part == 'files':
        for k, v in enumerate(items): v['start'] = said(v, .45 + .12 * k)
        p['box'] = (.13, .085, .87, r + .03); p['beats'] = [(start, 'spin')] + [(v['start'], 'pop') for v in items]
    elif part == 'versions':
        wide, gap = .160, .150; high = wide * 1.42; left = .5 - (wide * n + gap * (n - 1)) / 2; mid = .54 * r
        for k, v in enumerate(items): x = left + k * (wide + gap); v['box'] = (x, mid - high / 2, x + wide, mid + high / 2); v['start'] = said(v, .2 + .55 * k)
        p['beats'] = [b for k, v in enumerate(items) for b in ((v['start'] - .3, 'draw'), (v['start'], 'pop'))]
    elif part == 'phones':
        wide, gap = .172, .052; high = wide * 2.0; left = .5 - (wide * n + gap * (n - 1)) / 2; mid = (.56 if n > 0 else .5) * r
        for k, v in enumerate(items): x = left + k * (wide + gap); v['box'] = (x, mid - high / 2, x + wide, mid + high / 2); v['start'] = said(v, .1 + .12 * k)
        p['beats'] = [(v['start'], 'spin') for v in items]
    elif part == 'clock':
        number = str(wish.get('number') or next((m[0] for m in [re.search(r'[₹$]?\d[\d,.:]*\s*(?:%|k|K|x)?', full)] if m), '') or items[0]['text']).strip(); go = wish.get('run_at', start + .15); p.update(number=number, label=title, note=wish.get('note') or '', begin=wish.get('begin'), go=go); p['beats'] = [(start, 'pop')] + [(go + .1 + .08 * k, 'keys') for k in range(8)] + [(go + .9, 'thud')]
    elif part == 'gallery':
        text = full.split(); lines = rows(full, .036, .66, most=2); at = 0; top = .115 if p['icon'] else .085
        for k, line in enumerate(lines):
            x = .5 - s.width(line, 'swiss') * .036 / 2
            for w in line.split(): wide = s.width(w, 'swiss') * .036; p['told'].append((w, x + wide / 2, top + .045 * k, words[min(at * len(words) // len(text), len(words) - 1)][1])); x += wide + s.width('a a', 'swiss') * .036 - 2 * s.width('a', 'swiss') * .036; at += 1
        gap = .020; wide = min(.205, (.80 - gap * (n - 1)) / max(1, n)); high = min(wide * 1.7, r - top - .045 * len(lines) - .055); left = .5 - (wide * n + gap * (n - 1)) / 2; y0 = top + .045 * len(lines) - .004
        for k, v in enumerate(items): x = left + k * (wide + gap); v['box'] = (x, y0, x + wide, y0 + high); v['start'] = said(v, .35 + .09 * k)
        p['chief'] = wish.get('chief'); p['beats'] = [(start, 'pop')] + [(v['start'], 'pop') for v in items]
    elif part == 'drop':
        for k, v in enumerate(items): v['start'] = said(v, .75 + 1.0 * k); v['box'] = (.750 + .105 * (k - (n - 1) / 2) - .045, .5 * r - .048, .750 + .105 * (k - (n - 1) / 2) + .045, .5 * r + .072)
        p['me'] = (.045, .5 * r - .130, .045 + .462, .5 * r + .130); p['box'] = (.545, .5 * r - .150, .955, .5 * r + .150); p['beats'] = [(start + .05, 'spin')] + [b for v in items for b in ((v['start'] - .30, 'click'), (v['start'] + .45, 'pop'))]
    return p


# ---- small things that come again and again ---------------------------------------------------------------------------------------

def paint(tone, a=1, wide=0, **more):
    import skia
    return skia.Paint(Color=y._c(tone, a), AntiAlias=True, **({'Style': skia.Paint.kStroke_Style, 'StrokeWidth': wide, 'StrokeCap': skia.Paint.kRound_Cap, 'StrokeJoin': skia.Paint.kRound_Join} if wide else {}), **more)


def mark(canvas, x, at, z, q, tone=None, wrong=False):
    """A round tick (or cross) that comes with a small jump."""
    import skia
    if q <= 0: return
    e = s.back(s.clamp(q)); canvas.drawCircle(x, at, z * e, paint(tone or (RED if wrong else y.BLUE))); path = skia.Path()
    if wrong: path.moveTo(x - .34 * z, at - .34 * z); path.lineTo(x + .34 * z, at + .34 * z); path.moveTo(x + .34 * z, at - .34 * z); path.lineTo(x - .34 * z, at + .34 * z); canvas.drawPath(path, paint((1, 1, 1), s.clamp(q * 2 - 1), .20 * z)); return
    path.moveTo(x - .42 * z, at + .02 * z); path.lineTo(x - .10 * z, at + .34 * z); path.lineTo(x + .44 * z, at - .30 * z); y.run(canvas, path, s.clamp(q * 1.6 - .6), (1, 1, 1), .20 * z)


def pill(canvas, x, at, text, em, tone=(1, 1, 1), ink=y.INK, edge=None, dot=None, shade=.12, left=False):
    wide = s.width(text, 'swissbold') * em + 1.5 * em + (.9 * em if dot else 0); x0 = x if left else x - wide / 2; box = (x0, at - .95 * em, x0 + wide, at + .95 * em); y.card(canvas, box, .95 * em, tone, edge=edge, shade=shade)
    if dot: canvas.drawCircle(x0 + 1.0 * em, at, .24 * em, paint(dot))
    y.say(canvas, text, x0 + .75 * em + (.9 * em if dot else 0), at + .35 * em, em, ink, 1, 'swissbold', -1); return box


def cursor(canvas, x, at, z=.022, press=0):
    import skia
    k = z * (1 - .16 * press); path = skia.Path()
    for n, (u, v) in enumerate(((0, 0), (0, 1), (.25, .78), (.42, 1.14), (.58, 1.06), (.42, .72), (.72, .70))): (path.lineTo if n else path.moveTo)(x + u * k, at + v * k)
    path.close(); canvas.drawPath(path, skia.Paint(Color=y._c((0, 0, 0), .30), MaskFilter=y._blur(.003))); canvas.drawPath(path, paint((.04, .04, .05))); canvas.drawPath(path, paint((1, 1, 1), 1, .0016))


def send(canvas, x, at, z, press=0):
    import skia
    k = z * (1 - .12 * press); canvas.drawRRect(y._round((x - k, at - k, x + k, at + k), .42 * k), paint(y.BLUE)); up = skia.Path(); up.moveTo(x, at + .45 * k); up.lineTo(x, at - .42 * k); up.moveTo(x - .36 * k, at - .06 * k); up.lineTo(x, at - .44 * k); up.lineTo(x + .36 * k, at - .06 * k); canvas.drawPath(up, paint((1, 1, 1), 1, .17 * k))


def plus(canvas, x, at, z): canvas.drawRRect(y._round((x - z, at - z, x + z, at + z), .4 * z), paint((.80, .83, .88), 1, .0011)); canvas.drawLine(x - .45 * z, at, x + .45 * z, at, paint(y.INK, .8, .0014)); canvas.drawLine(x, at - .45 * z, x, at + .45 * z, paint(y.INK, .8, .0014))


def lights(canvas, x, at, z=.0042):
    for k, tone in enumerate(((.98, .37, .34), (.99, .74, .22), (.18, .78, .31))): canvas.drawCircle(x + 3.1 * z * k, at, z, paint(tone))


def shown(canvas, v, box, a=1, footage=None, k=1.0, seed=0):
    """What stands in a frame: the given picture, else his own shot cut to the frame, else quiet bars."""
    import skia
    from .cards import opaque
    x0, y0, x1, y1 = box; wide, high = x1 - x0, y1 - y0
    if v.get('picture'): y.picture(canvas, v['picture'], box, a=a, corner=.008, k=k * (1 if opaque(v['picture']) else .70)); return
    if footage is not None: crop(canvas, footage, box, v.get('hx', .5), .008, a); return
    for n in range(max(2, int(high / .022))): part = (.82, .58, .70, .42, .76)[(n + seed) % 5]; canvas.drawRRect(y._round((x0 + .08 * wide, y0 + .012 + .022 * n, x0 + .08 * wide + .84 * wide * part, y0 + .020 + .022 * n), .004), paint((.55, .68, .92), (.55 if n % 3 == 0 else .26) * a))


def crop(canvas, footage, box, hx, corner=0, a=1, grey=0):
    """The filmed shot, cut round him to the shape of the box; never stretched."""
    import skia
    x0, y0, x1, y1 = box; W, H = footage.width(), footage.height(); shape = (x1 - x0) / (y1 - y0); w, h = (H * shape, H) if W / H > shape else (W, W / shape); left = min(W - w, max(0, hx * W - w / 2)); more = {}
    if grey: g = 1 - grey; more['ColorFilter'] = skia.ColorFilters.Matrix([.3 + .7 * g, .59 - .59 * g, .11 - .11 * g, 0, 0, .3 - .3 * g, .59 + .41 * g, .11 - .11 * g, 0, 0, .3 - .3 * g, .59 - .59 * g, .11 + .89 * g, 0, 0, 0, 0, 0, 1, 0])
    canvas.save(); canvas.clipRRect(y._round(box, corner), skia.ClipOp.kIntersect, True); canvas.drawImageRect(footage, skia.Rect.MakeXYWH(left, (H - h) / 2, w, h), skia.Rect.MakeLTRB(*box), y._smooth(), skia.Paint(AntiAlias=True, Alphaf=s.clamp(a), **more)); canvas.restore()


def heading(canvas, text, at, a, em=.028): y.say(canvas, text, .5, at, fit(text, em, .8, 'swissbold'), y.INK, a / .35, 'swissbold')


# ---- on the footage ---------------------------------------------------------------------------------------------------------------

def rise(canvas, p, t, a, r, work):
    """Comes up from under the picture with a soft stop and goes down again."""
    left = p['end'] - t; e = s.far_out(a / .50) if left > .32 else s.smooth(left / .30); canvas.save(); canvas.translate(0, (1 - e) * (r - p['box'][1] + .06)); work(); canvas.restore()


def bar(canvas, p, t, a, r):
    x0, y0, x1, y1 = p['box']; begin, stop = p['type']; text = ' '.join(p['rows']); many = round(len(text) * s.clamp((t - begin) / max(.1, stop - begin))); press = s.clamp((t - stop - .10) / .08) * (1 - s.clamp((t - stop - .20) / .12)); wrong = bool(p['tag'])
    def draw():
        import skia
        y.card(canvas, p['box'], .014, shade=.42); left = many
        if not many: y.say(canvas, 'Type here', x0 + .022, y0 + .032, .0175, (.70, .72, .76), 1, align=-1)
        for n, line in enumerate(p['rows']):
            seen = line[:max(0, left)]; at = y0 + .032 + .024 * n
            if seen: y.say(canvas, seen, x0 + .022, at, .0175, y.INK, 1, align=-1)
            if 0 < left <= len(line) and t < stop: canvas.drawRect(skia.Rect.MakeXYWH(x0 + .024 + s.width(seen, 'swiss') * .0175, at - .016, .0014, .020), paint(y.BLUE))
            if wrong and t > stop + .15: q = s.smooth((t - stop - .15 - .1 * n) / .30); canvas.drawLine(x0 + .020, at - .005, x0 + .020 + (s.width(line, 'swiss') * .0175 + .004) * q, at - .005, paint(RED, 1, .0018)) if q > 0 else None
            left -= len(line) + 1
        plus(canvas, x0 + .031, y1 - .024, .0095); send(canvas, x1 - .028, y1 - .025, .0125, press)
        if p['label']: pill(canvas, x0, y0 - .017, p['label'], .0135, dot=y.BLUE, shade=.3, left=True)
        if wrong and t > stop + .35: q = (t - stop - .35) / .25; wide = s.width(p['tag'], 'swissbold') * .0135 + .046; box = (x1 - wide, y0 - .013, x1, y0 + .013); y.grown(canvas, box, q, lambda: (y.card(canvas, box, .013, RED, edge=None, shade=.3), y.say(canvas, p['tag'], x1 - .014, y0 + .005, .0135, (1, 1, 1), 1, 'swissbold', 1), mark(canvas, x1 - wide + .015, y0, .0085, 1, RED, True)))
    rise(canvas, p, t, a, r, draw)


def foot(canvas, p, t, a, r):
    y._dark(canvas, r, s.smooth(a / .4), .60, .66); em = p['em']; at = .860 * r; text = ' '.join(v[0] for v in p['told']); x = .5 - s.width(text, 'swiss') * em / 2; gap = (s.width('a a', 'swiss') - 2 * s.width('a', 'swiss')) * em
    for word, start in p['told']: wide = s.width(word, 'swiss') * em; y.say(canvas, word, x + wide / 2, at, em, (1, 1, 1), (t - start) / .32); x += wide + gap
    q = s.smooth((a - .2) / .4); down = at + .028 + .0035 * math.sin(4.2 * a)
    if q > 0 and p['arrow']: canvas.drawLine(.5, down - .008, .5, down + .008, paint((1, 1, 1), q, .0018)); canvas.drawLine(.4955, down + .0035, .5, down + .008, paint((1, 1, 1), q, .0018)); canvas.drawLine(.5045, down + .0035, .5, down + .008, paint((1, 1, 1), q, .0018))


def stack(canvas, p, t, a, r):
    for v in p['items']:
        b = t - v['start']; x0, y0, x1, y1 = v['box']; bad = v['tone'] == 'bad'; tone = RED if bad else y.BLUE; done = s.smooth((b - .50) / .25)
        def face(v=v, b=b, x0=x0, y0=y0, x1=x1, y1=y1, bad=bad, tone=tone, done=done):
            y.card(canvas, v['box'], .011, shade=.40, edge=None)
            if done > 0: canvas.drawRRect(y._round(v['box'], .011), paint(tone, done, .0026))
            tile = (x0 + .014, y0 + .016, x0 + .056, y0 + .058); canvas.drawRRect(y._round(tile, .009), paint(y._mix((1, 1, 1), tone, .13)))
            if v['picture']: y.picture(canvas, v['picture'], (tile[0] + .005, tile[1] + .005, tile[2] - .005, tile[3] - .005), corner=.005)
            else: mark(canvas, x0 + .035, y0 + .037, .0115, 1, tone, bad)
            room = x1 - x0 - .070 - .036; em = fit(v['text'], .0235, room, 'swissbold'); y.say(canvas, v['text'], x0 + .068, y0 + (.038 if v['note'] else .050), em, y.INK, 1, 'swissbold', -1)
            if v['note']: y.say(canvas, v['note'], x0 + .068, y0 + .065, fit(v['note'], .0190, room + .02), y.SOFT, 1, align=-1)
            line = y1 - .016; canvas.drawLine(x0 + .016, line, x1 - .016, line, paint((.90, .91, .93), 1, .0040)); q = s.smooth((b - .30) / .9) * (v.get('level') or 1); canvas.drawLine(x0 + .016, line, x0 + .016 + (x1 - x0 - .032) * max(.001, q), line, paint(tone, 1, .0040)); mark(canvas, x1 - .021, y0 + .021, .0095, (b - .50) / .28, tone, bad)
        y.grown(canvas, v['box'], b / .42, face)


def panel(canvas, p, t, a, r):
    x0, y0, x1, y1 = p['box']
    def face():
        y.card(canvas, p['box'], .013, shade=.42, edge=None); y.say(canvas, p['title'] or 'List', x0 + .018, y0 + .034, fit(p['title'] or 'List', .0215, x1 - x0 - .036, 'swissbold'), y.INK, 1, 'swissbold', -1); canvas.drawLine(x0 + .016, y0 + .050, x1 - .016, y0 + .050, paint((.89, .90, .92), 1, .0011))
        for n, v in enumerate(p['items']):
            b = t - v['start']; at = y0 + .062 + .047 * n; on = s.smooth(b / .25)
            if b <= 0: continue
            last = n == len(p['items']) - 1 or t < p['items'][n + 1]['start']; chosen = p['pick'] == n + 1 if p['pick'] else last
            if chosen: canvas.drawRRect(y._round((x0 + .008, at - .003, x1 - .008, at + .040), .008), paint(y.BLUE, .11 * on))
            if v['picture']: y.picture(canvas, v['picture'], (x0 + .016, at + .003, x0 + .046, at + .033), a=on, corner=.005)
            else: canvas.drawCircle(x0 + .031, at + .0185, .0125, paint((.93, .95, .98), on)); y.say(canvas, str(n + 1), x0 + .031, at + .0238, .0145, y.INK, on, 'swissbold')
            room = x1 - x0 - .058 - .036; y.say(canvas, v['text'], x0 + .056, at + (.0165 if v['note'] else .024), fit(v['text'], .0178, room, 'swissbold'), y.INK, b / .3, 'swissbold', -1)
            if v['note']: y.say(canvas, v['note'], x0 + .056, at + .0325, fit(v['note'], .0125, room), y.SOFT, b / .3, align=-1)
            if chosen: mark(canvas, x1 - .024, at + .0185, .0090, (b - .2) / .28, RED if v['tone'] == 'bad' else y.BLUE, v['tone'] == 'bad')
    y.grown(canvas, p['box'], a / .42, face)


def button(canvas, p, t, a, r):
    x0, y0, x1, y1 = p['box']; b = t - p['press']; press = s.clamp(b / .07 + 1) * (1 - s.clamp(b / .12)) if b > -.07 else 0; done = b > .05; mid = (y0 + y1) / 2
    def draw():
        y.card(canvas, p['box'], .014, shade=.45, edge=None); wide = s.width(p['label'], 'swissbold') * .0175 + .034; k = 1 - .05 * press; bx = (x0 + x1) / 2 if not p['name'] else x1 - .016 - wide / 2; box = (bx - wide / 2 * k, mid - .019 * k, bx + wide / 2 * k, mid + .019 * k); canvas.drawRRect(y._round(box, .019), paint((.90, .91, .93) if done else (.04, .04, .05))); y.say(canvas, p['label'], bx, mid + .0062, .0175, y.INK if done else (1, 1, 1), 1, 'swissbold')
        if p['name']:
            if p.get('icon'): y.picture(canvas, p['icon'], (x0 + .014, mid - .021, x0 + .056, mid + .021), corner=.021)
            else: canvas.drawCircle(x0 + .035, mid, .021, paint(y.BLUE)); y.say(canvas, p['name'][:1].upper(), x0 + .035, mid + .0080, .023, (1, 1, 1), 1, 'swissbold')
            y.say(canvas, p['name'], x0 + .066, mid + .0065, fit(p['name'], .0185, x1 - x0 - .066 - wide - .030, 'swissbold'), y.INK, 1, 'swissbold', -1)
        q = s.smooth((t - p['press'] + .60) / .55); cursor(canvas, bx + .16 * (1 - q) + .012, mid + .10 * (1 - q) + .004, press=press)
    rise(canvas, p, t, a, r, draw)


# ---- pages ------------------------------------------------------------------------------------------------------------------------

def half(canvas, p, t, a, r, footage):
    """The white part slides in from the right, he moves over and stays in the picture."""
    import skia
    q = s.far_out(a / .60) * (1 if p['end'] - t > .35 else s.smooth((p['end'] - t) / .33)); cut = 1 - (1 - p['cut']) * q; hx = p['head'][0]; shift = min(0, max(cut - 1, cut / 2 - hx)); canvas.save(); canvas.clipRect(skia.Rect.MakeWH(cut, r)); canvas.drawImageRect(footage, skia.Rect.MakeXYWH(shift, 0, 1, r), y._smooth(), skia.Paint(AntiAlias=True)); canvas.restore(); canvas.save(); canvas.clipRect(skia.Rect.MakeLTRB(cut, 0, 1, r)); y.paper(canvas, r); canvas.translate(cut - p['cut'], 0); mid = (1 + p['cut']) / 2
    if p['title']: y.say(canvas, p['title'], mid, .072, fit(p['title'], .0255, .50, 'swissbold'), y.INK, (a - .3) / .35, 'swissbold')
    for v in p['items']:
        b = t - v['start']; x0, y0, x1, y1 = v['box']; bad = v['tone'] == 'bad'; b2 = t - (v.get('mark') or v['start'] + .45)
        def face(v=v, b=b2 + .45, x0=x0, y0=y0, x1=x1, y1=y1, bad=bad): y.card(canvas, v['box'], .010); shown(canvas, v, (x0 + .006, y0 + .006, x1 - .006, y1 - .006)); canvas.drawRRect(y._round(v['box'], .010), paint(RED if bad else y.BLUE, s.smooth((b - .45) / .25), .0026)); mark(canvas, x1 - .010, y0 + .010, .0095, (b - .45) / .28, None, bad)
        y.grown(canvas, v['box'], b / .42, face); y.say(canvas, v['text'], (x0 + x1) / 2, y1 + .028, fit(v['text'], .0178, x1 - x0 + .022, 'swissbold'), y.INK, (b - .15) / .3, 'swissbold')
    if p['result'] and p['items']: last = p['shown'] or p['items'][-1]['start'] + .7; low = p['items'][0]['box'][3] + .070; y.grown(canvas, (mid - .10, low - .02, mid + .10, low + .02), (t - last) / .35, lambda: pill(canvas, mid, low, p['result'], .0235, RED if p['wrong'] else y.BLUE, (1, 1, 1), shade=.25))
    canvas.restore(); canvas.drawLine(cut, 0, cut, r, paint((0, 0, 0), .10, .0015))


def window(canvas, p, t, a, r, footage):
    """A text; only the line he is saying stays dark, on a pale strip with a bar at its left. It leans in, then comes slowly nearer."""
    import skia
    y.paper(canvas, r); e = s.far_out(a / .75); lean = skia.M44(); lean.setIdentity(); k = .90 + .10 * e + .010 * a; canvas.translate(.5, .5 * r); canvas.concat(skia.Matrix.MakeAll(k, .05 * (1 - e), 0, -.03 * (1 - e), k, .03 * (1 - e), .16 * (1 - e), 0, 1)); canvas.translate(-.5, -.5 * r); x0, y0, x1, y1 = p['box']
    if p['title']: em = fit(p['title'], .032, .55, 'swissbold'); wide = s.width(p['title'], 'swissbold') * em; more = .050 if p.get('icon') else 0; y.say(canvas, p['title'], .5 + more / 2, y0 - .026, em, y.INK, a / .3, 'swissbold'); p.get('icon') and y.picture(canvas, p['icon'], (.5 - wide / 2 - more / 2 - .006, y0 - .056, .5 - wide / 2 - more / 2 + .034, y0 - .016))
    y.card(canvas, p['box'], .018, a=s.clamp(a / .2), shade=.22); starts = [v[2] for v in p['lines']]; now = max([n for n, v in enumerate(starts) if t >= v - .05], default=-1)
    for n, (text, at, start) in enumerate(p['lines']):
        on = s.smooth((t - start + .05) / .22) * (1 if n == now or n == len(starts) - 1 else 1 - s.smooth((t - starts[n + 1] + .05) / .22)); top = y0 + .040 + at
        if on > 0: wide = max(s.width(v, 'swiss') for v in text) * p['em']; canvas.drawRRect(y._round((x0 + .024, top - .021, x0 + .036 + wide * s.out(on) + .010, top + .010 + 1.42 * p['em'] * (len(text) - 1)), .003), paint(y.BLUE, .11 * on)); canvas.drawRect(skia.Rect.MakeLTRB(x0 + .024, top - .021, x0 + .0262, top + .010 + 1.42 * p['em'] * (len(text) - 1)), paint(y.BLUE, on))
        for k, line in enumerate(text): y.say(canvas, line, x0 + .036, top + 1.42 * p['em'] * k, p['em'], y._mix((.70, .72, .76), y.INK, on), (a - .15 - .04 * n) / .3, align=-1)
    plus(canvas, x0 + .040, y1 - .032, .0115); send(canvas, x1 - .038, y1 - .033, .0145)


def check(canvas, p, t, a, r, footage):
    y.paper(canvas, r); y0 = .118; now = max([n for n, v in enumerate(p['items']) if t >= v['start']], default=0)
    for n, v in enumerate(p['items']):
        b = t - v['start']; x0, top, x1, low = v['box']; mid = (top + low) / 2; done = s.smooth((b - .30) / .2)
        def name(v=v, b=b, x0=x0, x1=x1, mid=mid, done=done, n=n):
            y.card(canvas, v['box'], .018, shade=.05, edge=y.INK if n == now and done < 1 else (.88, .90, .93)); canvas.drawCircle(x0 + .019, mid, .0072, paint((.80, .83, .87), 1, .0012)); mark(canvas, x0 + .019, mid, .0082, (b - .30) / .25, None, v['tone'] == 'bad'); y.say(canvas, v['text'], x0 + .033, mid + .35 * p['em'], p['em'], y._mix((.55, .58, .64), y.INK, s.smooth(b / .2)), 1, 'swissbold', -1)
        y.grown(canvas, v['box'], (a - .05 * n) / .35, name); leave = s.smooth((t - v['until'] + .16) / .16)
        if b < 0 or leave >= 1: continue
        big = (.5 - .185, y0 + .010, .5 + .185, r - .060); canvas.save()
        if leave > 0: import skia; canvas.saveLayer(None, skia.Paint(Alphaf=1 - leave))
        def face(v=v): y.card(canvas, big, .014, shade=.20); lights(canvas, big[0] + .016, big[1] + .015); canvas.drawLine(big[0], big[1] + .030, big[2], big[1] + .030, paint((.90, .91, .94), 1, .0011)); shown(canvas, v, (big[0] + .020, big[1] + .044, big[2] - .020, big[3] - (.078 if v['note'] else .056)), seed=n); y.say(canvas, v['text'], .5, big[3] - (.040 if v['note'] else .021), fit(v['text'], .026, .33, 'swissbold'), y.INK, 1, 'swissbold'); v['note'] and y.say(canvas, v['note'], .5, big[3] - .017, fit(v['note'], .0165, .33), y.SOFT, 1)
        y.grown(canvas, big, b / .42, face)
        if leave > 0: canvas.restore()
        canvas.restore()


def flow(canvas, p, t, a, r, footage):
    import skia
    y.paper(canvas, r); k = 1 + .007 * a; canvas.translate(.5, .5 * r); canvas.scale(k, k); canvas.translate(-.5, -.5 * r); items = p['items']
    if p['title']: heading(canvas, p['title'], .062, a)
    for v, w in zip(items, items[1:]): mid = (v['box'][1] + v['box'][3]) / 2; path = skia.Path(); path.moveTo(v['box'][2] + .009, mid); path.lineTo(w['box'][0] - .009, mid); y.run(canvas, path, s.smooth((t - w['start'] + .28) / .30), y.BLUE, .0022, .009, dash=(.0055, .0045))
    for n, v in enumerate(items):
        b = t - v['start']; x0, y0, x1, y1 = v['box']
        def face(v=v, n=n, b=b, x0=x0, y0=y0, x1=x1, y1=y1):
            y.card(canvas, v['box'], .010, shade=.12); lights(canvas, x0 + .014, y0 + .015, .0036); v['note'] and y.say(canvas, v['note'], x1 - .012, y0 + .019, fit(v['note'], .0118, x1 - x0 - .07), y.SOFT, 1, align=1); canvas.drawLine(x0, y0 + .030, x1, y0 + .030, paint((.90, .91, .94), 1, .0011)); shown(canvas, v, (x0 + .014, y0 + .042, x1 - .014, y1 - .026), seed=n); q = s.smooth((b - .3) / 1.6); canvas.drawLine(x0 + .014, y1 - .013, x0 + .014 + (x1 - x0 - .028) * max(.001, q), y1 - .013, paint(y.BLUE, 1, .0022)); mark(canvas, x1 - .010, y1 - .012, .0088, (b - 1.7) / .3, OK)
        y.grown(canvas, v['box'], b / .42, face); q = b / .3
        if q > 0: canvas.drawCircle(x0 + .011, y0 - .024, .0105 * s.back(s.clamp(q)), paint(y.INK)); y.say(canvas, str(n + 1), x0 + .011, y0 - .0190, .0140, (1, 1, 1), q, 'swissbold'); y.say(canvas, v['text'], x0 + .028, y0 - .0180, fit(v['text'], .0205, x1 - x0 - .026, 'swissbold'), y.INK, q, 'swissbold', -1)


ART = ('folders', 'nodes', 'timeline', 'type', 'keys')
MEANT = (('setup|install|folder|file', 'folders'), ('tool|plugin|connect|step', 'nodes'), ('better|style|font|text|caption|look', 'type'), ('first|cut|edit|video|timeline', 'timeline'), ('hack|trick|tip|animat|motion|setting', 'keys'))


def art(canvas, v, n, on, b):
    """A drawn picture on a dark card, in one colour: folders, joined steps, a timeline, letters or keyframes. It runs off the card at the sides and builds itself."""
    import skia
    x0, y0, x1, y1 = v['box']; w, h = x1 - x0, y1 - y0; kind = v.get('art') or next((k for words, k in MEANT if re.search(words, v['text'].lower())), ART[n % 5]); hue = lambda q, dark=0: y._mix(y._mix((.40, .42, .46), y.SKY, on), (.02, .05, .12), 1 - q); X, Y = lambda u: x0 + u * w, lambda k: y0 + k * h; grow = s.far_out((b + .1) / .9); z = w * .01
    bar = lambda a, k, c, high, q, corner=.003: c > a and canvas.drawRRect(y._round((X(a), Y(k) - high * w / 2, X(c), Y(k) + high * w / 2), corner), skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(X(a), 0), (X(c), 0)], [y._c(hue(q)), y._c(hue(q * .62))])))
    line = lambda a, k, c, d, q=.5, thick=.0011: canvas.drawLine(X(a), Y(k), X(c), Y(d), paint(hue(q), 1, thick))
    canvas.save(); canvas.clipRRect(y._round(v['box'], .010), skia.ClipOp.kIntersect, True); canvas.drawCircle(X(.6), Y(.48), .55 * w, skia.Paint(Color=y._c(y.SKY, .16 * on), MaskFilter=y._blur(.03)))
    if kind == 'folders':
        for m, (k, size, q) in enumerate(((.22, .20, .30), (.36, .15, .95), (.475, .15, .95), (.59, .15, .95), (.705, .15, .75))):
            u = X(.06); a = Y(k); g = size * w; tab = skia.Path(); tab.addRRect(y._round((u, a - .36 * g, u + .42 * g, a), .002)); tab.addRRect(y._round((u, a - .24 * g, u + g, a + .42 * g), .0025)); canvas.drawPath(tab, paint(hue(q))); c = .34 + (.72 - .10 * (m % 2)) * s.far_out((b + .1 - .07 * m) / .6); bar(.34, k - .012, c, .055, q); bar(.34, k + .026, .34 + (c - .34) * .5, .034, q * .42)
    elif kind == 'nodes':
        spots = ((.26, .27), (.74, .36), (.26, .48), (.74, .59), (.30, .70))
        for m in range(4): (a, k), (c, d) = spots[m], spots[m + 1]; path = skia.Path(); path.moveTo(X(a), Y(k)); path.cubicTo(X(c), Y(k), X(a), Y(d), X(c), Y(d)); y.run(canvas, path, s.smooth((b - .12 * m) / .4), hue(.7), .0016)
        for m, (a, k) in enumerate(spots):
            g = .135 * w * s.back((b + .15 - .12 * m) / .35)
            if g <= 0: continue
            canvas.drawRRect(y._round((X(a) - g, Y(k) - g, X(a) + g, Y(k) + g), .3 * g), paint(hue(.36))); canvas.drawRRect(y._round((X(a) - g, Y(k) - g, X(a) + g, Y(k) + g), .3 * g), paint(hue(.85), 1, .0011)); path = skia.Path(); ink = paint((1, 1, 1), .92, .0018); q = .45 * g
            if m == 0: path.addPoly([skia.Point(X(a) - .6 * q, Y(k) - q), skia.Point(X(a) + q, Y(k)), skia.Point(X(a) - .6 * q, Y(k) + q)], True); canvas.drawPath(path, paint((1, 1, 1), .92))
            elif m == 1: path.moveTo(X(a) - .4 * q, Y(k) - .8 * q); path.lineTo(X(a) - 1.1 * q, Y(k)); path.lineTo(X(a) - .4 * q, Y(k) + .8 * q); path.moveTo(X(a) + .4 * q, Y(k) - .8 * q); path.lineTo(X(a) + 1.1 * q, Y(k)); path.lineTo(X(a) + .4 * q, Y(k) + .8 * q); canvas.drawPath(path, ink)
            elif m == 2: [canvas.drawLine(X(a) + e * q, Y(k) - f * q, X(a) + e * q, Y(k) + f * q, ink) for e, f in ((-1, .4), (-.5, .9), (0, .6), (.5, 1), (1, .4))]
            elif m == 3: canvas.drawRRect(y._round((X(a) - q, Y(k) - q, X(a) + q, Y(k) + q), .2 * q), ink); canvas.drawLine(X(a) - .5 * q, Y(k), X(a) + .5 * q, Y(k), ink)
            else: path.moveTo(X(a) - .9 * q, Y(k)); path.lineTo(X(a) - .2 * q, Y(k) + .7 * q); path.lineTo(X(a) + q, Y(k) - .7 * q); canvas.drawPath(path, ink)
    elif kind == 'timeline':
        for m in range(17): line(m / 16, .225, m / 16, .250 if m % 4 == 0 else .238, .45)
        rows_ = (((-.1, .34, .9), (.37, .72, .55), (.75, 1.1, .9)), ((.10, .50, .7), (.53, 1.1, .95)), ((-.1, .22, .95), (.25, .60, .6), (.63, .90, .85)), ((.14, .66, .5), (.69, 1.1, .8)))
        for m, row in enumerate(rows_): k = .315 + .078 * m; [bar(a, k, a + (c - a) * s.far_out((b + .1 - .05 * (m + e)) / .5), .115, q) for e, (a, c, q) in enumerate(row)]; line(0, k + .038, 1, k + .038, .18, .0008)
        [line(.02 + .016 * m, .665 - g, .02 + .016 * m, .665 + g, .8, .0010) for m in range(61) for g in [.030 * abs(math.sin(1.3 * m) * math.sin(.31 * m + 1)) * grow + .002]]; u = .18 + .44 * s.smooth(b / 1.8); line(u, .235, u, .735, 1, .0016); canvas.drawCircle(X(u), Y(.235), 2.6 * z, paint(hue(1)))
    elif kind == 'type':
        canvas.drawRRect(y._round((X(.09), Y(.24), X(.91), Y(.53)), .006), paint(hue(.30))); canvas.drawRRect(y._round((X(.09), Y(.24), X(.91), Y(.53)), .006), paint(hue(.8), 1, .0011)); y.say(canvas, 'Aa', X(.5), Y(.445), .44 * w, (1, 1, 1), (b + .1) / .4); [canvas.drawRect(skia.Rect.MakeLTRB(X(a) - z, Y(k) - z, X(a) + z, Y(k) + z), paint((1, 1, 1))) for a in (.09, .91) for k in (.24, .53)]
        [canvas.drawCircle(X(.17 + .22 * m), Y(.605), .070 * w * s.back((b - .2 - .06 * m) / .3), paint(hue(q))) for m, q in enumerate((1, .75, .5, .3)) if b > .2 + .06 * m]; bar(.09, .70, .09 + .82 * grow, .06, .8); bar(.09, .74, .09 + .55 * grow, .045, .4)
    else:
        for m in range(4): k = .27 + .055 * m; line(.08, k, .92, k, .22, .0008)
        path = skia.Path(); path.moveTo(X(.08), Y(.44)); path.cubicTo(X(.45), Y(.44), X(.40), Y(.25), X(.92), Y(.25)); y.run(canvas, path, s.smooth(b / .8), hue(1), .0026); line(.08, .44, .45, .44, .7); line(.92, .25, .44, .25, .7); [canvas.drawCircle(X(a), Y(k), 2.4 * z, paint((1, 1, 1))) for a, k in ((.08, .44), (.45, .44), (.44, .25), (.92, .25))]
        for m, spots in enumerate(((.12, .46, .84), (.26, .62), (.12, .38, .72))):
            k = .55 + .075 * m; bar(.06, k, .06 + .88 * s.far_out((b - .08 * m) / .5), .075, .5 - .08 * m)
            for a in spots: q = 3.4 * z; path = skia.Path(); path.addPoly([skia.Point(X(a), Y(k) - q), skia.Point(X(a) + q, Y(k)), skia.Point(X(a), Y(k) + q), skia.Point(X(a) - q, Y(k))], True); canvas.drawPath(path, paint((1, 1, 1), s.clamp((b - .3 - .08 * m) / .2)))
    canvas.drawRect(skia.Rect.MakeLTRB(x0, Y(.74), x1, y1), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, Y(.74)), (0, Y(.88))], [y._c((.012, .018, .030), 0), y._c((.012, .018, .030), .94)]))); canvas.restore()


def deck(canvas, p, t, a, r, footage):
    """Dark tall cards on white. Each lights up when it is said; a bracket below says what belongs together."""
    import skia
    y.paper(canvas, r); k = 1 + .008 * a; canvas.translate(.5, .5 * r); canvas.scale(k, k); canvas.translate(-.5, -.5 * r); items = p['items']; last = items[-1]['start']
    for n, v in enumerate(items):
        on = s.smooth((t - v['start']) / .30); x0, y0, x1, y1 = v['box']; wide = x1 - x0
        def face(v=v, n=n, on=on, x0=x0, y0=y0, x1=x1, y1=y1, wide=wide):
            canvas.drawRRect(y._round((x0 - .004, y0 + .004, x1 + .004, y1 + .012), .012), skia.Paint(Color=y._c((0, .02, .06), .42), MaskFilter=y._blur(.013))); canvas.drawRRect(y._round(v['box'], .010), skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [y._c(NIGHT), y._c(y._mix((.13, .14, .16), (.035, .105, .26), on)), y._c((.012, .018, .030))], [0, .52, 1])))
            if not v['picture']: art(canvas, v, n, on, t - v['start'])
            for m in range(5 if v['picture'] else 0): part = (.78, .52, .66, .40, .72)[(m + 2 * n) % 5]; canvas.drawRRect(y._round((x0 + .12 * wide, y0 + (.30 + .085 * m) * (y1 - y0), x0 + (.12 + .76 * part) * wide, y0 + (.30 + .085 * m) * (y1 - y0) + .0055), .0027), paint(y._mix((.42, .44, .48), y.SKY, on), .34 if v['picture'] else .60))
            if v['picture']: z = .86 * wide; mid = y0 + .50 * (y1 - y0); y.picture(canvas, v['picture'], (x0 + .07 * wide, mid - z / 2, x1 - .07 * wide, mid + z / 2), a=.45 + .55 * on, corner=.007, k=.84 if str(v['picture']).endswith('_3d.png') else 1)
            canvas.drawRRect(y._round(v['box'], .010), paint(y._mix((.30, .32, .36), y.SKY, on), 1, .0014 + .0010 * on)); y.say(canvas, f'{n + 1:02d}', x0 + .10 * wide, y0 + .036, .0240, (1, 1, 1), 1, align=-1); em = .0205; text = rows(v['text'], em, .84 * wide, 'swissbold', 3); em = min(fit(line, em, .84 * wide, 'swissbold') for line in text); [y.say(canvas, line, x0 + .10 * wide, y1 - .016 - 1.16 * em * (len(text) - 1 - m), em, y._mix((.62, .64, .68), (1, 1, 1), on), 1, 'swissbold', -1) for m, line in enumerate(text)]
        y.grown(canvas, v['box'], (a - .07 * n) / .42, face); p['done'] and mark(canvas, x1 - .003, y0 + .003, .0095, (t - last - .35 - .07 * n) / .3, OK)
    for n, (label, x0, x1, start) in enumerate(p['groups']):
        low = items[0]['box'][3] + .014; path = skia.Path(); path.moveTo(x0 + .004, low); path.lineTo(x0 + .004, low + .013); path.lineTo(x1 - .004, low + .013); path.lineTo(x1 - .004, low); y.run(canvas, path, s.smooth((t - start) / .45), y.BLUE if not n else OK, .0020); mid = (x0 + x1) / 2; label and y.grown(canvas, (mid - .08, low, mid + .08, low + .05), (t - start - .25) / .35, lambda n=n, label=label, mid=mid: pill(canvas, mid, low + .036, label, .0165, (1, 1, 1), y.BLUE if not n else OK, edge=y.BLUE if not n else OK, shade=.05))
    if p['number']: b = t - last - .4; y.say(canvas, counted(p['number'], b / .8), .5, r - .072, .066, y.INK, b / .3, 'swissbold'); p['note'] and y.say(canvas, p['note'], .5, r - .038, fit(p['note'], .0215, .6), y.SOFT, (b - .15) / .3)


def counted(text, q):
    """"₹3,500" on its way up from nothing; signs and commas stay where they are."""
    m = re.search(r'\d[\d,]*', text)
    if not m or q >= 1: return text
    whole = m[0]; now = round(int(whole.replace(',', '')) * s.out(s.clamp(q))); done = f'{now:,}' if ',' in whole else str(now).zfill(len(whole) if whole[0] == '0' else 1); return text[:m.start()] + done + text[m.end():]


def rules(canvas, p, t, a, r, footage):
    y.paper(canvas, r); p['title'] and heading(canvas, p['title'], .064, a)
    for n, v in enumerate(p['items']):
        b = t - v['start']; x0, y0, x1, y1 = v['box']; bad = v['tone'] == 'bad'; chips = v.get('chips') or []
        def face(v=v, n=n, b=b, x0=x0, y0=y0, x1=x1, y1=y1, bad=bad, chips=chips):
            y.card(canvas, v['box'], .014, shade=.10); canvas.drawCircle(x0 + .034, y0 + .040, .0165, paint(RED if bad else y.BLUE)); y.say(canvas, str(n + 1), x0 + .034, y0 + .0480, .0225, (1, 1, 1), 1, 'swissbold'); y.say(canvas, v['text'], x0 + .062, y0 + (.038 if v['note'] else .048), fit(v['text'], .0270, x1 - x0 - .085, 'swissbold'), y.INK, 1, 'swissbold', -1); v['note'] and y.say(canvas, v['note'], x0 + .062, y0 + .060, fit(v['note'], .0165, x1 - x0 - .085), y.SOFT, 1, align=-1)
            cut = x0 + (.52 if chips else 1) * (x1 - x0); shown(canvas, v, (x0 + .034, y0 + .088, cut - (.012 if chips else .034), y1 - .028), seed=n)
            for m, text in enumerate(chips[:4]): at = y0 + .118 + .050 * m; q = (b - .5 - .28 * m) / .32; mid = cut + (x1 - cut) / 2 - .008; y.grown(canvas, (mid - .08, at - .02, mid + .08, at + .02), q, lambda text=text, at=at, mid=mid: pill(canvas, mid, at, text, fit(text, .0165, x1 - cut - .045, 'swissbold'), y._mix((1, 1, 1), y.SKY, .22), y.BLUE, shade=0))
        y.grown(canvas, v['box'], b / .45, face)
    if p['never']: b = t - min(p['end'] - 1, p['items'][-1]['start'] + 1.6); at = r - .052; wide = s.width(p['never'], 'swissbold') * .018 + .062; box = (.5 - wide / 2, at - .019, .5 + wide / 2, at + .019); y.grown(canvas, box, b / .35, lambda: (y.card(canvas, box, .019, (1, .95, .945), edge=RED, shade=.05, line=.0015), mark(canvas, box[0] + .020, at, .0085, 1, RED, True), y.say(canvas, p['never'], box[0] + .037, at + .0063, .018, RED, 1, 'swissbold', -1)))


def track(canvas, p, t, a, r, footage):
    """A cutting table: his shot above the words, one block per thing, a playhead that runs."""
    import skia
    y.paper(canvas, r); k = 1 + .008 * a; canvas.translate(.5, .5 * r); canvas.scale(k, k); canvas.translate(-.5, -.5 * r); x0, y0, x1, y1 = p['box']; items = p['items']; left = x0 + .105; room = x1 - .022 - left; n = len(items); start, end = p['start'], p['end']; at = left + room * s.clamp((t - start - .3) / max(.5, end - start - .5))
    def face():
        y.card(canvas, p['box'], .014, shade=.18); y.say(canvas, p['title'] or 'Timeline', x0 + .022, y0 + .034, .0205, y.INK, 1, 'swissbold', -1)
        for m in range(9): u = left + room * m / 8; canvas.drawLine(u, y0 + .056, u, y0 + .064, paint((.62, .65, .70), 1, .0011)); m < 8 and y.say(canvas, f'00:{m:02d}', u + .003, y0 + .052, .0115, y.SOFT, 1, align=-1)
        for m, (name, tall) in enumerate((('Text', .034), ('Pictures', .034), ('Video', .066), ('Sound', .034))):
            top = y0 + .076 + (0, .042, .084, .158)[m]; canvas.drawRRect(y._round((left, top, left + room, top + tall), .005), paint((.95, .957, .97))); y.say(canvas, name, x0 + .022, top + tall / 2 + .005, .0145, y.SOFT, 1, 'swiss', -1)
        top = y0 + .160; wide = room / 6; [crop(canvas, footage, (left + m * wide + .001, top, left + (m + 1) * wide - .001, top + .066), p['head'][0], .004) for m in range(6)]
        for m in range(110): u = left + room * (m + .5) / 110; h = .0025 + .012 * abs(math.sin(m * .9) * math.sin(m * .31 + 1)); canvas.drawLine(u, y0 + .251 - h, u, y0 + .251 + h, paint(y.BLUE if u < at else (.72, .77, .86), 1, .0017))
        for m, v in enumerate(items):
            b = t - v['start']; w = room / n; u = left + m * w; q = s.far_out(b / .4)
            if b <= 0: continue
            e = .30 + .70 * q; canvas.drawRRect(y._round((u + .003, y0 + .076, u + .003 + (w - .006) * e, y0 + .110), .005), paint(RED if v['tone'] == 'bad' else y.BLUE, q)); y.say(canvas, v['text'], u + .012, y0 + .0985, fit(v['text'], .0165, w - .024, 'swissbold'), (1, 1, 1), (b - .12) / .3, 'swissbold', -1); canvas.drawRRect(y._round((u + .003 + .18 * w, y0 + .118, u + .003 + .18 * w + (.72 * w) * e, y0 + .152), .005), paint(y.SKY, .42 * q)); v['picture'] and y.picture(canvas, v['picture'], (u + .18 * w + .008, y0 + .121, u + .18 * w + .040, y0 + .149), a=q, corner=.003)
        canvas.drawLine(at, y0 + .060, at, y1 - .016, paint(y.INK, 1, .0018)); canvas.drawRRect(y._round((at - .006, y0 + .052, at + .006, y0 + .068), .003), paint(y.INK))
    y.grown(canvas, p['box'], a / .45, face)


def files(canvas, p, t, a, r, footage):
    """A window with folders; each opens to full size when it is named, what is inside stands below."""
    import skia
    y.paper(canvas, r); x0, y0, x1, y1 = p['box']; items = p['items']; n = len(items); left = x0 + .175; room = x1 - .02 - left; wide = room / max(3, n); now = max([m for m, v in enumerate(items) if t >= v['start']], default=-1)
    def folder(x, at, z, on):
        path = skia.Path(); path.addRRect(y._round((x - z, at - .62 * z, x + z, at + .72 * z), .12 * z)); path.addRRect(y._round((x - z, at - .84 * z, x - .10 * z, at - .30 * z), .14 * z)); canvas.drawPath(path, paint(y._mix((.62, .80, .98), (.16, .48, .93), on))); canvas.drawRRect(y._round((x - .92 * z, at - .52 * z, x + .92 * z, at), .08 * z), paint((1, 1, 1), .85)); canvas.drawRRect(y._round((x - z, at - .36 * z, x + z, at + .72 * z), .12 * z), paint(y._mix((.70, .85, .99), (.29, .61, .98), on)))
    def face():
        y.card(canvas, p['box'], .014, shade=.20); canvas.save(); canvas.clipRRect(y._round(p['box'], .014), skia.ClipOp.kIntersect, True); canvas.drawRect(skia.Rect.MakeLTRB(x0, y0, x0 + .155, y1), paint((.945, .950, .960))); canvas.restore(); lights(canvas, x0 + .020, y0 + .022, .0052); y.say(canvas, p['title'] or 'Folder', left, y0 + .030, .0205, y.INK, 1, 'swissbold', -1)
        for m in range(7): canvas.drawCircle(x0 + .025, y0 + .070 + .034 * m, .0052, paint(y.BLUE, .55 if m == 1 else .22)); canvas.drawRRect(y._round((x0 + .038, y0 + .066 + .034 * m, x0 + .038 + (.074, .056, .090, .064, .082, .050, .070)[m], y0 + .074 + .034 * m), .004), paint((.60, .64, .70), .42))
        for m, v in enumerate(items):
            b = t - v['start']; on = s.smooth(b / .30); x = left + wide * (m + .5); at = y0 + .120; z = .026 + .024 * s.back(s.clamp(b / .38)) if b > 0 else .026
            if m == now: canvas.drawRRect(y._round((x - .064, at - .060, x + .064, at + .056), .008), paint((.25, .30, .38), .12 * on))
            folder(x, at, z, .35 + .65 * on)
            if v['picture'] and b > 0: y.picture(canvas, v['picture'], (x - .024, at - .012, x + .024, at + .030), a=on, corner=.004)
            y.say(canvas, v['text'], x, at + .078, fit(v['text'], .0185, wide - .014, 'swissbold'), y.INK, b / .3, 'swissbold'); inside = v.get('chips') or ([v['note']] if v['note'] else [])
            em = min([.0165, *(fit(text, .0165, wide - .038) for text in inside[:4])]); x1 = x - max([0, *(s.width(text, 'swiss') * em for text in inside[:4])]) / 2 + .005
            for i, text in enumerate(inside[:4]): q = (b - .35 - .25 * i) / .3; q > 0 and canvas.drawCircle(x1 - .009, at + .102 + .026 * i, .0026, paint(y.BLUE, s.clamp(q))); y.say(canvas, text, x1, at + .108 + .026 * i, em, y.SOFT, q, align=-1)
    y.grown(canvas, p['box'], a / .45, face)


def versions(canvas, p, t, a, r, footage):
    """v1 in grey, notes, v2, notes, v3 in colour with a blue frame."""
    import skia
    y.paper(canvas, r); p['title'] and heading(canvas, p['title'], .072, a); items = p['items']; n = len(items)
    for v, w in zip(items, items[1:]):
        x0, x1 = v['box'][2], w['box'][0]; mid = (v['box'][1] + v['box'][3]) / 2; b = t - w['start'] + .42; path = skia.Path(); path.moveTo(x0 + .006, mid); path.lineTo(x1 - .008, mid); y.run(canvas, path, s.smooth(b / .40), y.BLUE, .0022, .009); c = (x0 + x1) / 2; box = (c - .030, mid - .042, c + .030, mid + .042)
        y.grown(canvas, box, (b - .10) / .3, lambda box=box: (y.card(canvas, box, .007), [(canvas.drawCircle(box[0] + .010, box[1] + .018 + .016 * m, .0025, paint(y.BLUE)), canvas.drawLine(box[0] + .018, box[1] + .018 + .016 * m, box[0] + (.050, .042, .048, .036)[m], box[1] + .018 + .016 * m, paint((.62, .66, .73), 1, .0025))) for m in range(4)]))
    for m, v in enumerate(items):
        b = t - v['start']; x0, y0, x1, y1 = v['box']; last = m == n - 1 and n > 1; inner = (x0 + .005, y0 + .005, x1 - .005, y1 - .005)
        def face(v=v, m=m, last=last, inner=inner, x0=x0, y0=y0, x1=x1):
            y.card(canvas, v['box'], .010, shade=.22)
            if v['picture']: canvas.saveLayer(None, skia.Paint(ColorFilter=skia.ColorFilters.Matrix([.3, .59, .11, 0, 0] * 3 + [0, 0, 0, 1, 0]))) if not m and n > 1 else canvas.save(); y.picture(canvas, v['picture'], inner, corner=.007); canvas.restore()
            else: crop(canvas, footage, inner, p['head'][0], .007, grey=(1 - m / max(1, n - 1)) if n > 1 else 0)
            last and canvas.drawRRect(y._round(v['box'], .010), paint(y.BLUE, 1, .0032)); pill(canvas, x0 + .013, y0 + .024, f'v{m + 1}', .0135, y.BLUE if last else (.05, .06, .09), (1, 1, 1), shade=.1, left=True); last and mark(canvas, x1 - .004, y0 + .004, .0100, (b - .45) / .3)
        y.grown(canvas, v['box'], b / .42, face); y.say(canvas, v['text'], (x0 + x1) / 2, y1 + .030, fit(v['text'], .0195, x1 - x0 + .05, 'swissbold'), RED if v['tone'] == 'bad' else y.INK, (b - .15) / .3, 'swissbold')


def phones(canvas, p, t, a, r, footage):
    import skia
    y.paper(canvas, r); p['title'] and heading(canvas, p['title'], .052, a, .024); k = 1 + .006 * a; canvas.translate(.5, .6 * r); canvas.scale(k, k); canvas.translate(-.5, -.6 * r)
    for m, v in enumerate(p['items']):
        b = t - v['start']; x0, y0, x1, y1 = v['box']; screen = (x0 + .006, y0 + .006, x1 - .006, y1 - .006)
        def face(v=v, m=m, x0=x0, y0=y0, x1=x1, y1=y1, screen=screen):
            y.card(canvas, v['box'], .027, (.02, .02, .025), edge=(.42, .44, .48), shade=.34, line=.0018); canvas.save(); canvas.clipRRect(y._round(screen, .021), skia.ClipOp.kIntersect, True); canvas.drawRect(skia.Rect.MakeLTRB(*screen), paint((1, 1, 1)))
            if v['picture']: y.picture(canvas, v['picture'], (screen[0] + .008, screen[1] + .06, screen[2] - .008, screen[3] - .06), corner=.006)
            else: crop(canvas, footage, screen, p['head'][0])
            canvas.restore(); mid = (x0 + x1) / 2; canvas.drawRRect(y._round((mid - .024, y0 + .013, mid + .024, y0 + .025), .006), paint((.02, .02, .025)))
        y.grown(canvas, v['box'], b / .5, face); text = v['text']; q = (b - .3) / .35; at = y1 - .034; y.grown(canvas, (x0, at - .02, x1, at + .02), q, lambda text=text, x0=x0, x1=x1, at=at: pill(canvas, (x0 + x1) / 2, at, text, fit(text, .0165, x1 - x0 - .050, 'swissbold'), y.BLUE, (1, 1, 1), shade=.3))


def clock(canvas, p, t, a, r, footage):
    """A white card with one number; it runs up in time blocks when it is a time."""
    y.paper(canvas, r, .7 * s.smooth(a / .5), t); parts = p['number'].split(':') if re.fullmatch(r'\d+(:\d+)+', p['number']) else [p['number']]; em = .092; gap = .060; q = (t - p['go']) / .9; down = p['begin'] and q < 1; seen = [re.sub(r'\d[\d,]*', f"{round(p['begin'] * (1 - s.smooth(s.clamp(q)))):,}", v) for v in parts] if down else [counted(v, q) for v in parts]; wide = [s.width(u if down else v, 'swissbold') * em for u, v in zip(seen, parts)]; whole = sum(wide) + gap * (len(parts) - 1); em *= min(1, .74 / whole); k = min(1, .74 / whole); first = s.width(re.sub(r'\d[\d,]*', f"{p['begin']:,}", p['number']), 'swissbold') * em if p['begin'] else 0; half = max(.20, max(first, whole * k) / 2 + .065); box = (.5 - half, .5 * r - .115, .5 + half, .5 * r + .115)
    def face():
        y.card(canvas, box, .018, shade=.16); p['label'] and y.say(canvas, p['label'], .5, box[1] + .040, fit(p['label'], .0205, box[2] - box[0] - .05), y.INK, 1); p['note'] and y.say(canvas, p['note'], .5, box[3] - .030, fit(p['note'], .0235, box[2] - box[0] - .05), y.INK, (t - p['go'] - .7) / .3 if p['begin'] else 1); x = .5 - whole * k / 2
        for m, (v, w) in enumerate(zip(seen, wide)):
            mid = x + w * k / 2; y.say(canvas, v, mid, .5 * r + .33 * em + (.004 if p['label'] else 0), em, y.BLUE if not m else y.INK, 1, 'swissbold'); x += (w + gap) * k
            if m < len(parts) - 1: [canvas.drawCircle(x - gap * k / 2, .5 * r + d, .0035, paint((.72, .75, .80))) for d in (-.012, .012)]
    y.grown(canvas, box, a / .42, face)


def gallery(canvas, p, t, a, r, footage):
    y.paper(canvas, r); k = 1.02 - .006 * min(a, 6); canvas.translate(.5, .5 * r); canvas.scale(k, k); canvas.translate(-.5, -.5 * r)
    if p.get('icon'): q = s.clamp(a / .55); z = .032 * max(.02, s.back(q)); canvas.save(); canvas.translate(.5, .045); canvas.rotate(-150 * (1 - s.far_out(q))); y.picture(canvas, p['icon'], (-z, -z, z, z), a=q * 5); canvas.restore()
    for word, x, at, start in p['told']: chosen = p['chief'] and word.strip('.,!?').lower() == str(p['chief']).lower(); b = (t - start) / .34; y.say(canvas, word, x, at, .036, y._mix((.66, .69, .75), y.BLUE if chosen else y.INK, s.smooth(b * .8)), b)
    for n, v in enumerate(p['items']):
        b = t - v['start']; x0, y0, x1, y1 = v['box']
        def face(v=v, n=n, x0=x0, y0=y0, x1=x1, y1=y1): y.card(canvas, v['box'], .010, (.03, .04, .06), edge=(1, 1, 1), shade=.40, line=.0030); shown(canvas, v, (x0 + .003, y0 + .003, x1 - .003, y1 - .040), seed=n); y.say(canvas, v['text'], (x0 + x1) / 2, y1 - .015, fit(v['text'], .0175, x1 - x0 - .018, 'swissbold'), (1, 1, 1), 1, 'swissbold')
        y.grown(canvas, v['box'], b / .45, face)


def drop(canvas, p, t, a, r, footage):
    import skia
    y.paper(canvas, r); q = s.smooth(a / .60); back = s.smooth((p['end'] - t) / .30); q = min(q, back); full = (0, 0, 1, r); me = tuple(u + (v - u) * q for u, v in zip(full, p['me'])); x0, y0, x1, y1 = p['box']; items = p['items']; field = (x0 + .035, .5 * r - .068, x1 - .035, .5 * r + .092); near = any(0 < t - v['start'] < .5 for v in items)
    def face():
        y.card(canvas, p['box'], .014, shade=.20); lights(canvas, x0 + .018, y0 + .018); em = fit(p['title'], .0285, .30, 'swissbold'); half = s.width(p['title'], 'swissbold') * em / 2; more = .022 if p.get('icon') else 0; p['title'] and y.say(canvas, p['title'], (x0 + x1) / 2 + more, y0 + .058, em, y.INK, 1, 'swissbold'); p.get('icon') and y.picture(canvas, p['icon'], ((x0 + x1) / 2 - half - more, y0 + .032, (x0 + x1) / 2 - half - more + .034, y0 + .066)); y.card(canvas, field, .012, (.975, .982, .995), edge=y.BLUE if near else (.84, .87, .92), shade=0, line=.0024 if near else .0012)
    q > .3 and y.grown(canvas, p['box'], (a - .30) / .42, face); y.card(canvas, me, .012 * q, shade=.30 * q, edge=None); crop(canvas, footage, me, .5, .012 * q); q > .8 and canvas.drawRRect(y._round(tuple(u + d for u, d in zip(me, (-.004, -.004, .004, .004))), .015), paint(y.BLUE, (q - .8) / .2, .0026)); hand = None
    for n, v in enumerate(items):
        b = t - v['start']; bx = v['box']; from_ = (me[0] + .55 * (me[2] - me[0]), .5 * r); to = ((bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2)
        if b < -.30: continue
        go = s.smooth((b + .05) / .50); x, at = from_[0] + (to[0] - from_[0]) * go, from_[1] + (to[1] - from_[1]) * go - .045 * math.sin(math.pi * go); z = 1 + .16 * math.sin(math.pi * go); w, h = (bx[2] - bx[0]) / 2, (bx[3] - bx[1]) / 2
        canvas.save(); canvas.translate(x, at); canvas.rotate(-7 * math.sin(math.pi * go)); canvas.scale(z, z); y.grown(canvas, (-w, -h, w, h), (b + .30) / .28, lambda v=v, w=w, h=h, n=n: (y.card(canvas, (-w, -h, w, h), .008, shade=.32), shown(canvas, v, (-w + .004, -h + .004, w - .004, h - .026), seed=n), y.say(canvas, v['text'], 0, h - .0085, fit(v['text'], .0150, 2 * w - .010, 'swissbold'), y.INK, 1, 'swissbold'))); canvas.restore()
        if b < .75: hand = (x + .016, at + .012, 1 if b < .45 else 0)
    if hand and q > .9: cursor(canvas, *hand[:2], .026, hand[2])


PAGE = dict(drop=drop, half=half, window=window, check=check, flow=flow, deck=deck, rules=rules, track=track, files=files, versions=versions, phones=phones, clock=clock, gallery=gallery)
TOP = dict(bar=bar, foot=foot, stack=stack, panel=panel, button=button)
