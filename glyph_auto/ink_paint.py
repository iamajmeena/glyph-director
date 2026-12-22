"""Pieces of Ink Story: black-and-white film with print dots, worn letters, the white word box, torn strip, lamp, sheet, newspaper, old monitor. All textures are made here."""
import math
from functools import lru_cache
from . import space as s

YELLOW = (.925, .955, .06)


def _c(c, a=1): return s._colour(c, a)


def _blur(v):
    import skia
    return skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1e-4, v))


def _round(box, r):
    import skia
    path = skia.Path(); path.addRoundRect(skia.Rect.MakeLTRB(*box), r, r); return path


def _smooth(): import skia; return skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


# ---- light -----------------------------------------------------------------------------------------------------------------------

def _grey(picture):
    import numpy as np
    g = picture.astype(np.float32) @ np.array([.34, .52, .14], np.float32) / 255; return g[..., None]


def person(picture, colour=0):
    """Hard black and white; `colour` gives him his own colours back."""
    import numpy as np
    g = _grey(picture); ink = np.clip((g - .03) * 1.12, 0, 1) ** 1.10; own = picture.astype(np.float32) / 255; return np.clip((ink * (1 - .92 * colour) + own * .92 * colour) * 250, 0, 255)


def room(picture, kind='', amount=0):
    """A dark grey room; with good news it turns to olive yellow."""
    import numpy as np
    g = np.clip(_grey(picture) - .02, 0, 1) ** 1.12 * .62; tint = np.array([1, 1, 1], np.float32)
    if kind == 'green': g = g * (1 + .75 * amount); tint = tint * (1 - amount) + np.array([.90, .88, .06], np.float32) * amount
    return np.clip(g * tint * 255 + 4, 0, 255)


def skin(scene, t): return next((k for a, b, k in scene.get('skin', ()) if a <= t < b), 0)


@lru_cache(maxsize=4)
def _noise(H, W, seed, scale, soft=0):
    """Cloudy noise 0..1."""
    import numpy as np
    from PIL import Image
    dice = np.random.default_rng(seed); done = np.zeros((H, W), 'f'); total = 0
    for k in range(5):
        n = max(2, round(scale * 2 ** k)); a = dice.random((max(2, round(n * H / W)), n)).astype('f'); part = .55 ** k; done += part * np.asarray(Image.fromarray(a).resize((W, H), Image.BICUBIC)); total += part
    done /= total; low, high = np.percentile(done, (1, 99)); return np.clip((done - low) / (high - low), 0, 1)


@lru_cache(maxsize=2)
def _dots(H, W):
    """Print dots, turned by 45 degrees."""
    import numpy as np
    y, x = np.mgrid[0:H, 0:W].astype('f'); k = 2 * math.pi / (W / 150); return (np.sin((x + y) * k * .707) * np.sin((x - y) * k * .707)).astype('f')


def film(done, t):
    """Print dots in the middle tones, grain and dust that change twelve times a second."""
    import numpy as np, random
    H, W = done.shape[:2]; a = done.astype('f'); light = a.mean(-1, keepdims=True) / 255; a *= 1 + .13 * _dots(H, W)[..., None] * (1 - np.abs(2 * light - .75)).clip(0, 1); tick = int(t * 12); dice = random.Random(tick); noise = _grain(H + 64, W + 64); y, x = dice.randrange(64), dice.randrange(64); a += noise[y:y + H, x:x + W, None] * (2.2 + 5 * light * (1 - light) * 2)
    for _ in range(dice.randrange(2, 7)): px, py, r = dice.randrange(W - 4), dice.randrange(H - 4), dice.randrange(1, max(2, W // 320) + 1); a[py:py + r, px:px + r] += 85 if light[py, px, 0] < .5 else -90
    return a.clip(0, 255).astype('uint8')


@lru_cache(maxsize=2)
def _grain(H, W):
    import numpy as np
    return np.random.default_rng(3).normal(0, 1, (H, W)).astype('f')


def rim(canvas, person, whole, soft):
    """A thin red line round him, a little beside his outline, as if printed twice."""
    import skia
    for x, y, wide, strong in ((-.0045, -.003, .0012, .95), (.0035, .002, .0012, .55)): canvas.drawImageRect(person, whole, soft, skia.Paint(AntiAlias=True, ImageFilter=skia.ImageFilters.DropShadowOnly(x, y, wide, wide, _c((.82, .06, .13), strong))))


@lru_cache(maxsize=1)
def _wear():
    """Where the ink is missing: clouds of fine holes."""
    import numpy as np
    clouds, fine = _noise(900, 900, 11, 7), _noise(900, 900, 12, 90); hole = np.clip((.62 * clouds + .60 * fine - .88) * 9, 0, 1); a = (hole * 255).astype('uint8'); return s.picture_of(np.dstack([a, a, a, a]))


def wear(canvas, outline, number):
    """Take the holes out of a letter. Call it on a layer of its own."""
    import skia
    b = outline.getBounds(); x, y = (number * 137) % 380, (number * 71) % 330; canvas.drawImageRect(_wear(), skia.Rect.MakeXYWH(x, y, 380 * max(.2, b.width()), 380 * max(.2, b.height())), b, _smooth(), skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kDstOut))


# ---- pieces ----------------------------------------------------------------------------------------------------------------------

def _print(canvas, text, x, y, em, tone, font='type', track=-.02, align=0, alpha=1):
    import skia
    letters, wide = s.letters_of(dict(kind='word', text=text, font=font, size=em, track=track, align=align, circle=None, tall=1, order=0))
    for outline, spot, _ in letters: canvas.save(); canvas.translate(x + spot[0], y); canvas.scale(em, em); canvas.drawPath(outline, skia.Paint(Color=_c(tone, alpha), AntiAlias=True)); canvas.restore()
    return wide


def box(canvas, text, a, r):
    """What he says in the small white box, in one or two rows; it is wiped in from grey."""
    import skia
    from .ink import BOX
    from .reading import rows
    lines = [' '.join(w[0] for w in row) for row in rows([(w,) for w in text.split()], 17, 2)] or ['']; long = max(s.width(v, 'caps', -.02) for v in lines); em = min(.050, .74 / max(.1, long)); wide = long * em; x, y = .48, BOX * r; tall = 1.12 * em * (len(lines) - 1) / 2
    shape = _round((x - wide / 2 - .024, y - .046 - tall, x + wide / 2 + .024, y + .046 + tall), .013); canvas.drawPath(shape, skia.Paint(Color=_c((1, 1, 1)), AntiAlias=True)); q = s.clamp((a + .03) / .16)
    for grey, reach in ((.80, None), (.20, x - wide / 2 + (wide + .01) * q)):
        canvas.save()
        if reach is not None: canvas.clipRect(skia.Rect.MakeLTRB(0, 0, reach, r), skia.ClipOp.kIntersect, True)
        for n, v in enumerate(lines): _print(canvas, v, x, y - tall + 1.12 * em * n + .35 * em, em, (grey,) * 3, 'caps')
        canvas.restore()


def draw_box(canvas, piece, t, view, size, focus):
    W, H = size; canvas.save(); canvas.scale(W, W); box(canvas, piece['text'], t - piece['start'], H / W); canvas.restore()


def draw_smoke(canvas, piece, t, view, size, focus):
    """The reel opens in smoke that rises and thins out."""
    import skia, numpy as np
    W, H = size; q = 1 - s.smooth((t - .04) / (piece['end'] - .10))
    if q <= 0: return
    canvas.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=_c((.62, .62, .62), .90 * s.clamp(1.7 * q - .75))))
    for seed, speed, tone in ((21, .55, .80), (22, .95, .95)):
        cloud = _cloud(seed); high = 1.7 * H; canvas.drawImageRect(cloud, skia.Rect.MakeXYWH(-.15 * W, -.25 * H - speed * t * .45 * H, 1.3 * W, high), _smooth(), skia.Paint(ColorFilter=skia.ColorFilters.Blend(_c((tone, tone, tone)), skia.BlendMode.kSrcIn), Alphaf=.95 * q))


@lru_cache(maxsize=2)
def _cloud(seed):
    import numpy as np
    n = _noise(900, 520, seed, 3); y = np.linspace(0, 1, 900)[:, None]; a = np.clip((n - .28) * 1.6, 0, 1) * np.clip(np.sin(math.pi * y) * 1.6, 0, 1); a = (255 * a).astype('uint8'); return s.picture_of(np.dstack([a, a, a, a]))


def draw_lamp(canvas, piece, t, view, size, focus):
    """A caged lamp on the wall behind him. red: it beats like an alarm and its light runs down the wall."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size); W, H = size
    if a < 0 or t >= piece['end'] or m is None: return
    k = piece['size']; beat = .30 + .70 * (.5 + .5 * math.cos(2 * math.pi * a / .62)) ** 1.5 if piece['red'] else 1; hue = (1, .06, .12) if piece['red'] else (1, 1, 1); canvas.save(); canvas.concat(m)
    for wide, strong in ((11, .62 if piece['red'] else .16), (4, .55 if piece['red'] else .30)): canvas.drawCircle(0, 0, wide * k, skia.Paint(BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeRadial((0, 0), wide * k, [_c(hue, strong * beat), _c(hue, .35 * strong * beat), _c(hue, 0)], [0, .45, 1])))
    canvas.drawRect(skia.Rect.MakeLTRB(-.55 * k, -1.7 * k, .55 * k, -1.05 * k), skia.Paint(Color=_c((.09, .09, .09)), AntiAlias=True)); bulb = _round((-.62 * k, -1.05 * k, .62 * k, 1.0 * k), .55 * k); warm = tuple(.55 + .45 * v for v in hue); canvas.drawPath(bulb, skia.Paint(Color=_c(hue, .9 * beat), MaskFilter=_blur(.35 * k))); canvas.drawPath(bulb, skia.Paint(Color=_c(tuple(v * (.45 + .55 * beat) for v in warm)), AntiAlias=True)); wire = skia.Paint(Color=_c((.13, .13, .13)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.085 * k)
    for v in (-.62, -.21, .21, .62): canvas.drawLine(v * k, -1.05 * k, v * k * (.9 if abs(v) > .5 else 1), .95 * k, wire)
    for v in (-.55, .05, .62): canvas.drawLine(-.66 * k, v * k, .66 * k, v * k, wire)
    canvas.restore()


def _edge(seed, x0, x1, y, deep, step=46):
    import random
    dice = random.Random(seed); return [(x0 + (x1 - x0) * i / step, y + deep * (dice.random() - .5) * (1.8 if i % 5 == 0 else 1)) for i in range(step + 1)]


def draw_strip(canvas, piece, t, view, size, focus):
    """Black torn paper with a white edge, typewriter letters in yellow; white paper sweeps over it and leaves it behind."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size, (0, 0, -1.5))
    if a < 0 or t >= piece['end'] or m is None: return
    w, h = piece['box']; q = s.far_out(a / .34); canvas.save(); canvas.concat(m); canvas.translate(-(1 - q) * .3 * w, 0); canvas.clipRect(skia.Rect.MakeLTRB(-w, -3 * h, -w / 2 + 1.2 * w * q, 3 * h), skia.ClipOp.kIntersect, True)
    for deep, tone, grow, seed in ((.030, (.90, .90, .89), .012, 5), (.022, (.045, .045, .045), 0, 9)):
        up, down = _edge(seed, -w / 2 - grow, w / 2 + grow, -h / 2 - grow, deep), _edge(seed + 1, w / 2 + grow, -w / 2 - grow, h / 2 + grow, deep); path = skia.Path(); path.addPoly([skia.Point(*p) for p in up + down], True)
        if grow: canvas.drawPath(path, skia.Paint(Color=_c((0, 0, 0), .6), MaskFilter=_blur(.014)))
        canvas.drawPath(path, skia.Paint(Color=_c(tone), AntiAlias=True))
    _print(canvas, piece['text'], 0, .30 * piece['size'], piece['size'], YELLOW, 'typewriter', 0)
    if a < .30: x = -w / 2 + 1.05 * w * q; path = skia.Path(); path.addPoly([skia.Point(*p) for p in [(x - .05, -h), (x + .05, -.5 * h), (x + .02, 0), (x + .07, .6 * h), (x - .02, h), (x - .09, .4 * h), (x - .05, -.2 * h)]], True); canvas.drawPath(path, skia.Paint(Color=_c((.95, .95, .94)), AntiAlias=True))
    canvas.restore()


def draw_label(canvas, piece, t, view, size, focus):
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size)
    if a < 0 or t >= piece['end'] or m is None: return
    w, h = piece['box']; q = s.far_out(a / .28); canvas.save(); canvas.concat(m); area = skia.Rect.MakeLTRB(-w / 2, -h / 2, -w / 2 + w * q, h / 2); canvas.drawRect(area, skia.Paint(Color=_c((0, 0, 0), .5), MaskFilter=_blur(.02))); canvas.drawRect(area, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(-w / 2, 0), (w / 2, 0)], [_c((1, 1, 1)), _c((.93, .93, .93)), _c((.80, .80, .80))], [0, .7, 1]))); canvas.restore()


# ---- pages -----------------------------------------------------------------------------------------------------------------------

@lru_cache(maxsize=3)
def _sheet(kind):
    """white: plaster-like paper with stains. dark: the same as a negative. desk: black wood."""
    import numpy as np
    H, W = 1280, 760; big, fine = _noise(H, W, 31, 3), _noise(H, W, 32, 160); y, x = np.mgrid[0:H, 0:W].astype('f'); edge = ((x / W - .5) ** 2 * 1.6 + (y / H - .5) ** 2 * 1.4)
    if kind == 'desk': n = _noise(12, W, 33, 120); wood = np.repeat(np.repeat(n[:1], H, 0), 1, 1) * .5 + _noise(H, W, 34, 4) * .3 + fine * .2; v = .11 + .10 * wood - .12 * edge
    elif kind == 'dark': v = .125 + .035 * big + .03 * (fine - .5) - .10 * edge + .30 * (fine > .985)
    else: v = .925 - .045 * big - .035 * fine - .16 * edge - .20 * np.clip((big - .80) * 5, 0, 1) * (fine > .72)
    v = (np.clip(v, 0, 1) * 255).astype('uint8'); return s.picture_of(np.dstack([v, v, v, np.full((H, W), 255, 'uint8')]))


def _ground(canvas, kind, r):
    import skia
    canvas.drawImageRect(_sheet(kind), skia.Rect.MakeLTRB(-.35, -.35 * r, 1.35, 1.35 * r), _smooth(), skia.Paint())


def _camera(canvas, a, r, turn=0, near=1.0):
    """The page is seen from right above it, turned; then the camera draws back and comes to rest."""
    q = 1 - s.far_out(a / .85); k = 1 + near * q - .02 * min(4, a); canvas.translate(.48, .5 * r); canvas.scale(k, k); canvas.rotate(turn * q); canvas.translate(-.48, -.5 * r)


def _paper(canvas, piece, t, a, r):
    dark = piece.get('dark'); late = dark is not None and t >= dark
    _camera(canvas, t - dark if late else a, r, -2 if late else 5, .10); _ground(canvas, 'dark' if late else 'white', r)
    for x, y, em, begun, step, count, wide in [(x, y, em, b, step, n, w) for b, x, y, em, step, n, w in piece.get('cursor', ())][-99:]:
        if begun <= t < begun + step * count + .02 or piece['cursor'][-1][0] == begun and t >= begun and int(3 * t) % 2 == 0:
            import skia
            p = min(1, (t - begun) / max(.01, step * count)); canvas.drawRect(skia.Rect.MakeXYWH(x - wide * (1 - p), y - .76 * em, .010, .84 * em), skia.Paint(Color=_c((.08, .08, .08)), AntiAlias=True))


def _crowd(canvas, piece, t, a, r):
    """The things he talks about lie in two rows on a white wall, with long soft shadows; the rows pass each other."""
    import skia
    _camera(canvas, a, r, 6, .12); _ground(canvas, 'white', r); things = [f for f, _ in piece['things']]; n = len(things); q = 1 - s.far_out(a / .8)
    for row, (y, way) in enumerate(((.285, -1), (.715, 1))):
        for k in range(7):
            file = things[(k * 2 + row + (k // max(1, n // 2))) % n]; x = -.35 + .29 * k + way * (.075 * a + .25 * q) + .10 * row; picture = s._image(file); z = .205 / max(picture.width(), picture.height()); w, h = picture.width() * z, picture.height() * z; canvas.drawImageRect(picture, skia.Rect.MakeXYWH(x - w / 2, y * r - h / 2, w, h), _smooth(), skia.Paint(AntiAlias=True, ImageFilter=skia.ImageFilters.DropShadow(.030, .034, .020, .020, _c((0, 0, 0), .42))))


def _show(canvas, footage, head, area, a=0):
    from .noir_paint import _footage
    import skia
    _footage(canvas, footage, head, area, .34, skia.Paint(AntiAlias=True))


def _picture(canvas, file, area, whole=False):
    import skia
    picture = s._image(file); x0, y0, x1, y1 = area; fit = (min if whole else max)((x1 - x0) / picture.width(), (y1 - y0) / picture.height()); w, h = picture.width() * fit, picture.height() * fit; canvas.save(); canvas.clipRect(skia.Rect.MakeLTRB(*area), skia.ClipOp.kIntersect, True); canvas.drawImageRect(picture, skia.Rect.MakeXYWH((x0 + x1 - w) / 2, (y0 + y1 - h) / 2, w, h), _smooth(), skia.Paint(AntiAlias=True)); canvas.restore()


def _lines(canvas, x0, x1, y0, y1, seed, gap=.0125):
    """Small print: grey lines, no words."""
    import skia, random
    dice = random.Random(seed); y = y0
    while y < y1:
        x = x0; stop = x1 if dice.random() > .14 else x0 + (x1 - x0) * dice.uniform(.3, .8)
        while x < stop - .004: w = min(dice.uniform(.010, .036), stop - x); canvas.drawRect(skia.Rect.MakeXYWH(x, y, w, .0048), skia.Paint(Color=_c((.30, .30, .30), .80), AntiAlias=True)); x += w + .0055
        y += gap


def _newspaper(canvas, piece, t, footage, name, main):
    """One sheet, 0.72 wide, its left upper corner at 0, 0."""
    import skia
    w, h = .74, .93; canvas.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(Color=_c((0, 0, 0), .75), MaskFilter=_blur(.030))); canvas.drawRect(skia.Rect.MakeXYWH(.006, -.007, w, h), skia.Paint(Color=_c((.74, .74, .72)), AntiAlias=True)); canvas.save(); canvas.clipRect(skia.Rect.MakeWH(w, h), skia.ClipOp.kIntersect, True); canvas.drawImageRect(_sheet('white'), skia.Rect.MakeXYWH(-.1, -.1, w + .2, h + .2), _smooth(), skia.Paint()); em = min(.098, .60 / s.width(name, 'gothic', 0)); _print(canvas, name, w / 2, .098, em, (.05, .05, .05), 'gothic', 0); rule = skia.Paint(Color=_c((.1, .1, .1)), AntiAlias=True, StrokeWidth=.0022); canvas.drawLine(.03, .122, w - .03, .122, rule); _lines(canvas, .035, .26, .129, .133, 3); _lines(canvas, w - .24, w - .035, .129, .133, 4); canvas.drawLine(.03, .142, w - .03, .142, rule); y = .150
    line = piece['line']; rows, now = [[]], 0
    for v in line:
        if rows[-1] and sum(len(x[0]) + 1 for x in rows[-1]) + len(v[0]) > max(13, sum(len(x[0]) + 1 for x in line) / 2.6): rows.append([])
        rows[-1].append(v)
    for row in rows[:3]:
        em = min(.112, (w - .09) / (sum(s.width(v[0], 'cond', 0) for v in row) + .26 * (len(row) - 1))); wide = sum(s.width(v[0], 'cond', 0) for v in row) * em + .26 * em * (len(row) - 1); x = (w - wide) / 2; y += 1.0 * em
        for text, begun in row:
            long = s.width(text, 'cond', 0) * em; q = s.out((t - begun) / .24) if main else 0
            if q > 0: canvas.drawRect(skia.Rect.MakeXYWH(x - .12 * em, y - .93 * em, (long + .24 * em) * q, 1.02 * em), skia.Paint(Color=_c(YELLOW), AntiAlias=True))
            _print(canvas, text, x + long / 2, y, em, (.04, .04, .04), 'cond', 0); x += long + .26 * em
        y += .12 * em
    _lines(canvas, .035, w - .035, y + .012, y + .036, 8); y += .052; area = (.035, y, .435, min(h - .06, y + .30)); canvas.save()
    if piece['files']: _picture(canvas, piece['files'][0], area)
    else: _show(canvas, footage, piece['head'], area)
    canvas.restore(); _lines(canvas, .455, w - .035, y, area[3], 11); _lines(canvas, .035, .24, area[3] + .015, h, 12); _lines(canvas, .26, .465, area[3] + .015, h, 13); _lines(canvas, .485, w - .035, area[3] + .015, h, 14); canvas.restore()


def _news(canvas, piece, t, a, r, footage):
    """Two newspapers slide over a black desk; a marker runs over the headline while he says it."""
    k = 1 + .10 * (1 - s.far_out(a / .8)) + .012 * min(4, a); canvas.translate(.48, .40 * r); canvas.scale(k, k); canvas.translate(-.48, -.40 * r); _ground(canvas, 'desk', r)
    for name, x, y, turn, late, main in (('The Daily Ink', -.40, .150, 8, 0, False), ('Story Times', .165, .215, 11, .05, True)): q = 1 - s.far_out((a - late) / .55); canvas.save(); canvas.translate(x + 1.2 * q * (1 if main else -1), y * r - .25 * q); canvas.rotate(turn + 22 * q); _newspaper(canvas, piece, t, footage, name, main); canvas.restore()


def _screen(canvas, piece, t, a, r, footage):
    """An old monitor in olive yellow. A picture fills its glass; a logo stands on a green radar. A white arrow is drawn towards it by hand."""
    import skia
    from .cards import opaque
    q = 1 - s.far_out(a / .85); k = 1 + .16 * q + .015 * min(4, a); canvas.translate(.48, .40 * r); canvas.scale(k, k); canvas.translate(-.48, -.40 * r); _ground(canvas, 'desk', r); x0, y0, x1, y1 = .035, .150 * r, .925, .640 * r
    canvas.drawPath(_round((x0, y0, x1, y1 + .10), .03), skia.Paint(Color=_c((0, 0, 0), .8), MaskFilter=_blur(.05)))
    for x in (.20, .66): canvas.drawPath(_round((x, y0 - .035, x + .12, y0 + .02), .016), skia.Paint(Color=_c((.36, .35, .02)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.014))
    canvas.drawPath(_round((x0, y0, x1, y1 + .06), .030), skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [_c((.60, .58, .03)), _c((.38, .37, .02)), _c((.24, .235, .012))]))); canvas.drawPath(_round((x0 + .012, y0 + .012, x1 - .012, y1 + .048), .022), skia.Paint(Color=_c((.12, .115, .0), .9), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.004)); glass = (x0 + .075, y0 + .075, x1 - .075, y1 - .075); canvas.drawPath(_round((glass[0] - .016, glass[1] - .016, glass[2] + .016, glass[3] + .016), .035), skia.Paint(Color=_c((.05, .05, .02)), AntiAlias=True)); canvas.save(); canvas.clipPath(_round(glass, .024), skia.ClipOp.kIntersect, True); canvas.drawRect(skia.Rect.MakeLTRB(*glass), skia.Paint(Color=_c((.010, .085, .045)))); cx, cy = (glass[0] + glass[2]) / 2, (glass[1] + glass[3]) / 2; R = .335
    line = skia.Paint(Color=_c((.35, .95, .62), .55), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0022); flat = bool(piece['files']) and opaque(piece['files'][0]) and s._image(piece['files'][0]).width() > 1.15 * s._image(piece['files'][0]).height()
    if flat: _picture(canvas, piece['files'][0], glass, s._image(piece['files'][0]).width() > 2.2 * s._image(piece['files'][0]).height())
    else:
        for v in (.25, .5, .75, 1): canvas.drawCircle(cx, cy, R * v, line)
        canvas.drawLine(glass[0], cy, glass[2], cy, line); canvas.drawLine(cx, glass[1], cx, glass[3], line)
    turn = 95 * a - 60; canvas.save(); canvas.translate(cx, cy); canvas.rotate(turn); wedge = skia.Path(); wedge.moveTo(0, 0); wedge.arcTo(skia.Rect.MakeLTRB(-1.6 * R, -1.6 * R, 1.6 * R, 1.6 * R), -34, 34, False); wedge.close(); canvas.drawPath(wedge, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeSweep(0, 0, [_c((.05, .95, .50), 0), _c((.05, .95, .50), .22 if flat else .62)], [0, 1], skia.TileMode.kClamp, 326, 360))); canvas.restore()
    if not flat and piece['files']: _picture(canvas, piece['files'][0], (cx - .15, cy - .15, cx + .15, cy + .15), True)
    for n in range(0, 90, 2): y = glass[1] + n * (glass[3] - glass[1]) / 90; canvas.drawRect(skia.Rect.MakeXYWH(glass[0], y, 1, .004), skia.Paint(Color=_c((0, 0, 0), .10)))
    canvas.drawRect(skia.Rect.MakeLTRB(*glass), skia.Paint(Shader=skia.GradientShader.MakeRadial((cx, cy), .58, [_c((0, 0, 0), 0), _c((0, 0, 0), .55)], [.5, 1]))); canvas.restore()
    for n in range(14): lit = (n * 7 + int(3 * t)) % 5 < 2; canvas.drawPath(_round((x0 + .075 + .050 * n, y1 - .030, x0 + .075 + .050 * n + .030, y1 - .012), .003), skia.Paint(Color=_c((.95, .92, .10) if lit else (.17, .165, .01)), AntiAlias=True))
    for x in (x0 + .036, x1 - .036):
        for n in range(4): canvas.drawCircle(x, y0 + .16 + .16 * n, .013, skia.Paint(Color=_c((.13, .125, .01)), AntiAlias=True)); canvas.drawCircle(x, y0 + .16 + .16 * n, .006, skia.Paint(Color=_c((.90, .87, .08) if (n + int(2 * t)) % 3 == 0 else (.35, .34, .02)), AntiAlias=True))
    b = (t - piece['hit']) / .40
    if b > 0:                                                                  # a chalk arrow
        path = skia.Path(); path.moveTo(.085, .600 * r); path.quadTo(.215, .600 * r, .285, .500 * r); chalk = dict(Color=_c((.97, .97, .95)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.013, StrokeCap=skia.Paint.kRound_Cap); canvas.drawPath(path, skia.Paint(**chalk, **({'PathEffect': skia.TrimPathEffect.Make(0, max(.01, s.smooth(b)))} if b < 1 else {})))
        if b > .9: tip = skia.Path(); tip.moveTo(.225, .508 * r); tip.lineTo(.287, .497 * r); tip.lineTo(.296, .535 * r); canvas.drawPath(tip, skia.Paint(**chalk))


def draw_page(canvas, piece, t, footage, size):
    W, H = size; r = H / W; a = t - piece['start']; mode = piece['mode']; canvas.save(); canvas.scale(W, W); canvas.save()
    if mode == 'news': _news(canvas, piece, t, a, r, footage)
    elif mode == 'screen': _screen(canvas, piece, t, a, r, footage)
    elif mode == 'crowd': _crowd(canvas, piece, t, a, r)
    else: _paper(canvas, piece, t, a, r)
    if piece['told']:
        canvas.scale(1 / W, 1 / W)                                             # the words lie on the sheet and move with it
        for w in piece['told']: s.draw_word(canvas, w, t, (1, .5, r / 2), size, 0)
    canvas.restore()
    for text, begun, end in piece['boxes']:
        if begun <= t < end: box(canvas, text, t - begun, r)
    canvas.restore()


PIECES = {'ink_box': draw_box, 'ink_smoke': draw_smoke, 'ink_lamp': draw_lamp, 'ink_strip': draw_strip, 'ink_label': draw_label}
