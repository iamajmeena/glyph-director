"""Pieces of Silhouette: him as white light, him as a black shape on paper with a ribbon, the frame that follows his face, the dashed corner."""
import math
from . import space as s
from .ink_paint import _blur, _c, _print, _smooth

PAPER, BLACK, NIGHT, YELLOW = (.955, .950, .925), (.045, .042, .038), (.05, .07, .13), (.98, .87, .16)


def _him(canvas, person, r, view, tone, blur=0):
    """His cut-out in one flat colour, seen by the camera of this moment."""
    import skia
    if person is None: return
    z, x, y = view; canvas.save(); canvas.translate(.5, r / 2); canvas.scale(z, z); canvas.translate(-x, -y); more = {'ImageFilter': skia.ImageFilters.Blur(blur, blur)} if blur else {}
    canvas.drawImageRect(person, skia.Rect.MakeWH(1, r), _smooth(), skia.Paint(AntiAlias=True, ColorFilter=skia.ColorFilters.Blend(_c(tone), skia.BlendMode.kSrcIn), **more)); canvas.restore()


def _ribbon(canvas, points, q, wide):
    """A thick band that draws itself; lighter in the middle of its way."""
    import skia
    if q <= 0: return
    path = skia.Path(); path.moveTo(*points[0])
    for n in range(1, len(points) - 2, 3): path.cubicTo(*points[n], *points[n + 1], *points[n + 2])
    m = skia.PathMeasure(path, False); part = skia.Path(); m.getSegment(0, m.getLength() * min(1, q), part, True); (x0, y0), (x1, y1) = points[0], points[-1]
    for dy, tones in ((.007, ((.30, .19, .11), (.36, .23, .13), (.26, .16, .09))), (0, ((.42, .27, .17), (.70, .50, .31), (.48, .31, .19)))): canvas.save(); canvas.translate(0, dy); canvas.drawPath(part, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=wide, StrokeCap=skia.Paint.kRound_Cap, Shader=skia.GradientShader.MakeLinear([(x0, y0), (x1, y1 + .01)], [_c(v) for v in tones], [0, .5, 1]))); canvas.restore()


def draw_page(canvas, piece, t, footage, size, person=None):
    import skia
    W, H = size; r = H / W; a = t - piece['start']; mode = piece['mode']; canvas.save(); canvas.scale(W, W); whole = skia.Rect.MakeWH(1, r)
    if mode == 'light':                                                        # the first moment: he is pure light in his own room
        z, x, y = piece['view']; canvas.save(); canvas.translate(.5, r / 2); canvas.scale(z, z); canvas.translate(-x, -y); canvas.drawImageRect(footage, whole, _smooth(), skia.Paint()); canvas.restore(); q = 1 - s.smooth((a - .10) / .12)
        canvas.saveLayer(whole, skia.Paint(Alphaf=q)); canvas.drawRect(whole, skia.Paint(Color=_c((.55, .52, .48), .35))); _him(canvas, person, r, piece['view'], (1, 1, 1), .016); _him(canvas, person, r, piece['view'], (1, 1, 1)); canvas.restore(); canvas.restore(); return
    if mode == 'shot': from .cast_paint import draw_page as shot; canvas.restore(); return shot(canvas, piece, t, footage, size)
    first = a < .085; canvas.drawRect(whole, skia.Paint(Color=_c(NIGHT if first else PAPER)))          # two frames the other way round: white shape on dark blue
    x, y, rx, ry = piece['head']; q = s.smooth((a - .10) / .75); mid = y + 1.6 * ry
    if not first: _ribbon(canvas, [(.36, -.10), (-.12, .28 * r), (-.06, mid / 1 - .06), (x - rx, mid), (x + 1.2 * rx, mid + .05), (.95, mid - .02), (1.12, mid - .08)], q, .058)
    def words(group):
        canvas.save(); canvas.scale(1 / W, 1 / W)
        for w in group: s.draw_word(canvas, {**w, 'fill': 'white'} if first else w, t, (1, .5, r / 2), size, 0)
        canvas.restore()
    words(piece.get('back', ())); _him(canvas, person, r, piece['view'], (.94, .95, .97) if first else BLACK)
    if not first: low = r * .80; _ribbon(canvas, [(1.12, low - .10), (.80, low - .13), (.62, low + .02), (.42, low), (.24, low - .02), (.12, low + .08), (-.12, low + .12)], s.smooth((a - .35) / .60), .058)
    words(piece.get('front', ())); canvas.restore()


def draw_track(canvas, piece, t, view, size, focus):
    """Corner marks round his head and the small numbers of a computer that follows it; nothing on the face itself."""
    import skia
    m = s._plane(piece, view, size); a = t - piece['start']; left = piece['end'] - t
    if m is None or a < 0 or left <= 0: return
    cx, cy, rx, ry = piece['head']; k = 1 + .5 * (1 - s.far_out(a / .30)); w, h = 1.32 * rx * k, 1.24 * ry * k; cx += .003 * math.sin(5 * a); cy += .003 * math.sin(4.1 * a + 1); alpha = s.clamp(a / .10) * s.clamp(left / .12); canvas.save(); canvas.concat(m); pen = skia.Paint(Color=_c(YELLOW, alpha), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0046); e = .045
    for x in (-1, 1):
        for y in (-1, 1): path = skia.Path(); edge = cy + y * (h if y > 0 else .96 * ry * k); path.moveTo(cx + x * w, edge - y * e); path.lineTo(cx + x * w, edge); path.lineTo(cx + x * (w - e), edge); canvas.drawPath(path, pen)
    n = int(a * 10)
    for row, text in enumerate((f'FACE 0.{91 + n % 7}{n * 3 % 10}', f'X {int(cx * 1080) + n % 3:04d}  Y {int(cy * 1080) - n % 4:04d}')): _print(canvas, text, max(.165, cx - w - .125), cy - .02 + .034 * row, .025, YELLOW, font='typewriter', track=0, alpha=alpha)
    canvas.restore()


def draw_corner(canvas, piece, t, view, size, focus):
    """A dashed line comes down on the right and runs left under the words. spot: its corner."""
    import skia
    m = s._plane(piece, view, size); a = t - piece['start']; left = piece['end'] - t
    if m is None or a < 0 or left <= 0: return
    w, h = piece['box']; q = s.smooth(a / .55); path = skia.Path(); path.moveTo(0, -h); path.lineTo(0, 0); path.lineTo(-w, 0); long = (h + w) * q; cut = skia.Path(); skia.PathMeasure(path, False).getSegment(0, long, cut, True); canvas.save(); canvas.concat(m); canvas.drawPath(cut, skia.Paint(Color=_c((1, 1, 1), .9 * s.clamp(left / .12)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0042, PathEffect=skia.DashPathEffect.Make([.013, .010], 0))); canvas.restore()


PIECES = {'shade_track': draw_track, 'shade_corner': draw_corner}
