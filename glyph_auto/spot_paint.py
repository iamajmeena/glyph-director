"""Pieces of Black Spotlight: the lamp, the glass card, lime squares, the white line, plus signs, cursor, ring, the black page."""
import math
from . import space as s, stages_paint as p
from .youtube_paint import _blur, _c, _mix, _round, _smooth

LIME, WHITE, GREY = (.88, 1.0, .14), (1, 1, 1), (.52, .53, .52)
RED = (1.0, .27, .20)


def _pen(tone, a=1, wide=None, **more):
    import skia
    return skia.Paint(Color=_c(tone, a), AntiAlias=True, **({'Style': skia.Paint.kStroke_Style, 'StrokeWidth': wide, 'StrokeCap': skia.Paint.kRound_Cap} if wide else {}), **more)


def backdrop(canvas, film, t, r, where):
    import skia
    whole = skia.Rect.MakeWH(1, r); canvas.drawRect(whole, skia.Paint(Color=_c((.012, .013, .012)))); x = .4565 + .5 * where[0]
    canvas.drawRect(whole, skia.Paint(Shader=skia.GradientShader.MakeRadial((x, .72), .80, [_c((.17, .175, .17)), _c((.055, .058, .055)), _c((.012, .013, .012), 0)], [0, .5, 1])))
    path = skia.Path(); path.addPoly([(x - .07, -.05), (x + .07, -.05), (x + .30, .95), (x - .30, .95)], True); canvas.drawPath(path, skia.Paint(AntiAlias=True, MaskFilter=_blur(.030), Shader=skia.GradientShader.MakeLinear([(0, 0), (0, .95)], [_c((.85, .87, .85), .62), _c((.6, .62, .6), .16), _c((.5, .5, .5), 0)], [0, .45, 1])))


def low(canvas, film, t, r, q):
    """The light does not reach the lower end of the stage."""
    import skia
    canvas.drawRect(skia.Rect.MakeLTRB(0, 1.18, 1, r), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 1.18), (0, 1.66)], [_c((.012, .013, .012), 0), _c((.012, .013, .012), .97 * q)])))


def _tone(v): return RED if v.get('tone') == 'bad' else LIME


def draw_glass(canvas, v, t, film, where):
    import skia
    a, left = t - v['start'], v['end'] - t; x, y, w, h = v['x'], v['y'], v['w'], v['h']; k = 1; alpha = s.clamp(left / .14) * (s.clamp(a / .10) if v['start'] > 0 else 1); small = 0
    if v.get('zoom'): k = 1 + .55 * (1 - s.far_out((t - film['begin']) / .8)); alpha *= s.smooth((t - film['begin'] - .02) / .2)
    elif v['start'] > 0: k = .86 + .14 * s.back(a / .40)
    if v.get('shut') is not None:                                              # the cursor pulls it together to a small tile
        small = s.clamp((t - v['shut'] + .04) / .34); e = s.back(small) if small else 0; top = y - h / 2; w, h = w + (.21 - w) * e, h + (.21 - h) * e; y = (y + (.088 + .105 - y) * s.smooth(small)); top = 0
    canvas.translate(x, y); canvas.scale(k, k); w, h = max(.02, w), max(.02, h); box = _round((-w / 2, -h / 2, w / 2, h / 2), .085 if not small else .085 - .030 * small)
    dark = v.get('dark'); canvas.drawRRect(box, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -h / 2), (0, h / 2)], [_c((.08, .085, .08), .86 * alpha), _c((.03, .032, .03), .86 * alpha)] if dark else [_c((1, 1, 1), (.10 + .22 * small) * alpha), _c((1, 1, 1), (.035 + .16 * small) * alpha)])))
    canvas.drawRRect(box, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0028, Shader=skia.GradientShader.MakeLinear([(0, -h / 2), (0, h / 2)], [_c((1, 1, 1), .42 * alpha), _c((1, 1, 1), .10 * alpha)])))
    if small < .5: canvas.drawRRect(_round((-.062, -h / 2 + .020, .062, -h / 2 + .043), .0115), _pen(WHITE, alpha * (1 - 2 * small)))
    if small > .5:                                                             # a small seal with a tick
        q = s.back((small - .5) * 2); path = skia.Path(); x0, y0 = w / 2 - .058, h / 2 - .058
        for n in range(48): u = 2 * math.pi * n / 48; c = .030 * q * (1 + .10 * math.cos(8 * u)); path.moveTo(x0 + c, y0) if not n else path.lineTo(x0 + c * math.cos(u), y0 + c * math.sin(u))
        path.close(); canvas.drawPath(path, _pen(WHITE, alpha)); tick = skia.Path(); tick.moveTo(x0 - .012 * q, y0 + .001); tick.lineTo(x0 - .003 * q, y0 + .010 * q); tick.lineTo(x0 + .013 * q, y0 - .009 * q); canvas.drawPath(tick, _pen((.1, .1, .1), alpha, .0055))
    if v.get('file'):
        x0, y0, x1, y1 = v['picture']; image = s._image(v['file']); z = max((x1 - x0) / image.width(), (y1 - y0) / image.height()); near = 1.10 - .10 * s.far_out(a / .8) + .010 * a; canvas.save(); canvas.clipRRect(_round((x0, y0, x1, y1), .040), skia.ClipOp.kIntersect, True); canvas.translate((x0 + x1) / 2, (y0 + y1) / 2); canvas.scale(z * near, z * near); canvas.drawImage(image, -image.width() / 2, -image.height() / 2, _smooth(), skia.Paint(AntiAlias=True, Alphaf=alpha * s.smooth((a - .06) / .14))); canvas.restore()


def _shine(em, wide, tone, a):
    """The strong word: grey at its left end, white on the right."""
    import skia
    if tone != LIME: return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, 0), (wide / em, -.3)], [_c(tone, a), _c(_mix(tone, WHITE, .45), a)]))          # bad news: the word itself is red
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, 0), (wide / em, -.3)], [_c(_mix(GREY, tone, .1), a), _c(WHITE, a), _c(WHITE, a)], [0, .55, 1]))


def draw_rows(canvas, v, t, film, where):
    import skia
    a, left = t - v['start'], v['end'] - t; load = v.get('load', 0); go = s.clamp(1 - left / .26) if v.get('leave') else 0; fade = 1 if v.get('leave') else s.clamp(left / .08); canvas.translate(v['x'], v['y']); tone = _tone(v)
    big = next(w for w in v['rows'] if w[5])
    if load and a < load + .06:                                                # five squares fill up where the strong word will stand
        one = .062
        for n in range(5): e = s.clamp((a - .055 * n) / .07); wave = .55 + .45 * math.cos(5.5 * a - 1.1 * n); q = e * (1 - s.clamp((a - load) / .06)); x = (n - 2) * (one + .012); canvas.drawRRect(_round((x - one / 2, big[2] - .30 * big[3] - one / 2, x + one / 2, big[2] - .30 * big[3] + one / 2), .010), _pen(tone, q * wave))
    for n, (word, x, y, em, style, strong) in enumerate(v['rows']):
        if strong:
            b = a - load; e = s.far_out(b / .30)
            if b < 0: continue
            wide = s.width(word, **style) * em; move = -.10 * (1 - e); alpha = s.clamp(b / .07) * fade * (1 - s.smooth((go - .6) / .4)); soft = .016 * (1 - e)
            if any(c.isdigit() for c in word): p.pixels(canvas, word, x, y, em, style['font'], tone, alpha); continue
            p.glyphs(canvas, word, x + move, y, em, style, WHITE, alpha, soft, _shine(em, wide, tone, alpha))
            if v.get('dot') and x + wide / 2 + .05 < .41: canvas.drawCircle(x + move + wide / 2 + .030, y - .012, .0125 * (1 + .4 * (1 - e)), _pen(tone, alpha))
        else:
            fancy = style['font'] == 'script'; b = a - .03 * n; e = s.far_out(b / .30)
            if b < 0: continue
            slide = .75 * s.clamp(go / .75) ** 2.2; smear = .012 * go; alpha = s.clamp(b / .08) * fade * (1 - s.smooth((go - .55) / .3)); shown = tone if fancy else (.93, .94, .93)
            if fancy: p.glyphs(canvas, word, x + slide, y, em, style, tone, .38 * alpha, .020)
            p.glyphs(canvas, word, x + slide - .03 * (1 - e), y, em, style, _mix(shown, tone, go), alpha, max(smear, .010 * (1 - e)) if e < .98 or go else 0)
            if fancy: canvas.save(); canvas.translate(x + slide - .03 * (1 - e) - s.width(word, **style) * em / 2, y); canvas.scale(em, em); canvas.drawPath(p.outline(word, 'script', 0), _pen(tone, alpha, .016)); canvas.restore()


def draw_plus(canvas, v, t, film, where):
    a, left = t - v['start'], v['end'] - t
    for n, (x, y, one) in enumerate(v['spots']):
        b = a - .07 * n; q = s.back(b / .4) * s.clamp(left / .12)
        if b <= 0: continue
        canvas.save(); canvas.translate(x, y + .10 * (1 - s.far_out(b / .5))); canvas.rotate(45 + (1 - s.far_out(b / .8)) * 180 + 45 * s.smooth((b % 1.6 - .9) / .5) + 45 * int(b / 1.6)); canvas.scale(q, q)
        for turn in (0, 90): canvas.save(); canvas.rotate(turn); canvas.drawLine(-one * .72, 0, one * .72, 0, _pen(LIME, 1, one * .36)); canvas.restore()
        canvas.restore()


def draw_comet(canvas, v, t, film, where):
    """A white line with a thin tail that flies round the words."""
    q = (t - v['start']) / (v['end'] - v['start']); head = -2.5 + 5.6 * s.smooth(q); tail = 1.25 * math.sin(math.pi * s.clamp(q)); many = 26; spot = lambda u: (v['x'] + v['w'] * math.cos(u) * 1.06, v['y'] + v['h'] * math.sin(u) + .03 * math.sin(2 * u)); before = None
    for n in range(many + 1):
        now = spot(head - tail * (1 - n / many))
        if before: canvas.drawLine(*before, *now, _pen(WHITE, .25 + .75 * n / many, .0018 + .0082 * (n / many) ** 1.5))
        before = now


def draw_cursor(canvas, v, t, film, where):
    import skia
    q = s.smooth((t - v['start']) / max(.2, v['press'] - v['start'])); (x0, y0), (x1, y1), (x2, y2) = v['path']; x, y = ((1 - q) ** 2 * a + 2 * q * (1 - q) * b + q * q * c for a, b, c in ((x0, x1, x2), (y0, y1, y2))); down = s.clamp(1 - abs(t - v['press']) / .09); alpha = s.clamp((t - v['start']) / .15) * s.clamp((v['end'] - t) / .2); away = s.smooth((t - v['press'] - .15) / .4); x -= .30 * away; y += .10 * away
    canvas.translate(x, y); canvas.scale(1 - .25 * down, 1 - .25 * down); canvas.rotate(-20 * (1 - q)); path = skia.Path(); path.addPoly([(0, 0), (.044, .018), (.022, .024), (.014, .046)], True); canvas.drawPath(path, _pen(WHITE, alpha)); canvas.drawPath(path, _pen(WHITE, alpha, .005))


def draw_ring(canvas, v, t, film, where):
    """A wobbly ring of lime light that opens and goes out."""
    import skia
    a = t - v['start']; q = s.far_out(a / .9); alpha = 1 - s.smooth((a - .15) / 1.0); path = skia.Path(); size = .06 + .36 * q
    for n in range(97): u = 2 * math.pi * n / 96; c = size * (1 + .07 * math.sin(3 * u + 2.2 * a) + .05 * math.sin(5 * u - 1.4 * a)); x, y = v['x'] + c * math.cos(u), v['y'] + c * math.sin(u); path.moveTo(x, y) if not n else path.lineTo(x, y)
    path.close(); canvas.drawPath(path, _pen(LIME, .34 * alpha, .030, MaskFilter=_blur(.012))); canvas.drawPath(path, _pen(LIME, .85 * alpha, .013))


def draw_page(canvas, v, t, film, where):
    import skia
    r = film['ratio']; a, left = t - v['start'], v['end'] - t; e = s.far_out(a / .42); out = s.smooth(1 - left / .16) if left < .16 else 0; tone = _tone(v); canvas.drawRect(skia.Rect.MakeWH(1, r), skia.Paint(Color=_c((.012, .013, .012)))); canvas.drawRect(skia.Rect.MakeWH(1, r), skia.Paint(Shader=skia.GradientShader.MakeRadial((.55, v['y']), .75, [_c(_mix((.07, .075, .07), tone, .10)), _c((.012, .013, .012), 0)])))
    step = 1 / 13; canvas.drawPoints(skia.Canvas.kPoints_PointMode, [skia.Point((n + .5) * step, (m + .5 - .25 * a) * step) for n in range(13) for m in range(int(r / step) + 3)], _pen((.42, .43, .42), .55, .0034)); zoom = 1.05 - .016 * a + .25 * out; canvas.translate(v['x'] - .34 * (1 - e), v['y']); canvas.scale(zoom, zoom); soft = .020 * (1 - e) + .014 * out
    for word, x, y, em, style, strong in v['rows']:
        if not strong: p.glyphs(canvas, word, x, y, em, style, (.93, .94, .93), s.clamp((a - .10) / .12), soft); continue
        wide = s.width(word, **style) * em; run = -.25 + 1.25 * s.smooth(a / 1.5); f = wide / em; stops = [s.clamp(run - .38), s.clamp(run - .05), s.clamp(run + .10), s.clamp(run + .42)]; stops = [min(1, v_ + .0005 * n) for n, v_ in enumerate(stops)]
        p.glyphs(canvas, word, x, y, em, style, tone, .30 * s.clamp(a / .2), .050); p.glyphs(canvas, word, x, y, em, style, WHITE, 1, soft, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, 0), (f, 0)], [_c(WHITE), _c(tone), _c(tone), _c(WHITE)], stops)))
    w, h = min(.84, v['wide'] + .10), v['tall'] + .16; q = s.smooth((a - .15) / .45)
    for x, y, begin in ((min(.40, w / 2) - .07, -h / 2 + .07, -90), (-min(.40, w / 2) + .07, h / 2 - .07, 90)): path = skia.Path(); path.addArc(skia.Rect.MakeLTRB(x - .075, y - .075, x + .075, y + .075), begin, 88 * q); canvas.drawPath(path, _pen(WHITE, 1 if q > .02 else 0, .015))


DRAW = {'glass': draw_glass, 'rows': draw_rows, 'plus': draw_plus, 'comet': draw_comet, 'cursor': draw_cursor, 'ring': draw_ring, 'page': draw_page}
