"""Pictures of the Documentary style. Everything stands in real 3D before one camera: ground and borders, a town with its houses, a museum wall, paper on a table, a board with strings.
The picture is W x H units, the shorter side always 1080. World: x right, y to the back (north), z up."""
import math
from functools import lru_cache
import numpy as np
from . import space as s

RED, YELLOW, WHITE, INK, PAPER = (.89, .13, .10), (1.0, .82, .16), (.96, .95, .92), (.09, .08, .08), (.90, .86, .77)
DARK = (.030, .032, .038)


# ---- small tools -----------------------------------------------------------------------------------------------------------------

def _c(rgb, a=1): return s._colour(rgb, a)
def _mix(a, b, q): return tuple(x + (y - x) * q for x, y in zip(a, b))
def ease(q): q = s.clamp(q); return q * q * q * (q * (6 * q - 15) + 10)
def go(t, at, long): return ease((t - at) / long)


def _pen(rgb, a=1, wide=0, blur=0, **more):
    import skia
    p = skia.Paint(Color=_c(rgb, a), AntiAlias=True, **more)
    if wide: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(wide); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


@lru_cache(64)
def face(name, bold=True):
    import skia
    return skia.Font(skia.FontMgr().matchFamilyStyle(name, skia.FontStyle.Bold() if bold else skia.FontStyle.Normal()) or skia.Typeface('Arial'), 100)


HEAD, TYPED, SERIF = ('Bebas Neue', True), ('Courier Prime', True), ('Playfair Display', True)


@lru_cache(512)
def letters(text, font, track=0):
    """(outline at size 1, its width)"""
    import skia
    f = face(*font); path = skia.Path(); x = 0
    for g, w in zip(f.textToGlyphs(text), f.getWidths(f.textToGlyphs(text))):
        one = f.getPath(g)
        if one: path.addPath(one, x, 0)
        x += w + 100 * track
    path.transform(skia.Matrix.Scale(.01, .01)); return path, (x - 100 * track) / 100


def fit(text, font, em, room, track=0): return min(em, room / max(.01, letters(text, font, track)[1]))


def type_(canvas, text, x, y, em, rgb=WHITE, a=1, font=HEAD, track=0, glow=0, side=0, wide=0):
    """One line round (x, y = foot of the letters). side: -1 starts at x, 0 round x, 1 ends at x."""
    path, w = letters(text, font, track); left = x - w * em * (side + 1) / 2; canvas.save(); canvas.translate(left, y); canvas.scale(em, em)
    if glow: canvas.drawPath(path, _pen(rgb, a * glow, blur=.10)); canvas.drawPath(path, _pen(rgb, a * glow * .8, blur=.03))
    canvas.drawPath(path, _pen(rgb, a, wide / em if wide else 0)); canvas.restore(); return left, w * em


def typed(canvas, text, x, y, em, t, at, rgb=WHITE, pace=.052, till=1e9, font=TYPED, bar=RED, glow=.35):
    """Written letter by letter round x, with a bar that runs ahead."""
    n = int(max(0, t - at) / pace); a = s.clamp((till - t) / .18)
    if t < at or a <= 0: return
    whole = letters(text, font)[1] * em; left = x - whole / 2; now = text[:n]
    if now: type_(canvas, now, left, y, em, rgb, a, font, glow=glow, side=-1)
    if n < len(text) or (t * 2.2) % 1 < .55: import skia; canvas.drawRect(skia.Rect.MakeXYWH(left + letters(now, font)[1] * em + .08 * em if now else left, y - .70 * em, .10 * em, .84 * em), _pen(bar, a))


@lru_cache(24)
def image(file, most=2400):
    import skia
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None; m = Image.open(file); m = m.convert('RGBA' if m.mode in ('RGBA', 'LA', 'P') else 'RGB').convert('RGBA'); k = most / max(m.size)
    if k < 1: m = m.resize((round(m.width * k), round(m.height * k)), Image.LANCZOS)
    a = np.asarray(m).astype(np.float32); a[..., :3] *= a[..., 3:] / 255; return s.picture_of(a.astype(np.uint8)).withDefaultMipmaps()


def _smooth():
    import skia
    return skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


def grey(amount=1, gain=1.0, tint=(1, 1, 1), lift=0):
    """Old photographs: without colour, a little harder."""
    import skia
    k = 1 - amount; r, g, b = .30 * amount, .59 * amount, .11 * amount
    return skia.ColorFilters.Matrix([gain * tint[0] * (r + k), gain * tint[0] * g, gain * tint[0] * b, 0, lift, gain * tint[1] * r, gain * tint[1] * (g + k), gain * tint[1] * b, 0, lift, gain * tint[2] * r, gain * tint[2] * g, gain * tint[2] * (b + k), 0, lift, 0, 0, 0, 1, 0])


def put(canvas, file, box, a=1, part=None, filter=None, most=2400):
    """A picture in box (left, top, right, bottom); part: the shares of the picture that are used."""
    import skia
    m = image(file, most); p = skia.Paint(AntiAlias=True, Alphaf=s.clamp(a))
    if filter: p.setColorFilter(filter)
    w, h = m.width(), m.height(); x0, y0, x1, y1 = part or (0, 0, 1, 1); canvas.drawImageRect(m, skia.Rect.MakeLTRB(x0 * w, y0 * h, x1 * w, y1 * h), skia.Rect.MakeLTRB(*box), _smooth(), p)


def shape_of(file): m = image(file); return m.height() / m.width()


def _soft_noise(size, cells, seed):
    from PIL import Image
    dice = np.random.default_rng(seed); out = np.zeros((size, size), np.float32); k = 1
    for n in cells: out += k * np.asarray(Image.fromarray(dice.random((n, n)).astype(np.float32)).resize((size, size), Image.BICUBIC)); k *= .55
    out -= out.min(); return out / out.max()


@lru_cache(8)
def stuff(kind):
    """Paper, wood, wall, cork: made here once, 1024 x 1024."""
    n = 1024; fine = np.random.default_rng(3).normal(0, 1, (n, n)).astype(np.float32); y, x = np.mgrid[0:n, 0:n] / n
    if kind == 'paper': v = 1 + .07 * (_soft_noise(n, (5, 17, 60, 220), 1) - .5) + .012 * fine; rgb = np.array(PAPER) * v[..., None]
    elif kind == 'wood':
        bend = _soft_noise(n, (3, 9), 5); grain = np.sin(2 * np.pi * (x * 26 + 5 * bend + .5 * np.sin(y * 5))) * .5 + .5; board = np.floor(x * 5); tone = np.random.default_rng(8).random(6)[board.astype(int)]; gap = np.minimum(1, np.abs((x * 5) % 1 - .5) * -120 + 60)
        rgb = np.array((.250, .140, .076)) * ((.62 + .34 * grain * _soft_noise(n, (40, 200), 2) + .30 * tone) * (.35 + .65 * np.clip(gap, 0, 1)) + .02 * fine)[..., None]
    elif kind == 'board': rgb = np.array((.115, .105, .100)) * (1 + .30 * (_soft_noise(n, (4, 14, 90, 300), 6) - .5) + .05 * fine)[..., None]
    else: rgb = np.array((.085, .070, .065)) * (1 + .5 * (_soft_noise(n, (4, 20, 120), 9) - .5) + .03 * fine)[..., None]
    a = np.full((n, n, 4), 255, np.uint8); a[..., :3] = np.clip(rgb * 255, 0, 255); return s.picture_of(a)


def cover(canvas, box, kind, size, a=1):
    """box covered with a material whose sheet is `size` units wide."""
    import skia
    k = size / 1024; canvas.drawRect(skia.Rect.MakeLTRB(*box), skia.Paint(AntiAlias=True, Alphaf=a, Shader=stuff(kind).makeShader(skia.TileMode.kMirror, skia.TileMode.kMirror, _smooth(), skia.Matrix.Scale(k, k))))


# ---- the camera ------------------------------------------------------------------------------------------------------------------

class Eye:
    """A camera at `at` that looks at `to`. near: how long the lens is (1.6 = about 60 degrees). mid: where the point it looks at stands in the picture."""
    def __init__(self, at, to, W, H, near=1.6, mid=(.5, .5), roll=0):
        at, to = np.array(at, float), np.array(to, float); f = to - at; f /= np.linalg.norm(f); up = np.array((0, 0, 1.0)) if abs(f[2]) < .9995 else np.array((0, 1.0, 0)); r = np.cross(f, up); r /= np.linalg.norm(r); d = np.cross(f, r)
        if roll: c, n = math.cos(roll), math.sin(roll); r, d = c * r + n * d, c * d - n * r
        self.at = at; self.turn = np.stack([r, d, f]); k = near * min(W, H) / 2 * 1.0; self.lens = np.array([[k, 0, W * mid[0]], [0, k, H * mid[1]], [0, 0, 1]]); self.all = self.lens @ self.turn

    def see(self, points):
        """(places in the picture [n, 2], distance [n])"""
        q = (np.asarray(points, float) - self.at) @ self.all.T; far = np.maximum(q[:, 2], 1e-6); return q[:, :2] / far[:, None], q[:, 2]

    def sheet(self, origin, right, down):
        """The matrix that draws on a sheet in space: (u, v) -> origin + u right + v down."""
        import skia
        m = np.stack([self.all @ np.array(right, float), self.all @ np.array(down, float), self.all @ (np.array(origin, float) - self.at)], 1); m /= max(1e-3, abs(m[2, 2])); return skia.Matrix.MakeAll(*m.flatten().tolist())


def between(keys, t):
    """The camera's path: [(seconds, numbers)], soft from one place to the next."""
    if t <= keys[0][0]: return keys[0][1]
    for (a, one), (b, two) in zip(keys, keys[1:]):
        if t < b: q = ease((t - a) / (b - a)); return tuple(x + (y - x) * q for x, y in zip(one, two))
    return keys[-1][1]


# ---- things ----------------------------------------------------------------------------------------------------------------------

def spill(seed, points=46, rough=.34):
    """An ink spot round (0, 0), about 1 wide, with drops."""
    import skia
    dice = np.random.default_rng(seed); path = skia.Path(); ends = []
    for n in range(points): far = .5 * (1 - rough * dice.random() + (rough * 1.5 * dice.random() if n % 5 == 0 else 0)); v = 2 * math.pi * n / points; ends.append((far * math.cos(v), far * math.sin(v)))
    mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(ends, ends[1:] + ends[:1])]; path.moveTo(*mid[-1])
    for p, m in zip(ends, mid): path.quadTo(*p, *m)
    path.close()
    for _ in range(26): v, far, big = dice.random() * 2 * math.pi, .50 + .32 * dice.random() ** 1.6, .030 * dice.random() ** 2 + .004; path.addCircle(far * math.cos(v), far * math.sin(v), big)
    return path


_spill = lru_cache(16)(spill)


def splash(canvas, x, y, size, q, rgb=RED, seed=4, a=1):
    if q <= 0: return
    canvas.save(); canvas.translate(x, y); k = size * (.25 + .75 * s.far_out(q)); canvas.scale(k, k); canvas.drawPath(_spill(seed), _pen(rgb, a * s.clamp(q * 4))); canvas.restore()


def ring(canvas, x, y, w, h, q, wide=9, rgb=RED, seed=1, a=1):
    """A circle drawn by hand, a little more than once round."""
    import skia
    if q <= 0: return
    dice = np.random.default_rng(seed); push = dice.random(4) * 6.28; path = skia.Path(); n = 90
    for i in range(max(2, int(n * min(1, q)) + 1)): v = -2.2 + 2 * math.pi * 1.10 * i / n; k = 1 + .035 * math.sin(2 * v + push[0]) + .05 * i / n; X, Y = x + w / 2 * k * math.cos(v), y + h / 2 * k * math.sin(v + .06); path.lineTo(X, Y) if i else path.moveTo(X, Y)
    canvas.drawPath(path, _pen(rgb, a, wide))


def marker(canvas, box, q, rgb=YELLOW, a=.80):
    """A text marker over a printed line."""
    import skia
    if q <= 0: return
    x0, y0, x1, y1 = box; h = y1 - y0; e = x0 + (x1 - x0) * s.clamp(q); path = skia.Path(); path.moveTo(x0 - .15 * h, y0 + .10 * h); path.lineTo(e, y0 - .04 * h); path.lineTo(e + .12 * h, y1 - .06 * h); path.lineTo(x0 - .10 * h, y1 + .05 * h); path.close(); canvas.drawPath(path, _pen(rgb, a, BlendMode=skia.BlendMode.kMultiply))


def tag(canvas, text, x, y, em, q, rgb=WHITE, ground=RED, a=1):
    """A straight label that opens from its middle."""
    import skia
    if q <= 0: return
    w = letters(text, HEAD, .03)[1] * em / 2 + .34 * em; k = s.far_out(q); canvas.save(); canvas.clipRect(skia.Rect.MakeLTRB(x - w * k, y - em, x + w * k, y + em), skia.ClipOp.kIntersect, True)
    canvas.drawRect(skia.Rect.MakeLTRB(x - w, y - .60 * em, x + w, y + .60 * em), _pen(ground, a)); type_(canvas, text, x, y + .35 * em, em, rgb, a, track=.03); canvas.restore()


def stamp(canvas, text, x, y, em, t, at, rgb=RED):
    """A rubber stamp comes down: large and soft, then hard on the paper."""
    import skia
    b = t - at
    if b < 0: return
    k = 1 + 1.1 * (1 - s.far_out(b / .16)) ** 2; a = s.clamp(b / .06); w = letters(text, HEAD, .05)[1] * em / 2 + .35 * em; canvas.save(); canvas.translate(x, y); canvas.scale(k, k); box = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w, -.68 * em, w, .68 * em), .10 * em, .10 * em)
    canvas.drawRRect(box, _pen(DARK, .88 * a)); canvas.drawRRect(box, _pen(rgb, a, .075 * em)); type_(canvas, text, 0, .355 * em, em, rgb, a, track=.05); canvas.restore()


def torch(canvas, W, H, x, y, wide, dark=.86, a=1):
    """Only a round light is left, the rest of the picture sinks."""
    import skia
    canvas.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Dither=True, Shader=skia.GradientShader.MakeRadial((x, y), wide, [_c((0, 0, 0), 0), _c((0, 0, 0), .35 * dark * a), _c((0, 0, 0), dark * a)], [.25, .62, 1])))


def beam(canvas, W, H, x, foot, wide, a=.20):
    """Light from above falls on something."""
    import skia
    path = skia.Path(); path.addPoly([(x - .12 * wide, -20), (x + .12 * wide, -20), (x + .62 * wide, foot), (x - .62 * wide, foot)], True)
    canvas.drawPath(path, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kPlus, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 38), Shader=skia.GradientShader.MakeLinear([(0, 0), (0, foot)], [_c((1, .90, .70), a), _c((1, .88, .66), .12 * a)])))


def dust(canvas, W, H, t, many=46, a=.5, seed=2):
    dice = np.random.default_rng(seed); v = dice.random((many, 5))
    for x, y, z, w, f in v: canvas.drawCircle(((x + .010 * t * (1 + z) + .01 * math.sin(t * .7 + 9 * w)) % 1) * W, ((y - .012 * t * (1 + f)) % 1) * H, 1 + 4.5 * z ** 3, _pen((1, .92, .78), a * (.12 + .5 * w) * (.6 + .4 * math.sin(t * 1.3 + 20 * f)), blur=.6 + 2.5 * z))


def person(canvas, x, y, size, rgb, a=1):
    """A small standing figure with a hat, (x, y) = its feet."""
    import skia
    canvas.save(); canvas.translate(x, y); canvas.scale(size, size); p = _pen(rgb, a); canvas.drawCircle(0, -.86, .095, p); canvas.drawRect(skia.Rect.MakeLTRB(-.17, -.935, .17, -.905), p); canvas.drawRect(skia.Rect.MakeLTRB(-.095, -1.02, .095, -.91), p)
    path = skia.Path(); path.addPoly([(-.10, -.74), (.10, -.74), (.19, -.68), (.23, -.36), (.17, -.35), (.19, -.16), (-.19, -.16), (-.17, -.35), (-.23, -.36), (-.19, -.68)], True); canvas.drawPath(path, p); canvas.drawRect(skia.Rect.MakeLTRB(-.11, -.18, -.02, 0), p); canvas.drawRect(skia.Rect.MakeLTRB(.02, -.18, .11, 0), p); canvas.restore()


# ---- scenes: the earth -----------------------------------------------------------------------------------------------------------

@lru_cache(8)
def _land(name, c):
    import skia
    from .documentary_data import country
    path = skia.Path()
    for ring_ in country(name)[:60]: path.addPoly([skia.Point(x * c, -y) for x, y in ring_], True)
    return path


FLAGS = {'france': ('|', (.02, .16, .55), (.95, .95, .95), (.90, .12, .16)), 'italy': ('|', (.02, .50, .24), (.95, .95, .95), (.82, .13, .17)), 'india': ('-', (1.0, .55, .14), (.95, .95, .95), (.05, .50, .12)), 'spain': ('-', (.75, .05, .11), (.98, .76, .10), (.75, .05, .11)), 'germany': ('-', (.05, .05, .05), (.80, .05, .08), (.98, .80, .08)),
         'netherlands': ('-', (.68, .11, .16), (.95, .95, .95), (.13, .27, .54)), 'russia': ('-', (.95, .95, .95), (.05, .22, .62), (.82, .13, .17)), 'ireland': ('|', (.09, .60, .38), (.95, .95, .95), (1.0, .53, .24)), 'belgium': ('|', (.05, .05, .05), (.99, .85, .15), (.93, .16, .22)), 'austria': ('-', (.85, .10, .15), (.95, .95, .95), (.85, .10, .15))}


def raised(canvas, eye, text, x, y, em, a, rgb=WHITE, side=(.42, .40, .38), high=.10, font=HEAD, track=.05):
    """Letters that lie on the ground and are thick: em, high in the units of the ground. x, y: the middle."""
    if a <= 0: return
    path, w = letters(text, font, track)
    for n in range(9): z = high * em * n / 8; canvas.save(); canvas.concat(eye.sheet((x - w * em / 2, y - .35 * em, z), (em, 0, 0), (0, -em, 0))); canvas.drawPath(path, _pen(rgb if n == 8 else _mix(side, rgb, .10 * n / 8), a)); canvas.restore()


def earth(canvas, p, t, W, H):
    """The satellite ground from above. p: ground (file, west, north, east, south), cam [(t, (lon, lat, height, tilt 0..1, turn))], lands [{name, at, till, flag}], names [{text, lon, lat, size, at, till, tone}], route {points, at, long}, dots, glow"""
    import skia
    west, north, east, south = p['area']; c = p.setdefault('_c', math.cos(math.radians((north + south) / 2))); lon, lat, up, tilt, turn = between(p['cam'], t); up *= max(1, H / W * .8); back = up * tilt
    eye = Eye((lon * c + back * math.sin(turn), lat - back * math.cos(turn), up), (lon * c, lat, 0), W, H, 2.0); canvas.clear(_c((.010, .022, .036))); m = image(p['ground'], 9000)
    canvas.save(); canvas.concat(eye.sheet((0, 0, 0), (1, 0, 0), (0, -1, 0))); box = skia.Rect.MakeLTRB(west * c, -north, east * c, -south); night = p.get('night', 0)
    canvas.drawImageRect(m, box, _smooth(), skia.Paint(ColorFilter=grey(.30 + .25 * night, 1.75 - .75 * night, (.94, 1.0, 1.10), .012)))
    for land in p.get('lands', ()):
        q, a = go(t, land['at'], .75), s.clamp((land.get('till', 1e9) - t) / .3)
        if q <= 0 or a <= 0: continue
        path = _land(land['name'], c); b = _largest(land['name'], c); mx, my, far = b.centerX(), b.centerY(), .75 * math.hypot(b.width(), b.height()); canvas.save(); round_ = skia.Path(); round_.addCircle(mx, my, max(.001, far * q)); canvas.clipPath(round_, skia.ClipOp.kIntersect, True)
        for grown, dim in ((.26, .16), (.12, .26)): canvas.drawPath(path, _pen(land.get('tone', RED), a * dim, grown))
        canvas.save(); canvas.clipPath(path, skia.ClipOp.kIntersect, True); way, *three = FLAGS.get(land['name'].lower(), ('|', RED, RED, RED))
        for n, rgb in enumerate(three):
            stripe = skia.Rect.MakeLTRB(b.left() + n * b.width() / 3, b.top(), b.left() + (n + 1) * b.width() / 3, b.bottom()) if way == '|' else skia.Rect.MakeLTRB(b.left(), b.top() + n * b.height() / 3, b.right(), b.top() + (n + 1) * b.height() / 3); canvas.drawRect(stripe, _pen(rgb, .50 * a)); canvas.drawRect(stripe, _pen(rgb, .6 * a, BlendMode=skia.BlendMode.kOverlay))
        canvas.restore(); canvas.drawPath(path, _pen(WHITE, .95 * a, .022 * min(1, up / 6))); canvas.restore()
    way = p.get('route')
    if way and t > way['at']:
        q = go(t, way['at'], way['long']); (x0, y0), (x1, y1) = [(x * c, y) for x, y in way['points']]; n = 80; path = skia.Path(); path.moveTo(x0, -y0)
        canvas.restore(); dots = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, way.get('high', 1.1) * math.sin(math.pi * i / n)) for i in range(n + 1)]; seen, _ = eye.see(dots); low, _ = eye.see([(x, y, 0) for x, y, _ in dots]); last = max(1, int(n * q)); thick = 11
        for line, tone, a, blur in ((low, (0, 0, 0), .55, 9), (seen, RED, .55, 12), (seen, RED, 1, 0)):
            path = skia.Path(); path.moveTo(*map(float, line[0]))
            for v in line[1:last + 1]: path.lineTo(*map(float, v))
            canvas.drawPath(path, _pen(tone, a, thick + (8 if blur else 0), blur))
        x, y = map(float, seen[last]); canvas.drawCircle(x, y, 17, _pen(WHITE)); canvas.drawCircle(x, y, 10, _pen(RED)); canvas.save()
    canvas.restore()
    for spot in p.get('dots', ()):
        b = t - spot['at']
        if b < 0: continue
        (x, y), = eye.see([(spot['lon'] * c, spot['lat'], 0)])[0]; x, y = float(x), float(y); beat = (b * .9) % 1
        canvas.drawCircle(x, y, 14 + 70 * s.out(beat), _pen(RED, .75 * (1 - beat), 5)); canvas.drawCircle(x, y, 15 * s.back(b / .3), _pen(WHITE)); canvas.drawCircle(x, y, 9 * s.back(b / .3), _pen(RED)); tag(canvas, spot['text'], x, y - 78, 62, b / .35 - .3)
    for name in p.get('names', ()): q = s.far_out((t - name['at']) / .4); raised(canvas, eye, name['text'], name['lon'] * c, name['lat'], name['size'] * (.7 + .3 * q), min(q * 1.6, s.clamp((name.get('till', 1e9) - t) / .25)) if t > name['at'] else 0, name.get('tone', WHITE))


@lru_cache(8)
def _largest(name, c):
    import skia
    from .documentary_data import country
    path = skia.Path(); path.addPoly([skia.Point(x * c, -y) for x, y in country(name)[0]], True); return path.getBounds()


# ---- scenes: a town --------------------------------------------------------------------------------------------------------------

@lru_cache(4)
def _town(lat, lon, about, chief):
    import skia
    from .documentary_data import town
    d = town(lat, lon, about); houses = []; streets = {}; water = skia.Path()
    for ring_ in d['water']: water.addPoly([skia.Point(x, -y) for x, y in ring_], True)
    for line, wide in d['streets']: path = streets.setdefault(wide, skia.Path()); path.addPoly([skia.Point(x, -y) for x, y in line], False)
    for rings, high, name in d['houses']:
        walls = []
        for ring_ in rings:
            v = np.array(ring_, float); v = v[:-1] if len(v) > 1 and tuple(v[0]) == tuple(v[-1]) else v
            if len(v) < 3: continue
            w = np.roll(v, -1, 0); turn = np.sum(v[:, 0] * w[:, 1] - w[:, 0] * v[:, 1]); out = np.stack([w[:, 1] - v[:, 1], v[:, 0] - w[:, 0]], 1) * (1 if (turn > 0) == (ring_ is rings[0]) else -1); walls.append((v, w, out))
        if walls: houses.append((walls, high, name == chief, walls[0][0].mean(0)))
    return houses, streets, water


def city(canvas, p, t, W, H):
    """A real town in 3D. p: lat, lon, about, chief (name of the building the story is about), at (it lights up), cam [(t, (x, y, height, back, turn))], name, searchers {many, at, long}, stamp"""
    import skia
    houses, streets, water = _town(p['lat'], p['lon'], p.get('about', 750), p['chief']); x, y, up, back, turn = between(p['cam'], t); up, back = (v * max(1, H / W * .75) for v in (up, back)); eye = Eye((x + back * math.sin(turn), y - back * math.cos(turn), up), (x, y, 0), W, H, 1.9); canvas.clear(_c((.034, .040, .052)))
    lit = go(t, p['at'], .5); alarm = go(t, p.get('alarm', 1e9), .4); canvas.save(); canvas.concat(eye.sheet((0, 0, 0), (1, 0, 0), (0, -1, 0)))
    canvas.drawPath(water, _pen((.045, .125, .190)))
    for wide, path in streets.items(): canvas.drawPath(path, _pen((.95, .55, .22), .20, wide * 3.2, 3)); canvas.drawPath(path, _pen((1, .74, .42), .75 if wide > 4 else .40, wide * .6))
    canvas.restore(); flat = np.array([h[3] for h in houses]); far = np.hypot(flat[:, 0] - eye.at[0], flat[:, 1] - eye.at[1]); seen, _ = eye.see(np.c_[flat, np.zeros(len(flat))]); keep = (seen[:, 0] > -260) & (seen[:, 0] < W + 260) & (seen[:, 1] > -220) & (seen[:, 1] < H + 420); reach = max(200, 2.6 * math.hypot(up, back))
    for i in np.argsort(-far):
        walls, high, chief, _ = houses[i]
        if not (keep[i] or chief): continue
        fog = s.clamp(1 - (far[i] - .8 * reach) / (1.6 * reach)); high *= 1.0 + (1.1 * lit if chief else 0); roof = _mix((.205, .222, .262), _mix((.86, .66, .34), RED, alarm), lit) if chief else _mix((.034, .040, .052), (.205, .222, .262), fog); top = skia.Path(); sides = [skia.Path(), skia.Path()]
        for v, w, out in walls:
            up_, _ = eye.see(np.c_[v, np.full(len(v), high)]); top.addPoly([skia.Point(float(a), float(b)) for a, b in up_], True); front = np.sum((eye.at[:2] - v) * out, 1) > 0
            if not front.any(): continue
            low_, _ = eye.see(np.c_[v, np.zeros(len(v))]); n = len(v); light = np.abs(out[:, 0]) > np.abs(out[:, 1])
            for k in np.flatnonzero(front): j = (k + 1) % n; sides[int(light[k])].addPoly([skia.Point(*map(float, q)) for q in (up_[k], up_[j], low_[j], low_[k])], True)
        top.setFillType(skia.PathFillType.kEvenOdd); canvas.drawPath(sides[0], _pen(_mix(roof, (0, 0, 0), .42))); canvas.drawPath(sides[1], _pen(_mix(roof, (0, 0, 0), .66))); canvas.drawPath(top, _pen(roof)); canvas.drawPath(top, _pen(_mix(roof, WHITE, .22 + .4 * lit if chief else .10), 1, 1.8 if chief else .8))
        if chief and lit: canvas.drawPath(top, _pen(_mix((1, .80, .45), RED, alarm), .42 * lit, 12, 16))
    hunt = p.get('searchers')
    if hunt and t > hunt['at']:
        dice = np.random.default_rng(12); born = dice.random((hunt['many'], 4)); q = np.clip((t - hunt['at'] - born[:, 3] * hunt['long'] * .75) / 1.6, 0, 1); q = q * q * (3 - 2 * q); v = 2 * np.pi * born[:, 0]; begin, end = 430 + 260 * born[:, 1], 150 + 110 * born[:, 1]; r = begin + (end - begin) * q; X, Y = p.get('middle', (0, 0)); at = np.c_[X + r * np.cos(v) * 1.35, Y + r * np.sin(v), np.full(len(v), 24.0)]
        spots, away = eye.see(at)
        for (x, y), d, e in zip(spots, away, q):
            if e > 0: x, y = float(x), float(y); k = 1.9 * min(W, H) / 2 / max(1, d); canvas.drawCircle(x, y, 42 * k, _pen((1, .86, .52), .20 * min(1, 4 * e), blur=14)); canvas.drawCircle(x, y, 8.5 * k, _pen((1, .95, .78), min(1, 4 * e))); person(canvas, x, y, 44 * k, (1, .93, .80), min(1, 4 * e))
    name = p.get('name')
    if name and t > name['at']:
        (x, y), = eye.see([(*p.get('middle', (0, 0)), 70)])[0]; x, y = float(x), float(y); a = s.clamp((name.get('till', 1e9) - t) / .2); q = s.far_out((t - name['at']) / .45); high = min(y - 120, 250); canvas.drawLine(x, y, x, y + (high + 70 - y) * q, _pen(WHITE, .9 * a, 4)); canvas.drawCircle(x, y, 9, _pen(WHITE, a))
        if q > .5: em = fit(name['text'], HEAD, 170, .84 * W, .04); type_(canvas, name['text'], W / 2 + (x - W / 2) * (1 if W > H else 0), high + 40, em, WHITE, a * s.clamp((t - name['at'] - .15) / .15), track=.04)


# ---- scenes: the wall ------------------------------------------------------------------------------------------------------------

def frame(canvas, box, wide=.10, a=1):
    """A gilded frame round box."""
    import skia
    x0, y0, x1, y1 = box; w = wide * (x1 - x0); outer = skia.Rect.MakeLTRB(x0 - w, y0 - w, x1 + w, y1 + w)
    canvas.save(); canvas.clipRect(skia.Rect.MakeLTRB(*box), skia.ClipOp.kDifference, True); canvas.drawRect(outer, skia.Paint(AntiAlias=True, Alphaf=a, Shader=skia.GradientShader.MakeLinear([(x0 - w, y0 - w), (x1 + w, y1 + w)], [_c((.66, .48, .20)), _c((.96, .80, .44)), _c((.44, .29, .10)), _c((.80, .62, .30))], [0, .3, .62, 1])))
    for k, rgb in ((.12, (.25, .16, .05)), (.42, (.98, .86, .54)), (.58, (.36, .24, .09)), (.92, (.20, .12, .04))): d = w * (1 - k); canvas.drawRect(skia.Rect.MakeLTRB(x0 - d, y0 - d, x1 + d, y1 + d), _pen(rgb, a, .055 * w))
    canvas.restore()


def wall(canvas, p, t, W, H):
    """An old photograph of the place, the thing in its real place, then gone. p: photo, thing, spot (shares of the photo's width: left, top, right, bottom), cam [(t, (x, y, wide))], gone, hooks, counter {to, unit, at, long}, title, rings"""
    import skia
    x, y, wide = between(p['cam'], t); k = W / wide / (1 if W > H else .62); canvas.clear(_c(DARK)); canvas.save(); canvas.translate(W / 2, H / 2 - (0 if W > H else 60)); canvas.scale(k, k); canvas.translate(-x, -y)
    put(canvas, p['photo'], (0, 0, 1, shape_of(p['photo'])), filter=grey(1, .80, (1.05, .98, .90))); gone = p.get('gone', 1e9); a = 1 - go(t, gone, .14); x0, y0, x1, y1 = p['spot']
    if a > 0:
        lift = 0 if t < gone - .5 else .012 * go(t, gone - .5, .5); box = (x0, y0 - lift, x1, y1 - lift); canvas.drawRect(skia.Rect.MakeLTRB(x0 - .03, y0 - .02, x1 + .04, y1 + .05), _pen((0, 0, 0), .55 * a, blur=.018)); put(canvas, p['thing'], box, a, filter=grey(p.get('grey', 0), .96)); frame(canvas, box, .10, a)
    for n, (hx, hy) in enumerate(p.get('hooks', ())): ring(canvas, hx, hy, .052, .052, (t - p['rings'] - .11 * n) / .28, .0045, seed=n)
    canvas.restore(); sx, sy = W / 2 + ((x0 + x1) / 2 - x) * k, H / 2 - (0 if W > H else 60) + ((y0 + y1) / 2 - y) * k
    beam(canvas, W, H, sx, sy + .6 * (y1 - y0) * k, .95 * (x1 - x0) * k, .30 * (a if a > 0 else 0) + .06); torch(canvas, W, H, sx, sy, .74 * W if W > H else 1.1 * W, .80); dust(canvas, W, H, t, a=.45)
    title = p.get('title')
    if title: em = fit(title['text'], HEAD, 210, .86 * W, .06); type_(canvas, title['text'], W / 2, H - (90 if W > H else 470), em, WHITE, s.clamp((t - title['at']) / .12) * s.clamp((title['till'] - t) / .15), track=.06)
    count = p.get('counter')
    if count and t > count['at']:
        q = go(t, count['at'], count['long']); n = round(count['to'] * q); b = t - count['at']; em = 330; cy = H / 2 + .36 * em; words = f'{n}'; a = s.clamp(b / .1); unit = count['unit']; w1, w2 = letters(words, HEAD)[1] * em, letters(unit, HEAD, .04)[1] * 150; whole = w1 + 40 + w2
        if W > H: left = W / 2 - whole / 2; type_(canvas, words, left, H - 95, em, WHITE, a, side=-1); type_(canvas, unit, left + w1 + 40, H - 95, 150, RED, a, side=-1, track=.04)
        else: type_(canvas, words, W / 2, H - 620, em, WHITE, a); type_(canvas, unit, W / 2, H - 470, 150, RED, a, track=.04)


# ---- scenes: paper ---------------------------------------------------------------------------------------------------------------

def leaf(canvas, eye, file, x, y, wide, turn=0, z=.002, a=1, filter=None, marks=(), rings=(), t=0, edge=0, shade=.6):
    """A sheet that lies on the table round (x, y); marks/rings: boxes in shares of the sheet."""
    import skia
    high = wide * shape_of(file); c, n = math.cos(turn), math.sin(turn); right, down = (c, n, 0), (n, -c, 0); origin = (x - right[0] * wide / 2 - down[0] * high / 2, y - right[1] * wide / 2 - down[1] * high / 2, z)
    canvas.save(); canvas.concat(eye.sheet((origin[0], origin[1], 0), right, down)); canvas.drawRect(skia.Rect.MakeLTRB(-.012, -.006, wide + .02 + z, high + .025 + z), _pen((0, 0, 0), shade * a, blur=.018 + .3 * z)); canvas.restore()
    canvas.save(); canvas.concat(eye.sheet(origin, right, down))
    if edge: canvas.drawRect(skia.Rect.MakeLTRB(-edge, -edge, wide + edge, high + edge * 3), _pen((.93, .91, .86), a))
    put(canvas, file, (0, 0, wide, high), a, filter=filter)
    for box, at, long in marks: marker(canvas, (box[0] * wide, box[1] * high, box[2] * wide, box[3] * high), (t - at) / long)
    for box, at in rings: ring(canvas, (box[0] + box[2]) / 2 * wide, (box[1] + box[3]) / 2 * high, (box[2] - box[0]) * wide, (box[3] - box[1]) * high, (t - at) / .42, .012)
    canvas.restore()


def table(canvas, p, t, W, H):
    """Papers thrown on a wooden table, read by a moving light. p: sheets [{file, x, y, wide, turn, at, marks, rings}], cam [(t, (x, y, height, back))], tag, stamp, light"""
    x, y, up, back = between(p['cam'], t); k = max(1, H / W * .60); eye = Eye((x, y - back * k, up * k), (x, y, 0), W, H, 2.0); canvas.clear(_c(DARK)); canvas.save(); canvas.concat(eye.sheet((0, 0, 0), (1, 0, 0), (0, -1, 0))); cover(canvas, (-4, -4, 4, 4), 'wood', 2.2); canvas.restore()
    for one in p['sheets']:
        b = (t - one.get('at', -9)) / .42
        if b <= 0: continue
        e = 1 - s.out(b); sx, sy = one.get('from', (1.5, -.6)); leaf(canvas, eye, one['file'], one['x'] + sx * e, one['y'] + sy * e, one['wide'], one.get('turn', 0) + 1.1 * e, .004 + .5 * e, 1, grey(one.get('grey', 0), one.get('gain', .92), (1, .97, .90)), one.get('marks', ()), one.get('rings', ()), t, one.get('edge', 0))
    lx, ly = p.get('light', lambda t: (.5, .5))(t) if callable(p.get('light')) else p.get('light', (.5, .47)); torch(canvas, W, H, W * (lx + .02 * math.sin(.8 * t)), H * ly, .80 * max(W, H), .90); dust(canvas, W, H, t, a=.35)


def over(canvas, p, t, W, H):
    """What stands before every scene: a straight label at the foot, a stamp, the source of the picture."""
    one = p.get('tag')
    if one and one['at'] <= t < one.get('till', 1e9): tag(canvas, one['text'], W / 2, H - (120 if W > H else 480), fit(one['text'], HEAD, one.get('em', 120), .82 * W, .03), min((t - one['at']) / .35, (one.get('till', 1e9) - t) / .15), one.get('tone', WHITE), one.get('ground', RED))
    one = p.get('type')
    if one: typed(canvas, one['text'], W / 2, H * one.get('y', .20), fit(one['text'], TYPED, one.get('em', 120), .84 * W), t, one['at'], till=one.get('till', 1e9))
    one = p.get('stamp')
    if one and t < one.get('till', 1e9): stamp(canvas, one['text'], W / 2, H * one.get('y', .5), fit(one['text'], HEAD, one.get('em', 230), .74 * W, .05), t, one['at'])
    if p.get('source') and W > H: type_(canvas, p['source'], 60, 74, 30, WHITE, .80 * s.clamp((t - p['start'] - .3) / .3), TYPED, side=-1)


def panels(canvas, p, t, W, H):
    """One printed page, the camera goes from drawing to drawing. p: file, stops [(t, (left, top, right, bottom))] in shares of the page, marks"""
    import skia
    r = shape_of(p['file']); boxes = [(at, ((a + c) / 2, (b + d) / 2 * r, max((c - a) * W / H, (d - b) * r) if W > H else max((c - a) * H / W * .8, (d - b) * r))) for at, (a, b, c, d) in p['stops']]; keys = [(boxes[0][0] - 1, boxes[0][1])]
    for (at, one), (_, before) in zip(boxes, [boxes[0]] + boxes): keys += [(at - .22, before), (at + .20, one)]
    keys = sorted({k[0]: k for k in keys}.values()); x, y, high = between(keys, t); high *= 1.16 - .012 * min(6, t - p['start']); lean = p.get('lean', .34); up = high * .98; eye = Eye((x, -y - lean * up, up), (x, -y, 0), W, H, 2.0)
    canvas.clear(_c(DARK)); canvas.save(); canvas.concat(eye.sheet((0, 0, 0), (1, 0, 0), (0, -1, 0))); cover(canvas, (-3, -3, 4, 5), 'wood', 1.6); canvas.drawRect(skia.Rect.MakeLTRB(-.01, -.01, 1.03, r + .035), _pen((0, 0, 0), .7, blur=.02)); put(canvas, p['file'], (0, 0, 1, r), filter=grey(.25, .96, (1, .97, .90)), most=2800)
    now = max((n for n, (at, _) in enumerate(p['stops']) if t >= at - .1), default=0); at, (a, b, c, d) = p['stops'][now]
    if p.get('frames', True) and now not in p.get('plain', ()): q = s.clamp((t - at) / .3); box = skia.Rect.MakeLTRB(a, b * r, c, d * r); shade = skia.Path(); shade.addRect(skia.Rect.MakeLTRB(-3, -3, 4, 5)); shade.addRRect(skia.RRect.MakeRectXY(box, .02, .02)); shade.setFillType(skia.PathFillType.kEvenOdd); canvas.drawPath(shade, _pen((0, 0, 0), .55 * q)); canvas.drawRRect(skia.RRect.MakeRectXY(box, .02, .02), _pen(RED, q, .006))
    for box, at, long in p.get('marks', ()): marker(canvas, (box[0], box[1] * r, box[2], box[3] * r), (t - at) / long)
    canvas.restore(); torch(canvas, W, H, W / 2, H / 2, .72 * max(W, H), .72)


# ---- scenes: board, person, glass, trunk -----------------------------------------------------------------------------------------

def board(canvas, p, t, W, H):
    """A wall with pinned pictures and red strings. p: cards [{file, x, y, wide, at, grey, part, veil (dark until), name}], strings [(from, to, at)], cam [(t, (x, y, distance, side))]"""
    import skia
    x, y, far, side = between(p['cam'], t); far *= max(1, H / W * .62); eye = Eye((x + side, -far, y - .10 * far), (x, 0, y), W, H, 2.0); canvas.clear(_c(DARK)); canvas.save(); canvas.concat(eye.sheet((0, 0, 0), (1, 0, 0), (0, 0, -1))); cover(canvas, (-5, -4, 5, 4), 'board', 1.5); pins = []
    for card in p['cards']:
        w = card['wide']; part = card.get('part', (0, 0, 1, 1)); h = w * shape_of(card['file']) * (part[3] - part[1]) / (part[2] - part[0]); left, top = card['x'] - w / 2, -card['y'] - h / 2; b = s.back((t - card.get('at', -9)) / .3); pins.append((card['x'], top - .012))
        if t < card.get('at', -9): continue
        canvas.save(); canvas.translate(card['x'], top); canvas.scale(b, b); canvas.translate(-card['x'], -top); canvas.drawRect(skia.Rect.MakeLTRB(left - .01, top - .01, left + w + .05, top + h + .09), _pen((0, 0, 0), .6, blur=.022)); canvas.drawRect(skia.Rect.MakeLTRB(left - .025, top - .03, left + w + .025, top + h + (.10 if card.get('name') else .03)), _pen((.90, .88, .83)))
        put(canvas, card['file'], (left, top, left + w, top + h), part=part, filter=grey(card.get('grey', 1), .92, (1.03, 1, .95))); veil = 1 - go(t, card['veil'], .25) if 'veil' in card else 0
        if veil > 0: canvas.drawRect(skia.Rect.MakeLTRB(left, top, left + w, top + h), _pen((.03, .03, .035), .985 * veil)); type_(canvas, '?', card['x'], top + h * .70, .62 * h, RED, veil)
        if card.get('name'): type_(canvas, card['name'], card['x'], top + h + .072, min(.085, fit(card['name'], HEAD, 1, w * .96)), INK)
        if 'ring' in card: ring(canvas, card['x'], top + h * .42, w * .86, h * .72, (t - card['ring']) / .45, .016)
        if 'cross' in card and t > card['cross']:
            for n, (u, v) in enumerate((((-.42, .06), (.42, .94)), ((.42, .06), (-.42, .94)))): q = s.clamp((t - card['cross'] - .13 * n) / .13); canvas.drawLine(card['x'] + u[0] * w, top + u[1] * h, card['x'] + (u[0] + (v[0] - u[0]) * q) * w, top + (u[1] + (v[1] - u[1]) * q) * h, _pen(RED, 1 if q else 0, .026))
        canvas.restore()
    for a, b, at in p.get('strings', ()):
        q = go(t, at, .45)
        if q > 0: (x0, y0), (x1, y1) = pins[a], pins[b]; canvas.drawLine(x0, y0 + .02, x0 + (x1 - x0) * q + .01, y0 + (y1 - y0) * q + .02, _pen((0, 0, 0), .5, .010, .008)); canvas.drawLine(x0, y0, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, _pen(RED, 1, .0085))
    for (px, py), card in zip(pins, p['cards']):
        if t >= card.get('at', -9): canvas.drawCircle(px, py, .018, _pen((.60, .05, .04))); canvas.drawCircle(px - .005, py - .006, .007, _pen((1, .55, .5)))
    canvas.restore(); torch(canvas, W, H, W / 2, H * .48, .68 * max(W, H), .93); dust(canvas, W, H, t, a=.3)


def reveal(canvas, p, t, W, H):
    """The person of the story: cut out, a red spot behind, the name large on the chest, never on the face. p: person (cut-out), name (first, last), at, facts [(text, at)]"""
    import skia
    a = t - p['start']; canvas.clear(_c(DARK)); push = 1 + .035 * a; cover(canvas, (0, 0, W, H), 'wall', 900); canvas.save(); canvas.translate(W / 2, H / 2); canvas.scale(push, push); splash(canvas, 0, -.02 * H, 1.02 * H if W > H else 1.02 * W, (a - .02) / .5, seed=7); canvas.restore()
    k = shape_of(p['person']); high = (.84 if W > H else .56) * H; rise = s.far_out((a + .06) / .5); w = high / k; canvas.save(); canvas.translate(W / 2, H + 12); canvas.scale(1 + .055 * a, 1 + .055 * a); put(canvas, p['person'], (-w / 2, -high * rise, w / 2, high * (1 - rise)), filter=grey(1, 1.06)); canvas.restore()
    torch(canvas, W, H, W / 2, H * .40, .80 * max(W, H), .70); canvas.drawRect(skia.Rect.MakeLTRB(0, H * .5, W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, H * .5), (0, H)], [_c((0, 0, 0), 0), _c((0, 0, 0), .82)]))); dust(canvas, W, H, t, a=.4)
    first, last = p['name']; em = fit(last, HEAD, 330, .86 * W, .03); foot = H * (.90 if W > H else .80)
    for text, y, size, tone, at in ((first, foot - .80 * em, em * .36, WHITE, p['at'][0]), (last, foot, em, WHITE, p['at'][1])):
        q = s.far_out((t - at) / .35); type_(canvas, text, W / 2, y + 60 * (1 - q), size, tone, q if t > at else 0, track=.03)


def glass(canvas, p, t, W, H):
    """A picture in its frame and a pane of glass that comes before it, in 3D. p: picture, at (the pane arrives), cam [(t, turn)]"""
    import skia
    turn, = between(p['cam'], t); far = 3.05 * max(1, H / W * .62); eye = Eye((far * math.sin(turn), -far * math.cos(turn), .10), (0, 0, 0), W, H, 2.35); canvas.clear(_c(DARK)); r = shape_of(p['picture']); h, w = 1.62, 1.62 / r
    canvas.save(); canvas.concat(eye.sheet((0, .10, 0), (1, 0, 0), (0, 0, -1))); cover(canvas, (-6, -4, 6, 4), 'wall', 2.0); canvas.drawRect(skia.Rect.MakeLTRB(-w / 2 - .10, -h / 2 - .06, w / 2 + .20, h / 2 + .22), _pen((0, 0, 0), .75, blur=.06)); canvas.restore()
    canvas.save(); canvas.concat(eye.sheet((0, 0, 0), (1, 0, 0), (0, 0, -1))); box = (-w / 2, -h / 2, w / 2, h / 2); put(canvas, p['picture'], box, filter=grey(.15, .95)); frame(canvas, box, .11); canvas.restore()
    q = go(t, p['at'] - .55, .75)
    if q > 0:
        y = -.34 - 1.1 * (1 - q); W2, H2 = w / 2 + .20, h / 2 + .20; X = 1.6 * (1 - q); corner = eye.see([(sx * W2 + X, d, sz * H2) for d in (y, 0) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))])[0]
        for n in range(4): canvas.drawLine(*map(float, corner[n]), *map(float, corner[n + 4]), _pen((.70, .84, .90), .45 * go(t, p['at'], .3), 3))
        canvas.save(); canvas.concat(eye.sheet((X, y, 0), (1, 0, 0), (0, 0, -1))); pane = skia.Rect.MakeLTRB(-W2, -H2, W2, H2); canvas.drawRect(pane, _pen((.62, .82, .92), .10)); shine = -1.6 + 2.6 * s.clamp((t - p['at'] + .5) / 2.6)
        canvas.save(); canvas.clipRect(pane, skia.ClipOp.kIntersect, True)
        for off, wide, a in ((0, .26, .30), (.42, .09, .20)): path = skia.Path(); path.addPoly([(shine + off, -H2), (shine + off + wide, -H2), (shine + off + wide - .9, H2), (shine + off - .9, H2)], True); canvas.drawPath(path, _pen((1, 1, 1), a, blur=.012))
        canvas.restore(); canvas.drawRect(pane, _pen((.80, .93, 1), .95, .016)); canvas.drawRect(pane, _pen((.80, .93, 1), .5, .05, .04)); canvas.restore()
    torch(canvas, W, H, W / 2, H * .47, .74 * max(W, H), .85); dust(canvas, W, H, t, a=.5)


def trunk(canvas, p, t, W, H):
    """A wooden trunk, the picture lies in it, the lid closes; the years pass above. p: picture, shut, years [(text, at)]"""
    import skia
    a = t - p['start']; k = max(1, H / W * .62); eye = Eye((.15 - .05 * a, -2.35 * k + .05 * a, 2.05 * k), (0, .10, .22), W, H, 2.05, (.5, .60)); canvas.clear(_c(DARK)); canvas.save(); canvas.concat(eye.sheet((0, 0, 0), (1, 0, 0), (0, -1, 0))); cover(canvas, (-5, -5, 5, 5), 'wood', 2.6); canvas.drawRect(skia.Rect.MakeLTRB(-.95, -.68, 1.05, .66), _pen((0, 0, 0), .8, blur=.08)); canvas.restore()
    X, Y, Z = .82, .56, .52; q = s.clamp((t - p['shut']) / .55); swing = math.radians(112) * (1 - q * q)

    def side(origin, right, down, w, h, dim, bands=True):
        canvas.save(); canvas.concat(eye.sheet(origin, right, down)); cover(canvas, (0, 0, w, h), 'wood', .9); canvas.drawRect(skia.Rect.MakeWH(w, h), _pen((.78, .47, .22), .55)); canvas.drawRect(skia.Rect.MakeWH(w, h), _pen((0, 0, 0), dim))
        if bands:
            for u in (.14, .86): canvas.drawRect(skia.Rect.MakeLTRB(u * w - .045, 0, u * w + .045, h), _pen((.20, .17, .15)));  [canvas.drawCircle(u * w, h * v, .014, _pen((.62, .52, .34))) for v in (.12, .38, .64, .90)]
            canvas.drawRect(skia.Rect.MakeWH(w, h), _pen((.14, .11, .09), 1, .035))
        canvas.restore()
    side((-X, Y, Z), (1, 0, 0), (0, 0, -1), 2 * X, Z, .55, False); side((-X, -Y, Z), (0, 1, 0), (0, 0, -1), 2 * Y, Z, .62, False); side((X, -Y, Z), (0, 1, 0), (0, 0, -1), 2 * Y, Z, .50, False)
    r = shape_of(p['picture']); w = 1.30; h = w / r; canvas.save(); canvas.concat(eye.sheet((-X, Y, .06), (1, 0, 0), (0, -1, 0))); canvas.drawRect(skia.Rect.MakeWH(2 * X, 2 * Y), _pen((.20, .045, .04))); canvas.restore()
    canvas.save(); canvas.concat(eye.sheet((-w / 2, -h / 2, .16), (0, 1, 0), (1, 0, 0))); canvas.drawRect(skia.Rect.MakeLTRB(-.05, -.05, h + .06, w + .06), _pen((0, 0, 0), .7, blur=.03)); put(canvas, p['picture'], (0, 0, h, w)); frame(canvas, (0, 0, h, w), .07); canvas.restore()
    side((-X, -Y, Z), (1, 0, 0), (0, 0, -1), 2 * X, Z, .10); canvas.save(); canvas.concat(eye.sheet((-.10, -Y - .004, Z * .86), (1, 0, 0), (0, 0, -1))); canvas.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeWH(.20, .20), .02, .02), _pen((.66, .52, .26))); canvas.drawCircle(.10, .08, .022, _pen((.05, .04, .03))); canvas.drawRect(skia.Rect.MakeLTRB(.092, .08, .108, .15), _pen((.05, .04, .03))); canvas.restore()
    d = 2 * Y; down = (0, -math.cos(swing), math.sin(swing)); side((-X, Y, Z), (1, 0, 0), down, 2 * X, d, .22 + .30 * (1 - q)); shut = s.clamp((t - p['shut'] - .5) / .3)
    torch(canvas, W, H, W / 2, H * .58, .80 * max(W, H), .66 + .10 * shut); dust(canvas, W, H, t, a=.5)
    for n, (text, at) in enumerate(p.get('years', ())):
        till = p['years'][n + 1][1] if n + 1 < len(p['years']) else 1e9; b = t - at
        if 0 <= b and t < till: q = s.far_out(b / .22); type_(canvas, text, W / 2, 290 - 46 * (1 - q), 250, RED if till > 1e8 else WHITE, s.clamp(b / .06), track=.05)


def _corners(canvas, file, corners, a, filter):
    """A picture pulled onto four corners (left top, right top, right foot, left foot)."""
    import skia
    m = image(file); w, h = m.width(), m.height(); to = skia.Matrix(); to.setPolyToPoly([skia.Point(0, 0), skia.Point(w, 0), skia.Point(w, h), skia.Point(0, h)], [skia.Point(*c) for c in corners]); canvas.save(); canvas.concat(to); canvas.drawImage(m, 0, 0, _smooth(), skia.Paint(AntiAlias=True, Alphaf=a, ColorFilter=filter)); canvas.restore()


def photo(canvas, p, t, W, H):
    """One photograph, the camera goes into it. p: file, cam [(t, (x, y, wide))] in shares of its width, colour (its own colour returns at), then (another picture that takes over at)"""
    import skia
    x, y, wide = between(p['cam'], t); k = W / wide * (1 if W > H else 1.9); canvas.clear(_c(DARK)); canvas.save(); canvas.translate(W / 2, H / 2); canvas.scale(k, k); canvas.translate(-x, -y); r = shape_of(p['file']); put(canvas, p['file'], (0, 0, 1, r), filter=grey(1, .92, (1.05, .99, .90)))
    more = p.get('inside')
    if more: q = go(t, more['at'], more.get('long', .6)); q and _corners(canvas, more['file'], more['corners'], q, grey(1 - go(t, more['colour'], .5), .98))
    canvas.restore(); torch(canvas, W, H, W / 2, H / 2, .80 * max(W, H), .70)


def close(canvas, p, t, W, H):
    """The last picture: the thing itself in colour, the title before it. p: file, part, lines [(text, at, tone)]"""
    import skia
    a = t - p['start']; canvas.clear(_c(DARK)); r = shape_of(p['file']); wide = 1.02 * W * (1.10 - .022 * a) if W > H else 1.12 * H / r * (1.08 - .02 * a); y = max(H * .40, p.get('eyes', .215) * r * wide) if W < H else p.get('eyes', .215) * r * wide; put(canvas, p['file'], (W / 2 - wide * p.get('middle', .47), H * .40 - y, W / 2 + wide * (1 - p.get('middle', .47)), H * .40 - y + r * wide), filter=grey(.10, .96 - .42 * go(t, p['lines'][0][1] - .3, .5)))
    torch(canvas, W, H, W / 2, H * .42, .76 * max(W, H), .88); rows = p['lines']; em = [fit(text, HEAD, size, .88 * W, .03) for text, _, _, size in rows]; y = H * (.80 if W > H else .66) - sum(em[1:]) * .9 / 2
    for (text, at, tone, _), size in zip(rows, em): y += .44 * size; q = s.far_out((t - at) / .35); type_(canvas, text, W / 2, y + 40 * (1 - q), size, RED if tone == 'red' else WHITE, q if t > at else 0, track=.03); y += .52 * size
    dust(canvas, W, H, t, a=.6)


SCENES = {f.__name__: f for f in (earth, city, wall, table, panels, board, reveal, glass, trunk, photo, close)}
