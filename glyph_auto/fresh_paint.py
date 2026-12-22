"""Pieces of Fresh Green: letters that cool down from yellow to green, a glass tile whose thing is first a green shape, a glass card, a spark that runs under a word."""
import math
from . import space as s
from .ink_paint import _c, _print, _smooth

HOT, HIGH, LOW = (1, .90, .10), (.62, .98, .16), (.24, .76, .06)
RED = ((1, .36, .28), (.86, .05, .06))


def letters(canvas, outline, high, alpha, soft, piece, a):
    import skia
    q = s.smooth((a - .10) / .34); tones = RED if piece['fill'] == 'warn' else (HIGH, LOW); tones = [tuple(h + (v - h) * q for h, v in zip(HOT, tone)) for tone in tones]
    paint = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -high), (0, .02)], [_c(v) for v in tones], [0, 1]), **soft); paint.setAlphaf(alpha); canvas.drawPath(outline, paint)


def _glass(canvas, w, h, round_, alpha, tint=(1, 1, 1)):
    import skia
    box = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), round_, round_); canvas.drawRRect(box, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(-w / 2, -h / 2), (w / 2, h / 2)], [_c(tint, .46 * alpha), _c(tint, .22 * alpha)])))
    canvas.drawRRect(box, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0035, Shader=skia.GradientShader.MakeLinear([(-w / 2, -h / 2), (w / 2, h / 2)], [_c((1, 1, 1), .95 * alpha), _c((1, 1, 1), .25 * alpha)])))


def draw_tile(canvas, piece, t, view, size, focus):
    import skia
    m = s._plane(piece, view, size); a = t - piece['start']; left = piece['end'] - t
    if m is None or a < 0 or left <= 0: return
    k = s.back(a / .32) * (1 if left > .14 else s.clamp(left / .14)); side = piece['side']; canvas.save(); canvas.concat(m); canvas.scale(max(.01, k), max(.01, k)); canvas.rotate(-24 * (1 - s.far_out(a / .4))); _glass(canvas, side, side, side * .22, s.clamp(a / .08)); b = a - .12
    if b > 0:
        image = s._image(piece['file']); f = .70 * side / max(image.width(), image.height()); w, h = image.width() * f, image.height() * f; g = .55 + .45 * s.back(b / .30); q = 1 - s.smooth((b - .16) / .24); box = skia.Rect.MakeXYWH(-w / 2 * g, -h / 2 * g, w * g, h * g); canvas.drawImageRect(image, box, _smooth(), skia.Paint(AntiAlias=True))
        if q > 0: canvas.drawImageRect(image, box, _smooth(), skia.Paint(AntiAlias=True, Alphaf=q, ColorFilter=skia.ColorFilters.Blend(_c((.55, 1, .05)), skia.BlendMode.kSrcIn)))
    canvas.restore()


def draw_card(canvas, piece, t, view, size, focus):
    import skia
    m = s._plane(piece, view, size); a = t - piece['start']; left = piece['end'] - t
    if m is None or a < 0 or left <= 0: return
    w, h = piece['box']; q = s.far_out(a / .36); alpha = s.clamp(a / .10) * s.clamp(left / .12); canvas.save(); canvas.concat(m); canvas.translate(0, .05 * (1 - q)); canvas.scale(.7 + .3 * q, 1); _glass(canvas, w, h, .036, alpha, RED[1] if piece['red'] else LOW)
    glow = s.smooth((a - .2) / .8); bar = skia.Rect.MakeXYWH(-w / 2 + .03, h / 2 - .020, (w - .06) * glow, .007); canvas.drawRRect(skia.RRect.MakeRectXY(bar, .0035, .0035), skia.Paint(AntiAlias=True, Color=_c((1, 1, 1), .9 * alpha))); canvas.restore()


def draw_spark(canvas, piece, t, view, size, focus):
    import skia
    m = s._plane(piece, view, size); a = t - piece['start']
    if m is None or a < 0 or t >= piece['end']: return
    q = s.smooth(a / .42); wide = piece['wide']; x = -wide / 2 + wide * q; tail = .34 * wide * math.sin(math.pi * min(1, q)); alpha = 1 - s.smooth((a - .34) / .14); canvas.save(); canvas.concat(m)
    if piece['back']: canvas.scale(-1, 1)
    if tail > .004: canvas.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - tail, -.0035, x, .0035), .0035, .0035), skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(x - tail, 0), (x, 0)], [_c(HOT, 0), _c((1, .55, .45) if piece['red'] else (.95, 1, .45), alpha)])))
    canvas.restore()


def draw_page(canvas, piece, t, footage, size):
    from .cast_paint import draw_page as shot
    return shot(canvas, {**piece, 'start': piece['start'] - .30}, t, footage, size)          # the same way of showing a picture, but it is there at once: the bright moment joins the two


PIECES = {'fresh_tile': draw_tile, 'fresh_card': draw_card, 'fresh_spark': draw_spark}
