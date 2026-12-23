"""Pictures of YouTube Edit with real depth: one camera that flies, turns and dives. For long videos, where white pages alone get tired.
Pages   rooms: a row of dark cards; the camera dives into each card and there is a whole room in it (kinds: setup, tools, cut, better, hacks), he stays in a small window. broken: parts joined by one line feed a result; one part falls out and the result goes dark.
        climb: a logo jumps from step to step up to the height of another. wall: many videos that play on a leaning wall, a large fact on a card in the middle. browser: a search is typed, a real page opens, the mouse does it. layers: a thing comes apart into what it stands on.
On him  roles: his name and what he is, one after the other, with a clip of his work that shows each. scan: a tracking frame names him wrongly and is crossed out.
The seconds of single events come from "cues" of the wish: {"name": second}."""
import math
from . import space as s
from . import youtube_paint as y
from . import youtube_more as m
from . import youtube_world as w

TOPS, PAGES = ('roles', 'scan'), ('rooms', 'broken', 'climb', 'wall', 'browser', 'layers')
MOST = {'rooms': 9, 'broken': 7, 'climb': 6, 'wall': 16, 'browser': 3, 'layers': 3, 'roles': 5, 'scan': 1}
SOUNDS = {**{p: 'cover' for p in PAGES}, 'roles': 'picture', 'scan': 'picture'}
KINDS = ('setup', 'tools', 'cut', 'better', 'hacks')
WHITE, DIM, DEEP = (.95, .96, .98), (.55, .60, .70), (.020, .032, .062)
MOVE = .95                                                                     # seconds from room to room


def plan(part, p, items, words, wish, start, end, r):
    items = items[:MOST[part]]; cues = wish.get('cues') or {}; p.update(items=items, cues=cues, title=wish.get('title') or '', icon=wish.get('icon'), text=wish.get('text') or '', told=[], logos=wish.get('logos') or []); n = len(items); cue = lambda name, other: cues.get(name, other)
    if part == 'rooms':
        many = min(n, int(wish.get('rooms') or n)); rooms, p['films'] = items[:many], items[many:]; gap = .022; wide = min(.160, (.88 - gap * (many - 1)) / many); high = wide * 2.05; left = .5 - (wide * many + gap * (many - 1)) / 2; p['tools'] = wish.get('tools') or []; p['notes'] = wish.get('notes') or []
        for k, v in enumerate(rooms): x = left + k * (wide + gap); v['box'] = (x, .5 * r - high / 2, x + wide, .5 * r + high / 2); v['kind'] = (wish.get('kinds') or KINDS)[k % 5]; v['start'] = max(v['start'], start + .8) if not k else v['start']
        for k, v in enumerate(rooms): v['until'] = rooms[k + 1]['start'] if k + 1 < many else end
        p['rooms'] = rooms; p['fast'] = [(start, start + .5)] + [(v['start'] - .12, v['start'] + MOVE - .12) for v in rooms]; p['beats'] = [(start + .05 * k, 'tick') for k in range(many)] + [b for v in rooms for b in ((v['start'] - .10, 'wipe'), (v['start'] + MOVE - .25, 'thud'))]
        for v in rooms:
            a = v['start']; k = v['kind']
            p['beats'] += {'setup': [(cue('folder', a + 1.1), 'pop'), (cue('ready', a + 2.2), 'click')], 'tools': [(cue('engineer', a + 1.5), 'pop')] + [(cue('tools', a + 3) + .10 * j, 'click') for j in range(len(p['tools']))], 'cut': [(cue('cuts', a + 2) + .16 * j, 'click') for j in range(3)] + [(cue('cuts', a + 2) + .75, 'spin')] + [(cue('motion', a + 3.2) + .12 * j, 'pop') for j in range(4)], 'better': [(cue('better', a + 3), 'spin')] + [(cue('better', a + 3) + .5 + .30 * j, 'tick') for j in range(3)],
                           'hacks': [(cue('hacks', a + 1.6) + .16 * j, 'pop') for j in range(2)] + [(cue('weak', a + 2.8) + .16 * j, 'pop') for j in range(2)] + [(cue('avoid', a + 5), 'click')]}[k]
    elif part == 'broken': p['fall'] = cue('fall', start + .55); p['dead'] = cue('dead', start + 1.7); p['fast'] = [(p['fall'], p['fall'] + .7)]; p['beats'] = [(start, 'spin'), (p['fall'], 'click'), (p['fall'] + .45, 'thud'), (p['dead'], 'click')]
    elif part == 'climb':
        first, last = start + .45, max(start + 1.4, end - .75); p['hops'] = [first + (last - first) * k / n for k in range(n)]; p['top'] = p['hops'][-1] + (last - first) / n; p['fast'] = [(start, last)]; p['beats'] = [(start, 'pop')] + [(a, 'tick') for a in p['hops']] + [(p['top'], 'ping')]
    elif part == 'wall': p['shown'] = cue('fact', start + .7); p['brand'] = wish.get('brand'); p['tag'] = wish.get('tag'); p['tag_at'] = cue('tag', start + .7 * (end - start)); p['demo_at'] = cue('demo', 1e9); p['demo'] = items.pop() if 'demo' in cues else {}; p['item'] = p['demo']; p['fast'] = [(start, end)]; p['beats'] = [(start, 'wipe'), (p['shown'], 'thud')] + ([(p['demo_at'], 'spin')] if p['demo'] else []) + ([(p['tag_at'], 'pop')] if p['tag'] else [])
    elif part == 'browser':
        p['type'] = (start + .30, cue('open', start + 2.6) - .30); p['open'] = cue('open', start + 2.6); p['clicks'] = wish.get('clicks') or []; p['label'] = wish.get('label', ''); p['fast'] = [(start, start + .7), (p['open'], p['open'] + .8)]; long = p['type'][1] - p['type'][0]
        p['beats'] = [(start, 'spin')] + [(p['type'][0] + .11 * k, 'keys') for k in range(int(long / .11))] + [(p['open'] - .18, 'click'), (p['open'], 'spin')] + [(c['at'], 'click') for c in p['clicks']]
    elif part == 'layers': p['apart'] = cue('apart', start + 1.4); p['fast'] = [(start, start + .6), (p['apart'], p['apart'] + 1.1)]; p['beats'] = [(start, 'pop'), (p['apart'], 'wipe')] + [(max(v['start'], p['apart'] + .3), 'pop') for v in items[1:]]
    elif part == 'roles':
        p['boxes'] = [(.050, .090, .345, .40), (.665, .110, .950, .300)]; p['work'] = items[0]; p['roles'] = [(v['text'], max(v['start'], start + .3)) for v in items[1:]] or [(v['text'], v['start']) for v in items]; p['name_at'] = cue('name', start + .1); p['beats'] = [(p['name_at'], 'spin')] + [(a, 'pop') for _, a in p['roles']]
    elif part == 'scan': p['wrong'] = cue('wrong', end - .9); p['beats'] = [(start, 'draw'), (start + .3, 'tick'), (p['wrong'], 'click')]
    return p


# ---- depth --------------------------------------------------------------------------------------------------------------------------

def turned(rx, ry, rz):
    """Rows of the turn: first around z, then y, then x (degrees)."""
    a, b, c = (math.radians(v) for v in (rx, ry, rz)); ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    return ((cb * cc, -cb * sc, sb), (sa * sb * cc + ca * sc, -sa * sb * sc + ca * cc, -sa * cb), (-ca * sb * cc + sa * sc, ca * sb * sc + sa * cc, ca * cb))


def plane(turn, at=(0, 0, 0), centre=(.5, .28125), far=1.6, zoom=1):
    """The matrix that draws a flat thing (its own middle at 0, 0) at a place in a turned world, seen by a camera `far` away."""
    import skia
    (a, b, c), (d, e, f), (g, h, i) = turn; x, v, z = at; X, Y, Z = a * x + b * v + c * z, d * x + e * v + f * z, g * x + h * v + i * z; k = far / zoom; cx, cy = centre
    return skia.Matrix.MakeAll(*(far * a + cx * g, far * b + cx * h, far * X + cx * (k + Z), far * d + cy * g, far * e + cy * h, far * Y + cy * (k + Z), g, h, k + Z))


def point(turn, at, centre=(.5, .28125), far=1.6, zoom=1):
    q = plane(turn, at, centre, far, zoom).mapXY(0, 0); return q.x(), q.y()


def night(canvas, r, t, x=.5, at=.24, strong=1):
    """A deep blue room with a light in it and fine dots."""
    import skia
    canvas.drawRect(skia.Rect.MakeWH(1, r), m.paint(DEEP)); canvas.drawRect(skia.Rect.MakeWH(1, r), skia.Paint(Shader=skia.GradientShader.MakeRadial((x + .02 * math.sin(.7 * t), at), .52, [y._c((.13, .30, .72), .62 * strong), y._c((.06, .13, .34), .42 * strong), y._c(DEEP, 0)], [0, .45, 1])))
    step = .025; canvas.drawPoints(skia.Canvas.kPoints_PointMode, [skia.Point((n + .5) * step, (k + .5) * step) for n in range(int(1 / step)) for k in range(int(r / step) + 1)], skia.Paint(Color=y._c((.65, .78, 1), .13), StrokeWidth=.0016, StrokeCap=skia.Paint.kRound_Cap, AntiAlias=True))


def glass(canvas, box, corner=.014, tone=(.060, .085, .140), edge=(.22, .34, .58), shade=.55, a=1):
    import skia
    x0, y0, x1, y1 = box; canvas.drawRRect(y._round((x0, y0 + .008, x1, y1 + .016), corner), skia.Paint(Color=y._c((0, .01, .03), shade * a), MaskFilter=y._blur(.014))); canvas.drawRRect(y._round(box, corner), m.paint(tone, a)); canvas.drawRRect(y._round(box, corner), m.paint(edge, a, .0013))


def film_of(p, n, t):
    v = p['films'][n % len(p['films'])] if p.get('films') else {}; return v if v.get('picture') else None


# ---- rooms --------------------------------------------------------------------------------------------------------------------------

def _setup(canvas, p, v, t, b, r):
    """A project window: a folder is chosen, the button is pressed, it is ready."""
    folder, ready = p['cues'].get('folder', v['start'] + 1.1), p['cues'].get('ready', v['start'] + 2.2); lean = 1 - s.far_out((b - .3) / 1.1); canvas.save(); canvas.concat(plane(turned(8 * lean, -26 * lean + 2 * math.sin(.8 * t), 0), centre=(.500, .290), zoom=1.16 + .02 * b)); x0, y0, x1, y1 = box = (-.205, -.150, .205, .150)
    glass(canvas, box, .016, (.050, .055, .068), (.24, .28, .36)); y.say(canvas, 'Create Project', x0 + .024, y0 + .042, .0235, WHITE, 1, 'swissbold', -1); y.say(canvas, 'Where should the AI work?', x0 + .024, y0 + .067, .0150, DIM, 1, 'swiss', -1)
    row = (x0 + .024, y0 + .088, x1 - .024, y0 + .158); q = s.clamp((t - folder) / .35); canvas.drawRRect(y._round(row, .010), m.paint((.085, .095, .120))); canvas.drawRRect(y._round(row, .010), m.paint(y._mix((.24, .28, .36), y.SKY, s.smooth(q)), 1, .0014 + .0012 * s.smooth(q)))
    if q <= 0: w._icon(canvas, 'box', row[0] + .028, row[1] + .035, .011, DIM); y.say(canvas, 'Select folder', row[0] + .054, row[1] + .042, .0195, DIM, 1, 'swiss', -1)
    else:
        e = s.back(q); z = .040 * e; u, k = row[0] + .036, row[1] + .036; canvas.drawRRect(y._round((u - .5 * z, k - .42 * z, u, k), .003), m.paint(y.SKY)); canvas.drawRRect(y._round((u - .5 * z, k - .28 * z, u + .5 * z, k + .38 * z), .004), m.paint(y.SKY)); y.say(canvas, p['text'] or 'My project', row[0] + .068, row[1] + .0425, .0215, WHITE, q, 'swissbold', -1)
    pressed = max(0, 1 - abs(t - ready) / .10); go = (x1 - .134, y1 - .066, x1 - .024, y1 - .024); done = t > ready; canvas.drawRRect(y._round(go, .021), m.paint(m.OK if done else y.BLUE if q > 0 else (.14, .16, .20))); y.say(canvas, 'Ready' if done else 'Create', (go[0] + go[2]) / 2 - (.010 if done else 0), go[1] + .0275, .0190, WHITE, 1, 'swissbold'); m.mark(canvas, go[2] - .022, (go[1] + go[3]) / 2, .0105, (t - ready) / .3, m.OK)
    path = ((.23, .19), (row[0] + .15, row[1] + .04), ((go[0] + go[2]) / 2, (go[1] + go[3]) / 2)); one, two = w.ease((t - folder + .55) / .5), w.ease((t - ready + .55) / .5); x = path[0][0] + (path[1][0] - path[0][0]) * one + (path[2][0] - path[1][0]) * two; at = path[0][1] + (path[1][1] - path[0][1]) * one + (path[2][1] - path[1][1]) * two; m.cursor(canvas, x, at, .026, max(pressed, max(0, 1 - abs(t - folder) / .10))); canvas.restore()


def _tools(canvas, p, v, t, b, r):
    """The worker in the middle; his tools fly in from all sides and lock into place, then each feeds him."""
    import skia
    who, when = p['cues'].get('engineer', v['start'] + 1.5), p['cues'].get('tools', v['start'] + 3); cx, cy = .53, .266; tools = p['tools']; n = max(1, len(tools)); turn = turned(16, -13 + 3 * math.sin(.6 * b), 0); see = dict(centre=(cx, cy), zoom=1 + .012 * b)
    for k, z in enumerate((.105, .150, .195)):
        canvas.save(); canvas.concat(plane(turn, (0, 0, .03 * k), **see)); q = s.far_out((b - .45 - .10 * k) / .6); canvas.rotate((10 + 6 * k) * b * (1 if k % 2 else -1)); arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(-z, -z, z, z), 0, 359 * q); canvas.drawPath(arc, m.paint(y.SKY, .42 - .10 * k, .0014, PathEffect=skia.DashPathEffect.Make([.010, .008] if k else [.03, .006], 0))); canvas.restore()
    for k, tool in enumerate(tools):
        way = math.radians(-150 + 120 * (k % (n // 2 + n % 2)) / max(1, n // 2 + n % 2 - 1)) if k < n / 2 else math.radians(30 + 120 * (k - (n + 1) // 2) / max(1, n // 2 - 1)); at = when - .30 + .10 * k; q = s.clamp((t - at) / .42); wait = s.far_out((b - .8 - .06 * k) / .6)
        if wait <= 0: continue
        e = s.back(q) if q > 0 else 0; reach = 1.42 - .42 * e; x, down = .275 * reach * math.cos(way), .172 * (.7 + .3 * reach) * math.sin(way); drift = .006 * math.sin(1.4 * t + 2 * k) * (1 - q); z = -.06 * (1 - q) + .02
        if q >= 1:
            canvas.save(); canvas.concat(plane(turn, (0, 0, 0), **see)); path = skia.Path(); path.moveTo(x * .80, down * .74); path.lineTo(x * .27, down * .47); y.run(canvas, path, s.smooth((t - at - .40) / .25), y.SKY, .0026, 0, .75); go = ((t - at) * 1.3 + .2 * k) % 1; canvas.drawCircle(x * (.80 - .53 * go), down * (.74 - .27 * go), .0050, skia.Paint(Color=y._c((.75, .88, 1), math.sin(math.pi * go)), AntiAlias=True)); canvas.restore()
        canvas.save(); canvas.concat(plane(turn, (x, down + drift, z), **see)); on = s.smooth((q - .7) / .3); box = (-.052, -.036, .052, .036); glass(canvas, box, .012, y._mix((.055, .068, .100), (.070, .160, .380), on), y._mix((.22, .27, .38), y.SKY, on), .6, wait); icon = str(tool.get('icon') or 'box')
        if '.' in icon: y.picture(canvas, icon, (-.0145, -.0290, .0145, .0000), a=wait)
        elif icon == 'type': y.say(canvas, 'Aa', 0, -.003, .030, WHITE, wait, 'swissbold')
        else: w._icon(canvas, icon, 0, -.013, .0115, y._mix(DIM, WHITE, on), .0019)
        y.say(canvas, tool['text'], 0, .0235, m.fit(tool['text'], .0170, .092, 'swissbold'), y._mix(DIM, WHITE, on), wait, 'swissbold'); canvas.restore()
    canvas.save(); canvas.concat(plane(turn, (0, 0, -.05), **see)); beat = max(0, 1 - abs(t - when - .35) / .35); canvas.drawCircle(0, 0, .092 + .02 * beat, skia.Paint(Color=y._c(y.SKY, .35 + .3 * beat), MaskFilter=y._blur(.022))); canvas.drawCircle(0, 0, .066, m.paint((1, 1, 1))); z = .042 * (1 + .10 * beat); p['icon'] and y.picture(canvas, p['icon'], (-z, -z, z, z))
    if t > who: e = s.back((t - who) / .3); canvas.save(); canvas.translate(0, .064); canvas.scale(max(.02, e), max(.02, e)); m.pill(canvas, 0, 0, 'Engineer', .0200, y.BLUE, (1, 1, 1), shade=0); canvas.restore()
    canvas.restore()


STRIP = ((0, .17, 1), (.17, .26, 0), (.26, .46, 1), (.46, .54, 0), (.54, .76, 1), (.76, .85, 0), (.85, 1, 1))
def _cut(canvas, p, v, t, b, r):
    """A long clip: the blade falls, the empty parts drop out, the rest closes up; then movement lands on the upper track and the picture in the viewer changes with it."""
    import skia
    cuts, motion = p['cues'].get('cuts', v['start'] + 2), p['cues'].get('motion', v['start'] + 3.2); raw, edited = film_of(p, 0, t), film_of(p, 1, t); lean = 1 - s.far_out((b - .3) / 1.0); canvas.save(); canvas.concat(plane(turned(3 * math.sin(.7 * t), 16 - 24 * lean, 0), centre=(.165, .322), zoom=1 + .012 * b)); box = (-.0935, -.166, .0935, .166); show = edited if edited and t > motion + .15 else raw
    if show: w.tile(canvas, show, box, .012, .35)
    flash = max(0, 1 - abs(t - motion - .15) / .16); flash and canvas.drawRRect(y._round(box, .012), m.paint((1, 1, 1), .75 * flash)); canvas.restore()
    canvas.save(); canvas.concat(plane(turned(10 + 14 * lean, -9 + 22 * lean + .8 * b, 0), centre=(.635, .262), zoom=1 + .010 * b)); x0, x1 = -.300, .300; glass(canvas, (x0 - .020, -.130, x1 + .020, .126), .014, (.045, .055, .078)); span = x1 - x0; top, high = -.004, .066; shut = w.ease((t - cuts - .72) / .55)
    for n in range(31): u = x0 + span * n / 30; canvas.drawLine(u, -.112, u, -.112 + (.013 if n % 5 == 0 else .007), m.paint((.40, .46, .58), 1, .0011))
    at = 0; order = 0
    for a, c, keep in STRIP:
        u, z = x0 + span * a, x0 + span * c - .0012; drop = 0
        if keep: u -= span * at * shut; z -= span * at * shut
        else: hit = cuts + .16 * order; order += 1; at += c - a; drop = s.clamp((t - hit - .28) / .45)
        if not keep and drop >= 1: continue
        canvas.save(); canvas.translate(0, .16 * drop * drop); drop and canvas.rotate(9 * drop * (1 if order % 2 else -1), (u + z) / 2, top); q = 1 - drop; canvas.saveLayer(skia.Rect.MakeLTRB(u - .01, top - .01, z + .01, top + 2 * high), skia.Paint(Alphaf=q)) if drop else canvas.save(); canvas.clipRRect(y._round((u, top, z, top + high + .034), .005), skia.ClipOp.kIntersect, True); bad = 0 if keep else s.smooth((t - cuts - .16 * (order - 1)) / .10); canvas.drawRect(skia.Rect.MakeLTRB(u, top, z, top + high + .034), m.paint(y._mix((.10, .30, .52), (.62, .10, .12), bad)))
        if raw: [w.screen(canvas, raw['picture'], (u + .034 * i, top, u + .034 * (i + 1), top + high), 0, 1 - .55 * bad) for i in range(int((z - u) / .034) + 1)]
        ink = skia.Path(); loud = .012 if keep else .0016; [(ink.moveTo(u + .0032 * i, top + high + .017 - h), ink.lineTo(u + .0032 * i, top + high + .017 + h)) for i in range(int((z - u) / .0032) + 1) for h in [loud * (.15 + abs(math.sin(1.7 * i + 9 * a) * math.sin(.43 * i + a)))]]; canvas.drawPath(ink, m.paint((.62, .90, 1), .9, .0014)); canvas.restore(); canvas.restore()
    for n, (a, c, keep) in enumerate(v for v in STRIP if not v[2]):
        for edge, late in ((a, 0), (c, .05)):
            q = (t - cuts - .16 * n - late) / .16
            if 0 < q < 2.2: u = x0 + span * edge; fall = s.far_out(q); canvas.drawLine(u, -.10, u, -.10 + .225 * fall, m.paint((1, .42, .36), s.clamp(2.2 - q), .0030))
    for n, (a, c) in enumerate(((.02, .16), (.19, .36), (.40, .55), (.58, .73))):
        q = s.clamp((t - motion - .12 * n) / .34)
        if q <= 0: continue
        e = s.back(q); u, z = x0 + span * a, x0 + span * c; canvas.save(); canvas.translate(0, -.09 * (1 - e)); face = (u, -.066, z, -.020); canvas.drawRRect(y._round(face, .006), m.paint(((.48, .34, .86), (.20, .55, .92), (.84, .40, .62), (.90, .58, .22))[n], s.clamp(q * 3))); y.say(canvas, ('Title', 'Zoom', 'Text', 'Cards')[n], u + .009, -.0375, .0180, (1, 1, 1), 1, 'swissbold', -1)
        for k in range(3): g = u + (z - u) * (.62 + .15 * k); d = .0048; path = skia.Path(); path.addPoly([skia.Point(g, -.043 - d), skia.Point(g + d, -.043), skia.Point(g, -.043 + d), skia.Point(g - d, -.043)], True); canvas.drawPath(path, m.paint((1, 1, 1), .92))
        canvas.restore()
    head = x0 + span * (.05 + .60 * s.clamp((b - .3) / 6)); canvas.drawLine(head, -.118, head, .118, m.paint((.95, .30, .27), 1, .0024)); canvas.drawCircle(head, -.118, .0055, m.paint((.95, .30, .27))); canvas.restore()
    for n, (name, since) in enumerate((('Basic cuts', cuts), ('Basic animation', motion))): w.sign(canvas, .420 + .185 * n, .078, name, None, (t - since) / .3, .0205, (.13, .30, .70) if not n else (.44, .30, .82), (1, 1, 1))


def _better(canvas, p, v, t, b, r):
    """The same reel twice in one frame; the line that parts them runs over it and the better one stays."""
    import skia
    go = p['cues'].get('better', v['start'] + 3); one, two = film_of(p, 1, t), film_of(p, 2, t); lean = 1 - s.far_out((b - .3) / 1.0); canvas.save(); canvas.concat(plane(turned(4 * math.sin(.6 * t), -20 * lean + 7 * math.sin(.55 * b), 0), centre=(.500, .285), zoom=1 + .014 * b)); x0, y0, x1, y1 = box = (-.130, -.231, .130, .231)
    if one and two:
        w.tile(canvas, one, box, .014, .40); hint = .10 * math.sin(2.1 * (b - .9)) if b > .9 else 0; cut = .5 + hint + (1.0 - .5 - hint) * w.ease((t - go) / .95); u = x1 - (x1 - x0) * cut; canvas.save(); canvas.clipRect(skia.Rect.MakeLTRB(u, y0 - .01, x1 + .01, y1 + .01)); w.screen(canvas, two['picture'], box, .014); canvas.restore()
        if cut < .995: canvas.drawLine(u, y0 - .012, u, y1 + .012, m.paint((1, 1, 1), 1, .0032)); canvas.drawCircle(u, .02, .0195, m.paint((1, 1, 1))); [canvas.drawLine(u + d * .013, .02, u + d * .006, .02 + e * .007, m.paint(y.BLUE, 1, .0026)) for d in (-1, 1) for e in (-1, 1)]
    canvas.restore(); w.sign(canvas, .235, .315, 'First output', None, (b - .75) / .32 if t < go + .45 else 1, .0215, (.15, .17, .22), (.72, .76, .84)); w.sign(canvas, .770, .145, 'Better output', None, (t - go + .35) / .3, .0235, y.BLUE, (1, 1, 1))
    for n, name in enumerate(p['notes'][:3] or ('Timing', 'Text', 'Sound')): a = go + .50 + .30 * n; at = .212 + .050 * n; q = (t - a) / .3; q > 0 and y.say(canvas, name, .722, at, .0270, WHITE, q, 'swissbold', -1); m.mark(canvas, .695, at - .009, .0118, q, m.OK)


def _hacks(canvas, p, v, t, b, r):
    """Cards are dealt: blue ones to keep, red ones to stay away from. Then the red ones are crossed and fall."""
    import skia
    when = (p['cues'].get('hacks', v['start'] + 1.6), p['cues'].get('weak', v['start'] + 2.8)); avoid = p['cues'].get('avoid', v['start'] + 5); notes = p['cards'] if p.get('cards') else p['notes'][3:7] or ['One folder per project', 'One master prompt', 'Weekly limit', 'Lighter models']
    for n, name in enumerate(notes[:4]):
        bad = n > 1; at = when[bad] + .16 * (n % 2); q = s.clamp((t - at) / .55)
        if q <= 0: continue
        e = s.far_out(q); gone = s.clamp((t - avoid - .30 - .12 * (n % 2)) / .75) if bad else 0
        if gone >= 1: continue
        x = (.150, .365, .600, .815)[n] + (.115 * s.smooth((t - avoid - .75) / .7) * (1 if n == 0 else 1.6) if not bad else 0); canvas.save(); fall = gone * gone; canvas.concat(plane(turned(58 * fall, 178 * (1 - e) + (6 if n % 2 else -6) * math.cos(.7 * t + n), (3 if n % 2 else -3) + 16 * fall), (0, .42 * fall, .30 * (1 - e)), (x, .278), zoom=1.05)); front = 178 * (1 - e) < 90; box = (-.096, -.125, .096, .125); tone = (.46, .09, .11) if bad else (.075, .190, .470); glass(canvas, box, .016, tone, (.95, .40, .38) if bad else y.SKY, .55)
        if front:
            y.say(canvas, 'Weakness' if bad else 'Hack', -.078, -.086, .0185, (1, .72, .70) if bad else (.70, .85, 1), 1, 'swissbold', -1); rows = m.rows(name, .0300, .156, 'swissbold', 3); [y.say(canvas, line, -.078, .092 - .035 * (len(rows) - 1 - k), .0300, (1, 1, 1), 1, 'swissbold', -1) for k, line in enumerate(rows)]; u, k = 0, -.030; ink = m.paint((1, 1, 1), .95, .0042)
            if n == 0: canvas.drawRRect(y._round((-.034, -.052, -.002, -.035), .004), m.paint((1, 1, 1))); canvas.drawRRect(y._round((-.034, -.045, .034, .000), .005), m.paint((1, 1, 1)))
            elif n == 1: [canvas.drawLine(-.034, -.052 + .016 * j, -.034 + (.068, .052, .068, .030)[j], -.052 + .016 * j, ink) for j in range(4)]
            elif n == 2: arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(-.036, -.054, .036, .018), 180, 180); canvas.drawPath(arc, m.paint((1, .62, .58), .5, .0075)); arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(-.036, -.054, .036, .018), 180, 180 * s.smooth((t - at - .3) / .9)); canvas.drawPath(arc, m.paint((1, 1, 1), 1, .0075)); a = math.pi * (1 + s.smooth((t - at - .3) / .9) * .97); canvas.drawLine(0, -.018, .026 * math.cos(a), -.018 + .026 * math.sin(a), ink)
            else: [canvas.drawRRect(y._round((-.036 + .021 * j, -.002 - .052 * h, -.022 + .021 * j, 0), .002), m.paint((1, 1, 1), .95 if j < 2 else .35)) for j, h in enumerate((.35, .55, .80, 1.0))]
            if bad: k = s.smooth((t - avoid) / .22); k > 0 and canvas.drawLine(-.082, -.108, -.082 + .164 * k, -.108 + .216 * k, m.paint((1, 1, 1), 1, .0062))
            else: m.mark(canvas, .090, -.119, .0165, (t - avoid - .75 - .12 * n) / .3, m.OK)
        canvas.restore()


ROOM = dict(setup=_setup, tools=_tools, cut=_cut, better=_better, hacks=_hacks)


def _where(p, t, r):
    """The camera of rooms: (x, y, zoom). It stands before the row, dives into the first card and jumps from card to card in an arc."""
    x, at, z = .5, .5 * r, math.log(1 + .02 * (t - p['start'])); rooms = p['rooms']
    for n, v in enumerate(rooms):
        q = w.ease(.10 + .90 * s.clamp((t - v['start'] + .15) / MOVE)) if t > v['start'] - .15 else 0
        if q <= 0: break
        deep = math.log(1 / (v['box'][2] - v['box'][0])); mid = (v['box'][0] + v['box'][2]) / 2; arc = 1.25 * math.sin(math.pi * q) if n else 0; x += (mid - x) * (q if n else s.smooth(min(1, q * 1.5))); z = z + (deep - z) * q - arc
    return x, at, math.exp(z)


def rooms(canvas, p, t, a, r, footage):
    import skia
    y.paper(canvas, r); x, at, z = _where(p, t, r); inside = next((n for n in reversed(range(len(p['rooms']))) if t > p['rooms'][n]['start'] - .15), -1); canvas.save(); canvas.translate(.5, .5 * r); canvas.scale(z, z); canvas.translate(-x, -at)
    for n, v in enumerate(p['rooms']):
        x0, y0, x1, y1 = v['box']; wide = x1 - x0
        if (x1 - x) * z < -.6 or (x0 - x) * z > .6: continue
        on = s.smooth((a - .10 - .07 * n) / .35); b = t - p['start'] - .07 * n
        def face(v=v, n=n):
            canvas.drawRRect(y._round((x0 - .004, y0 + .004, x1 + .004, y1 + .012), .012), skia.Paint(Color=y._c((0, .02, .06), .42), MaskFilter=y._blur(.013))); canvas.drawRRect(y._round(v['box'], .010), skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [y._c(m.NIGHT), y._c(y._mix((.13, .14, .16), (.035, .105, .26), on)), y._c((.012, .018, .030))], [0, .52, 1])))
            m.art(canvas, v, n, on, b); canvas.drawRRect(y._round(v['box'], .010), m.paint(y._mix((.30, .32, .36), y.SKY, on), 1, .0024)); y.say(canvas, f'{n + 1:02d}', x0 + .10 * wide, y0 + .036, .0240, (1, 1, 1), 1, align=-1); y.say(canvas, v['text'], x0 + .10 * wide, y1 - .016, m.fit(v['text'], .0205, .84 * wide, 'swissbold'), WHITE, 1, 'swissbold', -1)
        y.grown(canvas, v['box'], (a - .05 * n) / .36, face); seen = s.clamp((math.log(z) - math.log(2.6)) / math.log(1.8))
        if seen > 0 and n in (inside, inside - 1):                              # the room fills the card as one comes close
            canvas.save(); canvas.translate(x0, at - .5 * r * wide); canvas.scale(wide, wide); canvas.saveLayer(skia.Rect.MakeLTRB(-.2, -.8, 1.2, r + .8), skia.Paint(Alphaf=seen)) if seen < 1 else canvas.save(); canvas.clipRect(skia.Rect.MakeWH(1, r)) if seen >= 1 else None; night(canvas, r, t, .55, .26); b = t - v['start']; y.say(canvas, f'PART {n + 1}', .050, .066, .0200, y.SKY, (b - .35) / .3, 'swissbold', -1); y.say(canvas, v['text'], .048, .116, .0520, WHITE, (b - .42) / .35, 'swissbold', -1); ROOM[v['kind']](canvas, p, v, t, b, r); canvas.restore(); canvas.restore()
    canvas.restore(); q = s.far_out((t - p['rooms'][0]['start'] - .55) / .5)
    if q > 0: box = (.788, .432 + .16 * (1 - q), .962, .432 + .16 * (1 - q) + .098); y.card(canvas, tuple(u + d for u, d in zip(box, (-.003, -.003, .003, .003))), .013, shade=.6, edge=None); m.crop(canvas, footage, box, p['head'][0], .011)


# ---- white pages --------------------------------------------------------------------------------------------------------------------

def broken(canvas, p, t, a, r, footage):
    """Parts on one line of light that ends in the result. One part drops out: the light stops at the hole and the result goes grey."""
    import skia
    y.paper(canvas, r); items = p['items'][:-1]; result = p['items'][-1]; n = len(items); lost = n // 2; fall = s.clamp((t - p['fall']) / .75); dead = s.smooth((t - p['dead']) / .3); mid = .5 * r - .010; look = 1 + .012 * a; canvas.translate(.5, .5 * r); canvas.scale(look, look); canvas.translate(-.5, -.5 * r); wide, gap = .098, .026; x = .062; screen = (.742, mid - .172, .742 + .194, mid + .172); live = 1 - s.smooth((t - p['fall'] - .10) / .25)
    xs = [x + k * (wide + gap) for k in range(n)]; hole = xs[lost] - gap; canvas.drawLine(xs[0] + wide, mid, screen[0], mid, m.paint((.80, .84, .90), 1, .0030)); reach = screen[0] if live > .5 else hole; tone = y._mix(m.RED, y.BLUE, live); canvas.drawLine(xs[0] + wide, mid, reach, mid, m.paint(tone, 1, .0044))
    for k in range(5): u = xs[0] + wide + ((t * .42 + k / 5) % 1) * (screen[0] - xs[0] - wide); u < reach and canvas.drawCircle(u, mid, .0055, m.paint(tone))
    if live < .5: canvas.drawCircle(hole, mid, .0085 + .004 * math.sin(9 * t), m.paint(m.RED))
    for k, v in enumerate(items):
        canvas.save(); q = s.far_out((a - .05 * k) / .4); box = (-wide / 2, -.080, wide / 2, .080); gone = k == lost and fall > 0; g = fall * fall if gone else 0
        if gone: canvas.concat(plane(turned(-50 * g, 20 * g, 24 * g), (0, .66 * g, -.10 * g), (xs[k] + wide / 2, mid)))
        else: canvas.translate(xs[k] + wide / 2, mid + .03 * (1 - q))
        off = k > lost and live < .5; canvas.drawRRect(y._round((box[0] - .003, box[1] + .005, box[2] + .003, box[3] + .011), .012), skia.Paint(Color=y._c((0, .02, .06), .36 * q), MaskFilter=y._blur(.010))); canvas.drawRRect(y._round(box, .011), m.paint((.16, .17, .20) if off else (.035, .085, .205), q)); canvas.drawRRect(y._round(box, .011), m.paint((.40, .42, .47) if off else m.RED if gone else y.SKY, q, .0022)); y.say(canvas, str(k + 1), 0, .020, .062, (.6, .62, .67) if off else (1, 1, 1), q, 'swissbold'); y.say(canvas, 'Part', 0, -.046, .0170, (.6, .62, .67) if off else (.70, .84, 1), q, 'swissbold'); canvas.restore()
        if gone: hollow = (xs[k], mid - .080, xs[k] + wide, mid + .080); canvas.drawRRect(y._round(hollow, .011), m.paint(m.RED, s.clamp(fall * 3), .0024, PathEffect=skia.DashPathEffect.Make([.012, .009], .05 * t))); m.mark(canvas, xs[k] + wide / 2, mid, .021, (t - p['fall'] - .42) / .3, m.RED, True)
    def face():
        w.tile(canvas, result, screen, .015, .30)
        if dead > 0: canvas.save(); canvas.clipRRect(y._round(screen, .015), skia.ClipOp.kIntersect, True); image = s._image(result['picture']); canvas.saveLayer(skia.Rect.MakeLTRB(*screen), skia.Paint(Alphaf=dead, ColorFilter=skia.ColorFilters.Matrix([.12, .24, .05, 0, .03, .12, .24, .05, 0, .03, .12, .24, .05, 0, .04, 0, 0, 0, 1, 0]))); w.screen(canvas, result['picture'], screen, .015); canvas.restore(); [canvas.drawRect(skia.Rect.MakeLTRB(screen[0] + .02 * math.sin(40 * t + k), u, screen[2], u + .006), m.paint((.9, .93, 1), .22 * (1 - s.clamp((t - p['dead']) / .5)))) for k, u in enumerate((mid - .10, mid - .02, mid + .07))]; canvas.restore(); canvas.drawRRect(y._round(screen, .015), m.paint(m.RED, dead, .0040))
    y.grown(canvas, screen, (a - .18) / .4, face); x = (screen[0] + screen[2]) / 2
    if dead <= 0: w.sign(canvas, x, screen[3] + .040, result['text'], None, (a - .4) / .3, .0220)
    else: w.sign(canvas, x, screen[3] + .040, result['note'] or 'Not that level', None, (t - p['dead'] + .06) / .28, .0220, m.RED, (1, 1, 1))


def climb(canvas, p, t, a, r, footage):
    """Steps grow and a logo jumps from one to the next, up to the line where the other one stands."""
    import skia
    y.paper(canvas, r, .7, t); steps, n = p['items'], len(p['items']); hops = p['hops']; far = max(0, sum(s.smooth((t - h) / .34) for h in hops) - 1); turn = (.5, .5 * r); z = 1.09 - .07 * s.smooth((t - p['start']) / max(.5, p['top'] - p['start'])); canvas.translate(*turn); canvas.scale(z, z); canvas.translate(-.5 + .035 * (1 - far / max(1, n - 1)), -.5 * r + .004); wide, gap = .108, .016; left = .5 - (n * wide + (n - 1) * gap) / 2; foot = .492; tall = lambda k: .058 + .048 * k; goal = foot - tall(n - 1); after = s.smooth((t - p['top']) / .3)
    canvas.drawLine(.10, goal, .90, goal, m.paint(y._mix((.62, .66, .74), m.OK, after), 1, .0024, PathEffect=skia.DashPathEffect.Make([.012, .009], 0)))
    for k, v in enumerate(steps):
        q = s.back((t - hops[k] + .16) / .36) if t > hops[k] - .16 else 0; x = left + k * (wide + gap); h = tall(k) * max(0, q)
        if h > .002: canvas.drawRRect(y._round((x, foot - h, x + wide, foot + .010), .010), skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, foot - h), (0, foot)], [y._c(y._mix(y.SKY, y.BLUE, k / max(1, n - 1))), y._c(y._mix((.86, .92, 1), y.SKY, .25))]))); y.say(canvas, v['text'], x + wide / 2, foot - h + .030, m.fit(v['text'], .0200, .88 * wide, 'swissbold'), (1, 1, 1), (t - hops[k]) / .25, 'swissbold')
    at = [(left - .070, foot - .040)] + [(left + k * (wide + gap) + wide / 2, foot - tall(k) - .040) for k in range(n)]; x, down = at[0]; air = 0
    for k, h in enumerate(hops): q = s.clamp((t - h) / .34); e = s.smooth(q); x += (at[k + 1][0] - at[k][0]) * e; down += (at[k + 1][1] - at[k][1]) * e; air = max(air, math.sin(math.pi * q) if q < 1 else 0)
    q = s.back(a / .4); down -= .052 * air; other = (min(.915, at[-1][0] + .125), goal - .040)
    for (u, k), file, size in ((other, p['logos'][0] if p['logos'] else None, s.back((a - .15) / .4) if a > .15 else 0), ((x, down), p['icon'], q)):
        g = .037 * max(.02, size)
        if file and size > 0: canvas.drawRRect(y._round((u - g, k - g + .006, u + g, k + g + .010), .014), skia.Paint(Color=y._c((.05, .08, .16), .30), MaskFilter=y._blur(.010))); canvas.drawRRect(y._round((u - g, k - g, u + g, k + g), .014), m.paint((1, 1, 1))); canvas.drawRRect(y._round((u - g, k - g, u + g, k + g), .014), m.paint((.84, .87, .92), 1, .0012)); y.picture(canvas, file, (u - .66 * g, k - .66 * g, u + .66 * g, k + .66 * g))
    if after > 0: q = s.clamp((t - p['top']) / .7); [canvas.drawCircle(at[-1][0], at[-1][1], .045 + (.07 + .03 * k) * s.out(q), m.paint(m.OK, .7 * (1 - q), .0026)) for k in range(2)]
    p['text'] and w.sign(canvas, .5, .080, p['text'], None, (a - .1) / .35, .0270)


def wall(canvas, p, t, a, r, footage):
    """Columns of videos on a wall that leans away; they run up and down, the camera draws back and the wall stands up."""
    import skia
    night(canvas, r, t, .5, .28, .8); items = p['items']; e = s.far_out(a / 2.6); turn = turned(40 - 16 * e, -18 + 9 * e, -13 + 5 * e); zoom = 1.75 - .62 * e + .02 * a; wide, high, gap = .250, .1406, .016; COLUMNS, ROWS = 5, 6; whole = ROWS * (high + gap)
    for c in range(COLUMNS):
        run = (.13 * a + .30 * s.far_out(a / 1.2)) * (1 if c % 2 else -1)
        for k in range(ROWS):
            v = items[(c * ROWS + k) % len(items)]; down = ((k * (high + gap) + run) % whole) - whole / 2; at = ((c - (COLUMNS - 1) / 2) * (wide + gap), down, 0); x, up = point(turn, at, zoom=zoom)
            if not v['picture'] or not (-.35 < x < 1.35 and -.35 < up < r + .35): continue
            edge = s.smooth((whole / 2 - abs(down)) / .10); canvas.save(); canvas.concat(plane(turn, at, zoom=zoom)); box = (-wide / 2, -high / 2, wide / 2, high / 2); w.screen(canvas, v['picture'], box, .009, edge); canvas.drawRRect(y._round(box, .009), m.paint((1, 1, 1), .28 * edge, .0014)); canvas.restore()
    q = (t - p['shown']) / .42
    if q > 0 and p['brand']:                                                  # the name of a product, then the product itself on the same card
        flip = w.ease((t - p['demo_at']) / .6); back = flip > .5; wide, tall_ = .225 + .085 * s.smooth(flip * 2 - 1) if back else .225, .112 + .042 * s.smooth(flip * 2 - 1) if back else .112; canvas.save(); canvas.concat(plane(turned(0, 40 * (1 - s.back(q)) + (180 * flip if not back else 180 * flip - 180), 0), (0, 0, .5 * (1 - s.far_out(q))), zoom=1 + .02 * max(0, t - p['shown']))); g = s.clamp(q * 3); box = (-wide, -tall_, wide, tall_); canvas.drawRRect(y._round(tuple(u + e for u, e in zip(box, (0, .008, 0, .016))), .022), skia.Paint(Color=y._c((0, 0, .02), .7 * g), MaskFilter=y._blur(.026)))
        if back: v = p['demo']; w.screen(canvas, v['picture'], box, .018); canvas.drawRRect(y._round(box, .018), m.paint((1, 1, 1), 1, .0040))
        else:
            canvas.drawRRect(y._round(box, .022), m.paint((.030, .036, .030), g)); canvas.drawRRect(y._round(box, .022), m.paint((.45, .55, .30), g, .0016)); n = len(p['brand'])
            for k, (text, tone) in enumerate(p['brand']): y.say(canvas, text, 0, .032 + .078 * (k - (n - 1) / 2) - .004, m.fit(text, .088, .39, 'black'), tuple(tone), (t - p['shown'] - .10 - .10 * k) / .3, 'black')
        canvas.restore(); p['tag'] and w.sign(canvas, .5, .5 * r + (.200 if back else .165), p['tag'], None, (t - p['tag_at']) / .3, .0290, m.OK, (1, 1, 1))
    elif q > 0: canvas.save(); canvas.concat(plane(turned(0, 40 * (1 - s.back(q)), 0), (0, 0, .5 * (1 - s.far_out(q))), zoom=1 + .02 * max(0, t - p['shown']))); g = s.clamp(q * 3); canvas.drawRRect(y._round((-.225, -.108, .225, .124), .026), skia.Paint(Color=y._c((0, 0, .02), .6 * g), MaskFilter=y._blur(.026))); canvas.drawRRect(y._round((-.225, -.112, .225, .112), .026), m.paint((1, 1, 1), g)); y.say(canvas, p['title'], 0, .030, m.fit(p['title'], .118, .39, 'swissbold'), y.BLUE, g, 'swissbold'); p['text'] and y.say(canvas, p['text'], 0, .078, m.fit(p['text'], .0290, .38, 'swissbold'), y.INK, g, 'swissbold'); canvas.restore()


def browser(canvas, p, t, a, r, footage):
    """The window leans in and stands up; a search is typed; the real page comes up and the camera goes to what is clicked."""
    import skia
    y.paper(canvas, r, .6, t); lean = 1 - s.far_out(a / 1.1); opened = s.far_out((t - p['open']) / .45); near = w.glide((t - p['open'] - .35) / 1.0); W, H = .80, .80 * .5625; top = .034; spot = (-W / 2 + .33 * W, -H / 2 + .545 * H); zoom = 1 + .012 * a + .62 * near; canvas.concat(plane(turned(12 * lean + 5 * near * math.sin(.5 * a), -30 * lean - 5 * near, 0), (-spot[0] * near, -spot[1] * near, 0), (.5, .5 * r), zoom=zoom)); x0, y0, x1, y1 = -W / 2, -H / 2 - top / 2, W / 2, H / 2 + top / 2; page = (x0, y0 + top, x1, y1)
    canvas.drawRRect(y._round((x0 - .010, y0 + .012, x1 + .004, y1 + .024), .016), skia.Paint(Color=y._c((.05, .08, .16), .34), MaskFilter=y._blur(.020))); canvas.save(); canvas.clipRRect(y._round((x0, y0, x1, y1), .014), skia.ClipOp.kIntersect, True); canvas.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), m.paint((1, 1, 1))); canvas.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, page[1]), m.paint((.915, .925, .945))); m.lights(canvas, x0 + .018, y0 + top / 2, .0045); bar = (x0 + .075, y0 + .0065, x1 - .075, y0 + top - .0065); canvas.drawRRect(y._round(bar, .0105), m.paint((1, 1, 1))); y.say(canvas, (p['label'] or 'website') if t > p['open'] else 'New tab', bar[0] + .016, bar[1] + .0148, .0128, (.28, .31, .38), 1, 'swiss', -1); show = None; pressed = 0
    shots = [v for v in p['items'] if v['picture']]; index = 0
    for c in p['clicks']: index = c.get('show', index) if t > c['at'] + .05 else index; pressed = max(pressed, 1 - abs(t - c['at']) / .09)
    text = p['text']; field = (-.265, -.040, .265, .022); q0, q1 = p['type']
    if opened < 1:
        p['icon'] and y.picture(canvas, p['icon'], (-.040, -.150, .040, -.070)); y.card(canvas, field, .031, shade=.16); canvas.drawCircle(field[0] + .031, -.011, .0085, m.paint((.45, .49, .57), 1, .0022)); canvas.drawLine(field[0] + .037, -.005, field[0] + .044, .002, m.paint((.45, .49, .57), 1, .0022)); seen = text[:round(len(text) * s.clamp((t - q0) / max(.1, q1 - q0)))]; em = .0235; seen and y.say(canvas, seen, field[0] + .058, -.0025, em, y.INK, 1, 'swiss', -1)
        if t < q1 + .1: u = field[0] + .061 + s.width(seen, 'swiss') * em; canvas.drawLine(u, -.022, u, .004, m.paint(y.BLUE, 1, .0018))
        go = (-.058, .050, .058, .088); hit = max(0, 1 - abs(t - p['open'] + .16) / .10); canvas.drawRRect(y._round(go, .019), m.paint(y._mix((.94, .95, .97), y.BLUE, s.smooth((t - q1) / .15)))); y.say(canvas, 'Search', 0, .0755, .0180, y._mix(y.INK, (1, 1, 1), s.smooth((t - q1) / .15)), 1, 'swissbold')
    if opened > 0 and shots: canvas.save(); canvas.translate(0, .10 * (1 - opened)); w.screen(canvas, shots[min(index, len(shots) - 1)]['picture'], page, 0, s.clamp(opened * 1.6)); canvas.restore()
    canvas.restore(); canvas.drawRRect(y._round((x0, y0, x1, y1), .014), m.paint((.80, .83, .88), 1, .0013)); track = [(p['open'] - .55, (.20, .16)), (p['open'] - .18, (.02, .070))] + [(c['at'], (page[0] + c['x'] * W, page[1] + c['y'] * H)) for c in p['clicks']]; x, down = track[0][1]
    for (t0, here), (t1, there) in zip(track, track[1:]): go = w.ease(s.clamp((t - max(t0 + .08, t1 - .55)) / max(.1, min(.50, t1 - t0 - .10)))); x += (there[0] - here[0]) * go; down += (there[1] - here[1]) * go
    for c in p['clicks']: q = (t - c['at']) / .45; 0 < q < 1 and canvas.drawCircle(page[0] + c['x'] * W, page[1] + c['y'] * H, .008 + .022 * s.out(q), m.paint(y.BLUE, .8 * (1 - q), .0022))
    t > p['open'] - .6 and m.cursor(canvas, x, down, .022 / (1 + .35 * near), max(pressed, 1 - abs(t - p['open'] + .16) / .09, 0))


def layers(canvas, p, t, a, r, footage):
    """First one card from the front; then the camera goes round it, it comes apart and one sees what lies below. A line leads from every sheet to its name."""
    import skia
    y.paper(canvas, r, .8, t); q = w.ease((t - p['apart']) / 1.15); items = p['items']; n = len(items); turn = turned(-57 * q, 0, -34 * q + 4 * q * math.sin(.5 * a)); see = dict(centre=(.5 - .150 * q, .5 * r - .010 * q), zoom=1 + .010 * a - .02 * q); half = .150 - .022 * q
    for k in reversed(range(n)):                                              # the lowest first
        v = items[k]; since = t - max(v['start'], p['apart'] + .15) if k else a; on = s.far_out(since / .5) if k else s.back(a / .42)
        if on <= 0: continue
        lift = (.176 * ((n - 1) / 2 - k)) * q + (.10 * (1 - on) if not k else -.12 * (1 - on)); mat = lambda d=0.: plane(turn, (0, 0, -lift + d), **see); alpha = s.clamp(since * 5); box = (-half, -half, half, half); tone = ((1, 1, 1), (.90, .945, 1), (.955, .965, .985))[k % 3]
        canvas.save(); canvas.concat(mat(.05 * q + .012)); canvas.drawRRect(y._round((-half * .97, -half * .97, half * .97, half * .97), .034), skia.Paint(Color=y._c((.06, .12, .28), .26 * alpha), MaskFilter=y._blur(.022))); canvas.restore()
        for d in range(5, 0, -1): canvas.save(); canvas.concat(mat(.0034 * d)); canvas.drawRRect(y._round(box, .034), m.paint(y._mix(tone, (.42, .56, .84), .45), alpha)); canvas.restore()
        canvas.save(); canvas.concat(mat()); canvas.drawRRect(y._round(box, .034), m.paint(tone, alpha)); canvas.drawRRect(y._round(box, .034), m.paint(y.SKY if q > .3 else (.84, .87, .92), alpha, .0016)); z = .078; v['picture'] and y.picture(canvas, v['picture'], (-z, -z, z, z), a=alpha); canvas.restore()
        if q > .55:
            u, down = point(turn, (half * .80, half * .10, -lift), **see); go = s.smooth((t - max(v['start'], p['apart'] + .75) - .10) / .35); path = skia.Path(); path.moveTo(u, down); path.lineTo(.655, down); y.run(canvas, path, go, y.BLUE, .0026); go > 0 and canvas.drawCircle(u, down, .0060, m.paint(y.BLUE)); y.say(canvas, v['text'], .672, down + .003, m.fit(v['text'], .0370, .27, 'swissbold'), y.INK, (go - .5) / .5, 'swissbold', -1); v['note'] and y.say(canvas, v['note'], .672, down + .033, m.fit(v['note'], .0210, .27), y.SOFT, (go - .6) / .4, 'swiss', -1)
    if q < .5 and p['title']: y.say(canvas, p['title'], .5, .5 * r + half + .058, .0340, y.INK, min((a - .25) / .3, (.4 - q) / .2), 'swissbold')


PAGE = dict(rooms=rooms, broken=broken, climb=climb, wall=wall, browser=browser, layers=layers)


# ---- on the footage -----------------------------------------------------------------------------------------------------------------

def roles(canvas, p, t, a, r):
    """Left his name and what he is, line after line. Right one clip of his work: seen through the viewfinder, graded, framed, on the timeline."""
    import skia
    y.say(canvas, p['title'], .055, .135, m.fit(p['title'], .0440, .29, 'swissbold'), (1, 1, 1), (t - p['name_at']) / .35, 'swissbold', -1); q = s.far_out((t - p['name_at'] - .15) / .5); q > 0 and canvas.drawLine(.056, .154, .056 + .10 * q, .154, m.paint(y.SKY, 1, .0036)); now = -1
    for n, (name, at) in enumerate(p['roles']):
        if t < at: break
        now = n
    for n, (name, at) in enumerate(p['roles']):
        b = t - at; on = 1 if n == now else .62; y.say(canvas, name, .078, .212 + .054 * n, .0370, y._mix((.70, .75, .84), (1, 1, 1), 1 if n == now else 0), b / .28, 'swissbold', -1); g = s.far_out(b / .3); b > 0 and canvas.drawRRect(y._round((.056, .212 + .054 * n - .028 * g, .0605, .212 + .054 * n + .002), .002), m.paint(y.SKY, on))
    v = p['work']; box = x0, y0, x1, y1 = (.668, .118, .946, .2744)
    if now < 0 or not v.get('picture'): return
    b = t - p['roles'][0][1]; since = t - p['roles'][now][1]; k = now % 4
    def face():
        w.tile(canvas, v, box, .012, .5); canvas.save(); canvas.clipRRect(y._round(box, .012), skia.ClipOp.kIntersect, True); ink = m.paint((1, 1, 1), .9, .0018); X, Y = lambda u: x0 + u * (x1 - x0), lambda d: y0 + d * (y1 - y0)
        if k == 0: [canvas.drawLine(X(u), Y(d), X(u + e * .10), Y(d), ink) or canvas.drawLine(X(u), Y(d), X(u), Y(d + f * .16), ink) for u, e in ((.06, 1), (.94, -1)) for d, f in ((.12, 1), (.88, -1))]; (t * 1.8) % 1 < .65 and canvas.drawCircle(X(.115), Y(.212), .0048, m.paint((.95, .18, .16))); y.say(canvas, 'REC', X(.150), Y(.215) + .0058, .0165, (1, 1, 1), 1, 'swissbold', -1); canvas.drawLine(X(.47), Y(.5), X(.53), Y(.5), ink); canvas.drawLine(X(.5), Y(.45), X(.5), Y(.55), ink)
        elif k == 1:                                                            # flat to the right of the line, graded to the left
            u = X(.12 + .80 * s.smooth(since / .55)); canvas.save(); canvas.clipRect(skia.Rect.MakeLTRB(u, y0, x1, y1)); canvas.saveLayer(skia.Rect.MakeLTRB(*box), skia.Paint(ColorFilter=skia.ColorFilters.Matrix([.34, .22, .05, 0, .24, .13, .43, .05, 0, .24, .13, .22, .26, 0, .25, 0, 0, 0, 1, 0]))); w.screen(canvas, v['picture'], box, .012); canvas.restore(); canvas.restore(); canvas.drawLine(u, y0, u, y1, m.paint((1, 1, 1), 1, .0028)); [canvas.drawCircle(X(.16 + .13 * j), Y(.80), .0135, m.paint(c, 1, .0042)) or canvas.drawCircle(X(.16 + .13 * j) + .005 * math.cos(3 * since + j), Y(.80) + .005 * math.sin(3 * since + j), .0028, m.paint((1, 1, 1))) for j, c in enumerate(((.95, .36, .32), (.34, .85, .48), (.36, .56, 1)))]
        elif k == 2: [canvas.drawLine(X(u), y0, X(u), y1, m.paint((1, 1, 1), .55, .0012)) or canvas.drawLine(x0, Y(u), x1, Y(u), m.paint((1, 1, 1), .55, .0012)) for u in (1 / 3, 2 / 3)]; z = .040 - .012 * s.far_out(since / .5); canvas.drawRect(skia.Rect.MakeLTRB(X(.5) - z, Y(.45) - z, X(.5) + z, Y(.45) + z), m.paint((1, .80, .20), 1, .0024))
        else:
            canvas.drawRect(skia.Rect.MakeLTRB(x0, Y(.66), x1, y1), m.paint((.05, .06, .08), .95)); [canvas.drawRRect(y._round((X(u) + .001, Y(.72 + .13 * row), X(u + (e - u) * s.far_out((since - .04 * j) / .3)), Y(.72 + .13 * row) + .0165), .002), m.paint(c)) for row, c, spans in ((0, (.52, .40, .82), ((.05, .28), (.36, .62), (.70, .92))), (1, (.24, .50, .80), ((.02, .34), (.35, .57), (.58, .97)))) for j, (u, e) in enumerate(spans)]; u = X(.10 + .30 * since); canvas.drawLine(u, Y(.66), u, y1, m.paint((.95, .30, .27), 1, .0024))
        canvas.restore()
    y.grown(canvas, box, b / .4, face)


def scan(canvas, p, t, a, r):
    """A frame closes round him like a machine that recognises things, names him - and is wrong."""
    import skia
    hx, hy, rx, ry = p['head']; q = s.far_out(a / .45); wrong = s.smooth((t - p['wrong']) / .2); jump = .004 * math.sin(int(t * 8) * 2.4); k = 1.9 - .65 * q; box = (hx - k * rx * 1.35 + jump, max(.05 * r, (hy - k * ry * .98) * r), hx + k * rx * 1.35 + jump, min(.93 * r, (hy + k * ry * 1.35) * r)); tone = y._mix(y.SKY, (1, .27, .25), wrong); ink = m.paint(tone, q, .0040); long = .040
    for u, e in ((box[0], 1), (box[2], -1)):
        for d, f in ((box[1], 1), (box[3], -1)): path = skia.Path(); path.moveTo(u + e * long, d); path.lineTo(u, d); path.lineTo(u, d + f * long); canvas.drawPath(path, ink)
    p_ = p['items'][0]; em = .0300; wide = s.width(p_['text'], 'swissbold') * em + .048; x = box[2] + .022; x = min(x, .955 - wide); at = box[1] + .060; pill = (x, at - .030, x + wide, at + .030)
    def face(): y.card(canvas, pill, .030, tone, shade=.45, edge=None); y.say(canvas, p_['text'], x + .024, at + .0105, em, (1, 1, 1), 1, 'swissbold', -1); g = s.width(p_['text'], 'swissbold') * em; wrong > 0 and canvas.drawLine(x + .020, at, x + .020 + (g + .008) * wrong, at, m.paint((1, 1, 1), 1, .0042))
    y.grown(canvas, pill, (a - .28) / .3, face); m.mark(canvas, pill[2] - .004, pill[1] + .004, .0165, (t - p['wrong'] - .05) / .28, (.86, .14, .13), True)
    if p_['note']: em = .0270; wide = s.width(p_['note'], 'swissbold') * em + .048; low = (x, at + .046, x + wide, at + .098); y.grown(canvas, low, (t - p['wrong'] - .28) / .3, lambda: (y.card(canvas, low, .026, (1, 1, 1), shade=.4, edge=None), y.say(canvas, p_['note'], x + .024, at + .0815, em, y.INK, 1, 'swissbold', -1)))


TOP = dict(roles=roles, scan=scan)
