"""Pieces of Bold Headline: the bright room and its grey moment, enamel letters with a light running over them, a thing that hangs from the top edge."""
import math
from . import space as s
from .podcast_paint import clear

# upper colour, lower colour, lighter spots
ENAMEL = {'marigold': ((1, .845, .070), (.985, .640, .015), (1, .93, .30)), 'ruby': ((.925, .035, .050), (.760, .0, .020), (1, .22, .20)), 'azure': ((.170, .640, 1), (.030, .450, .975), (.42, .80, 1))}


def person(picture): return clear(picture)


def room(picture, kind='', amount=0):
    import numpy as np
    done = clear(picture)
    if kind == 'bad' and amount: grey = (done @ np.array([.3, .59, .11], np.float32))[..., None] * .60; done = done * (1 - amount) + grey * amount
    return done


def enamel(canvas, outline, place, wide, high, alpha, soft, fill, shine):
    """One letter of a smooth painted word. place: where the letter stands in the word; wide: the word; shine: 0..1 where the running light is."""
    import skia
    top, low, spot = (s._colour(c) for c in ENAMEL[fill]); paint = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -high), (0, .15)], [top, low]), **soft); paint.setAlphaf(alpha); canvas.drawPath(outline, paint)
    if soft: return
    canvas.save(); canvas.clipPath(outline, skia.ClipOp.kIntersect, True); left = -wide / 2 - place
    for n in range(max(2, round(wide / 1.1))): x = left + (n * 1.13 + .35) % max(.4, wide); y = -(.62, .12, .45)[n % 3]; canvas.drawCircle(x, y, .34, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((x, y), .34, [spot, s._colour(ENAMEL[fill][2], 0)]), Alphaf=.75 * alpha))
    if 0 < shine < 1: x = left - .5 + (wide + 1) * shine; canvas.drawRect(skia.Rect.MakeLTRB(x - .5, -1.2, x + .5, .4), skia.Paint(Shader=skia.GradientShader.MakeLinear([(x - .34, -.12), (x + .34, .12)], [s._colour(s.WHITE, 0), s._colour(s.WHITE, .85 * alpha), s._colour(s.WHITE, 0)])))
    canvas.restore()


def draw_hang(canvas, piece, t, view, size, focus):
    """It drops from the top edge and swings out like a pendulum; a white light runs over it."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size) if 0 <= a and t < piece['end'] else None
    if m is None: return
    picture = s._image(piece['file']); w = piece['size']; h = w * picture.height() / picture.width(); box = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h); clear_edge = '_3d' in str(piece['file']) or not _solid(piece['file'])
    q = 1 - s.far_out(a / .38); canvas.save(); canvas.concat(m); canvas.translate(0, -.75 * q - .5 * h); canvas.rotate(8 * math.exp(-2.6 * a) * math.sin(6.5 * a + .6)); canvas.translate(0, .5 * h); fine = skia.SamplingOptions(skia.CubicResampler.Mitchell()) if picture.width() < 700 else skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
    canvas.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.DropShadow(0, .012, .018, .018, s._colour((0, 0, 0), .45))))
    if not clear_edge: canvas.drawRoundRect(box.makeOutset(.010, .010), .026, .026, skia.Paint(Color=s._colour(s.WHITE), AntiAlias=True)); path = skia.Path(); path.addRoundRect(box, .018, .018); canvas.clipPath(path, skia.ClipOp.kIntersect, True)
    canvas.drawImageRect(picture, box, fine, skia.Paint(AntiAlias=True)); b = (t - piece['shine']) / .50
    if 0 < b < 1: x = -.8 * w + 1.6 * w * b; canvas.drawRect(box, skia.Paint(BlendMode=skia.BlendMode.kSrcATop, Shader=skia.GradientShader.MakeLinear([(x - .16 * w, -.08 * w), (x + .16 * w, .08 * w)], [s._colour(s.WHITE, 0), s._colour(s.WHITE, .80), s._colour(s.WHITE, 0)])))
    canvas.restore(); canvas.restore()


def _solid(file):
    from . import cards
    return cards.opaque(file)


PIECES = {'hang': draw_hang}
