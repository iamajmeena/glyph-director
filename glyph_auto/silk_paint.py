"""Pieces of Silk Light: the ribbon of light, the white arc, the rose bar, the tinted picture, the white pages with his running shot on a card."""
import math
from . import space as s
from .podcast_paint import clear

ROSE, JADE = ((.900, .050, .215), (1, .330, .470)), ((.090, .450, .385), (.220, .620, .530))
GILT = (.98, .80, .22)                                                          # the haze every letter comes out of
BAR = (.905, .020, .290)


def _c(c, a=1): return s._colour(c, a)


def _blur(v):
    import skia
    return skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1e-4, v))


def person(picture): return clear(picture)


def room(picture, kind='', amount=0):
    """His own room, a step darker so that he and the light stand out."""
    import numpy as np
    return clear(picture) * np.array([.96, .93, .94], np.float32)


def satin(canvas, outline, left, right, high, alpha, soft, fill):
    """Rose or green with one broad soft sheen across the word."""
    import skia
    deep, pale = ROSE if fill == 'rose' else JADE; w = max(.1, right - left); paint = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(left, -high), (right, high * .5)], [_c(deep), _c(pale), _c(deep), _c(pale), _c(deep)], [0, .26, .50, .74, 1]), **soft); paint.setAlphaf(alpha); canvas.drawPath(outline, paint)


def gilded(tone, blur):
    """A letter that is still out of focus is golden."""
    q = s.clamp((blur - .02) / .16); return tuple(a * (1 - q) + b * q for a, b in zip(tone, GILT))


def _band(points, widths):
    """A ribbon with another width at every point."""
    import skia
    left, right = [], []
    for k, (x, y) in enumerate(points):
        a, b = points[max(0, k - 1)], points[min(len(points) - 1, k + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy) or 1; w = widths[k] / 2; left.append(skia.Point(x - dy / n * w, y + dx / n * w)); right.append(skia.Point(x + dy / n * w, y - dx / n * w))
    path = skia.Path(); path.addPoly(left + right[::-1], True); return path


def draw_helix(canvas, piece, t, view, size, focus):
    """A ribbon of rose light winds down round the words: wide in front of him, thin and dim behind."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size) if 0 <= a and t < piece['end'] else None
    if m is None: return
    rx, high = piece['box']; turns = 2.15; q = s.smooth(a / piece['grow']); n = max(2, int(150 * q)); pts, wide = [], []
    for k in range(n + 1):
        u = k / 150; angle = -.62 * math.pi + 2 * math.pi * turns * u + .10 * math.sin(1.2 * a); front = .5 + .5 * math.sin(angle); x = rx * (.80 + .20 * u) * math.cos(angle); y = -high / 2 + high * u + .050 * rx / .37 * math.sin(angle); pts.append((x, y)); wide.append((.009 + .024 * front ** 1.4) * rx / .37 * min(1, k / 14, (n - k) / 10 + .15) * (1 if q < 1 else min(1, (150 - k) / 20 + .1)))
    canvas.save(); canvas.concat(m); path = _band(pts, wide)
    for grow, strong, soft in ((3.4, .50, .030), (1.8, .75, .010)): canvas.drawPath(_band(pts, [v * grow for v in wide]), skia.Paint(Color=_c((1, .02, .30), strong), AntiAlias=True, MaskFilter=_blur(soft * rx / .37)))
    canvas.drawPath(path, skia.Paint(Color=_c((1, .17, .43)), AntiAlias=True)); canvas.drawPath(_band(pts, [v * .35 for v in wide]), skia.Paint(Color=_c((1, .62, .74), .8), AntiAlias=True, MaskFilter=_blur(.002)))
    if q < 1: x, y = pts[-1]; canvas.drawCircle(x, y, .030 * rx / .37, skia.Paint(Color=_c((1, .55, .70), .9), AntiAlias=True, MaskFilter=_blur(.014 * rx / .37)))
    canvas.restore()


def draw_swoosh(canvas, piece, t, view, size, focus):
    """A white arc of light: a round head at the upper left, under the word to a thin end at the right."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size) if 0 <= a and t < piece['end'] else None
    if m is None: return
    w, h = piece['box']; q = s.far_out(a / .55); n = max(2, int(80 * q)); pts, wide = [], []
    for k in range(n + 1):
        u = k / 80; x = -.5 * w - .055 * w - .05 * w * math.sin(math.pi * min(1, u * 3)) + 1.17 * w * u ** 1.25; y = -.62 * h + 1.38 * h * s.out(min(1, u * 2.3)) - .22 * h * max(0, u - .43) * 1.7; pts.append((x, y)); wide.append(.36 * h * (math.sin(math.pi * min(1, .10 + 1.5 * u) ** .75) * .9 if u < .45 else .52 * (1 - u) + .06))
    canvas.save(); canvas.concat(m)
    for grow, strong, soft in ((2.2, .35, .22 * h), (1.3, .75, .07 * h)): canvas.drawPath(_band(pts, [v * grow for v in wide]), skia.Paint(Color=_c((1, .80, .88), strong), AntiAlias=True, MaskFilter=_blur(soft)))
    canvas.drawPath(_band(pts, wide), skia.Paint(Color=_c((1, .985, .99)), AntiAlias=True, MaskFilter=_blur(.02 * h))); canvas.restore()


def draw_rosebar(canvas, piece, t, view, size, focus):
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size) if 0 <= a and t < piece['end'] else None
    if m is None: return
    w, h = piece['box']; q = s.far_out(a / .26); box = skia.Rect.MakeXYWH(-w / 2, -h / 2, w * q, h); canvas.save(); canvas.concat(m); canvas.drawRect(box, skia.Paint(Color=_c((1, .06, .36), .75), MaskFilter=_blur(.030))); canvas.drawRect(box, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(-w / 2, 0), (w / 2, 0)], [_c(BAR), _c((.98, .20, .42)), _c(BAR)]))); canvas.restore()


def draw_tinted(canvas, piece, t, view, size, focus):
    """The thing he talks about as a small rose picture inside four corners, as if it were being scanned. A logo keeps its own colours."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size) if 0 <= a and t < piece['end'] else None
    if m is None: return
    w = piece['size']; q = max(.05, s.back(a / .36)); picture = s._image(piece['file']); k = .74 * w * q / max(picture.width(), picture.height()); box = skia.Rect.MakeXYWH(-picture.width() * k / 2, -picture.height() * k / 2, picture.width() * k, picture.height() * k); paint = skia.Paint(AntiAlias=True, ImageFilter=skia.ImageFilters.DropShadow(0, 0, .10 * w, .10 * w, _c((1, .05, .36), .8)))
    if not piece['logo']: g = (.30, .59, .11); paint.setColorFilter(skia.ColorFilters.Matrix([*(v * .55 for v in g), 0, .46, *(v * .75 for v in g), 0, -.10, *(v * .75 for v in g), 0, .10, 0, 0, 0, 1, 0]))
    canvas.save(); canvas.concat(m); canvas.drawImageRect(picture, box, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), paint); line = skia.Paint(Color=_c((1, .10, .38)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.026 * w); e = .5 * w * (1.5 - .5 * s.far_out(a / .4)); c = .17 * w
    for x in (-1, 1):
        for y in (-1, 1): path = skia.Path(); path.moveTo(x * e, y * (e - c)); path.lineTo(x * e, y * e); path.lineTo(x * (e - c), y * e); canvas.drawPath(path, line)
    b = (a - .25) / .8
    if 0 < b < 1: y = -e + 2 * e * b; canvas.drawRect(skia.Rect.MakeLTRB(-e, y - .012 * w, e, y + .012 * w), skia.Paint(Color=_c((1, .55, .70), .9), MaskFilter=_blur(.014 * w)))
    canvas.restore()


def _mix(a, b, q): return tuple(x + (y - x) * q for x, y in zip(a, b))


def _round(box, r):
    import skia
    path = skia.Path(); path.addRoundRect(skia.Rect.MakeLTRB(*box), r, r); return path


def _dots(canvas, box):
    """A border of fine grey dots round a card, thinner the further away."""
    import skia
    x0, y0, x1, y1 = box; paint = skia.Paint(AntiAlias=True); step = .0085; reach = .042
    for j in range(int((y1 - y0 + 2 * reach) / step) + 1):
        for i in range(int((x1 - x0 + 2 * reach) / step) + 1):
            x, y = x0 - reach + i * step, y0 - reach + j * step; far = math.hypot(max(x0 + .03 - x, 0, x - x1 + .03), max(y0 + .03 - y, 0, y - y1 + .03)) - .03
            if 0 < far < reach and 0 < x < 1: paint.setColor(_c((.30, .42, .42), .55 * (1 - far / reach))); canvas.drawCircle(x, y, .0022, paint)


def draw_page(canvas, piece, t, footage, size):
    """A white page: his running shot on a rounded card, the words round it. Dark letters turn white where they lie on the card."""
    import skia
    from .noir_paint import _footage
    W, H = size; r = H / W; a = t - piece['start']; full = (0, 0, 1, r); start = piece['from'] or full; p = s.far_out(a / .50); box = _mix(start, piece['card'], p); rx = piece['head'][2]; near = 2 * rx * (1 - p) + .34 * p if not piece['from'] else .34
    drift = .010 * min(4, a); box = (box[0] - drift * .5, box[1] - drift, box[2] + drift * .5, box[3] + drift * .3) if p > .5 or piece['from'] else box; corner = .050 * (1 if piece['from'] else p); canvas.save(); canvas.scale(W, W); canvas.clear(_c((.992, .992, .992)))
    canvas.drawRect(skia.Rect.MakeWH(1, r), skia.Paint(Shader=skia.GradientShader.MakeRadial((.5, .45 * r), 1.1, [_c((1, 1, 1)), _c((1, 1, 1)), _c((.90, .91, .92))], [0, .60, 1])))
    if p > .6 or piece['from']: _dots(canvas, box); canvas.drawPath(_round((box[0] - .026, box[1] - .026, box[2] + .026, box[3] + .026), corner + .022), skia.Paint(Color=_c((.50, .56, .57), .8), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0022, PathEffect=skia.DashPathEffect.Make([.016, .012], .02 * a)))
    canvas.drawPath(_round(box, corner), skia.Paint(Color=_c((.08, .30, .27), .40), AntiAlias=True, MaskFilter=_blur(.014))); shape = _round(box, corner); canvas.save(); canvas.clipPath(shape, skia.ClipOp.kIntersect, True)
    if piece['files']:                                                          # his small shot beside a picture, both inside the card
        w = box[2] - box[0]; middle = box[0] + .36 * w * p + w * (1 - p); _footage(canvas, footage, piece['head'], (box[0], box[1], max(box[0] + .01, middle), box[3]), max(near, .40), skia.Paint(AntiAlias=True)); each = max(.6, (piece['end'] - piece['start']) / len(piece['files'])); picture = s._image(piece['files'][min(len(piece['files']) - 1, int(max(0, a) / each))]); there = (middle + .008, box[1], box[2] + .001, box[3]); wide, high = there[2] - there[0], there[3] - there[1]; k = max(wide / picture.width(), high / picture.height()) * (1.02 + .02 * a); canvas.save(); canvas.clipRect(skia.Rect.MakeLTRB(*there), skia.ClipOp.kIntersect, True); canvas.drawRect(skia.Rect.MakeLTRB(*there), skia.Paint(Color=_c((1, 1, 1)))); canvas.drawImageRect(picture, skia.Rect.MakeXYWH((there[0] + there[2] - picture.width() * k) / 2, (there[1] + there[3] - picture.height() * k) / 2, picture.width() * k, picture.height() * k), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True)); canvas.restore(); canvas.drawRect(skia.Rect.MakeLTRB(middle, box[1], middle + .008, box[3]), skia.Paint(Color=_c((1, 1, 1))))
    else: _footage(canvas, footage, piece['head'], box, near, skia.Paint(AntiAlias=True))
    canvas.restore()
    for name, tone, over in (('bar', BAR, (.10, .72, .50)), ('box', (.01, .01, .01), (.96, .91, .82))):
        if not piece.get(name) or t < piece[name][4]: continue
        x0, y0, x1, y1, begun = piece[name]; b = s.far_out((t - begun) / .28); rect = skia.Rect.MakeLTRB(x0, y0, x0 + (x1 - x0) * b, y1) if name == 'box' else skia.Rect.MakeLTRB(x1 - (x1 - x0) * b, y0, x1, y1)
        if name == 'bar': canvas.drawRect(rect, skia.Paint(Color=_c(tone, .45), MaskFilter=_blur(.022)))
        canvas.drawRect(rect, skia.Paint(Color=_c(tone), AntiAlias=True)); canvas.save(); canvas.clipPath(shape, skia.ClipOp.kIntersect, True); canvas.drawRect(rect, skia.Paint(Color=_c(over, .92), AntiAlias=True)); canvas.restore()
    canvas.save(); canvas.setMatrix(skia.Matrix.Scale(W, W)) if False else None; matrix = canvas.getTotalMatrix(); canvas.restore(); canvas.restore(); card = skia.Path(shape); card.transform(matrix); view = (1, .5, r / 2)
    if piece.get('past') and a < .30:                                           # the words of the page before go along with the card and are gone
        canvas.saveLayerAlpha(None, int(255 * (1 - a / .30))); canvas.translate(piece['shift'] * s.far_out(a / .50) * W, 0)
        for w in piece['past']: s.draw_word(canvas, {**w, 'end': t + 1}, t, view, size, 0)
        canvas.restore()
    for w in piece['told']:
        s.draw_word(canvas, w, t, view, size, 0)
        if w['fill'] in ('soot', 'white') and w['font'] == 'didone': canvas.save(); canvas.clipPath(card, skia.ClipOp.kIntersect, True); s.draw_word(canvas, {**w, 'fill': 'white' if w['fill'] == 'soot' else 'soot'}, t, view, size, 0); canvas.restore()


PIECES = {'helix': draw_helix, 'swoosh': draw_swoosh, 'rosebar': draw_rosebar, 'tinted': draw_tinted}
