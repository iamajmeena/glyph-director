"""Pictures of YouTube Edit: white pages, connected cards, a glowing time line, dark steps. Everything is drawn in shares of the frame's width. The footage keeps its own colours."""
import math
from functools import lru_cache
from . import space as s

INK, SOFT, BLUE, SKY, PAPER, GREEN = (.055, .070, .110), (.42, .46, .53), (.13, .38, .95), (.36, .62, 1.0), (.985, .988, .995), (.16, .78, .42)
STRAIGHT = {'bad': (.90, .20, .22), 'good': (.10, .66, .36)}


def _c(c, a=1): return s._colour(c, s.clamp(a))
def _blur(v):
    import skia
    return skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1e-5, v))
def _round(box, r):
    import skia
    return skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(*box), r, r)
def _mix(a, b, q): return tuple(x + (y - x) * q for x, y in zip(a, b))
def _smooth():
    import skia
    return skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


@lru_cache(maxsize=800)
def _outline(text, font):
    import skia
    path = skia.Path()
    for letter, at, _ in s.shape(text, font): path.addPath(letter, at, 0)
    return path


def say(canvas, text, x, y, em, tone, q=1, font='tight', align=0, glow=0, soft=0):
    """One text with its middle (0), left (-1) or right (1) at x. q: how far it has come (0-1): it rises a little out of a blur."""
    import skia
    if q <= 0: return
    e = s.out(q); wide = s.width(text, font) * em; canvas.save(); canvas.translate(x - wide * (align + 1) / 2, y + .42 * em * (1 - e)); canvas.scale(em, em); path = _outline(text, font); blur = max(soft, .16 * (1 - e))
    if glow: canvas.drawPath(path, skia.Paint(Color=_c(tone, glow * e), MaskFilter=_blur(.16)))
    canvas.drawPath(path, skia.Paint(Color=_c(tone, e), AntiAlias=True, **({'MaskFilter': _blur(blur)} if blur > .012 else {}))); canvas.restore()


def card(canvas, box, corner=.014, tone=(1, 1, 1), a=1, edge=(.86, .885, .925), shade=.16, line=.0011):
    import skia
    x0, y0, x1, y1 = box; canvas.drawRRect(_round((x0, y0 + .008, x1, y1 + .012), corner), skia.Paint(Color=_c((.10, .16, .30), shade * a), MaskFilter=_blur(.011))); canvas.drawRRect(_round(box, corner), skia.Paint(Color=_c(tone, a), AntiAlias=True))
    if edge: canvas.drawRRect(_round(box, corner), skia.Paint(Color=_c(edge, a), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=line))


def picture(canvas, file, box, a=1, corner=.010, k=1.0):
    """A photo fills the box, a cut-out thing stands inside it."""
    import skia
    from .cards import opaque
    image = s._image(file); x0, y0, x1, y1 = box; full = opaque(file); z = (max if full else min)((x1 - x0) / image.width(), (y1 - y0) / image.height()) * k; w, h = image.width() * z, image.height() * z; canvas.save()
    if full: canvas.clipRRect(_round(box, corner), skia.ClipOp.kIntersect, True)
    canvas.drawImageRect(image, skia.Rect.MakeXYWH((x0 + x1 - w) / 2, (y0 + y1 - h) / 2, w, h), _smooth(), skia.Paint(AntiAlias=True, Alphaf=s.clamp(a))); canvas.restore()


def run(canvas, path, q, tone, wide, head=0, a=1, dash=None):
    """A line that draws itself; head: size of the point it ends in."""
    import skia
    if q <= 0: return
    m = skia.PathMeasure(path, False); long = m.getLength(); part = skia.Path(); m.getSegment(0, long * s.clamp(q), part, True); paint = skia.Paint(Color=_c(tone, a), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=wide, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    line = skia.Paint(paint)
    if dash: line.setPathEffect(skia.DashPathEffect.Make(list(dash), 0))
    canvas.drawPath(part, line)
    if head and q > .12:
        at, way = m.getPosTan(long * s.clamp(q)); angle = math.atan2(way.y(), way.x()); tip = skia.Path()
        for turn in (2.55, -2.55): tip.moveTo(at.x(), at.y()); tip.lineTo(at.x() + head * math.cos(angle + turn), at.y() + head * math.sin(angle + turn))
        canvas.drawPath(tip, paint)


def grown(canvas, box, q, work):
    """`work` drawn while its box comes up out of nothing: a little smaller, lower and see-through first."""
    import skia
    if q <= 0: return
    e = s.far_out(q); x, y = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2; k = .93 + .07 * e; canvas.save(); canvas.translate(x, y + .014 * (1 - e)); canvas.scale(k, k); canvas.translate(-x, -y)
    if q < 1: m = .06; canvas.saveLayer(skia.Rect.MakeLTRB(box[0] - m, box[1] - m, box[2] + m, box[3] + m), skia.Paint(Alphaf=s.clamp(q * 2.2), **({'ImageFilter': skia.ImageFilters.Blur(.006 * (1 - e), .006 * (1 - e))} if e < .97 else {})))
    work()
    if q < 1: canvas.restore()
    canvas.restore()


# ---- pages -----------------------------------------------------------------------------------------------------------------------

def paper(canvas, r, glow=0, t=0):
    """White paper with a grid one hardly sees; glow: a pale blue light in the middle."""
    import skia
    canvas.drawRect(skia.Rect.MakeWH(1, r), skia.Paint(Color=_c(PAPER))); step = .040; thin = skia.Paint(Color=_c((.30, .42, .65), .075), StrokeWidth=.0008)
    for n in range(1, int(1 / step) + 1): canvas.drawLine(n * step, 0, n * step, r, thin)
    for n in range(1, int(r / step) + 1): canvas.drawLine(0, n * step, 1, n * step, thin)
    canvas.drawRect(skia.Rect.MakeWH(1, r), skia.Paint(Shader=skia.GradientShader.MakeRadial((.5, .5 * r), .62, [_c(PAPER, 0 if not glow else 0), _c(PAPER, .92)], [.35, 1])))
    if glow: canvas.drawRect(skia.Rect.MakeWH(1, r), skia.Paint(Shader=skia.GradientShader.MakeRadial((.5, .5 * r), .30 + .02 * math.sin(t), [_c((.62, .79, 1), .80 * glow), _c((.72, .85, 1), .34 * glow), _c((.8, .9, 1), 0)], [0, .5, 1])))


def words(canvas, rows, t, chief=BLUE, ink=INK):
    for text, x, y, em, start, strong in rows:
        q = (t - start) / .34
        if q > 0: say(canvas, text, x, y, em, _mix((.66, .69, .75), chief if strong else ink, s.smooth(q * .8)), q, 'tightbold' if strong and False else 'tight')


def note(canvas, p, t, a, r, footage):
    paper(canvas, r); k = 1.035 - .012 * min(a, 5) ; canvas.translate(.5, .5 * r); canvas.scale(k, k); canvas.translate(-.5, -.5 * r - .004 * a)
    if p.get('icon'):                                                          # it spins up from a dot
        q = s.clamp(a / .55); e = s.back(q); y = .325 * r; z = .055 * max(.02, e); canvas.save(); canvas.translate(.5, y); canvas.rotate(-150 * (1 - s.far_out(q))); picture(canvas, p['icon'], (-z, -z, z, z), a=q * 5); canvas.restore()
    words(canvas, p['text'], t)


def inside(canvas, v, box, t, number=0):
    """The face of one card: picture above, short text below."""
    x0, y0, x1, y1 = box; wide, high = x1 - x0, y1 - y0; pad = .055 * wide; card(canvas, box); small = high < .2; foot = y1 - (.285 if v.get('note') else .34 if small else .22) * high
    if v['picture']: picture(canvas, v['picture'], (x0 + pad, y0 + pad, x1 - pad, foot), corner=.009, k=1 if not str(v['picture']).endswith('_3d.png') else .72)
    em = min(.0215, .88 * wide / s.width(v['text'], 'tightbold')); y = foot + (.13 if small else .105) * high + .3 * em if v['picture'] else (y0 + y1) / 2 + .3 * em; say(canvas, v['text'], (x0 + x1) / 2, y, em, STRAIGHT.get(v['tone'], INK), (t - v['start'] - .12) / .3, 'tightbold')
    if v.get('note'): em2 = min(.0135, .88 * wide / s.width(v['note'], 'tight')); say(canvas, v['note'], (x0 + x1) / 2, y + .024, em2, SOFT, (t - v['start'] - .22) / .3)
    if number:
        import skia
        canvas.drawCircle(x0 + .004, y0 + .004, .0145, skia.Paint(Color=_c(BLUE), AntiAlias=True)); say(canvas, str(number), x0 + .004, y0 + .0105, .018, (1, 1, 1), 1, 'tightbold')


def _camera(track, t):
    now = track[0][1]
    for (_, a), (at, b) in zip(track, track[1:]): now += (b - a) * s.smooth((t - at) / .85)
    return now


def chain(canvas, p, t, a, r, footage):
    """The whole picture draws back and is a card; a blue line leaves it and finds one card after another."""
    import skia
    paper(canvas, r); q = s.smooth(a / .62) if a < .62 else 1; x0, y0, x1, y1 = p['me']; box = tuple(u + (v - u) * q for u, v in zip((0, 0, 1, r), (x0, y0, x1, y1))); canvas.save(); canvas.translate(.5 - _camera(p['camera'], t), 0); mid = .5 * r; left = x1
    for n, v in enumerate(p['items']):                                         # the line first, it lies under the cards
        path = skia.Path(); path.moveTo(left, mid); far = v['box'][0]; path.lineTo(far, mid) if n % 2 == 0 and False else path.cubicTo(left + .4 * (far - left), mid - .018 * (-1) ** n, left + .6 * (far - left), mid + .018 * (-1) ** n, far - .003, mid)
        run(canvas, path, s.smooth((t - v['start'] + .26) / .30), BLUE, .0030, .013); left = v['box'][2]
        if t > v['start'] - .26: canvas.drawCircle(path.getPoint(0).x(), mid, .0055, skia.Paint(Color=_c(BLUE), AntiAlias=True))
    for n, v in enumerate(p['items']): grown(canvas, v['box'], (t - v['start']) / .42, lambda v=v, n=n: inside(canvas, v, v['box'], t, n + 1))
    if q > .02: card(canvas, box, .016 * q, a=q)
    canvas.save(); canvas.clipRRect(_round(box, .016 * q), skia.ClipOp.kIntersect, True); canvas.drawImageRect(footage, skia.Rect.MakeLTRB(*box), _smooth(), skia.Paint(AntiAlias=True)); canvas.restore()
    if p['label']: em = .021; wide = s.width(p['label'], 'tightbold') * em + .040; x = (x0 + x1) / 2; pill = (x - wide / 2, y1 + .022, x + wide / 2, y1 + .062); grown(canvas, pill, (a - .55) / .35, lambda: (card(canvas, pill, .020, _mix((1, 1, 1), SKY, .16), edge=SKY, shade=.06), say(canvas, p['label'], x, pill[1] + .027, em, BLUE, 1, 'tightbold')))
    canvas.restore()


def orbit(canvas, p, t, a, r, footage):
    import skia
    paper(canvas, r, s.smooth(a / .5), t); cx, cy, ra, rb = p['ring']; q = s.far_out((a - .15) / .8); ring = skia.Path(); ring.addArc(skia.Rect.MakeLTRB(cx - ra, cy - rb, cx + ra, cy + rb), -90, 359.9); run(canvas, ring, q, (.55, .70, .95), .0013, a=.75)
    for n, v in enumerate(p['items']):
        b = t - v['start']; x, y = v['x'], v['y'] + .0022 * math.sin(1.1 * t + n); wide, high = .186, .142; box = (x - wide / 2, y - high / 2, x + wide / 2, y + high / 2)
        dx, dy = cx - x, cy - y; far = math.hypot(dx, dy); ux, uy = dx / far, dy / far; lean = .030 * (1 if n % 2 else -1); reach = min(abs(wide / 2 / ux) if ux else 9, abs(high / 2 / uy) if uy else 9) + .008; stop = min(abs(.135 / ux) if abs(ux) > 1e-6 else 9, abs(.052 / uy) if abs(uy) > 1e-6 else 9) + .010
        if far - reach - stop > .025: path = skia.Path(); path.moveTo(x + ux * reach, y + uy * reach); path.quadTo((x + cx) / 2 - uy * lean, (y + cy) / 2 + ux * lean, cx - ux * stop, cy - uy * stop); run(canvas, path, s.smooth((b - .22) / .34), BLUE, .0028, .012)
        grown(canvas, box, b / .4, lambda v=v, box=box: inside(canvas, v, box, t))
    grown(canvas, (cx - .13, cy - .05, cx + .13, cy + .05), a / .4, lambda: (card(canvas, (cx - .13, cy - .046, cx + .13, cy + .046), .046, BLUE, edge=None, shade=.34), say(canvas, p['middle'], cx, cy + .35 * p['em'], p['em'], (1, 1, 1), 1, 'tightbold')))


def chapter(canvas, p, t, a, r, footage):
    import skia
    canvas.drawRect(skia.Rect.MakeWH(1, r), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (1, r)], [_c((.90, .955, 1)), _c((.975, .99, 1)), _c((.83, .92, 1))], [0, .5, 1]))); k = 1.03 - .010 * a; canvas.translate(.5, .5 * r); canvas.scale(k, k); canvas.translate(-.5, -.5 * r); y = .5 * r + .32 * p['em'] + (.012 if p['label'] else 0); small = (p['label'] + ' ' + p['number']).strip()
    if small: em = .026; wide = s.width(small, 'tightbold') * em + .036; top = y - p['em'] * .78 - .070; box = (.5 - wide / 2, top, .5 + wide / 2, top + .044); grown(canvas, box, a / .35, lambda: (card(canvas, box, .009, (1, 1, 1), edge=BLUE, shade=.05, line=.0018), say(canvas, small, .5, top + .031, em, BLUE, 1, 'tightbold')))
    b = a - .14; em = p['em']; wide = s.width(p['title'], 'tightbold') * em; e = s.far_out(b / .55)
    if b > 0: canvas.save(); canvas.translate(.5 - wide / 2, y + .30 * em * (1 - e)); canvas.scale(em, em); path = _outline(p['title'], 'tightbold'); blur = .14 * (1 - e); canvas.drawPath(path, skia.Paint(AntiAlias=True, Alphaf=e, Shader=skia.GradientShader.MakeLinear([(0, -.75), (wide / em, .1)], [_c((.05, .20, .62)), _c(BLUE), _c((.20, .66, 1))], [0, .55, 1]), **({'MaskFilter': _blur(blur)} if blur > .01 else {}))); canvas.restore()
    for n in range(p['count']): on = str(n + 1) == p['number']; q = s.far_out((a - .35 - .06 * n) / .35); x = .5 + (n - (p['count'] - 1) / 2) * .034; canvas.drawRRect(_round((x - (.013 if on else .006) * q, y + .062, x + (.013 if on else .006) * q, y + .074), .006), skia.Paint(Color=_c(BLUE if on else (.70, .80, .93), q), AntiAlias=True))


def prompt(canvas, p, t, a, r, footage):
    """A window in which somebody types; at the end the button is pressed."""
    import skia
    paper(canvas, r, .5 * s.smooth(a / .5), t); k = 1 + .010 * a; canvas.translate(.5, .5 * r); canvas.scale(k, k); canvas.translate(-.5, -.5 * r); x0, y0, x1, y1 = p['box']
    if p['title']: say(canvas, p['title'], .5, y0 - .030, .030, INK, a / .35, 'tightbold')
    def window():
        card(canvas, p['box'], .024, shade=.24); q = s.clamp((t - p['press']) / .10) * (1 - s.clamp((t - p['press'] - .10) / .14)); z = .0215 * (1 - .14 * q); ready = t > p['text'][-1][4]; canvas.drawCircle(x1 - .043, y1 - .040, z, skia.Paint(Color=_c(BLUE if ready else (.80, .84, .90)), AntiAlias=True)); up = skia.Path(); up.moveTo(x1 - .043, y1 - .031); up.lineTo(x1 - .043, y1 - .049); run(canvas, up, 1, (1, 1, 1), .0030, .010)
        canvas.drawLine(x0 + .036, y1 - .040, x0 + .052, y1 - .040, skia.Paint(Color=_c(SOFT), StrokeWidth=.0022, AntiAlias=True)); canvas.drawLine(x0 + .044, y1 - .048, x0 + .044, y1 - .032, skia.Paint(Color=_c(SOFT), StrokeWidth=.0022, AntiAlias=True)); at = (x0 + .036, p['text'][0][2])
        for text, x, y, em, start, _ in p['text']:
            b = t - start; seen = text[:max(0, round(len(text) * s.clamp(b / .16)))]; wide = s.width(text, 'tight') * em
            if seen: say(canvas, seen, x - wide / 2, y, em, INK, 1, align=-1); at = (x - wide / 2 + s.width(seen, 'tight') * em + .003, y)
        if t < p['press'] and (t * 2.2) % 1 < .62: canvas.drawRect(skia.Rect.MakeXYWH(at[0], at[1] - .024, .0018, .030), skia.Paint(Color=_c(BLUE)))
    grown(canvas, p['box'], a / .42, window)


PAGE = {'note': note, 'chain': chain, 'orbit': orbit, 'chapter': chapter, 'prompt': prompt}


def draw_page(canvas, piece, t, footage, size):
    W, H = size; canvas.save(); canvas.scale(W, W); canvas.save(); PAGE[piece['mode']](canvas, piece, t, t - piece['start'], H / W, footage); canvas.restore(); canvas.restore()


# ---- on the footage ---------------------------------------------------------------------------------------------------------------

def _dark(canvas, r, a, top=.55, most=.62):
    import skia
    canvas.drawRect(skia.Rect.MakeWH(1, r), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, top * r), (0, r)], [_c((0, .01, .03), 0), _c((0, .01, .03), most * a)])))


def spread(canvas, p, t, a, r):
    for text, x, y, em, start, _ in p['text']: say(canvas, text, x, y, em, (1, 1, 1), (t - start) / .32, 'tight', glow=.55)


def points(canvas, p, t, a, r):
    """A line of light grows from the left edge; at every point a ring opens and its name comes up."""
    import skia
    _dark(canvas, r, s.smooth(a / .4)); y = p['y']; at = -.02
    for v in p['items']: at += (v['x'] - at) * s.smooth((t - v['start'] + .30) / .42)
    if t > p['items'][-1]['start'] + .25: at += (1.02 - at) * s.smooth((t - p['items'][-1]['start'] - .25) / 1.1)
    canvas.drawLine(0, y, 1, y, skia.Paint(Color=_c((1, 1, 1), .16 * s.smooth(a / .4)), StrokeWidth=.0016)); canvas.drawLine(0, y, at, y, skia.Paint(Color=_c(SKY, .85), StrokeWidth=.007, MaskFilter=_blur(.005))); canvas.drawLine(0, y, at, y, skia.Paint(Color=_c((.92, .97, 1)), StrokeWidth=.0026, AntiAlias=True))
    for v in p['items']:
        b = t - v['start']
        if b < 0: continue
        e = s.back(b / .35); ring = s.clamp(b / .8); canvas.drawCircle(v['x'], y, .008 + .026 * s.out(ring), skia.Paint(Color=_c(SKY, .8 * (1 - ring)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0018)); canvas.drawCircle(v['x'], y, .016, skia.Paint(Color=_c(SKY, .7 * s.clamp(b / .2)), MaskFilter=_blur(.007))); canvas.drawCircle(v['x'], y, .0082 * e, skia.Paint(Color=_c((1, 1, 1)), AntiAlias=True)); canvas.drawCircle(v['x'], y, .0044 * e, skia.Paint(Color=_c(BLUE), AntiAlias=True))
        say(canvas, v['text'], v['x'], y + .016 + 1.15 * p['em'], p['em'], (1, 1, 1), (b - .06) / .32, 'tightbold', glow=.25)


def steps(canvas, p, t, a, r):
    """Dark cards come up one after the other; each lights up when it is said."""
    import skia
    _dark(canvas, r, s.smooth(a / .4), .50, .50)
    for n, v in enumerate(p['items']):
        on = s.smooth((t - max(v['start'], p['start'] + .5)) / .30); box = v['box']; x0, y0, x1, y1 = box
        def face():
            card(canvas, box, .012, _mix((.075, .085, .110), (.055, .135, .115), on), edge=_mix((.24, .27, .33), GREEN, on), shade=.5, line=.0012 + .0010 * on)
            if on: canvas.drawRRect(_round(box, .012), skia.Paint(Color=_c(GREEN, .55 * on), Style=skia.Paint.kStroke_Style, StrokeWidth=.005, MaskFilter=_blur(.006)))
            say(canvas, f'{n + 1:02d}', x0 + .013, y0 + .029, .020, _mix((.45, .49, .56), GREEN, on), 1, 'tightbold', align=-1); em = min(.0230, (x1 - x0 - .026) / s.width(v['text'], 'tightbold')); say(canvas, v['text'], x0 + .013, y1 - .016, em, _mix((.50, .54, .60), (1, 1, 1), on), 1, 'tightbold', align=-1)
            if v['picture']: z = .052; picture(canvas, v['picture'], (x1 - z - .010, y0 + .010, x1 - .010, y0 + .010 + .8 * z), a=.35 + .65 * on, corner=.006)
        grown(canvas, box, (a - .07 * n) / .42, face)


def side(canvas, p, t, a, r):
    """One card beside him, its name in a pill under it."""
    v = p['item']; x0, y0, x1, y1 = p['card']; e = s.far_out(a / .5); right = x0 > p['head'][0]; canvas.save(); canvas.translate((.05 if right else -.05) * (1 - e), 0); pill = y1 - .052; big = (x0, y0, x1, pill - .010)
    def face():
        card(canvas, big, .018, shade=.45, edge=(1, 1, 1)); inner = .010
        if v['picture']: picture(canvas, v['picture'], (big[0] + inner, big[1] + inner, big[2] - inner, big[3] - inner), corner=.011, k=(1 + .012 * a) if not str(v['picture']).endswith('_3d.png') else .66)
    grown(canvas, big, a / .4, face); em = p['em']; wide = s.width(v['text'], 'tightbold') * em + .036; x = (x0 + x1) / 2; box = (x - wide / 2, pill, x + wide / 2, pill + .044); grown(canvas, box, (a - .28) / .35, lambda: (card(canvas, box, .022, BLUE, edge=None, shade=.4), say(canvas, v['text'], x, pill + .022 + .35 * em, em, (1, 1, 1), 1, 'tightbold'))); canvas.restore()


TOP = {'spread': spread, 'points': points, 'steps': steps, 'side': side}


def draw_top(canvas, piece, t, view, size, focus):
    import skia
    W, H = size; a = t - piece['start']; left = piece['end'] - t
    if a < 0 or left <= 0: return
    canvas.save(); canvas.scale(W, W); fade = s.smooth(left / .22)
    if fade < 1: canvas.saveLayer(skia.Rect.MakeWH(1, H / W), skia.Paint(Alphaf=fade))
    TOP[piece['mode']](canvas, piece, t, a, H / W)
    if fade < 1: canvas.restore()
    canvas.restore()


PIECES = {'youtube_top': draw_top}
