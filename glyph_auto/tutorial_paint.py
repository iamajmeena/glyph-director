"""Pieces of Tutorial Edit: purple studio, glowing posters that are made step by step, numbered gem, glass card, dark pages. All textures are made here."""
import math
from functools import lru_cache
from . import space as s
from .ink_paint import _blur, _c, _noise, _round, _smooth

VIOLET, PINK = (.50, .08, .98), (.88, .66, 1)


# ---- light -----------------------------------------------------------------------------------------------------------------------

def person(picture):
    """He keeps his own colours; the shadows get a little blue, the lights stay calm."""
    import numpy as np
    p = picture.astype(np.float32) / 255; light = p @ np.array([.3, .59, .11], np.float32); p = p ** 1.16 * np.array([.90, .88, .95], np.float32) + np.array([.030, .012, .075], np.float32) * (1 - light[..., None]) ** 3; return np.clip(p * 255, 0, 255)


def purple(scene, t):
    """How strong the purple light is at t: only in the spans of the strong moments, it goes on and off softly."""
    return max((min(s.smooth((t - a) / .28) if a > .05 else 1, s.smooth((b - t) / .34)) for a, b in scene['purple'] if a <= t < b), default=0)


def room(picture, kind='', amount=0):
    """The filmed room under purple light; only its lamps stay nearly white. kind own: his real room, `amount` of it, a little darker and cooler."""
    import numpy as np
    g = (picture.astype(np.float32) @ np.array([.34, .52, .14], np.float32) / 255)[..., None]; v = np.clip(g * 1.25, 0, 1) ** 1.05; done = np.array([.055, .0, .125], np.float32) + v * np.array([.40, .055, .84], np.float32) + np.clip(g - .72, 0, 1) * 1.6
    if kind == 'own': p = picture.astype(np.float32) / 255; own = p ** 1.22 * np.array([.80, .77, .88], np.float32) + np.array([.022, .006, .050], np.float32) * (1 - g); done = done * (1 - amount) + own * amount
    return np.clip(done * 255, 0, 255)


# ---- the poster ------------------------------------------------------------------------------------------------------------------

PW, PH = 432, 768


def _array(a):
    import numpy as np
    a = (np.clip(a, 0, 1) * 255).astype('uint8'); return s.picture_of(np.dstack([a, np.full(a.shape[:2], 255, 'uint8')]))


@lru_cache(maxsize=1)
def _paper():
    """Warm white paper with one soft lamp."""
    import numpy as np
    y, x = np.mgrid[0:PH, 0:PW].astype('f'); x /= PW; y /= PH; light = .86 + .12 * np.exp(-((x - .55) ** 2 / .20 + (y - .22) ** 2 / .30)) - .16 * np.clip(np.hypot(x - .5, (y - .5) * .9) - .35, 0, 1); n = _noise(PH, PW, 41, 5) - .5; f = _noise(PH, PW, 42, 120) - .5; return _array((light + .05 * n + .035 * f)[..., None] * np.array([.94, .885, .80], 'f'))


@lru_cache(maxsize=1)
def _print():
    """A fine grid and print dots, darker where the clouds are: only its strength, in black."""
    import numpy as np
    y, x = np.mgrid[0:PH, 0:PW].astype('f'); k = 2 * math.pi / 7; dots = (np.sin((x + y) * k * .707) * np.sin((x - y) * k * .707) > .35) * np.clip((_noise(PH, PW, 43, 4) - .35) * 1.8, 0, 1); grid = ((x % 36 < 1) | (y % 36 < 1)) * .45; a = np.clip(.17 * dots + .13 * grid, 0, 1); a = (a * 255).astype('uint8'); z = np.zeros_like(a); return s.picture_of(np.dstack([z, z, z, a]))


@lru_cache(maxsize=80)
def poster(file, word, sign, stage):
    """0 paper, 1 grid and dots, 2 window shadow, 3 the object in colour, 4 grey, with texture and shadow, 5 a golden word behind it and handwriting across, 6 a book and a pen at the edges."""
    import skia
    surface = skia.Surface(PW, PH); c = surface.getCanvas(); whole = skia.Rect.MakeWH(PW, PH); c.drawImageRect(_paper(), whole, _smooth(), skia.Paint())
    if stage >= 1: c.drawImageRect(_print(), whole, _smooth(), skia.Paint())
    if stage >= 2:                                                             # light falls through a window
        c.save(); c.translate(.44 * PW, .36 * PH); c.skew(.16, -.22); dark = skia.Paint(Color=_c((.20, .14, .10), .34), MaskFilter=_blur(11), AntiAlias=True)
        for x in (-.52, -.12, .30, .74): c.drawRect(skia.Rect.MakeXYWH(x * PW, -PH, .085 * PW, 2.4 * PH), dark)
        for y in (-.30, .02, .46): c.drawRect(skia.Rect.MakeXYWH(-PW, y * PH, 3 * PW, .035 * PH), dark)
        c.restore()
    x, y = .5 * PW, .47 * PH; picture = s._image(file) if file else None
    def type_(text, font, em, at, paint):
        letters, _ = s.letters_of(dict(kind='word', text=text, font=font, size=em, track=0, align=0, circle=None, tall=1, order=0))
        for outline, spot, _ in letters: c.save(); c.translate(x + spot[0], at); c.scale(em, em); c.drawPath(outline, paint); c.restore()
    if stage >= 5:
        if sign: type_(sign, 'monte', min(.36 * PW, .96 * PW / max(.1, s.width(sign, 'monte'))), y + .10 * PH, skia.Paint(Color=_c((.12, .10, .09), .50), AntiAlias=True))
        em = min(.27 * PW, .84 * PW / max(.1, s.width(word, 'cond'))); type_(word, 'cond', em, y - .105 * PH, skia.Paint(Color=_c((.10, .07, .03), .35), AntiAlias=True, MaskFilter=_blur(.06))); type_(word, 'cond', em, y - .110 * PH, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -.85), (0, 0)], [_c((.60, .48, .13)), _c((.42, .32, .07)), _c((.27, .19, .04))])))
    if stage >= 3 and picture:
        k = .56 * PW / max(picture.width(), picture.height()); w, h = picture.width() * k, picture.height() * k; box = skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h); grey = [.42 * 1.0, .50 * 1.0, .10, 0, -.06, .41, .49, .10, 0, -.065, .385, .46, .092, 0, -.07, 0, 0, 0, 1, 0]
        if stage >= 4: c.drawImageRect(picture, box, _smooth(), skia.Paint(AntiAlias=True, ImageFilter=skia.ImageFilters.DropShadowOnly(16, 24, 11, 11, _c((.10, .07, .05), .60))))
        c.saveLayer(); c.drawImageRect(picture, box, _smooth(), skia.Paint(AntiAlias=True, **({'ColorFilter': skia.ColorFilters.Matrix(grey)} if stage >= 4 else {})))
        if stage >= 4: c.drawImageRect(_grit(), skia.Rect.MakeWH(PW, PH), _smooth(), skia.Paint(BlendMode=skia.BlendMode.kSrcATop))
        c.restore()
    if stage >= 6:
        c.save(); c.translate(.10 * PW, .070 * PH); c.rotate(-32); c.drawPath(_round((-.30 * PW, -.18 * PH, .235 * PW, .085 * PH), 9), skia.Paint(Color=_c((.08, .05, .03), .6), MaskFilter=_blur(13))); c.drawPath(_round((-.30 * PW, -.18 * PH, .235 * PW, .080 * PH), 9), skia.Paint(Color=_c((.80, .78, .74)), AntiAlias=True)); c.drawPath(_round((-.30 * PW, -.19 * PH, .225 * PW, .070 * PH), 9), skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -.1 * PH), (.1 * PW, .07 * PH)], [_c((.09, .09, .10)), _c((.20, .20, .22))]))); c.restore()
        c.save(); c.translate(.72 * PW, .945 * PH); c.rotate(-13); c.drawPath(_round((-.32 * PW, -4, .5 * PW, 24), 9), skia.Paint(Color=_c((.08, .05, .03), .55), MaskFilter=_blur(8))); tube = lambda *tones: skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -9), (0, 9)], [_c(v) for v in tones])); c.drawPath(_round((-.22 * PW, -9, .5 * PW, 9), 5), tube((.10, .10, .11), (.42, .42, .45), (.07, .07, .08), (.03, .03, .03))); tip = skia.Path(); tip.moveTo(-.22 * PW, -8); tip.lineTo(-.34 * PW, 0); tip.lineTo(-.22 * PW, 8); tip.close(); c.drawPath(tip, tube((.95, .95, .95), (.55, .55, .56), (.25, .25, .26)))
        for v in (-.20, .06): c.drawRect(skia.Rect.MakeXYWH(v * PW, -9.5, 7, 19), tube((.98, .98, .98), (.62, .62, .62), (.32, .32, .32)))
        c.restore()
    return surface.makeImageSnapshot()


@lru_cache(maxsize=1)
def _grit():
    """Stone-like dirt laid over the grey object."""
    import numpy as np
    n = np.clip((.5 * _noise(PH, PW, 44, 22) + .6 * _noise(PH, PW, 45, 90) - .56) * 1.5, 0, .30); a = (n * 255).astype('uint8'); z = (a * .16).astype('uint8'); return s.picture_of(np.dstack([z, z, z, a]))


def glowing(canvas, image, box, alpha=1, white=False):
    """A picture with round corners in a thin bright line and purple light."""
    import skia
    w = box[2] - box[0]; shape = _round(box, .045 * w); stroke = lambda wide, tone, a, soft=0: skia.Paint(Color=_c(tone, a * alpha), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=wide * w, **({'MaskFilter': _blur(soft * w)} if soft else {}))
    canvas.drawPath(shape, stroke(.11, VIOLET, .55, .16)); canvas.drawPath(shape, stroke(.05, VIOLET if not white else (.80, .55, 1), .85, .035)); canvas.save(); canvas.clipPath(shape, skia.ClipOp.kIntersect, True); iw, ih = image.width(), image.height(); k = max(w / iw, (box[3] - box[1]) / ih); a, b = (w / k), (box[3] - box[1]) / k; canvas.drawImageRect(image, skia.Rect.MakeXYWH((iw - a) / 2, (ih - b) / 2, a, b), skia.Rect.MakeLTRB(*box), _smooth(), skia.Paint(AntiAlias=True, Alphaf=alpha)); canvas.restore(); canvas.drawPath(shape, stroke(.016, PINK if not white else (1, .97, 1), 1))


# ---- pieces ----------------------------------------------------------------------------------------------------------------------

def draw_row(canvas, piece, t, view, size, focus):
    """The posters come from the left one after the other and drift on."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size)
    if a < 0 or t >= piece['end'] or m is None or not piece['things']: return
    w = piece['wide']; h = w * 16 / 9; gap = 1.24 * w; q = s.far_out((a + .15) / 1.5); x = (-3.6 + 3.6 * q + .10 * a) * gap; alpha = s.clamp((piece['end'] - t) / .30); canvas.save(); canvas.concat(m); things = piece['things']
    for n in range(7): at = x + (n - 3) * gap; file, word = things[n % len(things)]; glowing(canvas, poster(file, word.upper(), things[(n + 1) % len(things)][1], 6), (at - w / 2, -h / 2, at + w / 2, h / 2), alpha, True) if abs(at) < 4 * gap else None
    canvas.restore()


def draw_poster(canvas, piece, t, view, size, focus):
    a = t - piece['start']; m = s._plane(piece, view, size)
    if a < 0 or t >= piece['end'] or m is None: return
    k = .3 + .7 * s.back(a / .42); w = piece['wide'] * k; h = w * 16 / 9; canvas.save(); canvas.concat(m); glowing(canvas, poster(piece['file'], piece['word'].upper(), '', 6), (-w / 2, -h / 2, w / 2, h / 2), s.clamp(a / .10)); canvas.restore()


def gem(canvas, x, y, size, number, a):
    """A purple stone standing on its corner in a thin silver line; it spins in."""
    import skia
    q = s.far_out(a / .55); k = size * (.35 + .65 * s.back(a / .45)); alpha = s.clamp(a / .14); canvas.save(); canvas.translate(x, y); canvas.scale(k, k); canvas.save(); canvas.rotate(45 - 200 * (1 - q)); e = .70; shape = _round((-e, -e, e, e), .10); inner = _round((-.80 * e, -.80 * e, .80 * e, .80 * e), .07)
    canvas.drawPath(shape, skia.Paint(Color=_c(VIOLET, .75 * alpha), MaskFilter=_blur(.22))); canvas.drawPath(shape, skia.Paint(Color=_c((.10, .02, .22), .82 * alpha), AntiAlias=True)); canvas.drawPath(shape, skia.Paint(Color=_c((.86, .80, .96), .9 * alpha), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.028)); paint = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(-e, -e), (e, e)], [_c((.66, .30, 1)), _c((.47, .10, .90)), _c((.27, .02, .60))])); paint.setAlphaf(alpha); canvas.drawPath(inner, paint)
    canvas.drawPath(inner, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.040, Shader=skia.GradientShader.MakeLinear([(-e, -e), (e, e)], [_c((.90, .72, 1), .9 * alpha), _c((.42, .10, .80), .5 * alpha), _c((.16, 0, .40), .9 * alpha)]))); canvas.restore(); canvas.rotate(-200 * (1 - q)); outlines, _ = s.letters_of(dict(kind='word', text=str(number), font='bold', size=.84, track=0, align=0, circle=None, tall=1, order=0))
    for outline, spot, _ in outlines: canvas.save(); canvas.translate(spot[0], .305); canvas.scale(.84, .84); canvas.drawPath(outline, skia.Paint(Color=_c((.97, .94, 1), alpha), AntiAlias=True)); canvas.restore()
    canvas.restore()


def draw_gem(canvas, piece, t, view, size, focus):
    a = t - piece['start']; m = s._plane(piece, view, size)
    if a < 0 or t >= piece['end'] or m is None: return
    canvas.save(); canvas.concat(m); gem(canvas, 0, .006 * math.sin(2 * a), piece['size'], piece['number'], a); canvas.restore()


def draw_glass(canvas, piece, t, view, size, focus):
    """A frosted card: a picture on the left, his words beside it, two quiet grey lines."""
    import skia
    from .cards import opaque
    a = t - piece['start']; m = s._plane(piece, view, size)
    if a < 0 or t >= piece['end'] or m is None: return
    w, h = piece['box']; k = .86 + .14 * s.back(a / .40); alpha = s.clamp(a / .16); canvas.save(); canvas.concat(m); canvas.scale(k, k); shape = _round((-w / 2, -h / 2, w / 2, h / 2), .12 * h); canvas.drawPath(shape, skia.Paint(Color=_c((0, 0, 0), .45 * alpha), MaskFilter=_blur(.12 * h))); canvas.save(); canvas.clipPath(shape, skia.ClipOp.kIntersect, True)
    canvas.drawPath(shape, skia.Paint(Color=_c((.15, .11, .22), .86 * alpha), AntiAlias=True)); canvas.drawPath(shape, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(-w / 2, -h / 2), (w / 2, h / 2)], [_c((1, 1, 1), .16 * alpha), _c((1, 1, 1), .02 * alpha), _c((.60, .30, 1), .16 * alpha)]))); canvas.restore();          # frosted by tone alone: blurring what lies behind crashes this skia canvas.drawPath(shape, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.010 * h, Shader=skia.GradientShader.MakeLinear([(-w / 2, -h / 2), (w / 2, h / 2)], [_c((1, 1, 1), .42 * alpha), _c((1, 1, 1), .08 * alpha)])))
    e = .39 * h; tile = (-w / 2 + .11 * h, -e, -w / 2 + .11 * h + 2 * e, e)
    if piece['file']:
        picture = s._image(piece['file']); full = opaque(piece['file']); canvas.save(); canvas.clipPath(_round(tile, .09 * h), skia.ClipOp.kIntersect, True)
        if not full: canvas.drawRect(skia.Rect.MakeLTRB(*tile), skia.Paint(Shader=skia.GradientShader.MakeLinear([(tile[0], tile[1]), (tile[2], tile[3])], [_c((.62, .26, 1)), _c((.27, .03, .58))])))
        z = (max if full else min)(2 * e / picture.width(), 2 * e / picture.height()) * (1 if full else .66); pw, ph = picture.width() * z, picture.height() * z; cx = (tile[0] + tile[2]) / 2; canvas.drawImageRect(picture, skia.Rect.MakeXYWH(cx - pw / 2, -ph / 2, pw, ph), _smooth(), skia.Paint(AntiAlias=True, Alphaf=alpha)); canvas.restore()
    for y, long in ((.25, .46), (.36, .33)): canvas.drawPath(_round((tile[2] + .13 * h, y * h, tile[2] + .13 * h + long * w * s.out((a - .15) / .4) + .001, y * h + .035 * h), .017 * h), skia.Paint(Color=_c((1, 1, 1), .20 * alpha), AntiAlias=True))
    canvas.restore()


# ---- pages -----------------------------------------------------------------------------------------------------------------------

def _night(canvas, t, r):
    """Deep blue above, purple below; two wide lights wander slowly."""
    import skia
    canvas.drawRect(skia.Rect.MakeWH(1, r), skia.Paint(Shader=skia.GradientShader.MakeLinear([(.2, 0), (.6, r)], [_c((.0, .035, .095)), _c((.022, .022, .200)), _c((.155, .0, .320))], [0, .48, 1])))
    for x, y, wide, tone, a in ((.85 + .10 * math.sin(.7 * t), .16 * r, .75, (.02, .16, .52), .42), (.20 + .12 * math.cos(.6 * t), .92 * r, .85, (.34, .02, .62), .50)): canvas.drawRect(skia.Rect.MakeWH(1, r), skia.Paint(BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeRadial((x, y), wide, [_c(tone, a), _c(tone, 0)])))


def _star(canvas, x, y, k, a):
    """A small four-pointed light."""
    import skia
    q = s.back(a / .35)
    if a <= 0: return
    path = skia.Path(); path.moveTo(0, -1)
    for px, py in ((1, 0), (0, 1), (-1, 0), (0, -1)): path.quadTo(.10 * (px or 1) * (1 if px or py > 0 else -1), .10 * (py or 1), px, py)
    canvas.save(); canvas.translate(x, y); canvas.scale(k * q, k * q); canvas.drawCircle(0, 0, .75, skia.Paint(Color=_c((.75, .60, 1), .55), MaskFilter=_blur(.35))); canvas.drawPath(_spark(), skia.Paint(Color=_c((1, 1, 1)), AntiAlias=True)); canvas.restore()


@lru_cache(maxsize=1)
def _spark():
    import skia
    path = skia.Path(); path.moveTo(0, -1); path.quadTo(.10, -.10, 1, 0); path.quadTo(.10, .10, 0, 1); path.quadTo(-.10, .10, -1, 0); path.quadTo(-.10, -.10, 0, -1); path.close(); return path


def draw_page(canvas, piece, t, footage, size):
    import skia
    W, H = size; r = H / W; a = t - piece['start']; canvas.save(); canvas.scale(W, W); _night(canvas, t, r); left = piece['end'] - t; k = 1 + .010 * min(5, a) - .07 * s.smooth(1 - left / .45); canvas.save(); canvas.translate(.48, .45 * r); canvas.scale(k, k); canvas.translate(-.48, -.45 * r); x0, y0, x1, y1 = piece['box']; z = .30 + .70 * s.back(a / .55); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; box = (cx - (x1 - x0) / 2 * z, cy - (y1 - y0) / 2 * z, cx + (x1 - x0) / 2 * z, cy + (y1 - y0) / 2 * z)
    if piece['mode'] == 'lesson':
        stage = sum(t >= v for v in piece['cuts_at']); q = s.clamp((t - piece['cuts_at'][stage - 1]) / .22) if stage else 1; now = poster(piece['file'], piece['word'], piece['sign'], stage)
        if stage and q < 1: surface = skia.Surface(PW, PH); c = surface.getCanvas(); c.drawImage(poster(piece['file'], piece['word'], piece['sign'], stage - 1), 0, 0); c.drawImage(now, 0, 0, _smooth(), skia.Paint(Alphaf=q)); now = surface.makeImageSnapshot()
        glowing(canvas, now, box, s.clamp(a / .15)); gem(canvas, .205, .222 * r, .092, piece['number'], a - .05)
        for begun, x, y in piece['stars']: _star(canvas, x, y, .026, t - begun)
    else:
        image = s._image(piece['files'][0]) if piece['files'] else footage; glowing(canvas, image, box, s.clamp(a / .15))
        for begun, x, near, tip in piece['pointers']:
            q = s.far_out((t - begun) / .40)
            if q > 0: canvas.drawCircle(x, near, .009 * q, skia.Paint(Color=_c((1, 1, 1)), AntiAlias=True)); canvas.drawLine(x, near, x, near + (tip - near) * q, skia.Paint(Color=_c((1, 1, 1)), AntiAlias=True, StrokeWidth=.0040))
    canvas.scale(1 / W, 1 / W)
    for w in piece['told']: s.draw_word(canvas, w, t, (1, .5, r / 2), size, 0)
    canvas.restore(); canvas.restore()


PIECES = {'tutor_row': draw_row, 'tutor_poster': draw_poster, 'tutor_gem': draw_gem, 'tutor_glass': draw_glass}
