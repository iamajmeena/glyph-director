"""The pieces only Lime Street has: white stickers, a frosted strip, a label bar, a glowing underline, the big star between two scenes, a white hill with a screenshot."""
import math
from . import space as s

LIME, COBALT = ((.44, .78, .03), (.63, .96, .16)), ((.10, .30, .99), (.32, .62, 1))          # measured in the reel: left and right end of a word


def _soft(canvas, path, tone, wide, alpha):
    import skia
    canvas.drawPath(path, skia.Paint(Color=s._colour(tone, alpha), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, wide)))


def _open(canvas, piece, t, view, size, turn=(0, 0, 0), lift=0):
    x, y, z = piece['spot']; m = s._plane(piece, view, size, turn, (x, y + lift, z))
    if m is None: return False
    canvas.save(); canvas.concat(m); return True


def draw_tag(canvas, piece, t, view, size, focus):
    """A white sticker under words that lie a little askew; it lands together with its first word."""
    import skia
    a = t - piece['start']; hop = s.move('hop', a, 0, 1)
    if hop is None or not _open(canvas, piece, t, view, size, piece['turn'], hop[1]): return
    x0, y0, x1, y1 = piece['box']; edge = x0
    for at, right in piece['told']: edge += (right - edge) * s.far_out((t - at) / .16) if t >= at else 0
    x1 = edge; k = s.back(a / .22); middle = (x0 + x1) / 2; half = (x1 - x0) / 2 * (.55 + .45 * k); path = skia.Path(); path.addRoundRect(skia.Rect.MakeLTRB(middle - half, y0, middle + half, y1), .006, .006)
    canvas.save(); canvas.translate(.003, .010); _soft(canvas, path, (0, 0, 0), .014, .45 * hop[7]); canvas.restore(); canvas.drawPath(path, skia.Paint(Color=s._colour((1, 1, 1), min(1, a / .06)), AntiAlias=True)); canvas.restore()


def draw_glass(canvas, piece, t, view, size, focus):
    """What lies under the strip goes out of focus and gets lighter; it opens from its middle."""
    import skia
    a = t - piece['start']
    if a < 0 or t >= piece['end']: return
    w, h = piece['box']; p = s.far_out(a / .32); box = skia.Rect.MakeLTRB(-w / 2 * p, -h / 2, w / 2 * p, h / 2); m = s._plane(piece, view, size)
    if m is None: return
    under = canvas.getSurface().makeImageSnapshot() if canvas.getSurface() else None; canvas.save(); canvas.concat(m); canvas.clipRRect(skia.RRect.MakeRectXY(box, .008, .008), skia.ClipOp.kIntersect, True); canvas.save(); canvas.resetMatrix()
    if under is not None: paint = skia.Paint(); paint.setImageFilter(skia.ImageFilters.Blur(.020 * size[0], .020 * size[0])); canvas.drawImage(under, 0, 0, skia.SamplingOptions(), paint)
    canvas.restore(); canvas.drawRect(box, skia.Paint(Shader=skia.GradientShader.MakeLinear([(-w / 2, 0), (w / 2, 0)], [s._colour((.20, .22, .18), .62), s._colour((.20, .22, .18), .46)]))); canvas.drawRect(skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2, -h / 2 + .003), skia.Paint(Color=s._colour((1, 1, 1), .30))); canvas.restore()


def draw_label(canvas, piece, t, view, size, focus):
    """A white bar, green at its left end; a logo may stand at its right end."""
    import skia
    a = t - piece['start']; hop = s.move('hop', a, 0, 1)
    if hop is None or t >= piece['end'] or not _open(canvas, piece, t, view, size, lift=hop[1]): return
    w, h = piece['box']; wide = w * (.35 + .65 * s.far_out(a / .34)); box = skia.Rect.MakeLTRB(-w / 2, -h / 2, -w / 2 + wide, h / 2); path = skia.Path(); path.addRoundRect(box, .007, .007); hue = piece['hue']
    canvas.save(); canvas.translate(0, .012); _soft(canvas, path, (0, 0, 0), .020, .45); canvas.restore(); paint = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(-w / 2, 0), (w / 2, 0)], [s._colour(hue[0]), s._colour(tuple(.5 + .5 * c for c in hue[1])), s._colour((1, 1, 1))], [0, .13, .30])); paint.setAlphaf(min(1, a / .06)); canvas.drawPath(path, paint)
    if piece.get('icon'):
        k = s.back((a - .16) / .26) if a > .16 else 0; side = .70 * h * k; x = w / 2 - .60 * h
        if k > .05: spot = skia.Rect.MakeXYWH(x - side / 2, -side / 2, side, side); canvas.clipRRect(skia.RRect.MakeRectXY(spot, .18 * side, .18 * side), skia.ClipOp.kIntersect, True); canvas.drawImageRect(s._image(piece['icon']), spot, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True))
    canvas.restore()


def star(x, y, r, turned, waist=.52):
    import skia
    path = skia.Path()
    for n in range(10): q = math.pi * n / 5 + turned; far = r if n % 2 == 0 else waist * r; (path.lineTo if n else path.moveTo)(x + far * math.sin(q), y - far * math.cos(q))
    path.close(); return path


def draw_star(canvas, piece, t, view, size, focus):
    """The big star that rolls over the frame from right to left; the cut happens while it covers him."""
    import skia
    a, long, (W, H) = t - piece['start'], piece['end'] - piece['start'], size
    if a < 0 or t >= piece['end']: return
    p = a / long; x = W * (1.95 - 2.90 * (p + .055 * math.sin(4 * math.pi * p))); y = H * (.50 + .03 * math.sin(3 * p)); r = .98 * W; path = star(x, y, r, .30 - 1.5 * p); path.setFillType(skia.PathFillType.kWinding); hue = (.86, 1, .0)
    _soft(canvas, path, (.75, 1, .35), .045 * W, .85); round_ = skia.CornerPathEffect.Make(.03 * W)
    canvas.drawPath(path, skia.Paint(AntiAlias=True, PathEffect=round_, Shader=skia.GradientShader.MakeLinear([(x - .75 * r, y - .45 * r), (x + .75 * r, y + .45 * r)], [s._colour(hue), s._colour(hue), s._colour((.98, 1, .62)), s._colour(hue), s._colour(hue)], [0, .30, .47, .66, 1])))
    canvas.drawPath(path, skia.Paint(Color=s._colour((1, 1, 1)), AntiAlias=True, PathEffect=round_, Style=skia.Paint.kStroke_Style, StrokeWidth=.011 * W, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .003 * W)))


def draw_hill(canvas, piece, t, view, size, focus):
    """A white hill rises from below with a real screenshot on it."""
    import skia
    a = t - piece['start']
    if a < 0 or t >= piece['end']: return
    picture = s._image(piece['file']); wide = piece['size']; high = wide * picture.height() / picture.width(); low = .9 * (1 - s.back(a / .50)) if a < .5 else 0
    if not _open(canvas, piece, t, view, size, lift=low): return
    top = -high / 2 - .055; path = skia.Path(); path.moveTo(-1.1, 1.6)
    for n in range(49): x = -1.1 + 2.2 * n / 48; path.lineTo(x, top + .20 * abs(x / .60) ** 2.6 + .006 * math.sin(6 * x + 2.2 * a))
    path.lineTo(1.1, 1.6); path.close(); canvas.save(); canvas.translate(0, -.010); _soft(canvas, path, (0, 0, 0), .030, .40); canvas.restore(); canvas.drawPath(path, skia.Paint(Color=skia.ColorWHITE, AntiAlias=True)); canvas.clipPath(path, skia.ClipOp.kIntersect, True)
    canvas.drawImageRect(picture, skia.Rect.MakeLTRB(-wide / 2, -high / 2, wide / 2, high / 2), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True)); canvas.restore()


PIECES = {'tag': draw_tag, 'glass': draw_glass, 'label': draw_label, 'star': draw_star, 'hill': draw_hill}


def room(picture, kind='', amount=0):
    """Tinted scenes: the room becomes light grey here, the green or blue light is laid over it in `light`. Other scenes keep the filmed colours."""
    import numpy as np
    if not kind: return picture.astype(np.float32)
    p = picture.astype(np.float32); grey = 255 * np.clip(.24 + .92 * (p @ np.array([.3, .59, .11], np.float32) / 255) ** .62, 0, 1)[..., None]; return p * (1 - amount) + grey * amount


def light(canvas, kind, amount, size):
    import skia
    W, H = size; tones = ((.36, .74, .02), (.62, .97, .10), (.86, 1, .36)) if kind == 'lime' else ((.34, .42, .92), (.46, .56, 1), (.66, .74, 1))
    canvas.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(BlendMode=skia.BlendMode.kMultiply, Shader=skia.GradientShader.MakeLinear([(0, .72 * H), (W, 0)], [s._colour(tuple(1 - (1 - c) * amount for c in v)) for v in tones], [0, .55, 1])))
