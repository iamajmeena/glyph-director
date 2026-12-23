"""Pictures of YouTube Edit for the last part of a long video: how things should move, what is learnt, what runs out, what stays, and the goodbye.
moves: two bad ways to animate are shown moving and crossed out, the camera goes on to two good ones (a drag, a morph). learn: a notes file fills up, then the camera flies along a rising row of videos from the first to the tenth.
tidy: a cutting table in a mess falls into order. credits: a ring runs empty, two sources are plugged in and it fills again. accounts: an account runs out and is swapped, the computer below with everything on it stays. outro: his shot becomes a card beside the next video.
The seconds of single events come from "cues" of the wish."""
import math
from . import space as s
from . import youtube_paint as y
from . import youtube_more as m
from . import youtube_world as w
from . import youtube_deep as d

PAGES = ('tidy', 'moves', 'learn', 'credits', 'accounts', 'outro')
MOST = {'tidy': 2, 'moves': 4, 'learn': 6, 'credits': 3, 'accounts': 3, 'outro': 2}
SOUNDS = {p: 'cover' for p in PAGES}
GREY, SLOT = (.62, .66, .74), (.925, .94, .965)


def plan(part, p, items, words, wish, start, end, r):
    items = items[:MOST[part]]; cues = wish.get('cues') or {}; cue = lambda name, other: cues.get(name, other); p.update(items=items, cues=cues, title=wish.get('title') or '', icon=wish.get('icon'), text=wish.get('text') or '', told=[], notes=wish.get('notes') or []); long = end - start
    if part == 'moves':
        p['at'] = [cue('one', start + .1), cue('two', start + .16 * long), cue('no', start + .34 * long), cue('three', start + .58 * long), cue('four', start + .74 * long)]; p['go'] = max(p['at'][2] + .9, p['at'][3] - 1.0); p['fast'] = [(p['go'], p['go'] + .95)]
        a, b, no, c, e = p['at']; p['beats'] = [(start, 'spin'), (a, 'pop'), (b, 'wipe'), (no, 'click'), (no + .14, 'click'), (p['go'], 'spin'), (c + .25, 'spin'), (c + .85, 'click'), (e + .2, 'draw'), (e + .9, 'pop')]
    elif part == 'learn':
        n = len(p['notes']) or 1; first = cue('first', start + .45 * long); p['write'] = [cue('note%d' % (k + 1), start + .5 + (first - start - 1.2) * k / n) for k in range(n)]; p['first'], p['tenth'] = first, cue('tenth', start + .75 * long); p['fast'] = [(start, start + .5), (first - .5, first + .55), (p['tenth'] - 1.0, p['tenth'] + .45)]
        p['beats'] = [(start, 'spin')] + [(at + .1 * k, 'keys') for at in p['write'] for k in range(4)] + [(first - .45, 'wipe'), (first + .35, 'click'), (p['tenth'] - .95, 'spin'), (p['tenth'] + .30, 'ping')]
    elif part == 'credits':
        p['empty'], p['one'], p['two'], p['full'] = cue('empty', start + .3 * long), cue('one', start + .45 * long), cue('two', start + .75 * long), cue('full', start + .82 * long); p['fast'] = [(p['one'] - .5, p['one'] + .5)]; p['beats'] = [(start, 'spin'), (p['empty'], 'click'), (p['one'] - .4, 'spin'), (p['one'], 'pop'), (p['two'], 'pop'), (p['one'] + .5, 'click'), (p['full'], 'draw')]
    elif part == 'accounts':
        p['base'], p['empty'], p['out'], p['into'] = cue('base', start + .15 * long), cue('empty', start + .4 * long), cue('out', start + .5 * long), cue('into', start + .55 * long); p['last'] = cue('again', start + .85 * long); p['fast'] = [(start, start + .5), (p['into'] - .5, p['into'] + .5), (p['last'], p['last'] + .8)]
        p['beats'] = [(start + .09 * k, 'tick') for k in range(5)] + [(p['base'], 'spin'), (p['base'] + .55, 'thud'), (p['empty'], 'click'), (p['out'], 'click'), (p['into'] - .45, 'spin'), (p['into'] + .2, 'pop'), (p['last'], 'spin'), (p['last'] + .5, 'ping')] + [(v['start'], 'pop') for v in items]
    elif part == 'tidy':
        p['bad'], p['good'] = cue('bad', start + .3 * long), cue('good', start + .55 * long); p['fast'] = [(p['good'] - .1, p['good'] + 1.0)]; p['beats'] = [(start, 'spin')] + [(start + .12 + .07 * k, 'tick') for k in range(6)] + [(p['bad'], 'click'), (p['good'] - .05, 'spin'), (p['good'] + .45, 'click'), (p['good'] + .7, 'click'), (p['good'] + 1.05, 'ping')]
    elif part == 'outro': p['card'] = cue('card', start); p['joins'] = True; p['fast'] = [(p['card'], p['card'] + .9)]; p['beats'] = [(p['card'], 'spin')] + [(p['card'] + .55, 'pop'), (p['card'] + .95, 'pop'), (cue('press', start + .75 * long), 'click')]
    return p


# ---- moves --------------------------------------------------------------------------------------------------------------------------

def _stage(canvas, box, name, q, verdict, t, bad, work):
    """A small viewer in which one way of moving plays over and over; its name below."""
    import skia
    if q <= 0: return
    x0, y0, x1, y1 = box; on = s.smooth((t - verdict) / .25); seen = s.clamp(q * 2.5); rise = .03 * (1 - s.far_out(q)); tone = m.RED if bad else m.OK
    canvas.save(); canvas.translate(0, rise); canvas.drawRRect(y._round((x0 - .004, y0 + .006, x1 + .002, y1 + .016), .018), skia.Paint(Color=y._c((.05, .08, .16), .24 * seen), MaskFilter=y._blur(.014))); canvas.drawRRect(y._round(box, .018), m.paint((1, 1, 1), seen)); canvas.save(); canvas.clipRRect(y._round(box, .018), skia.ClipOp.kIntersect, True)
    if bad and on > 0: canvas.saveLayer(skia.Rect.MakeLTRB(*box), skia.Paint(Alphaf=1 - .72 * on))
    else: canvas.saveLayer(skia.Rect.MakeLTRB(*box), skia.Paint(Alphaf=seen))
    work(canvas, box); canvas.restore(); canvas.restore(); canvas.drawRRect(y._round(box, .018), m.paint(y._mix((.82, .86, .92), tone, on), seen, .0014 + .0022 * on)); w.sign(canvas, (x0 + x1) / 2, y1 + .044, name, None, s.clamp((q - .3) / .7), .0270, tone if on > .5 else (1, 1, 1), (1, 1, 1) if on > .5 else y.INK); m.mark(canvas, x1 - .004, y0 + .004, .021, (t - verdict) / .28, tone, bad); canvas.restore()


def _pop(canvas, box, b):
    x, at = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2; b %= 1.05; z = 0 if b < .10 else s.back((b - .10) / .22) * (1 + .20 * math.exp(-7 * (b - .10)) * math.sin(34 * (b - .10))); z *= 1 - s.smooth((b - .88) / .12); k = .060 * max(.001, z)
    canvas.drawRRect(y._round((x - 1.75 * k, at - k, x + 1.75 * k, at + k), .30 * k), m.paint((.98, .74, .16))); y.say(canvas, 'POP!', x, at + .36 * k, 1.02 * k, (.12, .08, 0), 1, 'black')
    for n in range(8): a = math.pi * n / 4 + .2; e = s.clamp((b - .20) / .3); 0 < e < 1 and canvas.drawLine(x + (.12 + .03 * e) * math.cos(a), at + (.075 + .03 * e) * math.sin(a), x + (.14 + .04 * e) * math.cos(a), at + (.09 + .04 * e) * math.sin(a), m.paint((.98, .74, .16), 1 - e, .0040))


def _slash(canvas, box, b):
    import skia
    x0, y0, x1, y1 = box; x, at = (x0 + x1) / 2, (y0 + y1) / 2; b %= 1.05; q = s.far_out(b / .22); gone = s.smooth((b - .85) / .15); shake = .010 * math.exp(-9 * b) * math.sin(90 * b)
    for half in (0, 1):
        canvas.save(); path = skia.Path(); cut = [(x0, y1 - .02), (x1, y0 + .02)]; path.addPoly([skia.Point(*v) for v in (cut + ([(x1, y1), (x0, y1)] if half else [(x1, y0), (x0, y0)]))], True); canvas.clipPath(path, skia.ClipOp.kIntersect, True); u = (.030 if half else -.030) * (1 - q) + shake; y.say(canvas, 'SLASH', x + u * 3, at + .030 + u, .085, (.86, .16, .18), 1 - gone, 'black'); canvas.restore()
    e = s.clamp(b / .30); e < 1 and canvas.drawLine(x0, y1 - .02, x0 + (x1 - x0) * min(1, 2 * e), y1 - .02 - (y1 - y0 - .04) * min(1, 2 * e), m.paint((1, .30, .30), 1 - e, .008))


def _drag(canvas, box, b):
    """A hand brings a card in and lays it into the gap; the others make room."""
    import skia
    x0, y0, x1, y1 = box; at = (y0 + y1) / 2; b %= 2.6; q = w.glide((b - .25) / .85); away = s.smooth((b - 2.25) / .3); gap = s.smooth((q - .35) / .5) * (1 - away); mid = (x0 + x1) / 2; z, h = .044, .066
    for k, tone in ((-1, (.20, .48, .96)), (1, (.52, .36, .88))): u = mid + k * (.052 + .052 * gap); canvas.drawRRect(y._round((u - z, at - h, u + z, at + h), .010), m.paint(tone)); [canvas.drawRRect(y._round((u - .7 * z, at - .5 * h + .020 * j, u + (.7 if j else .2) * z, at - .5 * h + .020 * j + .006), .003), m.paint((1, 1, 1), .75)) for j in range(3)]
    canvas.drawRRect(y._round((mid - z, at - h, mid + z, at + h), .010), m.paint(y.SKY, .8 * gap * (1 - s.smooth((b - 1.05) / .1)), .0020)); u, k = x1 + .06 + (mid - x1 - .06) * q, y1 + .02 + (at - y1 - .02) * q; k += .22 * away; held = q < 1; turn = 7 * math.sin(math.pi * q)
    canvas.save(); canvas.translate(u, k); canvas.rotate(turn); held and canvas.drawRRect(y._round((-z, -h + .012, z, h + .016), .012), skia.Paint(Color=y._c((.05, .08, .16), .35), MaskFilter=y._blur(.010))); canvas.drawRRect(y._round((-z, -h, z, h), .010), m.paint((.13, .70, .48))); [canvas.drawRRect(y._round((-.7 * z, -.5 * h + .020 * j, (.7 if j else .2) * z, -.5 * h + .020 * j + .006), .003), m.paint((1, 1, 1), .85)) for j in range(3)]; canvas.restore()
    e = s.smooth((b - 1.25) / .5); m.cursor(canvas, u + .012 + .05 * e, k + .020 + .05 * e, .026, 1 if held else 0)


def _morph(canvas, box, b):
    """One and the same body: a dot, a button, a card with a picture and lines, a dot again."""
    import skia
    x, at = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2; shapes = ((.028, .028, .028, (.16, .42, .96)), (.094, .028, .028, (.16, .42, .96)), (.104, .080, .014, (1, 1, 1)), (.028, .028, .028, (.16, .42, .96))); b = (b % 3.0) / .92; n = min(2, int(b)); q = w.glide((b - n) / .62); a, c = shapes[n], shapes[n + 1]; wide, high, corner = (a[k] + (c[k] - a[k]) * q for k in range(3)); tone = y._mix(a[3], c[3], q)
    canvas.drawRRect(y._round((x - wide - .002, at - high + .004, x + wide, at + high + .009), corner), skia.Paint(Color=y._c((.05, .08, .16), .28), MaskFilter=y._blur(.010))); canvas.drawRRect(y._round((x - wide, at - high, x + wide, at + high), corner), m.paint(tone)); go = (1 - s.smooth(q / .4)) if n == 1 else s.smooth((q - .6) / .4) if n == 0 else 0; go > 0 and y.say(canvas, 'Subscribe', x, at + .0105, .0300, (1, 1, 1), go, 'swissbold')
    full = s.smooth((q - .55) / .45) if n == 1 else 1 - s.smooth(q / .35) if n == 2 else 0
    if full > 0: canvas.drawRRect(y._round((x - .092, at - .068, x + .092, at + .020), .008), m.paint((.80, .88, 1), full)); play = skia.Path(); play.addPoly([skia.Point(x - .012, at - .040), skia.Point(x + .018, at - .023), skia.Point(x - .012, at - .006)], True); canvas.drawPath(play, m.paint(y.BLUE, full)); [canvas.drawRRect(y._round((x - .092, at + .034 + .017 * j, x + (.070 if not j else .010), at + .042 + .017 * j), .004), m.paint((.72, .77, .85), full)) for j in range(2)]


def moves(canvas, p, t, a, r, footage):
    y.paper(canvas, r, .5, t); one, two, no, three, four = p['at']; x = w.glide((t - p['go']) / .95); look = 1 + .0025 * a; canvas.translate(.5, .5 * r); canvas.scale(look, look); canvas.translate(-.5 - 1.06 * x, -.5 * r); names = [v['text'] for v in p['items']] if len(p['items']) == 4 else ['Pop', 'Slash', 'Drag', 'Morph']; low, high = .118, .402
    if x < 1: _stage(canvas, (.070, low, .485, high), names[0], (t - one + .1) / .4, no, t, True, lambda c, b: _pop(c, b, t - one)); _stage(canvas, (.515, low, .930, high), names[1], (t - two + .1) / .4, no + .14, t, True, lambda c, b: _slash(c, b, t - two)); y.say(canvas, p['title'] or 'AI without a skill', .5, .078, .0310, y.INK, a / .35, 'swissbold')
    if x > 0: _stage(canvas, (1.130, low, 1.545, high), names[2], (t - three + .55) / .4, three + 1.1, t, False, lambda c, b: _drag(c, b, t - three + .15)); _stage(canvas, (1.575, low, 1.990, high), names[3], (t - four + .45) / .4, four + 1.0, t, False, lambda c, b: _morph(c, b, t - four + .1)); y.say(canvas, p['text'] or 'My rule', 1.56, .078, .0310, y.INK, (t - p['go'] - .3) / .35, 'swissbold')


# ---- learn --------------------------------------------------------------------------------------------------------------------------

def learn(canvas, p, t, a, r, footage):
    import skia
    y.paper(canvas, r, .4, t); xs = [1.42] + [1.80 + .165 * k for k in range(8)] + [3.36]; ys = [.36] + [.375 - .021 * k for k in range(8)] + [.150]; q1, q2 = w.glide((t - p['first'] + .5) / 1.05), w.glide((t - p['tenth'] + 1.0) / 1.45); cx = .5 + (xs[0] - .5) * q1 + (xs[9] - xs[0]) * q2; cy = .5 * r + (.362 - .5 * r) * q1 + (.152 - .362) * q2; zoom = 1.06 + .010 * a + .10 * q1 - .30 * math.sin(math.pi * q2) + .04 * q2; canvas.translate(.5, .5 * r); canvas.scale(zoom, zoom); canvas.translate(-cx, -cy)
    if q1 < 1:
        box = x0, y0, x1, y1 = (.235, .110, .765, .410)
        def face():
            y.card(canvas, box, .016, (.045, .055, .078), shade=.36, edge=None); m.lights(canvas, x0 + .022, y0 + .022, .0050); y.say(canvas, p['title'] or 'LEARNINGS.md', (x0 + x1) / 2, y0 + .0275, .0180, d.DIM, 1, 'swiss'); canvas.drawLine(x0, y0 + .044, x1, y0 + .044, m.paint((.16, .19, .25), 1, .0012)); p['icon'] and y.picture(canvas, p['icon'], (x1 - .044, y0 + .009, x1 - .018, y0 + .035))
            for k, (note, at) in enumerate(zip(p['notes'], p['write'])):
                seen = note[:round(len(note) * s.clamp((t - at) / .50))]; low = y0 + .102 + .062 * k; em = m.fit(note, .0310, x1 - x0 - .110, 'swissbold')
                if t < at: break
                y.say(canvas, str(k + 1), x0 + .034, low, .0220, (.36, .42, .54), 1, 'swiss'); fresh = 1 - s.smooth((t - at - .7) / .5); canvas.drawRRect(y._round((x0 + .056, low - .032, x1 - .020, low + .014), .007), m.paint(y.BLUE, .30 * fresh)); seen and y.say(canvas, seen, x0 + .068, low, em, d.WHITE, 1, 'swissbold', -1); m.mark(canvas, x1 - .040, low - .010, .0120, (t - at - .55) / .28, m.OK)
        y.grown(canvas, box, a / .42, face)
    if q1 <= 0: return
    path = skia.Path(); path.moveTo(.765, .33); path.cubicTo(1.0, .47, 1.1, ys[0], xs[0], ys[0]); [path.lineTo(u, v) for u, v in zip(xs[1:], ys[1:])]; y.run(canvas, path, max(.30 * q1, .30 + .70 * q2 if q2 > 0 else 0), y.BLUE, .0040)
    films = p['items']
    for k in range(10):
        big = k in (0, 9); q = q1 if not k else s.clamp((q2 - .08 * k + .30) / .25); wide, high = (.152, .270) if big else (.118, .0664); level = .16 + .84 * (k / 9) ** 1.2
        if q <= 0 or abs(xs[k] - cx) > .75: continue
        z = max(.02, s.far_out(q)) if not big else 1; box = (xs[k] - wide / 2 * z, ys[k] - high / 2 * z, xs[k] + wide / 2 * z, ys[k] + high / 2 * z); v = films[0] if not k else films[-1] if k == 9 and films else None; tone = y._mix(m.RED, m.OK, s.smooth((level - .1) / .8))
        if v and v.get('picture'): canvas.save(); w.tile(canvas, v, box, .012, .30); canvas.restore()
        else: y.card(canvas, box, .009, y._mix((.10, .13, .20), (.10, .24, .52), k / 9), shade=.24, edge=None); y.say(canvas, str(k + 1), xs[k], ys[k] + .013, .036 * z, (1, 1, 1), 1, 'swissbold')
        low = box[3] + (.022 if big else .012); fill = s.far_out((t - (p['first'] if not k else p['tenth']) - .15) / .7) if big else 1; canvas.drawRRect(y._round((box[0], low, box[2], low + (.009 if big else .005)), .004), m.paint((.88, .90, .94))); canvas.drawRRect(y._round((box[0], low, box[0] + (box[2] - box[0]) * max(.03, level * fill), low + (.009 if big else .005)), .004), m.paint(tone))
        big and w.sign(canvas, xs[k], box[1] - .030, 'Video 1' if not k else 'Video 10', None, (t - (p['first'] if not k else p['tenth'] - .1)) / .3, .0250, m.RED if not k else m.OK, (1, 1, 1))


# ---- tidy ---------------------------------------------------------------------------------------------------------------------------

CLIPS = ((2, .00, .17), (2, .17, .39), (2, .39, .55), (2, .55, .78), (2, .78, 1), (1, .03, .15), (1, .20, .33), (1, .42, .54), (1, .60, .76), (1, .82, .96), (0, .08, .26), (0, .45, .63), (0, .74, .93), (3, .00, 1))
HUES = ((.90, .58, .22), (.50, .36, .88), (.16, .46, .92), (.16, .62, .44))


def tidy(canvas, p, t, a, r, footage):
    """The same clips twice: thrown about, then every one in its place."""
    import skia
    y.paper(canvas, r, .6, t); x0, y0, x1, y1 = box = (.085, .150, .915, .470); good = s.smooth((t - p['good'] - .5) / .5); lean = 1 - s.far_out(a / 1.0); canvas.concat(d.plane(d.turned(10 * lean + 7, -14 * lean + 5 * math.sin(.4 * a), 0), (0, 0, 0), (.5, .5 * r + .020), zoom=1 + .006 * a)); canvas.translate(-.5, -.310); d.glass(canvas, box, .018, (.050, .058, .080), (.24, .29, .40), .45); left, span = x0 + .030, x1 - x0 - .060
    for n in range(41): u = left + span * n / 40; canvas.drawLine(u, y0 + .018, u, y0 + .018 + (.013 if n % 5 == 0 else .007), m.paint((.42, .48, .60), 1, .0012))
    for k in range(4): low = y0 + .050 + .064 * k; canvas.drawRRect(y._round((left, low, left + span, low + .056), .006), m.paint((.075, .088, .118)))
    for n, (row, u0, u1) in enumerate(CLIPS):
        q = s.far_out((a - .12 - .05 * n) / .45); go = w.glide((t - p['good'] - .035 * n) / .62)
        if q <= 0: continue
        chaos = 1 - go; wide = span * (u1 - u0) - .003; cx, cy = left + span * (u0 + u1) / 2, y0 + .078 + .064 * row; sx, sy, turn = math.sin(12.9 * n + 1), math.sin(7.3 * n + 2), math.sin(4.7 * n); wide *= 1 - (.55 if row == 3 else .18) * chaos; cx += .085 * sx * chaos; cy += (.055 * sy + .004 * math.sin(3 * t + n)) * chaos + .10 * (1 - q); canvas.save(); canvas.translate(cx, cy); canvas.rotate(11 * turn * chaos); tone = y._mix(HUES[row], (.55, .20, .22), .62 * s.smooth((t - p['bad']) / .3) * chaos)
        canvas.drawRRect(y._round((-wide / 2, -.026, wide / 2, .026), .006), m.paint(tone, q)); canvas.drawRRect(y._round((-wide / 2, -.026, wide / 2, .026), .006), m.paint((1, 1, 1), .22 * q, .0012))
        if row == 3: ink = skia.Path(); [(ink.moveTo(-wide / 2 + .006 + .0055 * i, -h), ink.lineTo(-wide / 2 + .006 + .0055 * i, h)) for i in range(int((wide - .012) / .0055)) for h in [.003 + .017 * abs(math.sin(1.3 * i) * math.sin(.21 * i + .5))]]; canvas.drawPath(ink, m.paint((.80, 1, .90), .85 * q, .0020))
        else: y.say(canvas, ('Text', 'Motion', 'Shot')[row], -wide / 2 + .010, .0068, .0190, (1, 1, 1), q, 'swissbold', -1)
        canvas.restore()
    if t > p['good'] + .9: u = left + span * min(1, (t - p['good'] - .9) / 2.6); canvas.drawLine(u, y0 + .012, u, y1 - .010, m.paint((.95, .30, .27), 1, .0030)); canvas.drawCircle(u, y0 + .012, .0070, m.paint((.95, .30, .27)))
    names = [v['text'] for v in p['items']] + ['Before', 'Today'][len(p['items']):]; marks = [v['picture'] for v in p['items']] + [None, None]
    if good <= .5: w.sign(canvas, .5, .098, names[0], marks[0], (a - .3) / .3, .0330, m.RED if t > p['bad'] else (1, 1, 1), (1, 1, 1) if t > p['bad'] else y.INK)
    else: w.sign(canvas, .5, .098, names[1], marks[1], (t - p['good'] - .72) / .28, .0330, m.OK, (1, 1, 1))


# ---- credits ------------------------------------------------------------------------------------------------------------------------

def credits(canvas, p, t, a, r, footage):
    import skia
    y.paper(canvas, r, .8, t); look = 1 + .035 * s.clamp(a / 12); canvas.translate(.5, .5 * r); canvas.scale(look, look); canvas.translate(-.5, -.5 * r); go = w.glide((t - p['one'] + .55) / .9); cx, cy, big = .5 - .215 * go, .5 * r - .012, .150 - .020 * go; down = s.smooth((t - p['start'] - .35) / max(.4, p['empty'] - p['start'] - .35)); up = s.smooth((t - p['full']) / 1.3); level = 1 - down + up; tone = y._mix(m.RED, y.BLUE, s.smooth((level - .12) / .35)) if up < 1 else m.OK
    ends = ((.735, .5 * r - .098), (.735, .5 * r + .098))
    for (u, v_), v, at in zip(ends, p['items'], (p['one'], p['two'])):
        q = (t - at) / .4
        if q <= 0: continue
        path = skia.Path(); path.moveTo(u - .130, v_); path.cubicTo(u - .22, v_, cx + big + .10, cy + .55 * (v_ - cy), cx + big * .93, cy + .32 * (v_ - cy)); y.run(canvas, path, s.smooth((t - at - .20) / .45), (.76, .82, .92), .0110); y.run(canvas, path, s.smooth((t - at - .20) / .45), y.BLUE, .0040)
        measure = skia.PathMeasure(path, False)
        if t > at + .65: [canvas.drawCircle(*(lambda o: (o.x(), o.y()))(measure.getPosTan(measure.getLength() * ((t * .55 + k / 4) % 1))[0]), .0062, m.paint(y.BLUE)) for k in range(4)]
        box = (u - .130, v_ - .058, u + .195, v_ + .058)
        def face(v=v, box=box, v_=v_): y.card(canvas, box, .018, shade=.24); v['picture'] and y.picture(canvas, v['picture'], (box[0] + .018, v_ - .034, box[0] + .086, v_ + .034)); y.say(canvas, v['text'], box[0] + .104, v_ + (-.002 if v['note'] else .010), m.fit(v['text'], .0310, .205, 'swissbold'), y.INK, 1, 'swissbold', -1); v['note'] and y.say(canvas, v['note'], box[0] + .104, v_ + .030, m.fit(v['note'], .0200, .205), m.OK if v.get('tone') == 'good' else y.SOFT, 1, 'swissbold', -1)
        y.grown(canvas, box, q, face)
    z = max(.02, s.far_out(a / .45)); canvas.save(); canvas.translate(cx, cy); beat = max(0, 1 - abs(t - p['empty']) / .20); canvas.scale(z * (1 + .03 * beat), z * (1 + .03 * beat)); canvas.drawCircle(0, .006, big, skia.Paint(Color=y._c((.05, .10, .24), .22), MaskFilter=y._blur(.022))); canvas.drawCircle(0, 0, big, m.paint((1, 1, 1))); ring = skia.Rect.MakeLTRB(-big + .016, -big + .016, big - .016, big - .016); canvas.drawCircle(0, 0, big - .016, m.paint((.90, .925, .96), 1, .0190)); arc = skia.Path(); level > .004 and arc.addArc(ring, -90, 359.9 * level); canvas.drawPath(arc, m.paint(tone, 1, .0190)); k = .042 * big / .15; p['icon'] and y.picture(canvas, p['icon'], (-k, -.092 * big / .15, k, -.092 * big / .15 + 2 * k)); y.say(canvas, f'{round(100 * level)}%', 0, .052 * big / .15, .070 * big / .15, y.INK if level > .02 else m.RED, 1, 'swissbold'); y.say(canvas, p['title'] or 'Credits', 0, .083 * big / .15, .0230 * big / .15, y.SOFT, 1, 'swiss'); canvas.restore()
    if t > p['empty'] and up <= 0: w.sign(canvas, cx, cy + big + .034, p['text'] or 'Limit reached', None, (t - p['empty']) / .28, .0230, m.RED, (1, 1, 1))
    if up > .9: w.sign(canvas, cx, cy + big + .034, 'Back to work', None, (up - .9) / .1, .0230, m.OK, (1, 1, 1))


# ---- accounts -----------------------------------------------------------------------------------------------------------------------

def _account(canvas, n, level, icon, on=1, out=False):
    """One account card, its middle at 0, 0."""
    import skia
    box = (-.150, -.066, .150, .066); d.glass(canvas, box, .018, (.98, .985, 1) if on else (.60, .64, .72), (1, 1, 1), .55); icon and y.picture(canvas, icon, (-.130, -.044, -.082, .004)); y.say(canvas, f'Account {n}', -.062, -.010, .0310, y.INK, 1, 'swissbold', -1); y.say(canvas, 'Signed out' if out else 'Credits', -.128, .029, .0180, m.RED if out else y.SOFT, 1, 'swiss', -1); y.say(canvas, f'{round(100 * level)}%', .130, .029, .0180, m.RED if level < .15 else y.INK, 1, 'swissbold', 1); canvas.drawRRect(y._round((-.130, .040, .130, .050), .005), m.paint((.86, .89, .94))); level > .01 and canvas.drawRRect(y._round((-.130, .040, -.130 + .260 * level, .050), .005), m.paint(y._mix(m.RED, y.BLUE, s.smooth((level - .1) / .3))))


def accounts(canvas, p, t, a, r, footage):
    """Above: accounts come and go. Below: one computer that keeps the folder, the files and the skills."""
    import skia
    d.night(canvas, r, t, .5, .20); base = s.far_out((t - p['base']) / .8) if t > p['base'] else 0; swap = w.glide((t - p['into'] + .50) / .95); again = w.glide((t - p['last']) / .75); turn = swap + again; empty = s.smooth((t - max(p['base'], p['empty'] - 5)) / min(5, max(.3, p['empty'] - p['base']))); up = .5 * r - (.5 * r - .150) * w.glide((t - p['base'] + .1) / .8); see = dict(centre=(.5, up), zoom=1.08)
    if base > 0:
        flat = d.turned(-58, 0, 4 * math.sin(.35 * a)); low = .418 + .10 * (1 - base); at = dict(centre=(.5, low), zoom=1.0); plate = (-.330, -.180, .330, .180)
        canvas.save(); canvas.concat(d.plane(flat, (0, 0, .05), **at)); canvas.drawRRect(y._round(plate, .03), skia.Paint(Color=y._c((0, 0, .01), .8 * base), MaskFilter=y._blur(.03))); canvas.restore()
        for k in range(7, -1, -1): canvas.save(); canvas.concat(d.plane(flat, (0, 0, .0042 * k), **at)); canvas.drawRRect(y._round(plate, .026), m.paint((.20, .27, .42) if k else (.070, .120, .250), base)); k or canvas.drawRRect(y._round(plate, .026), m.paint(y.SKY, base, .0024)); canvas.restore()
        x, up_ = .5, up + .075; line = skia.Path(); line.moveTo(.5, up_); line.lineTo(.5, low - .098); live = 1 - math.sin(math.pi * min(1, swap)) if 0 < swap < 1 else 1 - math.sin(math.pi * again) if 0 < again < 1 else 1; canvas.drawPath(line, m.paint(y.SKY, .9 * live * base, .0030)); [canvas.drawCircle(.5, up_ + (low - .098 - up_) * ((1.1 * t + k / 3) % 1), .0055, m.paint((.80, .90, 1), live * base)) for k in range(3)]
        y.say(canvas, p['title'] or 'Your computer', .5, low + .083, .0250, d.WHITE, (t - p['base'] - .4) / .3, 'swissbold')
        for k, v in enumerate(p['items']):
            q = (t - v['start']) / .38
            if q <= 0: continue
            u = .5 + .165 * (k - (len(p['items']) - 1) / 2); drop = .06 * (1 - s.far_out(q)); box = (u - .068, low - .068 - drop, u + .068, low + .028 - drop); beat = max(0, 1 - abs(t - p['last'] - .5 - .08 * k) / .25); d.glass(canvas, box, .014, y._mix((.090, .200, .480), (.10, .46, .30), beat), y.SKY, .6, s.clamp(3 * q)); tone = (1, 1, 1); c = box[1] + .034
            if k == 0: canvas.drawRRect(y._round((u - .020, c - .017, u - .001, c), .003), m.paint(tone)); canvas.drawRRect(y._round((u - .020, c - .012, u + .020, c + .015), .004), m.paint(tone))
            elif k == 1: canvas.drawRRect(y._round((u - .013, c - .018, u + .013, c + .016), .003), m.paint(tone)); [canvas.drawLine(u - .007, c - .008 + .008 * j, u + .007, c - .008 + .008 * j, m.paint(y.BLUE, 1, .0022)) for j in range(3)]
            else: w._icon(canvas, 'node', u, c, .0165, tone, .0030)
            y.say(canvas, v['text'], u, box[3] - .015, m.fit(v['text'], .0215, .118, 'swissbold'), tone, 1, 'swissbold'); m.mark(canvas, box[2] - .003, box[1] + .003, .0135, (t - p['last'] - .45 - .10 * k) / .28, m.OK)
    for n in sorted(range(5), key=lambda n: -abs(n - turn)):                     # the row of accounts turns like a drum
        q = s.far_out((a - .09 * n) / .5); o = n - turn
        if q <= 0 or abs(o) > 2.6: continue
        side = math.copysign(min(1, abs(o)), o); away = max(0, abs(o) - 1); canvas.save(); lean = math.radians(-34 * side); X, Z = .335 * side + .150 * math.copysign(away, o), .22 * abs(side) + .30 * away; canvas.concat(d.plane(d.turned(0, -34 * side, 0), (math.cos(lean) * X - math.sin(lean) * Z, .10 * (1 - q), math.sin(lean) * X + math.cos(lean) * Z), **see)); level = max(0, 1 - empty) if n == 0 else 1; _account(canvas, n + 1, level, p['icon'], 1, n == 0 and t > p['out']); shade = .50 * min(1, abs(o)) + .25 * min(1, away); shade > 0 and canvas.drawRRect(y._round((-.150, -.066, .150, .066), .018), m.paint(d.DEEP, shade)); canvas.restore()
    if p['out'] - .05 < t < p['into'] - .25: w.sign(canvas, .5, up + .118, 'Sign out', None, (t - p['out'] + .05) / .25, .0230, m.RED, (1, 1, 1))
    elif p['into'] + .20 <= t < p['into'] + 2.4: w.sign(canvas, .5, up + .118, 'New login', None, (t - p['into'] - .20) / .25, .0230, m.OK, (1, 1, 1))


# ---- outro --------------------------------------------------------------------------------------------------------------------------

def outro(canvas, p, t, a, r, footage):
    """His shot draws back into a card; beside it there is room for the next video and the channel."""
    import skia
    q = w.glide((t - p['card']) / .9); q > 0 and y.paper(canvas, r, .8 * q, t); goal = (.050, .088, .590, .088 + .540 * r); box = tuple(u + (v - u) * q for u, v in zip((0, 0, 1, r), goal)); b = t - p['card']
    if q > 0: canvas.drawRRect(y._round((box[0] - .006, box[1] + .008, box[2] - .002, box[3] + .020), .02), skia.Paint(Color=y._c((.05, .08, .16), .34 * q), MaskFilter=y._blur(.018))); canvas.drawRRect(y._round(tuple(u + e * .005 * q for u, e in zip(box, (-1, -1, 1, 1))), .022 * q + .001), m.paint((1, 1, 1)))
    m.crop(canvas, footage, box, .5, .018 * q); y.say(canvas, p['title'], .052, .448, m.fit(p['title'], .0440, .53, 'swissbold'), y.INK, (b - .65) / .35, 'swissbold', -1); p['text'] and y.say(canvas, p['text'], .053, .486, m.fit(p['text'], .0220, .53), y.SOFT, (b - .80) / .35, 'swiss', -1)
    v = (p['items'] or [{}])[0]; face = (.640, .088, .950, .088 + .310 * r)
    if v.get('picture'): y.grown(canvas, face, (b - .55) / .42, lambda: w.tile(canvas, v, face, .013, .30)); y.say(canvas, v.get('text') or 'Watch next', .641, .298, .0250, y.INK, (b - .85) / .3, 'swissbold', -1)
    if p['icon']:
        z = .060 * max(.02, s.far_out((b - .85) / .45)) if b > .85 else 0; press = p['cues'].get('press', 1e9)
        if z: canvas.drawCircle(.700, .408, z + .004, m.paint((1, 1, 1))); canvas.drawCircle(.700, .408, z + .004, m.paint(y.BLUE, 1, .0030)); y.picture(canvas, p['icon'], (.700 - z, .408 - z, .700 + z, .408 + z), corner=z); done = t > press; hit = max(0, 1 - abs(t - press) / .10); k = 1 - .05 * hit; canvas.drawRRect(y._round((.865 - .082 * k, .408 - .027 * k, .865 + .082 * k, .408 + .027 * k), .027), m.paint((.88, .90, .94) if done else (.86, .10, .12))); y.say(canvas, 'Subscribed' if done else 'Subscribe', .865, .4165, .0245, y.INK if done else (1, 1, 1), 1, 'swissbold'); go = w.ease((t - press + .6) / .5); m.cursor(canvas, .885 + .06 * (1 - go), .418 + .08 * (1 - go), .026, hit)


PAGE = dict(tidy=tidy, moves=moves, learn=learn, credits=credits, accounts=accounts, outro=outro)
