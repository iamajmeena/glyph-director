"""Pictures of the stage styles: the room that fades away round him, his cut-out on the stage, words. Every style draws its own stage and things (studio_paint.py and so on)."""
from functools import lru_cache
from . import space as s, stages as g
from .youtube_paint import _blur, _c, _mix, _round, _smooth


def text(canvas, words, x, y, tone, a=1, strong=None, blur=0):
    """Rows of stages.lockup round (x, y)."""
    import skia
    if a <= 0: return
    for v, dx, dy, em, style, big in words: glyphs(canvas, v, x + dx, y + dy, em, style, strong if big and strong else tone, a, blur)


@lru_cache(maxsize=2000)
def outline(word, font, track):
    import skia
    path = skia.Path(); x = 0
    for letter, at, wide in s.shape(word, font): path.addPath(letter, x + at - (at if at < 0 else 0) if False else at + x, 0); x += track
    return path


def glyphs(canvas, word, x, y, em, style, tone, a=1, blur=0, paint=None):
    """One word with its middle at x."""
    import skia
    canvas.save(); canvas.translate(x - s.width(word, **style) * em / 2, y); canvas.scale(em, em); pen = paint or skia.Paint(Color=_c(tone, a), AntiAlias=True)
    if blur: pen.setMaskFilter(_blur(blur / em))
    canvas.drawPath(outline(word, style['font'], style.get('track', 0)), pen); canvas.restore()


@lru_cache(maxsize=200)
def dots(word, font, high=11):
    """A word as squares, like the figures of an old display: [(column, row)], columns, rows."""
    import skia, numpy as np
    path = s.shape(word, font); wide = s.width(word, font); cap = s.cap(font); k = high / cap; w = int(wide * k) + 3; surface = skia.Surface(w * 4, (high + 4) * 4); canvas = surface.getCanvas(); canvas.clear(0); canvas.scale(4 * k, 4 * k); canvas.translate(1 / k, cap + 1 / k)
    for letter, at, _ in path: canvas.save(); canvas.translate(at, 0); canvas.drawPath(letter, skia.Paint(AntiAlias=True)); canvas.restore()
    seen = surface.toarray()[..., 3].reshape(high + 4, 4, w, 4).mean((1, 3)); return tuple((int(x), int(y)) for y, x in np.argwhere(seen > 118)), w, high


def pixels(canvas, word, x, y, em, font, tone, a=1, show=1):
    """A word in squares, its middle at x, standing on the line y."""
    import skia
    cells, wide, high = dots(word, font); one = em * s.cap(font) / high; x0, y0 = x - wide * one / 2, y - (high + 1) * one; pen = skia.Paint(Color=_c(tone, a))
    for n, (cx, cy) in enumerate(cells):
        if show >= 1 or (n * 7919 % 97) / 97 < show: canvas.drawRect(skia.Rect.MakeXYWH(x0 + cx * one, y0 + cy * one, one * 1.03, one * 1.03), pen)


def white(film, t, soft=.16):
    """How far the room is gone: 0 = his own room."""
    return max((min(s.smooth((t - a) / soft), s.smooth((b - t) / soft)) for a, b in film['white'] if a <= t < b), default=0)


def him(canvas, person, r, where, a=1):
    """His cut-out at his place on the stage; the ends of a cut-off arm or cable fade out at the left side of the filmed picture."""
    import skia
    if person is None or a <= 0: return
    dx, dy, z, blur = where; whole = skia.Rect.MakeWH(1, r); canvas.save(); canvas.translate(.5 + dx, r / 2 + dy); canvas.scale(z, z); canvas.translate(-.5, -r / 2); fade = dx > .02
    pen = skia.Paint(AntiAlias=True, Alphaf=a)
    if blur > .0006: pen.setImageFilter(skia.ImageFilters.Blur(blur, blur))
    if fade: canvas.saveLayer(skia.Rect.MakeLTRB(-.1, -.1, 1.1, r + .1), skia.Paint())
    canvas.drawImageRect(person, whole, _smooth() if z > 1.15 else skia.SamplingOptions(skia.FilterMode.kLinear), pen)
    if fade: canvas.drawRect(skia.Rect.MakeLTRB(-.1, -.1, .16, r + .1), skia.Paint(BlendMode=skia.BlendMode.kDstIn, Shader=skia.GradientShader.MakeLinear([(.0, 0), (.16, 0)], [_c((0, 0, 0), 0), _c((0, 0, 0), 1)]))); canvas.restore()
    canvas.restore()


_SOFT = {}


def soft(canvas, key, box, draw, a=1):
    """Something without any sharp edge (gradients, light): drawn once for a moment, small, and enlarged. Full size costs ten times as much and looks the same."""
    import skia
    x0, y0, x1, y1 = box; image = _SOFT.get(key)
    if image is None:
        k = 300; sheet = skia.Surface.MakeRaster(skia.ImageInfo.Make(max(2, round((x1 - x0) * k)), max(2, round((y1 - y0) * k)), skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType)); c = sheet.getCanvas(); c.clear(0); c.scale(sheet.width() / (x1 - x0), sheet.height() / (y1 - y0)); c.translate(-x0, -y0); draw(c); image = sheet.makeImageSnapshot()
        while len(_SOFT) > 5: _SOFT.pop(next(iter(_SOFT)))
        _SOFT[key] = image
    canvas.drawImageRect(image, skia.Rect.MakeLTRB(*box), skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=a))


def draw_page(canvas, film, t, footage, size, person=None):
    import importlib, skia
    look = importlib.import_module(f'glyph_auto.{film["style"]}_paint'); W, H = size; r = H / W; whole = skia.Rect.MakeWH(1, r); q = white(film, t, getattr(look, 'SOFT', .16)); where = g.place(film, t); canvas.save(); canvas.scale(W, W)
    if q < 1: canvas.drawImageRect(footage, whole, _smooth(), skia.Paint(AntiAlias=True))
    if q > 0: canvas.saveLayer(whole, skia.Paint(Alphaf=q)) if q < 1 else canvas.save(); soft(canvas, (film['style'], round(t * 24), round(where[0], 2), round(where[3], 3)), (0, 0, 1, r), lambda c: look.backdrop(c, film, t, r, where)) if getattr(look, 'EVEN', False) else look.backdrop(canvas, film, t, r, where); canvas.restore()
    now = [v for v in film['items'] if v['start'] <= t < v['end']]
    for v in now:
        if not v.get('front'): canvas.save(); look.DRAW[v['kind']](canvas, v, t, film, where); canvas.restore()
    if (q > 0 or any(not v.get('front') for v in now)) and not any(v['kind'] in g.COVERS and not v.get('room') and t > v['start'] + .4 for v in now): him(canvas, person, r, where)
    if q > 0 and hasattr(look, 'low'): look.low(canvas, film, t, r, q)
    for v in now:
        if v.get('front'): canvas.save(); look.DRAW[v['kind']](canvas, v, t, film, where); canvas.restore()
    if hasattr(look, 'over'): look.over(canvas, film, t, r, where, footage, person)
    canvas.restore()
