"""Pieces of Spotlight Noir: light patterns on the wall, tape strips, and the full-screen scenes on black: he in a golden frame, a paper star, a torn red poster, a rounded picture."""
import math
from . import space as s

RED, CREAM, YELLOW = (.890, .080, .020), (.960, .880, .800), (1, .780, .040)


def room(picture, kind='', amount=0):
    """The room nearly disappears: dark, almost without colour. The light on the wall is drawn over it."""
    import numpy as np
    p = picture.astype(np.float32) / 255; light = (p @ np.array([.3, .59, .11], np.float32))[..., None]; done = (.25 * p + .75 * light) ** 1.45 * .42
    if kind: done = done * (1 - .45 * amount)
    return np.clip(done * 255, 0, 255)


def person(picture):
    """A hard key light: more contrast, less colour."""
    import numpy as np
    p = picture.astype(np.float32) / 255; light = (p @ np.array([.3, .59, .11], np.float32))[..., None]; q = .72 * p + .28 * light; return np.clip((q ** 1.35 * .96) * 255, 0, 255)


def _c(tone, alpha=1): return s._colour(tone, alpha)


def _blur(wide):
    import skia
    return skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, wide)


def draw_beam(canvas, piece, t, view, size, focus):
    """Light on the wall behind him. 'sun': rays of different length round his head; 'disc': one large round spot. It opens like a lamp that is switched on."""
    import skia, random
    a = t - piece['start']; m = s._plane(piece, view, size) if 0 <= a and t < piece['end'] else None
    if m is None: return
    x, y, r = piece['round']; q = s.far_out(a / .30); canvas.save(); canvas.concat(m)
    if piece['mode'] == 'disc':
        canvas.drawCircle(x, y, r * (.75 + .25 * q), skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kScreen, MaskFilter=_blur(.010), Shader=skia.GradientShader.MakeRadial((x, y), r, [_c((.68, .68, .685), q), _c((.62, .62, .625), q), _c((.44, .44, .45), q)], [0, .6, 1])))
    else:
        dice = random.Random(piece.get('seed', 4)); n = 26; paint = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kScreen, MaskFilter=_blur(.004), Shader=skia.GradientShader.MakeRadial((x, y), 2.6 * r, [_c((.78, .78, .82), q), _c((.62, .62, .66), q), _c((.20, .20, .22), q)], [0, .5, 1]))
        for i in range(n):
            angle = 2 * math.pi * (i + .5 * dice.random()) / n; near, far = r * dice.uniform(1.0, 1.25), r * dice.uniform(1.6, 2.9) * (.6 + .4 * q); w0, w1 = .030 * r, r * dice.uniform(.11, .21) * far / (2 * r); c, d = math.cos(angle), math.sin(angle); path = skia.Path()
            for k, (along, side) in enumerate(((near, -w0), (far, -w1), (far, w1), (near, w0))): (path.lineTo if k else path.moveTo)(x + c * along - d * side, y + d * along + c * side)
            path.close(); paint.setPathEffect(skia.CornerPathEffect.Make(.018)); canvas.drawPath(path, paint)
    canvas.restore()


def draw_tape(canvas, piece, t, view, size, focus):
    """A white strip that rolls out from behind his head, black heavy letters on it."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size, piece['turn']) if 0 <= a and t < piece['end'] else None
    if m is None: return
    wide, high, em = piece['box']; p = s.far_out(a / .30); canvas.save(); canvas.concat(m); canvas.clipRect(skia.Rect.MakeLTRB(-wide * p, -high, .02, high)); box = skia.Rect.MakeLTRB(-wide, -high / 2, 0, high / 2)
    canvas.drawRect(box.makeOffset(-.004, .010), skia.Paint(Color=_c((0, 0, 0), .5), MaskFilter=_blur(.010))); canvas.drawRect(box, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(-wide, 0), (0, 0)], [_c((1, 1, 1)), _c((.88, .88, .90))])))
    x = -wide + .28 * em
    for text, start in piece['told']:
        long = s.width(text, 'black', -.045) * em
        if t >= start: _text(canvas, text, x, .36 * em, em, (.05, .05, .055))
        x += long + .24 * em
    edge = -wide * p
    if p < .97: canvas.drawRect(skia.Rect.MakeLTRB(edge - .012, -high / 2 - .004, edge + .014, high / 2 + .004), skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(edge - .012, 0), (edge + .014, 0)], [_c((.45, .45, .47)), _c((1, 1, 1)), _c((.55, .55, .57))])))          # the roll itself
    canvas.restore()


def _text(canvas, text, x, y, em, tone, font='black', track=-.045):
    import skia
    for outline, _, wide in s.shape(text, font): canvas.save(); canvas.translate(x + wide * em / 2, y); canvas.scale(em, em); canvas.drawPath(outline, skia.Paint(Color=_c(tone), AntiAlias=True)); canvas.restore(); x += (wide + track) * em


def draw_window(canvas, piece, t, view, size, focus):
    """The shot opens as a small picture with round corners on black and grows until it fills the frame."""
    import skia
    a = t - piece['start']; long = piece['long']
    if not 0 <= a < long: return
    W, H = size; p = s.smooth(a / long) ** 1.3; half_w, half_h = W * (.47 + .06 * p), H * (piece.get('high', .30) + (.53 - piece.get('high', .30)) * p); mid = H * (.47 + .03 * p); hole = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(W / 2 - half_w, mid - half_h, W / 2 + half_w, mid + half_h), .11 * W * (1 - p) + 1, .11 * W * (1 - p) + 1)
    canvas.save(); canvas.clipRRect(hole, skia.ClipOp.kDifference, True); canvas.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=_c((.010, .008, .010)))); canvas.restore()


# ---- full screen on black --------------------------------------------------------------------------------------------------------

def _footage(canvas, footage, head, box, near, paint=None):
    """His picture as it runs, his head in the middle of `box`. near: head width as a share of the box."""
    import skia
    x0, y0, x1, y1 = box; cx, cy, rx, _ = head; k = near * (x1 - x0) / (2 * rx); ratio = footage.height() / footage.width()
    k = max(k, (x1 - x0), (y1 - y0) / ratio); left, top = (x0 + x1) / 2 - cx * k, y0 + .46 * (y1 - y0) - cy * k; left, top = min(x0, max(x1 - k, left)), min(y0, max(y1 - k * ratio, top)); canvas.save(); canvas.clipRect(skia.Rect.MakeLTRB(*box), skia.ClipOp.kIntersect, True); canvas.drawRect(skia.Rect.MakeLTRB(*box), skia.Paint(Color=_c((.03, .035, .035)))); canvas.drawImageRect(footage, skia.Rect.MakeXYWH(left, top, k, k * ratio), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), paint); canvas.restore()


def _golden(canvas, footage, head, wide, high, near):
    """Dark wood, a gold line, a cream mat with the lamp on its upper right corner, and he inside. Its middle is 0, 0."""
    import skia
    rect = lambda d: skia.Rect.MakeLTRB(-wide / 2 + d, -high / 2 + d, wide / 2 - d, high / 2 - d); k = wide / .8; line = lambda tones, a, b: skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([a, b], [_c(v) for v in tones])); corner = ((-wide / 2, high / 2), (wide / 2, -high / 2))
    canvas.drawRect(rect(0).makeOffset(-.012, .030), skia.Paint(Color=_c((0, 0, 0), .8), MaskFilter=_blur(.030)))
    for d, tones in ((0, ((.10, .045, .025), (.22, .11, .06), (.42, .24, .13))), (.014, ((.05, .02, .012), (.13, .06, .03), (.27, .14, .07))), (.034, ((.34, .20, .07), (.62, .42, .17), (.98, .82, .48))), (.043, ((.16, .09, .03), (.36, .22, .08), (.60, .42, .18))), (.050, ((.44, .36, .26), (.72, .62, .48), (1, .95, .82))), (.106, ((.30, .22, .12), (.62, .50, .32), (1, .92, .72)))): canvas.drawRect(rect(d * k), line(tones, *corner))
    inner = rect(.113 * k); _footage(canvas, footage, head, (inner.left(), inner.top(), inner.right(), inner.bottom()), near)
    canvas.drawRect(inner, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(inner.left(), inner.top()), (inner.left(), inner.top() + .06)], [_c((0, 0, 0), .55), _c((0, 0, 0), 0)])))
    canvas.drawRect(rect(0), skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kMultiply, Shader=skia.GradientShader.MakeRadial((wide * .22, -high * .18), .95 * max(wide, high), [_c((1, 1, 1)), _c((.86, .82, .78)), _c((.32, .27, .24))], [0, .45, 1])))


def _star(r, n=12):
    import skia, random
    dice = random.Random(5); path = skia.Path()
    for i in range(2 * n): q = math.pi * i / n + dice.uniform(-.05, .05); k = r * (dice.uniform(.92, 1.08) if i % 2 == 0 else .54); (path.lineTo if i else path.moveTo)(k * math.sin(q), -k * math.cos(q))
    path.close(); return path


def _torn(y, seed, depth=.030):
    import random
    dice = random.Random(seed); waves = [(k, dice.uniform(0, 6.3), depth * dice.uniform(.3, 1) / k ** .6) for k in (1.5, 4, 9, 21, 47, 90)]; return [(i / 120, y + sum(a * math.sin(k * 6.28 * i / 120 + q) for k, q, a in waves)) for i in range(-3, 124)]


def draw_hung(canvas, piece, t, footage, size):
    import skia
    W, H = size; ratio = H / W; a = t - piece['start']; mode = piece['mode']; canvas.save(); canvas.scale(W, W); canvas.clear(_c((.012, .013, .012)))
    if mode == 'frame':                                                         # he in a golden frame that swings into place under a lamp
        canvas.drawRect(skia.Rect.MakeWH(1, ratio), skia.Paint(Shader=skia.GradientShader.MakeRadial((.62, .40 * ratio), .95, [_c((.10, .12, .10)), _c((.035, .045, .038)), _c((.008, .009, .008))], [0, .5, 1])))
        q = 1 - s.far_out(a / .45); canvas.save(); canvas.translate(.5 + .06 * q, .465 * ratio); canvas.rotate(piece['lean'] * (1 - .4 * q) + 1.6 * math.sin(1.5 * a) * math.exp(-a / 3)); canvas.scale(1 + .55 * q, 1 + .55 * q); _golden(canvas, footage, piece['head'], .80, 1.02, .50); canvas.restore()
    elif mode == 'wall':                                                        # the frame hangs small above, the hard word stands below in its own red light
        canvas.drawRect(skia.Rect.MakeWH(1, ratio), skia.Paint(Shader=skia.GradientShader.MakeRadial((.5, .33 * ratio), .75, [_c((.13, .12, .10)), _c((.04, .036, .03)), _c((.006, .006, .006))], [0, .5, 1])))
        hit = piece.get('hit'); glow = s.smooth((t - hit) / .15) if hit else 0; canvas.drawRect(skia.Rect.MakeWH(1, ratio), skia.Paint(BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeRadial((.5, .70 * ratio), .62, [_c((.34, .012, .008), glow), _c((.10, .004, .003), glow), _c((0, 0, 0), glow)], [0, .5, 1])))
        k = 1 + .012 * a; canvas.save(); canvas.translate(.5, .345 * ratio); canvas.rotate(1.1 * math.sin(1.3 * a)); canvas.scale(k, k); _golden(canvas, footage, piece['head'], .62, .56, .30); canvas.restore()
    elif mode == 'star':                                                        # a cut paper star: small at first, so that the screen is never empty; it bursts open with its word
        b = t - piece['hit']; q = .56 * s.back(a / .28) + (.44 * s.back(b / .24) if b > 0 else 0); path = _star(.42); canvas.save(); canvas.translate(.5, .46 * ratio); canvas.rotate(-10 * (1 - q) + 3 * a); canvas.scale(max(.02, q), max(.02, q)); canvas.drawPath(path, skia.Paint(Color=_c((0, 0, 0), .8), MaskFilter=_blur(.03))); canvas.drawPath(path, skia.Paint(AntiAlias=True, Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=.012, Color=_c((.99, .95, .90)), PathEffect=skia.DiscretePathEffect.Make(.016, .005))); canvas.drawPath(path, skia.Paint(AntiAlias=True, Color=_c(CREAM), PathEffect=skia.DiscretePathEffect.Make(.016, .005))); canvas.restore()
    elif mode == 'poster':                                                      # red paper torn open over his picture in black and white dots
        flat = [.45, .88, .16, 0, -.14] * 3 + [0, 0, 0, 1, 0]; _footage(canvas, footage, piece['head'], (0, .22 * ratio, 1, .64 * ratio), .22, skia.Paint(ColorFilter=skia.ColorFilters.Matrix(flat)))
        dots = skia.Paint(Color=_c((0, 0, 0), .30), AntiAlias=True)
        for j in range(int(.42 * ratio / .010) + 1):
            for i in range(101): canvas.drawCircle(.010 * i + (.005 if j % 2 else 0), .22 * ratio + .010 * j, .0030, dots)
        q = s.far_out(a / .34)
        for edge, seed, up in ((.275 * ratio - .10 * (1 - q), 3, True), (.575 * ratio + .16 * (1 - q), 8, False)):
            for shift, tone in ((.010, (.97, .93, .91)), (0, None)):
                run = _torn(edge + (shift if up else -shift), seed); path = skia.Path(); path.moveTo(-.1, -.2 if up else ratio + .2); [path.lineTo(*v) for v in run]; path.lineTo(1.1, -.2 if up else ratio + .2); path.close()
                if tone: canvas.drawPath(path, skia.Paint(Color=_c((0, 0, 0), .6), MaskFilter=_blur(.014))); canvas.drawPath(path, skia.Paint(Color=_c(tone), AntiAlias=True))
                else: canvas.drawPath(path, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((.72, .30 * ratio), 1.2, [_c((.86, .04, .035)), _c((.70, .02, .02)), _c((.24, .005, .008))], [0, .45, 1])))
    else:                                                                       # a picture or a clip with round corners, without colour, the words lie on it
        from .paper_paint import BEAT, cover
        files = piece['files']; canvas.drawRect(skia.Rect.MakeWH(1, ratio), skia.Paint(Color=_c((.008, .008, .009))))
        if files:
            file = files[min(len(files) - 1, int(a * BEAT))]; picture = s._image(file); shape = min(1.45, max(.60, picture.height() / picture.width())); q = 1 - s.far_out(a / .40); k = (.88 + .010 * a) * (1 - .25 * q); high = k * shape; box = skia.Rect.MakeXYWH(.5 - k / 2, .46 * ratio - high / 2, k, high)
            canvas.save(); canvas.clipRRect(skia.RRect.MakeRectXY(box, .055, .055), skia.ClipOp.kIntersect, True); grey = [.30, .56, .12, 0, -.02] * 3 + [0, 0, 0, 1, 0]; cover(canvas, file, (box.left(), box.top(), box.right(), box.bottom()), 1.02 + .02 * a, paint=skia.Paint(AntiAlias=True, ColorFilter=skia.ColorFilters.Matrix(grey)))
            canvas.drawRect(box, skia.Paint(Color=_c((0, 0, 0), .42))); canvas.restore()
    canvas.restore()
    for w in piece['told']: s.draw_word(canvas, w, t, (1, .5, ratio / 2), size, 0)


PIECES = {'beam': draw_beam, 'tape': draw_tape, 'window': draw_window}
