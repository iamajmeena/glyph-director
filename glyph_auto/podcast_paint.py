"""Pieces of Quiet Podcast: the shot in clear daylight colours, pink glass letters and the pink smear of light behind them."""
import math
from . import space as s

PINK = (.945, .090, .945)


def clear(picture, kind='', amount=0):
    """As it was filmed, a little brighter and fresher: skin, wood and cloth keep their own colours."""
    import numpy as np
    p = (picture.astype(np.float32) / 255) ** .86; light = (p @ np.array([.3, .59, .11], np.float32))[..., None]; return np.clip((light + (p - light) * 1.14) * 255, 0, 255)


def glass(canvas, outline, place, wide, high, alpha, soft, seed, fill='glass'):
    """One letter of a word cut out of coloured glass: hard slanted facets run through the whole word, the edge is bright. place: where the letter stands in the word; wide: the word."""
    import skia, random
    from .sunny_paint import GLASS, GLOW
    base, pale, deep = GLASS[fill]
    if fill in GLOW: canvas.drawPath(outline, skia.Paint(Color=s._colour(base, GLOW[fill] * alpha), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .13)))
    if fill != 'glass': canvas.save(); canvas.translate(-.012, .020); canvas.drawPath(outline, skia.Paint(Color=s._colour(tuple(.62 * c for c in deep), alpha), AntiAlias=True, **soft)); canvas.restore()          # a thin side in its own dark colour
    paint = skia.Paint(Color=s._colour(base, .94 * alpha), AntiAlias=True, **soft)
    if fill == 'glass_violet': paint.setShader(skia.GradientShader.MakeLinear([(0, -high), (0, .05)], [s._colour((.98, .07, .16)), s._colour((.62, .04, .62)), s._colour((.24, .06, 1))], [0, .5, 1])); paint.setAlphaf(.96 * alpha)
    canvas.drawPath(outline, paint)
    if soft: return
    dice = random.Random(seed); canvas.save(); canvas.clipPath(outline, skia.ClipOp.kIntersect, True); canvas.translate(-place, 0); x = -wide / 2 - .3
    while x < wide / 2 + .3:                                                    # a facet: from the top edge to the foot, never upright
        long, lean = dice.uniform(.10, .34), dice.uniform(-.5, .5); tone, strong = dice.choice(((pale, .62), (deep, .55), (pale, .30), (deep, .28), (base, 0))); strong *= .35 if fill == 'glass_violet' else 1; path = skia.Path(); y0, y1 = -high * dice.choice((1.35, .62)), high * dice.choice((.35, -.30))
        path.moveTo(x, y0); path.lineTo(x + long, y0); path.lineTo(x + long + lean, y1); path.lineTo(x + lean * .6, y1); path.close(); canvas.drawPath(path, skia.Paint(Color=s._colour(tone, strong * alpha), AntiAlias=True)); x += long * dice.uniform(.6, 1.1)
    canvas.restore(); canvas.save(); canvas.clipPath(outline, skia.ClipOp.kIntersect, True)
    canvas.drawPath(outline, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.022, Shader=skia.GradientShader.MakeLinear([(0, -high), (0, 0)], [s._colour(tuple(.45 * c + .55 for c in pale), .85 * alpha), s._colour(pale, .25 * alpha), s._colour(tuple(.8 * c for c in deep), .55 * alpha)], [0, .5, 1]))); canvas.restore()


def draw_smear(canvas, piece, t, view, size, focus):
    """Pink light smeared sideways behind the word. It comes with the word and thins out."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size) if 0 <= a < piece['end'] - piece['start'] else None
    if m is None: return
    wide, high = piece['box']; q = s.clamp(a / .08) * (.45 + .55 * math.exp(-a / .35)); canvas.save(); canvas.concat(m)
    for shift, k, w, h in ((-.10, .60, 1, 1), (.16, .42, 1.15, .62), (.02, .50, .6, 1.6)):
        canvas.save(); canvas.translate((shift + .05 * a) * wide, 0); canvas.scale(w * wide, h * high); canvas.drawCircle(0, 0, 1, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((0, 0), 1, [s._colour(PINK, k * q), s._colour(PINK, .45 * k * q), s._colour(PINK, 0)], [0, .45, 1]))); canvas.restore()
    canvas.restore()


PIECES = {'smear': draw_smear}
