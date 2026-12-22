"""Pieces of Simple Edit: dark warm room, orange light in the letters, the panel from above, glowing timeline strips, number tiles, the dark card."""
import math
from functools import lru_cache
from . import space as s
from .ink_paint import _blur, _c, _noise, _round, _smooth

DEEP, WARM, LIGHT = (.93, .34, .02), (1, .55, .10), (1, .72, .38)


def person(picture):
    """His own colours, a little deeper, warm in the lights."""
    import numpy as np
    p = picture.astype(np.float32) / 255; g = (p @ np.array([.3, .59, .11], np.float32))[..., None]; p = g + (p - g) * .90; return np.clip(p ** 1.20 * np.array([.97, .92, .87], np.float32) * 255, 0, 255)


def room(picture, kind='', amount=0):
    """His own room by night: cold light nearly goes out, warm light stays."""
    import numpy as np
    p = picture.astype(np.float32) / 255; g = (p @ np.array([.3, .59, .11], np.float32))[..., None]; warm = np.clip((p[..., :1] - p[..., 2:]) * 2.4, 0, 1); calm = g * np.array([.40, .36, .36], np.float32); fire = .35 * p ** 1.25 * np.array([1.0, .62, .42], np.float32) + .60 * p.max(-1, keepdims=True) ** 1.3 * np.array([1.0, .47, .15], np.float32); return np.clip((calm * (1 - warm) + fire * warm + np.array([.018, .006, .003], np.float32)) * 255, 0, 255)


def blaze(canvas, outline, l, r, high, alpha, soft):
    """Orange that gets lighter to the right."""
    import skia
    paint = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(l, 0), (r, -.4 * high)], [_c(DEEP), _c((.98, .47, .06)), _c((1, .58, .14))], [0, .55, 1]), **soft); paint.setAlphaf(alpha); canvas.drawPath(outline, paint)


@lru_cache(maxsize=24)
def _wave(seed, kind):
    """The hills of one sound: (x, height) from 0 to 1."""
    import numpy as np
    n = 220; rng = np.random.default_rng(seed); x = np.linspace(0, 1, n); base = .28 + .22 * np.abs(np.sin(x * 9 + seed)) + .30 * rng.random(n) ** 2
    if kind == 1: base = .10 + .85 * x ** 1.6 * (.75 + .25 * rng.random(n))              # a riser
    if kind == 2: base = np.exp(-((x - .5) / .17) ** 2) * (.7 + .3 * rng.random(n)) + .04          # a whoosh
    if kind == 3: base = np.exp(-3.2 * x) * (.65 + .35 * rng.random(n)) + .04          # an impact
    for k in range(3): base[int(rng.random() * n * .9):][:3] += .35 if not kind else 0
    return [(float(a), float(min(.98, b))) for a, b in zip(x, base)]


def strip(canvas, box, seed, kind=0, alpha=1, glow=1):
    """One sound on a timeline, burning orange."""
    import skia
    l, t, r, b = box; h = b - t; rect = skia.Rect.MakeLTRB(*box)
    canvas.drawRect(rect, skia.Paint(Color=_c(DEEP, .55 * glow * alpha), MaskFilter=_blur(.42 * h))); canvas.drawRect(rect, skia.Paint(Color=_c((1, .50, .10), .50 * glow * alpha), MaskFilter=_blur(.13 * h))); canvas.drawRect(rect, skia.Paint(Color=_c((.76, .33, .04), alpha), AntiAlias=True))
    for n in (0, 1):
        foot = t + h * (.5 if not n else .97); high = .44 * h; path = skia.Path(); path.moveTo(l, foot)
        for x, y in _wave(seed + n, kind): path.lineTo(l + (r - l) * x, foot - high * y)
        path.lineTo(r, foot); path.close(); canvas.drawPath(path, skia.Paint(Color=_c((1, .74, .40), alpha), AntiAlias=True))
    canvas.drawRect(rect, skia.Paint(Color=_c(LIGHT, .85 * alpha), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.035 * h))


def playhead(canvas, x, top, foot, u, knob=True, alpha=1):
    import skia
    canvas.drawRect(skia.Rect.MakeLTRB(x - .010 * u, top, x + .010 * u, foot), skia.Paint(Color=_c((.85, 1, .92), .35 * alpha), MaskFilter=_blur(.010 * u))); canvas.drawRect(skia.Rect.MakeLTRB(x - .0018 * u, top, x + .0018 * u, foot), skia.Paint(Color=_c((.95, 1, .97), alpha), AntiAlias=True))
    if knob: k = .011 * u; path = skia.Path(); path.moveTo(x - k, top - 1.6 * k); path.lineTo(x + k, top - 1.6 * k); path.lineTo(x + k, top - .3 * k); path.lineTo(x, top + .6 * k); path.lineTo(x - k, top - .3 * k); path.close(); canvas.drawPath(path, skia.Paint(Color=_c((1, 1, 1), alpha), AntiAlias=True))


# ---- pieces ----------------------------------------------------------------------------------------------------------------------

def _coming(piece, t, long=.70, leave=.26):
    """0 outside, 1 in its place; it comes fast, settles long, and leaves quickly the same way."""
    return s.far_out((t - piece['start']) / long) * (1 - s.smooth((t - piece['end'] + leave) / leave))


def draw_panel(canvas, piece, t, view, size, focus):
    """A sheet of dark glass from the top edge, 40 % high; he stands before it."""
    import skia
    if not piece['start'] <= t < piece['end']: return
    W, H = size; r = H / W; high = .410 * r; q = max(_coming(piece, t), min(1.2, (s.on_screen((.5, 0, 0), view, r)[1] * r + .004) / high) if s.on_screen((.5, 0, 0), view, r)[1] > .001 else 0)          # its foot is never higher than the upper edge of the filmed picture
    a = t - piece['start']; long = max(.6, piece['end'] - piece['start']); canvas.save(); canvas.scale(W, W); canvas.translate(0, -high * (1 - q)); canvas.drawRect(skia.Rect.MakeLTRB(0, -.02, 1, high + .012), skia.Paint(Color=_c((0, 0, 0), .55), MaskFilter=_blur(.030))); page = skia.Rect.MakeLTRB(0, -.02, 1, high); canvas.drawRect(page, skia.Paint(Color=_c((.115, .115, .120)))); canvas.save(); canvas.clipRect(page); top = .125 * r
    if piece['files']:
        from .cards import opaque
        image = s._image(piece['files'][min(len(piece['files']) - 1, int(max(0, a) * 12))]); room_ = high; k = 1.02 + .012 * min(5, a); z = max(1 / image.width(), room_ / image.height()) if image.width() / image.height() < 1.9 or opaque(piece['files'][0]) and image.width() / image.height() < 2.4 else 1 / image.width(); w, h = image.width() * z * k, image.height() * z * k; canvas.drawImageRect(image, skia.Rect.MakeXYWH(.5 - w / 2, (high - h) / 2, w, h), _smooth(), skia.Paint(AntiAlias=True)); canvas.drawRect(page, skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, high)], [_c((.02, .01, .01), .55), _c((.02, .01, .01), .0), _c((.02, .01, .01), .30)], [0, .40, 1])))
    elif piece['thing']:
        for n in range(1, 8): canvas.drawRect(skia.Rect.MakeXYWH(0, n * high / 7, 1, .0012), skia.Paint(Color=_c((1, 1, 1), .045))); canvas.drawRect(skia.Rect.MakeXYWH(n / 7.5, 0, .0012, high), skia.Paint(Color=_c((1, 1, 1), .045)))
        x, y = .48, .245 * r; e = .150 * (.55 + .45 * s.back((a - .12) / .45)); canvas.drawCircle(x, y, .24, skia.Paint(Shader=skia.GradientShader.MakeRadial((x, y), .24, [_c(DEEP, .55), _c(DEEP, 0)]))); tile = _round((x - e, y - e, x + e, y + e), .26 * e); canvas.drawPath(tile, skia.Paint(Color=_c(DEEP, .8), MaskFilter=_blur(.022))); canvas.drawPath(tile, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(x - e, y - e), (x + e, y + e)], [_c((.24, .20, .19)), _c((.10, .085, .08))]))); canvas.drawPath(tile, skia.Paint(Color=_c(WARM, .9), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0035)); image = s._image(piece['thing']); z = 1.40 * e / max(image.width(), image.height()); w, h = image.width() * z, image.height() * z; canvas.drawImageRect(image, skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), _smooth(), skia.Paint(AntiAlias=True))
    else:
        many = piece['tracks']; row = min(.090, (high - top - .015 * r) / many); spots = [(-.04, .52), (.47, 1.04), (.04, .52), (.42, .63), (.51, .96)]
        for n in range(many): born = s.far_out((a - .16 - .09 * n) / .5); l, e = spots[n]; strip(canvas, (l - .5 * (1 - born), top + n * row, l + (e - l) - .5 * (1 - born), top + n * row + .88 * row), 11 + n, (0, 0, 1, 2, 3)[n])
        for y in (top - .012, top + many * row + .010): canvas.drawRect(skia.Rect.MakeXYWH(0, y, 1, .0012), skia.Paint(Color=_c((1, 1, 1), .16)))
        playhead(canvas, .04 + .92 * s.clamp(a / long), 0, high, .55, False)
    canvas.restore(); canvas.drawRect(skia.Rect.MakeXYWH(0, high - .0016, 1, .0016), skia.Paint(Color=_c((1, 1, 1), .13))); canvas.restore()


def draw_bars(canvas, piece, t, view, size, focus):
    """Three pieces of a timeline before his chest; the white line runs over them while he speaks. They come from below and fall away again."""
    a = t - piece['start']; m = s._plane(piece, view, size)
    if a < 0 or t >= piece['end'] or m is None: return
    w, h = piece['box']; q = s.far_out(a / .60); g = s.smooth((t - piece['end'] + .24) / .24); canvas.save(); canvas.concat(m); canvas.translate(0, .55 * (1 - q) + .60 * g); row = h / 3; n = piece['seed']; cut = .30 + .25 * ((n * 37) % 10) / 10
    for k, box in enumerate(((-w / 2, -h / 2, -w / 2 + cut * w, -h / 2 + .88 * row), (-w / 2 + (cut - .02) * w, -h / 2 + row, w / 2, -h / 2 + 1.88 * row), (-w / 2 + .12 * w, -h / 2 + 2 * row, w / 2 - .10 * w, -h / 2 + 2.88 * row))): strip(canvas, box, 3 * n + k, (0, 0, 1 + n % 3)[k], 1)
    playhead(canvas, -w / 2 + w * (.04 + .92 * s.clamp(a / max(.6, piece['end'] - piece['start'] - .2))), -h / 2 - .02 * w, h / 2 + .012 * w, w); canvas.restore()


def draw_tile(canvas, piece, t, view, size, focus):
    """A dark glass tile with an orange number, floating."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size)
    if a < 0 or t >= piece['end'] or m is None: return
    n = piece['number']; k = piece['size'] / 2 * (.2 + .8 * s.back(a / .42)) * (1 - s.smooth((t - piece['end'] + .16) / .16)); alpha = s.clamp(a / .10); canvas.save(); canvas.concat(m); canvas.translate(0, .010 * math.sin(1.9 * t + 2 * n) + .10 * (1 - s.far_out(a / .5))); canvas.rotate((-7, 6, 9, -5, 5, -8)[(n - 1) % 6] * (.5 + .5 * math.cos(1.2 * t + n)) ); canvas.scale(max(.001, k), max(.001, k)); shape = _round((-1, -1, 1, 1), .34); canvas.drawPath(shape, skia.Paint(Color=_c((0, 0, 0), .6 * alpha), MaskFilter=_blur(.22))); canvas.drawPath(shape, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(-1, -1), (1, 1)], [_c((.27, .22, .21), .97 * alpha), _c((.085, .07, .07), .97 * alpha)]))); canvas.drawPath(shape, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.035, Shader=skia.GradientShader.MakeLinear([(-1, -1), (1, 1)], [_c((1, .90, .84), .55 * alpha), _c((1, 1, 1), .06 * alpha)])))
    for outline, spot, _ in s.letters_of(dict(kind='word', text=str(n), font='bold', size=1.15, track=0, align=0, circle=None, tall=1, order=0))[0]:
        canvas.save(); canvas.translate(spot[0], .42); canvas.scale(1.15, 1.15); canvas.drawPath(outline, skia.Paint(Color=_c(DEEP, .6 * alpha), MaskFilter=_blur(.14))); canvas.drawPath(outline, skia.Paint(Color=_c((1, .52, .08), alpha), AntiAlias=True)); canvas.restore()
    canvas.restore()


def draw_card(canvas, piece, t, view, size, focus):
    """A dark card: the picture in a round-cornered tile, quiet grey lines, three buttons; when he asks for it a pointer comes and presses the first one."""
    import skia
    from .cards import opaque
    a = t - piece['start']; m = s._plane(piece, view, size)
    if a < 0 or t >= piece['end'] or m is None: return
    w, h = piece['box']; q = s.far_out(a / .55); g = s.smooth((t - piece['end'] + .22) / .22); alpha = s.clamp(a / .12); canvas.save(); canvas.concat(m); canvas.translate(0, .30 * (1 - q) + .35 * g); shape = _round((-w / 2, -h / 2, w / 2, h / 2), .13 * h); canvas.drawPath(shape, skia.Paint(Color=_c((0, 0, 0), .6 * alpha), MaskFilter=_blur(.12 * h))); canvas.drawPath(shape, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(-w / 2, -h / 2), (w / 2, h / 2)], [_c((.14, .125, .125), .95 * alpha), _c((.06, .052, .052), .95 * alpha)]))); canvas.drawPath(shape, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.009 * h, Shader=skia.GradientShader.MakeLinear([(-w / 2, -h / 2), (w / 2, h / 2)], [_c((1, .95, .92), .50 * alpha), _c((1, 1, 1), .10 * alpha)]))); e = .27 * h; x, y = -w / 2 + .10 * h + e, -h / 2 + .10 * h + e; tile = _round((x - e, y - e, x + e, y + e), .30 * e if piece['file'] else e); warm = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(x - e, y - e), (x + e, y + e)], [_c((1, .60, .16)), _c((.86, .27, .01))])); canvas.save(); canvas.clipPath(tile, skia.ClipOp.kIntersect, True)
    if piece['file']:
        full = opaque(piece['file'])
        if not full: canvas.drawPaint(warm)
        image = s._image(piece['file']); z = (max if full else min)(2 * e / image.width(), 2 * e / image.height()) * (1 if full else .70); pw, ph = image.width() * z, image.height() * z; canvas.drawImageRect(image, skia.Rect.MakeXYWH(x - pw / 2, y - ph / 2, pw, ph), _smooth(), skia.Paint(AntiAlias=True, Alphaf=alpha))
    else: canvas.drawPaint(warm); white = skia.Paint(Color=_c((1, .96, .92)), AntiAlias=True); canvas.drawCircle(x, y - .22 * e, .34 * e, white); canvas.drawOval(skia.Rect.MakeLTRB(x - .66 * e, y + .24 * e, x + .66 * e, y + 1.5 * e), white)
    canvas.restore(); left = x + e + .14 * h; run = s.out((a - .12) / .45)
    for dy, long, bright in ((-.62, .74, .62), (-.12, .92, .24), (.32, .60, .24)): canvas.drawPath(_round((left, y + dy * e, left + max(.03, long * run) * (w / 2 - .12 * h - left), y + dy * e + .055 * h), .027 * h), skia.Paint(Color=_c((1, 1, 1), bright * alpha), AntiAlias=True))
    press = piece.get('press'); done = press is not None and t >= press; top, foot = h / 2 - .29 * h, h / 2 - .09 * h; room_ = w - .20 * h; spots = [(0, .36), (.385, .675), (.70, 1)]
    for n, (l, r) in enumerate(spots):
        box = (-w / 2 + .10 * h + l * room_, top, -w / 2 + .10 * h + r * room_, foot); k = 1 - .06 * math.exp(-((t - press) / .06) ** 2) if press is not None and not n else 1; cx, cy = (box[0] + box[2]) / 2, (top + foot) / 2; canvas.save(); canvas.translate(cx, cy); canvas.scale(k, k); canvas.translate(-cx, -cy); hot = not n and not done
        if hot: canvas.drawPath(_round(box, .055 * h), skia.Paint(Color=_c(DEEP, .7 * alpha), MaskFilter=_blur(.05 * h)))
        canvas.drawPath(_round(box, .055 * h), skia.Paint(Color=_c((.97, .45, .05) if hot else (.24, .22, .22), alpha), AntiAlias=True)); text = ('Follow' if not done else 'Following') if not n and press is not None else ''
        if text:
            em = .110 * h; letters, _ = s.letters_of(dict(kind='word', text=text, font='bold', size=em, track=0, align=0, circle=None, tall=1, order=0))
            for outline, spot, _ in letters: canvas.save(); canvas.translate(cx + spot[0], cy + .36 * em); canvas.scale(em, em); canvas.drawPath(outline, skia.Paint(Color=_c((1, 1, 1), alpha), AntiAlias=True)); canvas.restore()
        else: canvas.drawPath(_round((cx - .16 * (box[2] - box[0]) * (1.4 if not n else 1), cy - .018 * h, cx + .16 * (box[2] - box[0]) * (1.4 if not n else 1), cy + .018 * h), .018 * h), skia.Paint(Color=_c((1, 1, 1), (.9 if hot else .45) * alpha), AntiAlias=True))
        canvas.restore()
    if press is not None:
        p = s.smooth((t - press + .50) / .42); px, py = -w / 2 + .10 * h + .30 * room_ + .45 * w * (1 - p), foot - .04 * h + .55 * h * (1 - p); arrow = skia.Path()
        for n, (ax, ay) in enumerate(((0, 0), (0, .185), (.045, .145), (.075, .215), (.105, .200), (.075, .133), (.135, .130))): (arrow.moveTo if not n else arrow.lineTo)(px + ax * h, py + ay * h)
        arrow.close(); canvas.drawPath(arrow, skia.Paint(Color=_c((0, 0, 0), .55 * s.clamp(p * 6)), MaskFilter=_blur(.02 * h))); canvas.drawPath(arrow, skia.Paint(Color=_c((1, 1, 1), s.clamp(p * 6)), AntiAlias=True))
    canvas.restore()


PIECES = {'simple_panel': draw_panel, 'simple_bars': draw_bars, 'simple_tile': draw_tile, 'simple_card': draw_card}
