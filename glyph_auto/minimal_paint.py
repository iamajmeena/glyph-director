"""Pieces of Minimal Text: the quiet green-grey room out of focus, words whose foot fades, flowing silk pages, the small tree, the picture card, brackets, the dotted frame with its pointer."""
import math
from functools import lru_cache
from . import space as s
from .ink_paint import _blur, _c, _round, _smooth

PAPER, INK, FRAME = (.996, .998, .990), (.075, .085, .085), (.13, .70, .92)


def person(picture):
    """His own colours, a little calmer."""
    import numpy as np
    p = picture.astype(np.float32) / 255; g = (p @ np.array([.3, .59, .11], np.float32))[..., None]; p = g + (p - g) * .86; return np.clip(p ** 1.10 * np.array([.94, .97, .95], np.float32) * 255, 0, 255)


def room(picture, kind='', amount=0):
    """The wall in one quiet green-grey."""
    import numpy as np
    p = picture.astype(np.float32) / 255; g = (.6 * p.max(-1) + .4 * p.mean(-1))[..., None]; return np.clip((np.array([.030, .045, .048], np.float32) + g ** .95 * np.array([.40, .56, .52], np.float32) + .05 * p) * 255, 0, 255)


def near(mask):
    """Where the filmed picture itself stays: a little round him from the chest down (a microphone or a desk before him is not cut away). Above, only the soft room is behind him."""
    import numpy as np
    from PIL import Image, ImageFilter
    H, W = mask.shape; small = Image.fromarray(mask).resize((max(8, W // 6), max(8, H // 6))).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(W / 6 * .018)); wide = np.asarray(small.resize((W, H), Image.BILINEAR), np.float32) / 255; y = np.clip((np.arange(H) / H - .47) / .10, 0, 1)[:, None]; return (np.clip(wide * 1.3, 0, 1) * y * 255).astype(np.uint8)


def drag(a):
    """How far the word still is from its place while the pointer pulls it (shares of its frame)."""
    q = 1 - s.smooth((a - .16) / .62); return .55 * q, .62 * q


def soft(a, em, how):
    """(x, y, opacity) of a word that has just been said."""
    q = 1 - s.far_out(a / .50); return (0, .34 * em * q, s.clamp(a / .26) * (.35 + .65 * s.clamp(a / .34))) if how == 'soft' else (0, 0, s.clamp(a / .12))


def settle(piece, t):
    """A row of the small size finds its own size and place when everything is said."""
    at, spot, size = piece['settle']; q = s.smooth((t - at) / .46); return {**piece, 'settle': None, 'size': piece['size'] + (size - piece['size']) * q, 'spot': tuple(a + (b - a) * q for a, b in zip(piece['spot'], spot))}


def veil(canvas, outline, high, alpha, soft_, piece, a):
    """White (or ink) that thins out towards the foot; while the word comes its foot is nearly not there."""
    import skia
    foot = (piece.get('rest', 1) if piece['behind'] or piece['fill'] != 'veil' else 1) * (.25 + .75 * s.smooth((a - .10) / .45)); tone = (1, 1, 1) if piece['fill'] == 'veil' else INK; canvas.drawPath(outline, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -high), (0, .06)], [_c(tone, alpha), _c(tone, alpha), _c(tone, alpha * foot)], [0, .28, 1]), **soft_))


# ---- pages -----------------------------------------------------------------------------------------------------------------------

@lru_cache(maxsize=4)
def _grid(w, h):
    import numpy as np
    y, x = np.mgrid[0:h, 0:w].astype('f'); return x / w, y / w


def silk(canvas, t, r, seed, dark):
    """Large folds of cloth that flow slowly: some edges sharp, most soft."""
    import numpy as np, skia
    w, h = 108, round(108 * r); x, y = _grid(w, h); p = .42 * t + 2.1 * seed; u = x + .22 * np.sin(2.3 * y + p) + .10 * np.sin(5.1 * y - 1.3 * p + 2 * x); v = y + .20 * np.sin(2.7 * x - .8 * p + seed) + .08 * np.sin(6 * x + p); f = np.sin(3.1 * u + 1.7 * v + p) + .7 * np.sin(4.3 * v - 2.2 * u - .7 * p + 1.4 * seed); g = np.clip((f + .35) / 1.9, 0, 1); g = g * g * (3 - 2 * g); fold = np.clip((np.sin(4.2 * v - 2.6 * u + .5 * p) - .45) / .32, 0, 1) ** 1.2 * .75
    calm = np.exp(-(((x - .48) / .42) ** 2 + ((y - .42 * r) / .20) ** 2)); g = np.clip(.72 * g + .5 * fold, 0, 1) * (1 - .62 * calm); a, b = (np.array([.012, .030, .030], 'f'), np.array([.27, .385, .365], 'f')) if dark else (np.array([.965, .985, .972], 'f'), np.array([.44, .565, .535], 'f')); out = a + (b - a) * g[..., None]
    if not dark: out -= (.13 * np.clip(np.sin(3 * u - 2 * v + p), 0, 1) ** 2 * (1 - calm))[..., None]
    a8 = (np.clip(out, 0, 1) * 255).astype('uint8'); canvas.drawImageRect(s.picture_of(np.dstack([a8, np.full((h, w), 255, 'uint8')])), skia.Rect.MakeWH(1, r), skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint())


def draw_page(canvas, piece, t, footage, size):
    import skia
    from .cards import opaque
    W, H = size; r = H / W; a = t - piece['start']; mode = piece['mode']; canvas.save(); canvas.scale(W, W)
    if mode == 'silk': silk(canvas, t, r, piece['seed'], piece['dark'])
    else: canvas.drawRect(skia.Rect.MakeWH(1, r), skia.Paint(Color=_c(PAPER)))
    k = (1.0 + .16 * (1 - s.far_out(a / .55)) if mode == 'silk' and piece['start'] < .2 else 1 + .010 * a if mode != 'card' else .95 + .05 * s.far_out(a / .6) + .012 * a); canvas.translate(.48, .43 * r); canvas.scale(k, k); canvas.translate(-.48, -.43 * r)
    if mode == 'tree':
        v = piece['tree']; b = t - v['start']; line = lambda l, y0, e, y1, q: canvas.drawRect(skia.Rect.MakeLTRB(l, y0, e, y1), skia.Paint(Color=_c(INK, s.clamp(.35 + q)), AntiAlias=True)) if q > 0 else None; e = .0085; q1, q2, q3, q4 = s.out(b / .26), s.far_out((b - .22) / .40), s.out((b - .48) / .24), s.out((t - v['second']) / .24)
        line(v['x'] - e, v['top'], v['x'] + e, v['top'] + (v['bar'] - v['top']) * q1, q1); line(v['x'] - e - (v['half']) * q2, v['bar'] - e, v['x'] + e + v['half'] * q2, v['bar'] + e, q2); line(v['x'] - v['half'] - e, v['bar'] - e, v['x'] - v['half'] + e, v['bar'] + (v['foot'] - v['bar']) * q3, q3); line(v['x'] + v['half'] - e, v['bar'] - e, v['x'] + v['half'] + e, v['bar'] + (v['foot'] - v['bar']) * q4, q4)
    if mode == 'card':                                                         # the picture has no upper edge: it comes out of the paper
        files = piece['files']; x0, y0, x1, y1 = piece['box']; q = s.far_out(a / .5); canvas.saveLayer(skia.Rect.MakeWH(1, r)); canvas.save(); canvas.clipPath(_round(piece['box'], .045), skia.ClipOp.kIntersect, True)
        if files:
            image = s._image(files[min(len(files) - 1, int(max(0, a) * 12))]); z = max((x1 - x0) / image.width(), (y1 - y0) / image.height()) if opaque(files[0]) else .8 * min((x1 - x0) / image.width(), (y1 - y0) / image.height()); w, h = image.width() * z, image.height() * z; canvas.drawImageRect(image, skia.Rect.MakeXYWH((x0 + x1 - w) / 2, (y0 + y1 - h) / 2, w, h), _smooth(), skia.Paint(AntiAlias=True, Alphaf=q))
        else: canvas.drawImageRect(footage, skia.Rect.MakeXYWH(x0, y0 - .1, x1 - x0, (x1 - x0) * r), _smooth(), skia.Paint(AntiAlias=True))
        canvas.restore()
        if not files or opaque(files[0]): canvas.drawRect(skia.Rect.MakeLTRB(x0 - .01, y0 - .01, x1 + .01, y1 + .01), skia.Paint(BlendMode=skia.BlendMode.kDstIn, Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y0 + .34 * (y1 - y0))], [_c((0, 0, 0), 0), _c((0, 0, 0), 1)])))
        canvas.restore()
    if mode == 'bracket':
        l, e, top, foot, em, last = piece['bracket']; q = s.far_out((t - last) / .4); hook = .16 * em; tone = skia.Paint(Color=_c(INK), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.075 * em)
        for x, d, p in ((l - .22 * em, 1, s.clamp(a / .15)), (e + .22 * em, -1, s.clamp((t - last - .05) / .2))): tone.setAlphaf(p); path = skia.Path(); path.moveTo(x + d * hook, top - .84 * em); path.lineTo(x, top - .84 * em); path.lineTo(x, foot + .20 * em); path.lineTo(x + d * hook, foot + .20 * em); canvas.drawPath(path, tone)
    canvas.scale(1 / W, 1 / W)
    for w in piece['told']: s.draw_word(canvas, w, t, (1, .5, r / 2), size, 0)
    canvas.restore()


def draw_select(canvas, piece, t, view, size, focus):
    """A thin blue frame with handles round the word; the pointer pulls both into place, lets go and leaves."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size)
    if a < 0 or t >= piece['end'] or m is None: return
    w, h = piece['box']; u = piece['u']; dx, dy = drag(a); g = s.smooth((a - .98) / .22); on = s.clamp(a / .06) * (1 - g); canvas.save(); canvas.concat(m); canvas.save(); canvas.translate(dx * .30 * u, dy * .16 * u); paint = skia.Paint(Color=_c(FRAME, on), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0024 * u); canvas.drawRect(skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2, h / 2), paint)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            if x or y: canvas.drawCircle(x * w / 2, y * h / 2, .0056 * u, skia.Paint(Color=_c(FRAME, on), AntiAlias=True))
    canvas.restore(); px, py = w / 2 - .012 * u + dx * .30 * u + .20 * g * u, h / 2 - .010 * u + dy * .16 * u + .10 * g * u; arrow = skia.Path(); z = .27 * u
    for n, (ax, ay) in enumerate(((0, 0), (0, .185), (.045, .145), (.075, .215), (.105, .200), (.075, .133), (.135, .130))): (arrow.moveTo if not n else arrow.lineTo)(px + ax * z, py + ay * z)
    arrow.close(); q = s.clamp(a / .08) * (1 - s.smooth((a - 1.16) / .16)); canvas.drawPath(arrow, skia.Paint(Color=_c((0, 0, 0), .5 * q), MaskFilter=_blur(.006 * u))); canvas.drawPath(arrow, skia.Paint(Color=_c((1, 1, 1), q), AntiAlias=True)); canvas.restore()


PIECES = {'mini_select': draw_select}
