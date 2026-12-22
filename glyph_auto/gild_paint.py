"""Pieces of Gold Deal: polished gold and dull steel letters, a turning coin, a black card with a gold rim, a page with gold dust."""
import math, random
from . import space as s
from .ink_paint import _c, _print

RICH = [(1, .96, .72), (1, .82, .30), (.80, .50, .09), (1, .88, .42), (.88, .60, .14)]
STEEL = [(.78, .80, .84), (.50, .53, .58), (.24, .26, .31), (.55, .58, .63), (.34, .37, .42)]
STOPS = [0, .34, .56, .66, 1]


def letters(canvas, outline, high, alpha, soft, piece, a):
    """Metal: light sky above, a dark line where the ground begins, warm light below; one narrow light passes over it once."""
    import skia
    tones = STEEL if piece['fill'] == 'steel' else RICH; paint = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -high), (0, .02)], [_c(v) for v in tones], STOPS), **soft); paint.setAlphaf(alpha); canvas.drawPath(outline, paint)
    if soft or piece['fill'] == 'steel': return                                   # steel has no light edge and no light: it is dull
    canvas.save(); canvas.clipPath(outline, skia.ClipOp.kIntersect, True); canvas.drawPath(outline, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.016, Shader=skia.GradientShader.MakeLinear([(0, -high), (0, 0)], [_c((1, 1, .92), .9 * alpha), _c((1, .9, .6), .10 * alpha)])))
    q = (a - .30) / .60
    if 0 < q < 1: box = outline.getBounds(); x = box.left() - .3 + (box.width() + .6) * s.smooth(q); canvas.drawRect(box.makeOutset(.1, .1), skia.Paint(BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeLinear([(x - .14, 0), (x + .14, .10)], [_c((1, 1, .9), 0), _c((1, 1, .9), .75 * alpha), _c((1, 1, .9), 0)])))
    canvas.restore()


def draw_coin(canvas, piece, t, view, size, focus):
    import skia
    m = s._plane(piece, view, size); a = t - piece['start']; left = piece['end'] - t
    if m is None or a < 0 or left <= 0: return
    R = piece['side'] / 2; k = s.back(a / .34) * (1 if left > .14 else s.clamp(left / .14)); turn = 9.4 * (1 - s.far_out(a / 1.5)) + .22 * math.sin(1.6 * a); c = math.cos(turn); wide = max(.05, abs(c)); canvas.save(); canvas.concat(m); canvas.translate(0, -.05 * math.sin(math.pi * s.clamp(a / .5))); canvas.scale(max(.01, k), max(.01, k))
    side = .13 * R * math.sin(turn) * (1 if c > 0 else -1); rim = skia.Paint(AntiAlias=True, Color=_c((.52, .31, .05)))
    for n in range(7): canvas.drawOval(skia.Rect.MakeXYWH(-R * wide + side * n / 6, -R, 2 * R * wide, 2 * R), rim)
    canvas.scale(wide, 1); canvas.drawCircle(0, 0, R, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(-R, -R), (R, R)], [_c(v) for v in RICH], [0, .3, .5, .68, 1])))
    for q, w, tone in ((.86, .05, (.60, .36, .06)), (.83, .02, (1, .95, .70))): canvas.drawCircle(0, 0, R * q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=R * w, Color=_c(tone)))
    for dy, tone in ((.012 * 2, (1, .95, .72)), (0, (.50, .29, .04))): _print(canvas, '₹', 0, .40 * R + dy * R, 1.15 * R, tone, font='black', track=0)
    canvas.restore()


def draw_card(canvas, piece, t, view, size, focus):
    import skia
    m = s._plane(piece, view, size); a = t - piece['start']; left = piece['end'] - t
    if m is None or a < 0 or left <= 0: return
    w, h = piece['box']; q = s.far_out(a / .36); alpha = s.clamp(a / .10) * s.clamp(left / .12); canvas.save(); canvas.concat(m); canvas.translate(0, .04 * (1 - q)); box = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), .030, .030); canvas.drawRRect(box, skia.Paint(AntiAlias=True, Color=_c((.035, .030, .022), .94 * alpha)))
    canvas.rotate(0); canvas.drawRRect(box, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0055, Shader=skia.GradientShader.MakeSweep(0, 0, [_c(v, alpha) for v in (RICH[2], RICH[0], RICH[2], RICH[1], RICH[2])], localMatrix=skia.Matrix().setRotate(90 * a)))); canvas.restore()


def draw_page(canvas, piece, t, footage, size):
    import skia
    from .cast_paint import draw_page as shot
    if piece['mode'] == 'shot': return shot(canvas, piece, t, footage, size)
    W, H = size; r = H / W; a = t - piece['start']; canvas.save(); canvas.scale(W, W); whole = skia.Rect.MakeWH(1, r); canvas.drawRect(whole, skia.Paint(Color=_c((.022, .018, .012)))); canvas.drawRect(whole, skia.Paint(Shader=skia.GradientShader.MakeRadial((.5, .47 * r), .80, [_c((.46, .28, .05), .60), _c((.10, .06, .01), .20), _c((0, 0, 0), 0)], [0, .55, 1])))
    dice = random.Random(11)
    for n in range(90):                                                        # dust, thrown out once, then it sinks
        x, y, deep, far, speed = dice.random(), dice.random() * r, dice.random(), dice.uniform(0, 6.28), dice.uniform(.01, .04); q = s.far_out(a / 1.1); x = .5 + (x - .5) * (.35 + .75 * q) + .008 * math.sin(a * 1.3 + far); y = .47 * r + (y - .47 * r) * (.35 + .75 * q) + speed * a; R = .0014 + .0045 * deep ** 3; canvas.drawCircle(x, y, R, skia.Paint(AntiAlias=True, Color=_c(RICH[1] if n % 3 else RICH[0], (.30 + .55 * abs(math.sin(2.2 * a + far))) * s.clamp(a / .1))))
    canvas.scale(1 / W, 1 / W)
    for w in piece['told']: s.draw_word(canvas, w, t, (1, .5, r / 2), size, 0)
    canvas.restore()


PIECES = {'gild_coin': draw_coin, 'gild_card': draw_card}
