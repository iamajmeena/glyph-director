"""Pieces of Brush Punch: a full-screen picture with a small caption, coloured paper that tears open over a cut, and the light of the room."""
import math
from . import space as s

SUN, PAINT = (.992, .769, .235), (.941, .294, .165)                       # the yellow and the red of the letters, as measured
TEAR = (.09, .19)                                                          # the paper closes before the cut and is open again after it


def room(picture, kind='', amount=0):
    """Darker, a little more contrast, its own colours stay; on bad news the colour goes out of it."""
    import numpy as np
    p = picture.astype(np.float32) / 255; done = p ** 1.30 * .80
    if kind: grey = (done @ np.array([.3, .59, .11], np.float32))[..., None] * .80; done = done * (1 - .75 * amount) + grey * .75 * amount
    return np.clip(done * 255, 0, 255)


def person(picture):
    import numpy as np
    p = picture.astype(np.float32) / 255; return np.clip(p ** 1.18 * .93 * 255, 0, 255)


def negative(picture, bright=True):
    """The first frames: he is a photographic negative without colour."""
    import numpy as np
    grey = picture.astype(np.float32) @ np.array([.3, .59, .11], np.float32); done = 255 - grey * (.55 if bright else 1.05); return np.clip(done if bright else done * .74, 0, 255)[..., None].repeat(3, 2)


def scratches(canvas, outline, number):
    """Dry places in a brush stroke: a few thin straight scratches along it. Call it on a layer of its own."""
    import skia, random
    b = outline.getBounds(); dice = random.Random(31 * number + 7); canvas.save(); canvas.clipPath(outline, skia.ClipOp.kIntersect, True)
    for group in range(2):
        x, y = b.left() + b.width() * dice.uniform(.10, .90), b.top() + b.height() * dice.choice((.10, .22, .62, .74)); lean = math.radians(-66 + dice.uniform(-7, 7))
        for n in range(dice.randint(2, 4)):
            long = b.height() * dice.uniform(.14, .40); px, py = x + n * dice.uniform(.014, .030), y + dice.uniform(-.05, .05); path = skia.Path(); path.moveTo(px, py + long / 2); path.lineTo(px + long * math.cos(lean), py + long / 2 + long * math.sin(lean))
            canvas.drawPath(path, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap, StrokeWidth=dice.uniform(.004, .011), BlendMode=skia.BlendMode.kDstOut))
    canvas.restore()


def draw_shot(canvas, piece, t, view, size, focus):
    """A picture or a clip over the whole frame, going in slowly; what he says stands small and white in the lower part."""
    import skia
    from .paper_paint import BEAT, cover
    if not piece['start'] <= t < piece['end']: return
    W, H = size; ratio = H / W; a = t - piece['start']; files = piece['files']; canvas.save(); canvas.scale(W, W)
    if piece.get('wide'):                                                       # a screenshot or another lying picture: whole in the middle, itself soft and dark behind
        canvas.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(.035, .035))); cover(canvas, files[0], (0, 0, 1, ratio), 1.15); canvas.restore(); canvas.drawRect(skia.Rect.MakeWH(1, ratio), skia.Paint(Color=s._colour((0, 0, 0), .55)))
        picture = s._image(files[min(len(files) - 1, int(a * BEAT))]); k = .90 * (1 + .012 * a + .10 * math.exp(-a / .10)); high = k * picture.height() / picture.width(); box = skia.Rect.MakeXYWH((1 - k) / 2, .44 * ratio - high / 2, k, high)
        canvas.drawRect(box.makeOffset(0, .012), skia.Paint(Color=s._colour((0, 0, 0), .6), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .025))); canvas.drawImageRect(picture, box, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    else: cover(canvas, files[min(len(files) - 1, int(a * BEAT))], (0, 0, 1, ratio), 1.02 + .012 * a)
    if not piece.get('plain'): canvas.drawRect(skia.Rect.MakeWH(1, ratio), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, .52 * ratio), (0, .80 * ratio)], [s._colour((0, 0, 0), 0), s._colour((0, 0, 0), .60)])))
    canvas.restore()
    for w in piece['told']: s.draw_word(canvas, w, t, (1, .5, ratio / 2), size, 0)


def _ragged(seed, n=150):
    """One ragged ring: [(angle, radius around 1)]"""
    import random
    dice = random.Random(seed); waves = [(k, dice.uniform(0, 6.3), dice.uniform(.3, 1) / k ** .75) for k in (2, 3, 5, 9, 17, 31, 53)]
    return [(2 * math.pi * i / n, 1 + .10 * sum(a * math.sin(k * 2 * math.pi * i / n + q) for k, q, a in waves)) for i in range(n)]


def draw_tear(canvas, piece, t, view, size, focus):
    """A sheet of coloured paper lies over the cut and tears open from the middle."""
    import skia
    a = t - piece['at']; before, after = TEAR
    if not -before <= a < after: return
    W, H = size; canvas.save(); canvas.scale(W, W); ratio = H / W; sheet = skia.Rect.MakeWH(1, ratio); p = max(0, a / after); r = 1.30 * p ** 1.4
    tones = [(.98, .97, 1), (.80, .35, .95), (.60, .13, .95), (.52, .28, .97)] if a < 0 else [(.40, .20, .62), (.66, .42, .86), (.62, .62, .95), (.36, .66, .93)]
    path = skia.Path(); path.addRect(sheet); hole = skia.Path()
    if a >= 0:
        ring = [(.5 + r * k * math.sin(q), .46 * ratio + 1.15 * r * k * math.cos(q)) for q, k in _ragged(piece.get('seed', 3))]; hole.moveTo(*ring[0]); [hole.lineTo(*v) for v in ring[1:]]; hole.close(); path.addPath(hole); path.setFillType(skia.PathFillType.kEvenOdd)
    canvas.drawPath(path, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, 0), (.1, ratio)], [s._colour(c) for c in tones], [0, .20, .55, 1])))
    grain = skia.Paint(AntiAlias=True, Shader=skia.PerlinNoiseShader.MakeFractalNoise(14, 14, 3, 2 + piece.get('seed', 3)), BlendMode=skia.BlendMode.kSoftLight); grain.setAlphaf(.55); canvas.drawPath(path, grain)
    if a >= 0:
        canvas.save(); canvas.clipPath(hole, skia.ClipOp.kDifference, True); canvas.drawPath(hole, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.050, Color=s._colour((.96, .90, 1)), PathEffect=skia.DiscretePathEffect.Make(.018, .008))); canvas.restore()          # the white inside of the paper
        canvas.save(); canvas.clipPath(hole, skia.ClipOp.kIntersect, True); canvas.drawPath(hole, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.050, Color=s._colour((0, 0, 0), .45), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .018))); canvas.restore()
    canvas.restore()


PIECES = {'shot': draw_shot, 'tear': draw_tear}
