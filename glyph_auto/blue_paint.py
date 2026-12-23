"""Pieces of Blue Card: the blue studio, the tall card, tile, key and curl, the flying line, the page with the arrow, the page with the globe."""
import math, random
from functools import lru_cache
from . import space as s, stages_paint as p
from .spot_paint import _pen, draw_comet
from .youtube_paint import _blur, _c, _mix, _round, _smooth

EVEN = True                                                                # the backdrop has no sharp edge
WHITE, SKY, DEEP, RED, LIME = (1, 1, 1), (.22, .62, .98), (.012, .040, .115), (1.0, .10, .10), (.90, 1.0, .10)


def backdrop(canvas, film, t, r, where):
    import skia
    whole = skia.Rect.MakeWH(1, r); canvas.drawRect(whole, skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, r)], [_c((.014, .060, .165)), _c((.020, .085, .230)), _c((.045, .130, .330))], [0, .55, 1]))); canvas.drawRect(whole, skia.Paint(Shader=skia.GradientShader.MakeRadial((.46, .75), 1.0, [_c((.05, .20, .48), .75), _c((.02, .08, .22), 0)])))


def low(canvas, film, t, r, q):
    import skia
    canvas.drawRect(skia.Rect.MakeLTRB(0, 1.25, 1, r), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 1.25), (0, 1.74)], [_c(DEEP, 0), _c(DEEP, .92 * q)])))


def _body(canvas, w, h, t, tall):
    import skia
    whole = skia.Rect.MakeLTRB(-w, -h, w, h); canvas.drawRect(whole, skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, -h / 2), (0, h / 2)], [_c((.13, .50, .88)), _c((.10, .38, .80)), _c((.08, .20, .62))], [0, .45, 1]))); sway = .05 * math.sin(1.1 * t)
    for gx, gy, size, tone, strong in ((.40 * w, -.10 * min(h, .9) + sway, .36, (1.0, .66, .72), .85), (.12 * w - sway, .10 * h, .34, (.50, .42, .95), .60), (-.42 * w, -.36 * h, .34, (.35, .78, 1.0), .55)): canvas.drawRect(whole, skia.Paint(Shader=skia.GradientShader.MakeRadial((gx, gy), size * (1 if tall else .8), [_c(tone, strong), _c(tone, 0)])))
    if tall: canvas.drawRect(whole, skia.Paint(BlendMode=skia.BlendMode.kDstIn, Shader=skia.GradientShader.MakeLinear([(0, 0), (0, h / 2)], [_c((0, 0, 0), 1), _c((0, 0, 0), 0)])))


def draw_card(canvas, v, t, film, where):
    import skia
    a, left = t - v['start'], v['end'] - t; x, y, w, h = v['x'], v['y'], v['w'], v['h']; tall = v.get('tall'); k = 1; alpha = s.clamp(left / .14) * (s.clamp(a / .10) if v['start'] > 0 else 1)
    if v.get('zoom'): k = 1 + .45 * (1 - s.far_out((t - film['begin']) / .8))
    elif v['start'] > 0: k = .84 + .16 * s.back(a / .42); y += .10 * (1 - s.far_out(a / .4))
    canvas.translate(x, y); canvas.scale(k, k); box = _round((-w / 2, -h / 2, w / 2, h / 2), .095 if tall else .070); canvas.saveLayer(skia.Rect.MakeLTRB(-.51 * w, -.51 * h, .51 * w, .51 * h), skia.Paint(Alphaf=alpha)) if alpha < 1 else canvas.save()
    canvas.save(); canvas.clipRRect(box, skia.ClipOp.kIntersect, True); p.soft(canvas, ('card', round(w, 3), round(h, 3), round(t * 24)), (-w / 2, -h / 2, w / 2, h / 2), lambda c: _body(c, w, h, t, tall)); canvas.restore()
    canvas.drawRRect(box, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0045, Shader=skia.GradientShader.MakeLinear([(0, -h / 2), (0, h / 2)], [_c((.75, .92, 1), .80), _c((.80, .92, 1), .35), _c((.95, .85, 1), 0)], [0, .5, 1]) if tall else skia.GradientShader.MakeLinear([(-w / 2, -h / 2), (w / 2, h / 2)], [_c((.75, .92, 1), .85), _c((.75, .92, 1), .15), _c((.95, .85, 1), .55)], [0, .55, 1])))
    if not (v.get('bare') and t >= v['bare']): one = .066 if tall or v.get('file') else .045; canvas.drawRRect(_round((-one, -h / 2 + .022, one, -h / 2 + .050), .014), _pen(WHITE))
    if v.get('file'):
        x0, y0, x1, y1 = v['picture']; image = s._image(v['file']); z = max((x1 - x0) / image.width(), (y1 - y0) / image.height()); near = 1.10 - .10 * s.far_out(a / .8) + .010 * a; canvas.save(); canvas.clipRRect(_round((x0, y0, x1, y1), .040), skia.ClipOp.kIntersect, True); canvas.translate((x0 + x1) / 2, (y0 + y1) / 2); canvas.scale(z * near, z * near); canvas.drawImage(image, -image.width() / 2, -image.height() / 2, _smooth(), skia.Paint(AntiAlias=True, Alphaf=s.smooth((a - .06) / .14))); canvas.restore()
    canvas.restore()


def draw_rows(canvas, v, t, film, where, shown=WHITE, script=LIME):
    """Word after word out of a blur; the strong word a little later, heavy."""
    a, left = t - v['start'], v['end'] - t; fade = s.clamp(left / .08); canvas.translate(v['x'], v['y'])
    for n, (word, x, y, em, style, big) in enumerate(v['rows']):
        b = a - .028 * n - (.05 if big else 0); e = s.far_out(b / .34); alpha = s.clamp(b / .09) * fade
        if b <= 0: continue
        if big and any(c.isdigit() for c in word): p.pixels(canvas, word, x, y, em, style['font'], shown, alpha); continue
        fancy = style['font'] == 'script'; tone = script if fancy else (1, .80, .78) if big and v['tone'] == 'bad' and v.get('glow') else shown
        if fancy: p.glyphs(canvas, word, x, y, em, style, script, .5 * alpha, .016)
        p.glyphs(canvas, word, x, y + .02 * (1 - e), em * (1 + (.10 if big else 0) * (1 - e)), style, tone, alpha, .015 * (1 - e))


def _seal(canvas, x, y, one, a=1):
    import skia
    path = skia.Path()
    for n in range(48): u = 2 * math.pi * n / 48; c = one * (1 + .10 * math.cos(8 * u)); path.moveTo(x + c, y) if not n else path.lineTo(x + c * math.cos(u), y + c * math.sin(u))
    path.close(); canvas.drawPath(path, _pen(WHITE, a)); tick = skia.Path(); tick.moveTo(x - .40 * one, y + .04 * one); tick.lineTo(x - .10 * one, y + .34 * one); tick.lineTo(x + .44 * one, y - .30 * one); canvas.drawPath(tick, _pen((.05, .16, .40), a, .18 * one))


def _kick(v, t): return max([math.exp(-6 * (t - k)) * math.sin(20 * (t - k)) for k in v.get('kicks', ()) if t >= k], default=0)


def draw_tile(canvas, v, t, film, where):
    """A small dark blue tile with a seal, a little turned."""
    import skia
    a, left = t - v['start'], v['end'] - t; q = max(0, s.back(a / .42)) * s.clamp(left / .12); one = v['one']; canvas.translate(v['x'], v['y'] + .006 * math.sin(1.7 * t)); canvas.scale(1 + .10 * _kick(v, t), 1 + .10 * _kick(v, t)); canvas.scale(max(.01, q), max(.01, q)); box = _round((-one, -one, one, one), .42 * one)
    canvas.drawRRect(box, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(-one, -one), (one, one)], [_c((.05, .20, .50)), _c((.02, .08, .26))]))); canvas.drawRRect(box, _pen((.55, .82, 1), .8, .0042)); _seal(canvas, .42 * one, .42 * one, .27 * one)


def draw_key(canvas, v, t, film, where):
    """A thin glowing pill with an arrow."""
    import skia
    a, left = t - v['start'], v['end'] - t; q = max(0, s.back(a / .42)) * s.clamp(left / .12); canvas.translate(v['x'] - .10 * (1 - s.far_out(a / .5)), v['y'] - .006 * math.sin(1.5 * t + 1)); canvas.scale(max(.01, q), max(.01, q)); canvas.scale(1 + .06 * _kick(v, t), 1 + .06 * _kick(v, t)); w, h = .078, .034; box = _round((-w, -h, w, h), h)
    canvas.drawRRect(box, _pen(SKY, .55, .012, MaskFilter=_blur(.008))); canvas.drawRRect(box, _pen((.04, .22, .52), .85)); canvas.drawRRect(box, _pen((.45, .88, 1), 1, .0045)); x, y, o = .036, 0, .012; canvas.drawLine(x - o, y + o, x + o, y - o, _pen(WHITE, 1, .005)); canvas.drawLine(x - .4 * o, y - o, x + o, y - o, _pen(WHITE, 1, .005)); canvas.drawLine(x + o, y - o, x + o, y + .4 * o, _pen(WHITE, 1, .005))


def draw_curl(canvas, v, t, film, where):
    """A little loop written by hand over the sentence."""
    import skia
    a, left = t - v['start'], v['end'] - t; path = skia.Path(); x, y = v['x'], v['y']; path.moveTo(x - .050, y + .030); path.cubicTo(x - .010, y + .020, x + .030, y - .030, x + .006, y - .042); path.cubicTo(x - .018, y - .046, x - .016, y + .020, x + .008, y + .026); path.cubicTo(x + .024, y + .030, x + .030, y + .004, x + .020, y + .004); path.cubicTo(x + .006, y + .006, x + .016, y + .034, x + .052, y + .024)
    m = skia.PathMeasure(path, False); part = skia.Path(); m.getSegment(0, m.getLength() * s.smooth(a / .55), part, True); canvas.drawPath(part, _pen(WHITE, s.clamp(left / .1), .0050))


def draw_line(canvas, v, t, film, where):
    """The white pill leaves the card, bends and flies round him out of the picture."""
    import skia
    q = (t - v['start']) / (v['end'] - v['start']); path = skia.Path(); path.moveTo(.52, .227); path.lineTo(.39, .227); path.cubicTo(.10, .23, .015, .42, .020, .66); path.cubicTo(.03, .98, .16, 1.10, .36, 1.10); path.cubicTo(.66, 1.10, .80, .80, 1.45, .72); m = skia.PathMeasure(path, False); long = m.getLength(); go = s.clamp(q) ** 1.9; head = .13 + (long + .1) * go; part = skia.Path(); m.getSegment(max(0, head - .13 - .22 * go), min(long, head), part, True); canvas.drawPath(part, _pen(WHITE, 1, .028 - .006 * go))


def draw_melt(canvas, v, t, film, where):
    """His first moment: white squares lie on him and vanish. The picture is given by over()."""


def over(canvas, film, t, r, where, footage, person):
    import skia
    now = next((v for v in film['items'] if v['kind'] == 'melt' and v['start'] <= t < v['end']), None)
    if now is None or person is None or p.white(film, t) < .5 or any(v['kind'] in ('arrow', 'globe') and v['start'] <= t < v['end'] for v in film['items']): return
    q = (t - now['start']) / (now['end'] - now['start']); step = .062; path = skia.Path()
    for m in range(int(r / step) + 1):
        for n in range(int(1 / step) + 2):
            here = ((n * 73 + m * 151 + n * m * 31) % 101) / 101 * .75 + .25 * (1 - m * step / r)
            if here > .15 + q: path.addRect(skia.Rect.MakeXYWH(n * step, m * step, step * 1.01, step * 1.01))
    canvas.save(); canvas.clipPath(path, skia.ClipOp.kIntersect, False); dx, dy, z, _ = where; canvas.translate(.5 + dx, r / 2 + dy); canvas.scale(z, z); canvas.translate(-.5, -r / 2); canvas.drawImageRect(person, skia.Rect.MakeWH(1, r), _smooth(), skia.Paint(AntiAlias=True, Alphaf=.86 * (1 - q), ColorFilter=skia.ColorFilters.Blend(_c((.86, .93, 1)), skia.BlendMode.kSrcIn))); canvas.restore()


def _ribbon(canvas, r, tone, a, q):
    """A wide soft band of light that winds behind the square."""
    import skia
    path = skia.Path(); path.moveTo(-.2, .24); path.cubicTo(.10, .40, .30, .66 + .03 * math.sin(1.3 * a), .22, .84); path.cubicTo(.14, 1.02, -.02, 1.06, .02, 1.22); path.cubicTo(.08, 1.40, .55, 1.30, 1.2, 1.02 + .04 * math.sin(1.1 * a)); m = skia.PathMeasure(path, False); part = skia.Path(); m.getSegment(0, m.getLength() * q, part, True)
    canvas.drawPath(part, _pen(tone, .30, .17, MaskFilter=_blur(.075))); canvas.drawPath(part, _pen(tone, .62, .058, MaskFilter=_blur(.020))); canvas.drawPath(part, _pen(_mix(tone, WHITE, .35), .35, .012, MaskFilter=_blur(.008)))


def draw_arrow(canvas, v, t, film, where):
    import skia
    r = film['ratio']; a, left = t - v['start'], v['end'] - t; bad = v['tone'] == 'bad'; q = s.smooth((t - v['turn']) / .42); goal = RED if bad else (.10, .55, 1.0); tone = _mix((.20, .46, .80), goal, q); room = v.get('room')
    if not room: canvas.drawRect(skia.Rect.MakeWH(1, r), skia.Paint(Color=_c((.010, .012, .024)))); canvas.drawRect(skia.Rect.MakeWH(1, r), skia.Paint(Shader=skia.GradientShader.MakeRadial((.30, .80), 1.0, [_c(tone, .16 + .20 * q), _c(tone, 0)]))); _ribbon(canvas, r, tone, a, s.smooth(a / .7))
    out = s.smooth(1 - left / .16) if left < .16 else 0; e = s.back(a / .45); zoom = (.72 + .28 * e) * (1.0 - .3 * out if room else 1.03 - .010 * a + .35 * out); canvas.translate(v['x'] - .10 * (1 - s.far_out(a / .4)), v['y']); canvas.scale(zoom, zoom); w, h = v['w'], v['h']; box = _round((-w / 2, -h / 2, w / 2, h / 2), .110)
    canvas.drawRRect(box, _pen(tone, .50, .030, MaskFilter=_blur(.020))); canvas.drawRRect(box, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(-w / 2, -h / 2), (w / 2, h / 2)], [_c(_mix((.02, .025, .045), tone, .26), .93), _c((.02, .02, .035), .95)]))); canvas.drawRRect(box, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0075, Shader=skia.GradientShader.MakeLinear([(-w / 2, -h / 2), (w / 2, h / 2)], [_c(_mix(tone, WHITE, .35), .9), _c(tone, .22), _c(_mix(tone, WHITE, .2), .7)], [0, .5, 1])))
    hot = math.exp(-((t - v['turn'] - .25) / .22) ** 2); canvas.save(); canvas.translate(0, -h / 2 + (.080 if room else .155)); canvas.scale(*((.60, .60) if room else (1, 1))); canvas.rotate((-45 if bad else 0) + (90 if bad else -45) * s.back(q) if q > 0 else (-45 if bad else 0)); size = .072 * (1 + .12 * hot); ink = _mix(WHITE, goal, hot)
    for wide, soft in ((.040, .016), (.0185, 0)):
        pen = _pen(ink if not soft else tone, 1 if not soft else .55, wide, **({'MaskFilter': _blur(soft)} if soft else {})); canvas.drawLine(-size, 0, size, 0, pen); canvas.drawLine(size - .62 * size, -.66 * size, size, 0, pen); canvas.drawLine(size - .62 * size, .66 * size, size, 0, pen)
    canvas.restore(); draw_rows(canvas, {**v, 'x': 0, 'y': 0, 'start': v['start'] + .06, 'end': 1e9}, t, film, where)


@lru_cache(maxsize=1)
def _moss():
    """A globe covered with moss: noise as height, light from the upper left. Drawn once."""
    import numpy as np, skia
    from PIL import Image
    N = 720; rng = np.random.default_rng(5); y, x = np.mgrid[0:N, 0:N] / (N / 2) - 1; d = np.hypot(x, y); lift = np.zeros((N, N), np.float32)
    for cells, much in ((7, .9), (15, 1.0), (32, 1.0), (70, .85), (150, .6), (300, .35)): lift += much * np.asarray(Image.fromarray(rng.random((cells, cells)).astype(np.float32)).resize((N, N), Image.BICUBIC))
    lift = (lift - lift.min()) / (lift.max() - lift.min()); edge = .93 + .055 * (lift - .5); z = np.sqrt(np.clip(1 - (d / .97) ** 2, 0, 1)); gy, gx = np.gradient(lift); rough = 26; nx, ny, nz = x - gx * rough, y - gy * rough, z + .25; n = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2); light = np.clip((-.45 * nx - .62 * ny + .64 * nz) / n, 0, 1); hole = np.clip((lift - .30) / .34, 0, 1); glow = light * (.25 + .75 * hole)
    dark, mid, tip = (np.array(v, np.float32) for v in ((.07, .15, .02), (.42, .62, .09), (.93, 1.0, .50))); rgb = dark + (mid - dark) * np.clip(glow * 2.3, 0, 1)[..., None] + (tip - mid) * np.clip((glow - .42) / .46, 0, 1)[..., None] ** 1.4; rgb = rgb * (1 - .45 * np.clip((d - .55) / .4, 0, 1) * (x + y > 0))[..., None]; alpha = np.clip((edge - d) / .012, 0, 1)
    out = np.dstack([np.clip(rgb, 0, 1) * alpha[..., None], alpha]) * 255; return skia.Image.fromarray(np.ascontiguousarray(out.astype(np.uint8)), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)


def _green(canvas, r, t):
    import skia
    whole = skia.Rect.MakeWH(1, r)
    canvas.drawRect(whole, skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, r)], [_c((.20, .30, .06)), _c((.36, .47, .14)), _c((.64, .76, .34))], [0, .45, 1])))
    for x, y, size, tone, k in ((.30, .10, .55, (.05, .12, .01), .85), (.95, .30, .35, (.55, .62, .22), .5)): canvas.drawRect(whole, skia.Paint(Shader=skia.GradientShader.MakeRadial((x + .03 * math.sin(t), y), size, [_c(tone, k), _c(tone, 0)])))


def draw_globe(canvas, v, t, film, where):
    import skia
    r = film['ratio']; a, left = t - v['start'], v['end'] - t; whole = skia.Rect.MakeWH(1, r); grey = 0 <= t - v['glitch'] < .085 or .17 <= t - v['glitch'] < .21
    if grey: canvas.saveLayer(whole, skia.Paint(ColorFilter=skia.ColorFilters.Matrix([-.45, -.9, -.17, 0, 1.12] * 3 + [0, 0, 0, 1, 0]))); canvas.translate(.02 * math.sin(90 * t), 0)
    p.soft(canvas, ('green', round(t * 24)), (0, 0, 1, r), lambda c: _green(c, r, t))
    cx, cy = v['x'], 1.010; e = s.far_out(a / .55); size = .225 * (1.5 - .5 * e); ring = .300 * (2.0 - 1.0 * e); canvas.drawCircle(cx, cy, ring, _pen((.86, .98, .50), .35, .060, MaskFilter=_blur(.026))); canvas.drawCircle(cx, cy, ring, _pen((.80, .92, .46), .85, .024)); canvas.save(); canvas.translate(cx, cy); canvas.rotate(7 * a); canvas.drawImageRect(_moss(), skia.Rect.MakeLTRB(-size, -size, size, size), _smooth(), skia.Paint(AntiAlias=True)); canvas.restore()
    dice = random.Random(7); one = .038; half = max(abs(w[1]) + s.width(w[0], **w[4]) * w[3] / 2 for w in v['rows'])
    for n in range(30):                                                        # lime squares that come and go beside the words, never on them
        side = 1 if n % 2 else -1; x = v['x'] + side * (half + .03 + .16 * dice.random()); y = v['y'] + (dice.random() - .5) * .42; born = .05 + .5 * dice.random(); on = s.clamp((a - born) / .05) * s.clamp((born + .34 - a) / .08)
        if on: canvas.drawRect(skia.Rect.MakeXYWH(round(x / one) * one, round(y / one) * one, one, one), _pen((.93, 1, .32), .85 * on))
    draw_rows_on = {**v, 'start': v['start'] + .05, 'end': 1e9}; canvas.save(); draw_rows(canvas, draw_rows_on, t, film, where); canvas.restore(); style = dict(font='swissbold', track=-.04)
    for n, c in enumerate(v['cards']):
        b = t - c['at']
        if b < 0: continue
        q = s.back(b / .36); w = c['w']; h = .118; away = .10 * (1 - s.far_out(b / .4)); canvas.save(); canvas.translate(c['x'] + (away if c['x'] > cx else -away), c['y'] + .005 * math.sin(1.6 * t + n)); canvas.scale(max(.01, q), max(.01, q)); box = _round((-w / 2, -h / 2, w / 2, h / 2), .030); canvas.drawRRect(box, _pen((.90, .98, .70), .93)); canvas.drawRRect(box, _pen((1, 1, .92), .95, .0035)); note = dict(font='swissbold', track=-.02); canvas.drawRRect(_round((-.042, -h / 2 + .012, .042, -h / 2 + .047), .0175), _pen(((1, .60, .42), (.86, .97, .24), (.98, .84, .30))[n % 3])); p.glyphs(canvas, c['note'], 0, -h / 2 + .0385, .027, note, (.12, .16, .04)); em = min(.050, .86 * w / s.width(c['text'], **style)); p.glyphs(canvas, c['text'], 0, h / 2 - .022, em, style, (.10, .15, .03)); canvas.restore()
    if a < .34: canvas.drawRect(whole, skia.Paint(Color=_c((.95, 1, .78), .85 * (1 - s.smooth(a / .34)))))
    if grey: canvas.restore()


DRAW = {'comet': draw_comet, 'card': draw_card, 'rows': draw_rows, 'tile': draw_tile, 'key': draw_key, 'curl': draw_curl, 'line': draw_line, 'melt': draw_melt, 'arrow': draw_arrow, 'globe': draw_globe}
