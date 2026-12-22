"""Pieces of Pink Flash: the pink opening, the crimson studio with its lamp, lemon letters, corner squares, hand-drawn rings, framed pictures, the crimson page."""
import math
from functools import lru_cache
from . import space as s

PINK, MAGENTA, ROSE = (.945, .480, .640), (1, .0, .92), (.880, .200, .470)
WINE, RED, LEMON = (.46, .0, .035), (.86, .035, .06), (.895, .955, .56)


def dawn(t): return 1.0 if t < .20 else round(max(0, 1 - (t - .20) / .20), 2)    # how pink the room still is
def skin(t): return 1.0 if t < .26 else round(max(0, 1 - (t - .26) / .38), 2)    # and he himself: the colour leaves him in patches



def red(scene, t):
    """How red the room is. Most of the time his own room is seen with a breath of red (0); only behind the strong lines it is the crimson studio (1)."""
    return round(max((min(1, (t - a) / .12 + .2, (b - t) / .45) for a, b in scene.get('deep', ()) if a <= t < b), default=0), 1)


def room(picture, kind='', amount=0):
    """The filmed room as a crimson studio: nearly one colour, its shapes only just seen. kind 'own': amount = how much of the real room is left."""
    import numpy as np
    p = picture.astype(np.float32) / 255; light = (p @ np.array([.3, .59, .11], np.float32))[..., None]; done = np.array([.165, .012, .040], np.float32) + light ** 1.3 * np.array([.30, .035, .075], np.float32)
    if kind == 'own': done = done * (1 - amount) + np.clip(p ** 1.12 * np.array([.90, .66, .72], np.float32) + np.array([.030, .0, .010], np.float32), 0, 1) * amount
    if kind == 'pink': done = done * (1 - amount) + (np.array(PINK, np.float32) * (.84 + .30 * light)) * amount
    return np.clip(done * 255, 0, 255)


@lru_cache(maxsize=2)
def _blots(H, W):
    import numpy as np
    from PIL import Image
    dice = np.random.default_rng(5); return sum(k * np.asarray(Image.fromarray((dice.random((n * H // W, n)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255 for n, k in ((9, .6), (26, .4)))


def person(picture, amount=0):
    import numpy as np
    p = picture.astype(np.float32) / 255; done = np.clip(p ** 1.06 * np.array([1.0, .955, .955], np.float32), 0, 1)
    if amount:
        from PIL import Image, ImageFilter
        W = picture.shape[1]; light = np.asarray(Image.fromarray(picture).convert('L').filter(ImageFilter.GaussianBlur(W / 150)), np.float32)[..., None] / 255; own = (p @ np.array([.3, .59, .11], np.float32))[..., None]          # large calm shapes, and his face stays a face
        high, low = (np.clip((light - at) / .05 + .5, 0, 1) for at in (.50, .20)); tone = lambda c: np.array(c, np.float32) * (.74 + .62 * own); pink = tone(ROSE) * (1 - low) + (tone(MAGENTA) * .80 + tone(ROSE) * .20) * low * (1 - high) + tone(PINK) * high; pink = np.clip(pink, 0, 1); b = _blots(*picture.shape[:2])[..., None]; done = done + (pink - done) * np.clip((amount * 1.25 - b) * 9, 0, 1)
    return done * 255


def _c(tone, alpha=1): return s._colour(tone, alpha)


def _blur(wide):
    import skia
    return skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, wide)


def lemon(canvas, outline, left, right, high, alpha, soft):
    """White letters; one light the colour of lemon lies over the middle of the word. A fine lemon edge."""
    import skia
    middle = left + .47 * (right - left); half = .36 * (right - left); shader = skia.GradientShader.MakeLinear([(middle - half, -.7 * high), (middle + half, -.3 * high)], [_c((.985, .985, .965)), _c((.955, .980, .80)), _c(LEMON), _c((.955, .980, .82)), _c((.985, .985, .985))], [0, .28, .55, .78, 1])
    paint = skia.Paint(AntiAlias=True, Shader=shader, **soft); paint.setAlphaf(alpha); canvas.drawPath(outline, paint)
    if not soft: canvas.save(); canvas.clipPath(outline, skia.ClipOp.kIntersect, True); canvas.drawPath(outline, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.022, Shader=skia.GradientShader.MakeLinear([(0, -high), (0, 0)], [_c((1, 1, .92), .9 * alpha), _c((.70, .76, .40), .55 * alpha)]))); canvas.restore()


def draw_lamplight(canvas, piece, t, view, size, focus):
    """The lamp above him: a soft cone of rose light on the wall."""
    import skia
    W, H = size; q = (1 - dawn(t)) * (.16 + .84 * red(piece, t))
    if q <= 0: return
    path = skia.Path(); path.moveTo(.44 * W, -.02 * H); path.lineTo(.56 * W, -.02 * H); path.lineTo(.86 * W, .50 * H); path.lineTo(.14 * W, .50 * H); path.close()
    canvas.drawPath(path, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kScreen, MaskFilter=_blur(.030 * W), Shader=skia.GradientShader.MakeLinear([(0, 0), (0, .48 * H)], [_c((.86, .42, .50), q), _c((.52, .13, .20), .85 * q), _c((.30, .03, .08), 0)], [0, .40, 1])))
    canvas.drawCircle(.5 * W, 0, .10 * W, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kScreen, MaskFilter=_blur(.045 * W), Color=_c((1, .80, .84), .9 * q)))


def draw_halftone(canvas, piece, t, view, size, focus):
    """While the pink goes, the room breaks up into dots from the edges, a ring that runs outwards."""
    import skia
    W, H = size; q = s.clamp((t - piece['start']) / (piece['end'] - piece['start'])); step = W / 44; paint = skia.Paint(Color=_c((.95, .78, .82), .85 * s.clamp(q * 5)), AntiAlias=True)
    for j in range(int(H / step) + 1):
        for i in range(45):
            x, y = i * step, (j + .5) * step; near = math.hypot((x - .5 * W) / (.62 * W), (y - .42 * H) / (.40 * H)); r = .46 * step * s.clamp((near - .35 - 1.0 * q) * 2.2)
            if r > .4: canvas.drawRect(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), paint)


def wobbly(r, seed, t=0, deep=.045):
    """A circle drawn by an unsteady hand."""
    import skia
    path = skia.Path(); n = 120
    for k in range(n):
        a = 2 * math.pi * k / n; q = r * (1 + deep * (math.sin(5 * a + seed) + .7 * math.sin(8 * a - 2.1 * seed + 3 * t) + .4 * math.sin(13 * a + seed * 3))); (path.lineTo if k else path.moveTo)(q * math.cos(a), q * math.sin(a))
    path.close(); return path


def draw_wobble(canvas, piece, t, view, size, focus):
    """It bursts from behind the word, white and soft, and is gone."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size) if 0 <= a and t < piece['end'] else None
    if m is None: return
    q = s.far_out(a / .55); fade = s.clamp((.72 - a) / .30); r = piece['size'] * (.12 + .88 * q); path = wobbly(r, 1.7, a); canvas.save(); canvas.concat(m)
    for wide, strong, soft in ((.034, .40, .020), (.017, .95, .003)): canvas.drawPath(path, skia.Paint(Color=_c((1, 1, 1), strong * fade), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=wide * (1.25 - .75 * q), MaskFilter=_blur(soft)))
    canvas.restore()


def draw_corners(canvas, piece, t, view, size, focus):
    """Four small white squares, as round something that has just been selected."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size) if 0 <= a and t < piece['end'] else None
    if m is None: return
    x0, y0, x1, y1 = piece['box']; q = s.far_out(a / .32); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; h = piece['size'] / 2; paint = skia.Paint(Color=_c((1, 1, 1), s.clamp(a / .06)), AntiAlias=True); canvas.save(); canvas.concat(m)
    for x in (x0, x1):
        for y in (y0, y1): px, py = cx + (x - cx) * (.45 + .55 * q), cy + (y - cy) * (.45 + .55 * q); canvas.drawRect(skia.Rect.MakeLTRB(px - h, py - h, px + h, py + h), paint)
    canvas.restore()


def draw_trail(canvas, piece, t, view, size, focus):
    """Three dots on each side of the small line."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size) if 0 <= a and t < piece['end'] else None
    if m is None: return
    canvas.save(); canvas.concat(m); d = piece['dot']
    for n in range(3):
        if a > .05 * n:
            for side in (-1, 1): canvas.drawCircle(side * (piece['reach'] + 2.7 * d * n), 0, d * s.back((a - .05 * n) / .2), skia.Paint(Color=_c((1, 1, 1)), AntiAlias=True))
    canvas.restore()


def _case(canvas, wide, high, q, tone='white'):
    import skia
    box = skia.Rect.MakeLTRB(-wide / 2, -high / 2, -wide / 2 + wide * q, high / 2); r = .16 * high if tone == 'white' else high / 2; canvas.drawRoundRect(box, r, r, skia.Paint(Color=_c((0, 0, 0), .35), AntiAlias=True, MaskFilter=_blur(.10 * high)))
    paint = skia.Paint(Color=_c((.985, .98, .975)), AntiAlias=True) if tone == 'white' else skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -high / 2), (0, high / 2)], [_c((1, .16, .18)), _c((.70, .0, .03))])); canvas.drawRoundRect(box, r, r, paint)
    if tone != 'white': canvas.drawRoundRect(box, r, r, skia.Paint(Color=_c((1, .62, .62), .7), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.03 * high))


def draw_case(canvas, piece, t, view, size, focus):
    a = t - piece['start']; m = s._plane(piece, view, size, piece['turn']) if 0 <= a and t < piece['end'] else None
    if m is None: return
    canvas.save(); canvas.concat(m); _case(canvas, *piece['box'], s.far_out(a / .24), piece['tone']); canvas.restore()


def draw_pixels(canvas, piece, t, view, size, focus):
    """A few warm yellow blocks glow on the wall behind his shoulder."""
    import skia, random
    a = t - piece['start']; m = s._plane(piece, view, size) if 0 <= a and t < piece['end'] else None
    if m is None: return
    dice = random.Random(piece['seed']); u = piece['size']; canvas.save(); canvas.concat(m); q = s.clamp(a / .15) * s.clamp((piece['end'] - t) / .12)
    canvas.drawCircle(0, 0, 2.6 * u, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kScreen, Shader=skia.GradientShader.MakeRadial((0, 0), 2.6 * u, [_c((.85, .42, .02), .75 * q), _c((.60, .20, .0), 0)])))
    for n in range(7):
        x, y, w = u * dice.uniform(-1.1, 1.0), u * dice.choice((-.9, -.45, 0, .45, .9)), u * dice.uniform(.45, 1.1); on = q * (.45 + .55 * (math.sin(9 * a + 2.3 * n) > -.3)); box = skia.Rect.MakeXYWH(x, y, w, .40 * u)
        canvas.drawRect(box, skia.Paint(Color=_c((1, .66, .04), .5 * on), AntiAlias=True, MaskFilter=_blur(.10 * u))); canvas.drawRect(box, skia.Paint(Color=_c((1, .80, .16), .85 * on), AntiAlias=True))
    canvas.restore()


def _flower(canvas, r, a, alpha=1):
    import skia
    canvas.save(); canvas.rotate(26 * a)
    for wide, soft, strong in ((.34, .16 * r, .45), (.27, .025 * r, 1)):
        for n in range(4): canvas.save(); canvas.rotate(45 * n); canvas.drawLine(-.86 * r, 0, .86 * r, 0, skia.Paint(Color=_c((1, 1, 1), strong * alpha), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=wide * r, StrokeCap=skia.Paint.kRound_Cap, MaskFilter=_blur(soft))); canvas.restore()
    canvas.drawCircle(0, 0, .15 * r, skia.Paint(Color=_c((.42, .02, .06), alpha), AntiAlias=True)); canvas.restore()


def draw_flower(canvas, piece, t, view, size, focus):
    a = t - piece['start']; m = s._plane(piece, view, size) if 0 <= a and t < piece['end'] else None
    if m is None: return
    canvas.save(); canvas.concat(m); _flower(canvas, piece['size'] * (1 + .06 * math.sin(3 * a)), a + piece['start'], .92); canvas.restore()


def draw_snap(canvas, piece, t, view, size, focus):
    """A picture in a red frame leans above him, a second one behind it; two white arcs at its corners."""
    import skia
    from .paper_paint import BEAT
    a = t - piece['start']; m = s._plane(piece, view, size) if 0 <= a and t < piece['end'] else None
    if m is None or not piece['files']: return
    w, h = piece['box']; q = max(.05, s.back(a / .36)); r = .055 * w; box = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h); film = len(piece['files']) > 2; canvas.save(); canvas.concat(m)
    for n in (1, 0):
        file = piece['files'][min(len(piece['files']) - 1, int(a * BEAT))] if film else piece['files'][min(n, len(piece['files']) - 1)]; picture = s._image(file); canvas.save(); canvas.scale(q, q); canvas.rotate((-3.0, 6.5)[n] * s.far_out(a / .5) - .5 * a * (1 - 2 * n)); canvas.translate(*((0, 0), (.035 * w, -.012 * w))[n])
        canvas.drawRoundRect(box, r, r, skia.Paint(Color=_c((1, .03, .06), .50), AntiAlias=True, MaskFilter=_blur(.045 * w))); clip = skia.Path(); clip.addRoundRect(box, r, r); canvas.save(); canvas.clipPath(clip, skia.ClipOp.kIntersect, True); shape = picture.height() / picture.width(); k = max(1, shape * w / h); zoom = 1.02 + .02 * a
        canvas.scale(zoom, zoom); tall = w * shape * (1 if k > 1 else h / (w * shape)); wide = tall / shape; canvas.drawImageRect(picture, skia.Rect.MakeXYWH(-wide / 2, -tall / 2, wide, tall), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True)); canvas.restore()
        if n: canvas.drawRoundRect(box, r, r, skia.Paint(Color=_c((.25, 0, .02), .45), AntiAlias=True))
        canvas.drawRoundRect(box, r, r, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.020 * w, Shader=skia.GradientShader.MakeLinear([(-w / 2, -h / 2), (w / 2, h / 2)], [_c((1, .30, .30)), _c(RED), _c((.62, 0, .03))]))); canvas.restore()
    p = s.far_out((a - .15) / .3) if a > .15 else 0; paint = skia.Paint(Color=_c((1, 1, 1)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.013 * w, StrokeCap=skia.Paint.kRound_Cap)
    if p:
        for x, y, start in ((.52 * w, -.55 * h, -80), (-.52 * w, .55 * h, 100)): canvas.drawArc(skia.Rect.MakeXYWH(x - .06 * w, y - .06 * w, .12 * w, .12 * w), start, 90 * p, False, paint)
    canvas.restore()


def _wall(canvas, piece, t, a, person, r):
    """He stands, cut out, before a red poster; pictures hang left and right of it. When the strong word falls everything comes a step nearer."""
    import skia
    canvas.clear(_c((.965, .965, .965))); near = s.far_out((t - piece['hit']) / .30); files = piece['files']; canvas.save(); canvas.translate(.5, .5 * r); k = 1 + .02 * a + .07 * near; canvas.scale(k, k); canvas.rotate(-3.5 * near); canvas.translate(-.5, -.5 * r)
    for n, (x, y, w, h) in enumerate(((.145, .125, .69, .600), (-.03, .555, .27, .200), (.795, .400, .25, .190), (.80, .640, .24, .150))):
        if n and n >= len(files) or not files: continue
        b = a - .05 * n; q = s.far_out(b / .30) if b > 0 else 0
        if not q: continue
        box = skia.Rect.MakeXYWH(x, y * r + .5 * (1 - q), w, h * r); image = s._image(files[n]); f = max(box.width() / image.width(), box.height() / image.height()); canvas.save(); round_ = 0 if not n else .022; clip = skia.Path(); clip.addRoundRect(box, round_, round_)
        canvas.drawRoundRect(box.makeOffset(0, .010), round_, round_, skia.Paint(Color=_c((0, 0, 0), .28), AntiAlias=True, MaskFilter=_blur(.016))); canvas.clipPath(clip, skia.ClipOp.kIntersect, True); paint = skia.Paint(AntiAlias=True)
        if not n: g = (.30, .59, .11); paint.setColorFilter(skia.ColorFilters.Matrix([*(v * 1.02 for v in g), 0, .10, *(v * .12 for v in g), 0, 0, *(v * .14 for v in g), 0, .01, 0, 0, 0, 1, 0]))          # the poster is printed in one red
        canvas.drawImageRect(image, skia.Rect.MakeXYWH(box.centerX() - image.width() * f / 2, box.centerY() - image.height() * f / 2, image.width() * f, image.height() * f), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), paint); canvas.restore()
    canvas.restore()
    for p in piece['extra']:
        b = t - p['start']
        if b < 0: continue
        w, h = p['box']; box = skia.Rect.MakeXYWH(p['spot'][0] - w / 2, p['spot'][1] - h / 2, w * s.far_out(b / .18), h); canvas.drawRect(box.makeOffset(.004, .007), skia.Paint(Color=_c((0, 0, 0), .35), MaskFilter=_blur(.006))); canvas.drawRect(box, skia.Paint(Color=_c((1, .560, .030)), AntiAlias=True))
    if person is not None: q = (.80 + .06 * near) * (.9 + .1 * s.far_out(a / .3)); canvas.drawImageRect(person, skia.Rect.MakeLTRB(.5 - q / 2, r * (1 - q), .5 + q / 2, r), skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint(AntiAlias=True, ImageFilter=skia.ImageFilters.DropShadow(-.010, .004, .010, .010, _c((.45, 0, .02), .75))))


def draw_page(canvas, piece, t, footage, size, person=None):
    """The crimson page without him: words set as one block, a white box, a pill that fills, a running wave, hand-drawn rings, dots in the corners."""
    import skia
    W, H = size; r = H / W; a = t - piece['start']; canvas.save(); canvas.scale(W, W)
    if piece['mode'] == 'wall':
        _wall(canvas, piece, t, a, person, r); canvas.restore()
        for w in piece['told']: s.draw_word(canvas, w, t, (1, .5, r / 2), size, 0)
        return
    full = skia.Rect.MakeWH(1, r); canvas.clear(_c((.085, .0, .008)))
    canvas.drawRect(full, skia.Paint(Shader=skia.GradientShader.MakeRadial((-.08, .42 * r), .95, [_c((.62, .0, .035)), _c((.24, .0, .015)), _c((.24, 0, .015), 0)], [0, .5, 1]))); canvas.drawRect(full, skia.Paint(Shader=skia.GradientShader.MakeRadial((1.1, 1.02 * r), .75, [_c((.52, .0, .03)), _c((.30, 0, .02), 0)])))
    for j in range(int(r / .032)):                                              # a fine net of dots; towards two corners they grow
        for i in range(32):
            x, y = (i + .5) / 32, (j + .5) * .032; near = max(1 - math.hypot(1 - x, r - y) / .55, 1 - math.hypot(x, y) / .42, 0); canvas.drawCircle(x, y, .0016 + .0105 * near, skia.Paint(Color=_c((.80, .06, .10), .30 + .55 * near), AntiAlias=True))
    line = skia.Paint(Color=_c((1, 1, 1)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.010)
    for n, (x, y, k) in enumerate(((.18, .205, .062), (.32, .175, .038), (.41, .160, .020), (.80, .770, .050), (.68, .795, .026))):
        q = s.back((a - .05 * n) / .3) if a > .05 * n else 0
        if q > 0: canvas.save(); canvas.translate(x, y * r); canvas.rotate(20 * a); canvas.drawPath(wobbly(k * q, n + 1, a), line); canvas.restore()
    for x, y, k in ((.80, .195, .034), (.16, .775, .034)): canvas.save(); canvas.translate(x, y * r); _flower(canvas, k * s.back(a / .3), a); canvas.restore()
    for p in piece['extra']:
        b = t - p['start']
        if b < 0: continue
        x, y = p['spot']; w, h = p['box']; canvas.save(); canvas.translate(x, y)
        if p['kind'] == 'case': _case(canvas, w, h, s.far_out(b / .24))
        elif p['kind'] == 'gauge':                                              # one square after the other
            q = s.far_out(b / .28); canvas.drawRoundRect(skia.Rect.MakeXYWH(0, 0, w * q, h), h / 2, h / 2, line); count = max(2, int((w - .5 * h) / (.60 * h))); k = .44 * h
            for n in range(count):
                if b > .18 + .11 * n: canvas.drawRoundRect(skia.Rect.MakeXYWH(.38 * h + (w - .76 * h - k) * n / (count - 1), (h - k) / 2, k, k), .10 * h, .10 * h, skia.Paint(Color=_c((1, 1, 1)), AntiAlias=True))
        else:                                                                   # a red bar with a running sound wave
            q = s.far_out(b / .30); box = skia.Rect.MakeXYWH(0, 0, w * q, h); canvas.drawRoundRect(box, h / 2, h / 2, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, 0), (w, 0)], [_c((.50, 0, .02)), _c((.90, .05, .08))]))); canvas.drawRoundRect(box, h / 2, h / 2, skia.Paint(Color=_c((1, .55, .55), .6), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.003)); n = 46
            for k in range(int(n * q)): v = h * (.10 + .30 * abs(math.sin(1.7 * k + 7 * b) * math.sin(.37 * k + 2.2 * b))); at = .5 * h + (w - h) * k / (n - 1); canvas.drawLine(at, h / 2 - v, at, h / 2 + v, skia.Paint(Color=_c((1, .90, .90)), AntiAlias=True, StrokeWidth=.0055, StrokeCap=skia.Paint.kRound_Cap))
        canvas.restore()
    canvas.restore(); view = (1 + .010 * a, .5, r / 2)
    for w in piece['told']: s.draw_word(canvas, w, t, view, size, 0)


PIECES = {'lamplight': draw_lamplight, 'halftone': draw_halftone, 'wobble': draw_wobble, 'corners': draw_corners, 'trail': draw_trail, 'case': draw_case, 'blocks': draw_pixels, 'flower': draw_flower, 'snap': draw_snap}
