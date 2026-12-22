"""Pieces of Night Signal: teal light that cools down, pixel blocks, blue labels and bars, chips, the circle with turning things, the phone, the clip page, the video call."""
import math
from . import space as s

TEAL, CYAN = (.31, .88, .88), ((.10, .58, .90), (.36, .84, .97))
NAME = (.05, .66, .95)                                                          # the blue of name tags and titles


def _c(c, a=1): return s._colour(c, a)


def _blur(v):
    import skia
    return skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1e-4, v))


def _mix(a, b, q): return tuple(x + (y - x) * q for x, y in zip(a, b))


def _round(box, r):
    import skia
    path = skia.Path(); path.addRoundRect(skia.Rect.MakeLTRB(*box), r, r); return path


# ---- light -----------------------------------------------------------------------------------------------------------------------

def person(picture):
    """Him: a little cooler and calmer, his skin stays skin."""
    import numpy as np
    p = picture.astype(np.float32); grey = (p @ np.array([.3, .59, .11], np.float32))[..., None]; return (grey + (p - grey) * .95) * np.array([1.0, 1.02, 1.05], np.float32)


def room(picture, kind='', amount=0):
    """His own room at night: dark, nearly without its own colours, blue-grey."""
    import numpy as np
    p = picture.astype(np.float32); grey = (p @ np.array([.34, .46, .20], np.float32))[..., None]; return ((grey + (p - grey) * .30) * np.array([.50, .66, .78], np.float32) + np.array([3, 8, 11], np.float32)).clip(0, 255)


def chill(piece, a):
    """A word that has just come is teal light; in half a second it cools down to its own colour."""
    q = 1 - s.smooth((a - .10) / .38); return piece if q <= 0 else {**piece, 'tint': _mix((1, 1, 1), TEAL, .85 * q), 'aura': (.10, .85, .88), 'aura_by': q}


def pixels(canvas, piece, t, view, size, focus):
    """The word builds itself out of square blocks, from the top to the foot."""
    import skia
    a = t - piece['start']; W, H = size; cell = W / 22; q = a / .42; path = skia.Path()
    for j in range(int(H / cell) + 1):
        for i in range(23):
            chance = (math.sin(i * 12.9898 + j * 78.233) * 43758.5453) % 1; high = j * cell / H
            if q * 1.5 > high * 1.3 - .10 + chance * .55: path.addRect(skia.Rect.MakeXYWH(i * cell, j * cell, cell + .5, cell + .5))
    canvas.save(); canvas.clipPath(path, skia.ClipOp.kIntersect, False); s.draw_word(canvas, {**piece, 'built': True}, t, view, size, focus); canvas.restore()


def wash(canvas, outline, left, right, high, alpha, soft, fill, a):
    """cyan: blue to light blue. slate: dark to pale grey, for white pages. alarm: red, white light wipes it from the left."""
    import skia
    w = max(.1, right - left)
    if fill == 'cyan': colours, stops, ends = [_c(CYAN[0]), _c(CYAN[1]), _c(CYAN[0])], [0, .62, 1], [(left, -high), (right, 0)]
    elif fill == 'slate': q = s.clamp(a / .8); colours, stops, ends = [_c((.16, .17, .18)), _c(_mix((.62, .63, .64), (.34, .35, .36), q))], [0, 1], [(left, 0), (right, 0)]
    else: p = -.25 + 1.9 * s.smooth(a / .62); colours, stops, ends = [_c((1, 1, 1)), _c((1, 1, 1)), _c((1, .50, .54)), _c((.86, .10, .17)), _c((.62, .04, .10))], [0, *(s.clamp(p + d) for d in (0, .16, .38)), 1], [(left, 0), (right, 0)]
    paint = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(ends, colours, stops), **soft); paint.setAlphaf(alpha); canvas.drawPath(outline, paint)


def negative(done, q):
    """The whole picture for a moment as a blue-white negative."""
    import numpy as np
    light = 1 - (done.astype(np.float32) @ np.array([.3, .59, .11], np.float32)) / 255; light = light[..., None]; turned = 255 * (np.array([.02, .42, .72], np.float32) * (1 - light) * 1.1 + np.array([.93, .985, 1], np.float32) * np.clip(light * 1.15, 0, 1)); return (done * (1 - q) + turned * q).clip(0, 255).astype(np.uint8)


def scan(done, q):
    """Dark lines across the picture, as on an old screen that comes on."""
    import numpy as np
    H = done.shape[0]; step = max(3, H // 160); dark = (np.arange(H) % step < step / 2).astype(np.float32)[:, None, None]; return (done * (1 - .55 * q * dark) + 26 * q * (1 - dark)).clip(0, 255).astype(np.uint8)


# ---- things on his chest ---------------------------------------------------------------------------------------------------------

def _begin(canvas, piece, t, view, size, turn=0, shift=(0, 0)):
    a = t - piece['start']; x, y, z = piece['spot']; m = s._plane(piece, view, size, (0, 0, turn), (x + shift[0], y + shift[1], z)) if 0 <= a and t < piece['end'] else None
    if m is None: return None
    canvas.save(); canvas.concat(m); return a


def draw_plate(canvas, piece, t, view, size, focus):
    """A frosted blue label. points: green corner points and a white flash when it lands; otherwise four white corner marks that close in."""
    import skia
    a = _begin(canvas, piece, t, view, size)
    if a is None: return
    w, h = piece['box']; q = s.far_out(a / .30); k = 1 + (.16 if piece['points'] else .10) * (1 - q); canvas.scale(k, k); box = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h); show = s.clamp(a / .07)
    canvas.drawRect(box, skia.Paint(Color=_c((.05, .75, .45) if piece['points'] else (.10, .40, .95), .30 * show), MaskFilter=_blur(.035))); canvas.drawRect(box, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(-w / 2, 0), (w / 2, 0)], [_c((.13, .30, .46), .90 * show), _c((.22, .42, .60), .90 * show), _c((.13, .30, .46), .90 * show)])))
    if piece['points']:
        canvas.drawRect(box, skia.Paint(Color=_c((.55, .85, .95), .8 * show), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0022)); flash = 1 - s.clamp((a - .04) / .24)
        for x in (-w / 2, w / 2):
            for y in (-h / 2, h / 2): canvas.drawCircle(x, y, .0085, skia.Paint(Color=_c((.05, .95, .42), show), AntiAlias=True))
        if flash: canvas.drawRect(box, skia.Paint(Color=_c((.92, 1, 1), .92 * flash))); canvas.drawRect(box, skia.Paint(Color=_c((.80, 1, .98), .8 * flash), MaskFilter=_blur(.03)))
    else:
        g = .020 + .05 * (1 - q); c = .026; line = skia.Paint(Color=_c((1, 1, 1), .95 * show), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0040)
        for sx in (-1, 1):
            for sy in (-1, 1): x, y = sx * (w / 2 + g * .35), sy * (h / 2 + g * .35); path = skia.Path(); path.moveTo(x, y - sy * c); path.lineTo(x, y); path.lineTo(x - sx * c, y); canvas.drawPath(path, line)
    canvas.restore()


def _hand(canvas, x, y, k):
    """A small white grabbing pointer."""
    import skia
    path = skia.Path(); path.addRoundRect(skia.Rect.MakeXYWH(x - .5 * k, y - .10 * k, k, .72 * k), .26 * k, .26 * k)
    for n in range(4): path.addRoundRect(skia.Rect.MakeXYWH(x - .5 * k + n * .25 * k, y - (.42, .54, .50, .36)[n] * k, .23 * k, .70 * k), .115 * k, .115 * k)
    path.addRoundRect(skia.Rect.MakeXYWH(x - .74 * k, y - .02 * k, .34 * k, .30 * k), .14 * k, .14 * k); canvas.drawPath(path, skia.Paint(Color=_c((0, 0, 0), .9), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.16 * k)); canvas.drawPath(path, skia.Paint(Color=_c((1, 1, 1)), AntiAlias=True))


def draw_chip(canvas, piece, t, view, size, focus):
    """A small chip: white and askew, or dark glass that a pointer drags to its place."""
    import skia
    a = t - piece['start']; q = 1 - s.smooth(a / .22) if piece.get('pulled') else 0; w, h = piece['box']; a = _begin(canvas, piece, t, view, size, piece['turn'], (.34 * q, .12 * q))
    if a is None: return
    k = max(.05, s.back(a / .30)) if not piece.get('pulled') else 1; canvas.scale(k, k); box = (-w / 2, -h / 2, w / 2, h / 2); shape = _round(box, .24 * h if piece['light'] else .20 * h); canvas.drawPath(shape, skia.Paint(Color=_c((0, 0, 0), .55), AntiAlias=True, MaskFilter=_blur(.020)))
    if piece['light']: canvas.drawPath(shape, skia.Paint(Color=_c((.985, .985, .985)), AntiAlias=True))
    else: canvas.drawPath(shape, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -h / 2), (0, h / 2)], [_c((.21, .21, .20), .94), _c((.11, .11, .11), .94)]))); canvas.drawPath(shape, skia.Paint(Color=_c((.72, .72, .66), .55), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0024))
    if piece.get('pulled') and a < .75: canvas.saveLayerAlpha(None, int(255 * s.clamp((.75 - a) / .15))); _hand(canvas, .02, -h / 2 + .006, .040); canvas.restore()
    canvas.restore()


def draw_thing(canvas, piece, t, view, size, focus):
    """A small real picture of the thing he names; it pops in, turning."""
    import skia
    a = t - piece['start']; q = max(.03, s.back(a / .34)); a = _begin(canvas, piece, t, view, size, piece['turn'] - 35 * (1 - s.out(a / .4)) + 2 * math.sin(1.7 * a))
    if a is None: return
    picture = s._image(piece['file']); k = piece['size'] * q / max(picture.width(), picture.height()); box = skia.Rect.MakeXYWH(-picture.width() * k / 2, -picture.height() * k / 2, picture.width() * k, picture.height() * k); canvas.drawImageRect(picture, box, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True, ImageFilter=skia.ImageFilters.DropShadow(0, .05 * piece['size'], .06 * piece['size'], .06 * piece['size'], _c((0, 0, 0), .5)))); canvas.restore()


def draw_board(canvas, piece, t, view, size, focus):
    """The white card behind a running number."""
    import skia
    a = _begin(canvas, piece, t, view, size)
    if a is None: return
    w, h = piece['box']; k = max(.05, s.back(a / .32)); canvas.scale(k, k); shape = _round((-w / 2, -h / 2, w / 2, h / 2), .040); canvas.drawPath(shape, skia.Paint(Color=_c((0, 0, 0), .5), MaskFilter=_blur(.03))); canvas.drawPath(shape, skia.Paint(Color=_c((.985, .985, .985)), AntiAlias=True)); canvas.restore()


# ---- the whole picture changes ---------------------------------------------------------------------------------------------------

def _fill(canvas, picture, box, k=1):
    """A picture that fills a box."""
    import skia
    x0, y0, x1, y1 = box; k *= max((x1 - x0) / picture.width(), (y1 - y0) / picture.height()); w, h = picture.width() * k, picture.height() * k; canvas.save(); canvas.clipRect(skia.Rect.MakeLTRB(*box), skia.ClipOp.kIntersect, True); canvas.drawImageRect(picture, skia.Rect.MakeXYWH((x0 + x1 - w) / 2, (y0 + y1 - h) / 2, w, h), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True)); canvas.restore()


def _inside(canvas, picture, box, share):
    """A picture that keeps its shape, in the middle of a box."""
    import skia
    x0, y0, x1, y1 = box; k = share * min((x1 - x0) / picture.width(), (y1 - y0) / picture.height()); w, h = picture.width() * k, picture.height() * k; canvas.drawImageRect(picture, skia.Rect.MakeXYWH((x0 + x1 - w) / 2, (y0 + y1 - h) / 2, w, h), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True))


def _print(canvas, text, x, y, em, tone, font='type', middle=True):
    import skia
    letters, wide = s.letters_of(dict(kind='word', text=text, font=font, size=em, track=-.02, align=0, circle=None, tall=1, order=0)); x += 0 if middle else wide / 2
    for outline, spot, _ in letters: canvas.save(); canvas.translate(x + spot[0], y); canvas.scale(em, em); canvas.drawPath(outline, skia.Paint(Color=_c(tone), AntiAlias=True)); canvas.restore()
    return wide


def _shot(canvas, footage, head, card, corner, a, near, soft=True):
    """His running shot on its way from the full picture into its card."""
    import skia
    from .noir_paint import _footage
    r = footage.height() / footage.width(); p = s.smooth(a / .36); box = _mix((0, 0, 1, r), card, p); near = 2 * head[2] * (1 - p) + near * p; half = min(box[2] - box[0], box[3] - box[1]) / 2; edge = corner * p + .10 * math.sin(math.pi * p); shape = _round(box, min(edge if corner < .1 else edge + .10 * math.sin(math.pi * p), half)); canvas.save(); canvas.clipPath(shape, skia.ClipOp.kIntersect, True); _footage(canvas, footage, head, box, near, skia.Paint(AntiAlias=True)); canvas.restore(); return box, p


def _ring(canvas, piece, t, a, r, footage):
    import skia
    canvas.clear(_c((.994, .994, .994))); x0, y0, x1, y1 = piece['card']; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; things = piece['things']; n = max(1, len(things)); far = .305
    for wide in (.195, far, .415): canvas.drawCircle(cx, cy, wide * (.6 + .4 * s.far_out(a / .7)), skia.Paint(Color=_c((.80, .81, .82), .75), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0018))
    for k, (file, name) in enumerate(things):
        b = a - .12 - .05 * k
        if b < 0: continue
        angle = -math.pi / 2 + 2 * math.pi * k / n + .16 * a + 1.1 * (1 - s.far_out(b / .8)); x, y = cx + far * math.cos(angle), cy + far * math.sin(angle); q = max(.05, s.back(b / .4)); canvas.save(); canvas.translate(x, y); canvas.scale(q, q)
        canvas.drawCircle(0, .006, .058, skia.Paint(Color=_c((0, 0, 0), .28), MaskFilter=_blur(.012))); canvas.drawCircle(0, 0, .058, skia.Paint(Color=_c((1, 1, 1)), AntiAlias=True)); canvas.drawCircle(0, 0, .053, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -.05), (0, .05)], [_c((.87, .94, .99)), _c((.72, .85, .95))]))); _inside(canvas, s._image(file), (-.053, -.053, .053, .053), .74)
        em = .030; text = name[:12].capitalize(); wide = s.width(text, 'type', -.02) * em + .024; canvas.drawPath(_round((-wide / 2 + .020, -.088, wide / 2 + .020, -.046), .008), skia.Paint(Color=_c(NAME), AntiAlias=True)); _print(canvas, text, .020, -.056, em, (1, 1, 1)); canvas.restore()
    box = (cx - .16, cy - .16, cx + .16, cy + .16); canvas.drawPath(_round(box, .16), skia.Paint(Color=_c((0, 0, 0), .20 * s.clamp(a / .5)), MaskFilter=_blur(.018))) if a > .3 else None; _shot(canvas, footage, piece['head'], piece['card'], piece['corner'], a, .50)


KEYS = ('QWERTYUIOP', 'ASDFGHJKL', 'ZXCVBNM')


def _phone(canvas, piece, t, a, r):
    """A phone on black: upright after a moment, the camera creeps in while the line is typed."""
    import skia
    canvas.clear(_c((.012, .014, .016))); canvas.translate(.48, .45 * r); q = 1 - s.far_out(a / .75); k = .96 + .02 * min(4, a) - .12 * q; canvas.scale(k, k); canvas.rotate(-9 * q); canvas.translate(-.48, -.45 * r); canvas.translate(0, .10 * q); left, top, right, foot = .125, .150 * r, .835, .150 * r + 1.42
    canvas.drawPath(_round((left - .3, top + .1, right + .3, foot), .3), skia.Paint(Color=_c((.12, .22, .32), .35), MaskFilter=_blur(.14)))
    for grow, tone in ((.020, (.34, .35, .37)), (.016, (.72, .74, .77)), (.011, (.10, .10, .11)), (0, (.055, .068, .080))): canvas.drawPath(_round((left - grow, top - grow, right + grow, foot + grow), .085 + grow), skia.Paint(Color=_c(tone), AntiAlias=True))
    canvas.drawPath(_round((.40, top + .022, .56, top + .062), .02), skia.Paint(Color=_c((0, 0, 0)), AntiAlias=True)); _print(canvas, '9:41', left + .095, top + .055, .032, (.95, .96, .97), 'type')
    bar = skia.Rect.MakeXYWH(right - .115, top + .032, .050, .024); canvas.drawRoundRect(bar, .006, .006, skia.Paint(Color=_c((.9, .9, .92)), AntiAlias=True)); y = top + .125; canvas.drawCircle(left + .115, y, .030, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(left + .08, y - .03), (left + .14, y + .03)], [_c((.10, .55, .90)), _c((.45, .30, .95))]))); _print(canvas, 'Chat', left + .165, y + .012, .036, (.97, .97, .98), 'type', False)
    line = skia.Paint(Color=_c((.9, .9, .92)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.005, StrokeCap=skia.Paint.kRound_Cap); path = skia.Path(); path.moveTo(left + .058, y - .016); path.lineTo(left + .042, y); path.lineTo(left + .058, y + .016); canvas.drawPath(path, line); canvas.drawRect(skia.Rect.MakeLTRB(left, y + .052, right, y + .053), skia.Paint(Color=_c((.2, .22, .24))))
    field = .640 * r; canvas.drawPath(_round((left + .035, field, right - .035, field + .078), .039), skia.Paint(Color=_c((.12, .135, .15)), AntiAlias=True)); canvas.drawCircle(left + .076, field + .039, .027, skia.Paint(Color=_c((.40, .30, .95)), AntiAlias=True)); _print(canvas, 'Message...', left + .120, field + .050, .032, (.55, .57, .60), 'type', False)
    for n, keys in enumerate(KEYS):
        wide = .0645; x = (left + right) / 2 - wide * len(keys) / 2; y = field + .108 + .092 * n
        for c in keys: canvas.drawPath(_round((x + .005, y, x + wide - .005, y + .078), .010), skia.Paint(Color=_c((.20, .215, .23)), AntiAlias=True)); _print(canvas, c, x + wide / 2, y + .051, .034, (.88, .89, .90), 'type'); x += wide
    canvas.drawPath(_round((left + .17, field + .384, right - .17, field + .462), .010), skia.Paint(Color=_c((.20, .215, .23)), AntiAlias=True))
    for x0, y0, x1, y1, begun, mine in piece['bubbles']:
        b = t - begun
        if b < 0: continue
        q = s.far_out(b / .30); canvas.drawPath(_round((x0, y0 + .03 * (1 - q), x1, y1 + .03 * (1 - q)), min(.036, (y1 - y0) / 2)), skia.Paint(Color=_c((.40, .27, .93) if mine else (.165, .185, .205), q), AntiAlias=True))


def _clips(canvas, piece, t, a, r, footage):
    import skia
    canvas.clear(_c((.994, .994, .994)))
    for n, (x0, y0, x1, y1, begun) in enumerate(piece['panels']):
        if n >= len(piece['files']): continue
        b = t - begun; q = s.far_out(b / .45)
        if b < 0: continue
        canvas.save(); canvas.translate(0, .10 * (1 - q)); box = (x0, y0, x1, y1); canvas.drawRect(skia.Rect.MakeLTRB(*box), skia.Paint(Color=_c((.1, .2, .3), .25 * q), MaskFilter=_blur(.016))); shape = _round(box, .012); canvas.clipPath(shape, skia.ClipOp.kIntersect, True); _fill(canvas, s._image(piece['files'][n]), box, 1.02 + .03 * min(4, b)); canvas.restore()
    if piece['card']: _shot(canvas, footage, piece['head'], piece['card'], piece['corner'], a, .30)


def _call(canvas, piece, t, a, r, footage):
    """A video call: a logo or a picture above, his running shot below, the round buttons."""
    import skia
    canvas.clear(_c((.050, .066, .080))); q = s.far_out((a - .05) / .5); x0, y0, x1, y1 = piece['other']; canvas.save(); canvas.translate(0, -.10 * (1 - q)); shape = _round((x0, y0, x1, y1), .040); canvas.clipPath(shape, skia.ClipOp.kIntersect, True); canvas.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), skia.Paint(Shader=skia.GradientShader.MakeRadial(((x0 + x1) / 2, (y0 + y1) / 2), .45, [_c((.12, .34, .52)), _c((.045, .11, .18))])))
    if piece['files']:
        from .cards import opaque
        file = piece['files'][0]; picture = s._image(file); flat = picture.width() > 1.25 * picture.height() and opaque(file); _fill(canvas, picture, (x0, y0, x1, y1), 1.02 + .02 * a) if flat else _inside(canvas, picture, (x0, y0, x1, y1), .56 + .015 * min(4, a))
    canvas.restore(); _shot(canvas, footage, piece['head'], piece['card'], piece['corner'], a, .30); show = s.clamp((a - .35) / .15); y = .742 * r
    if show <= 0: return
    _print(canvas, 'You', piece['card'][0] + .035, piece['card'][3] - .028, .034, (1, 1, 1), 'type', False)
    for n, x in enumerate((.27, .37, .47, .57)):
        canvas.drawCircle(x, y, .034, skia.Paint(Color=_c((.15, .175, .20), show), AntiAlias=True)); line = skia.Paint(Color=_c((.92, .93, .95), show), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0040, StrokeCap=skia.Paint.kRound_Cap)
        if n == 0: canvas.drawPath(_round((x - .0065, y - .017, x + .0065, y + .005), .0065), line); arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(x - .012, y - .010, x + .012, y + .011), 0, 180); canvas.drawPath(arc, line); canvas.drawLine(x, y + .011, x, y + .017, line)
        elif n == 1: canvas.drawPath(_round((x - .017, y - .010, x + .006, y + .010), .004), line); path = skia.Path(); path.addPoly([skia.Point(x + .008, y - .002), skia.Point(x + .018, y - .009), skia.Point(x + .018, y + .009)], True); canvas.drawPath(path, line)
        elif n == 2: canvas.drawCircle(x, y, .014, line); arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(x - .007, y - .006, x + .007, y + .008), 20, 140); canvas.drawPath(arc, line)
        else: [canvas.drawCircle(x, y + d, .0028, skia.Paint(Color=_c((.92, .93, .95), show), AntiAlias=True)) for d in (-.010, 0, .010)]
    canvas.drawPath(_round((.625, y - .034, .735, y + .034), .034), skia.Paint(Color=_c((.86, .07, .16), show), AntiAlias=True)); arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(.655, y - .008, .705, y + .030), 200, 140); canvas.drawPath(arc, skia.Paint(Color=_c((1, 1, 1), show), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.010, StrokeCap=skia.Paint.kRound_Cap))


def draw_page(canvas, piece, t, footage, size):
    W, H = size; r = H / W; a = t - piece['start']; mode = piece['mode']; canvas.save(); canvas.scale(W, W)
    if mode == 'ring': _ring(canvas, piece, t, a, r, footage)
    elif mode == 'phone': _phone(canvas, piece, t, a, r)
    elif mode == 'clips': _clips(canvas, piece, t, a, r, footage)
    else: _call(canvas, piece, t, a, r, footage)
    if mode != 'phone': canvas.restore()
    else: canvas.scale(1 / W, 1 / W)                                           # the typed words move with the phone
    for w in piece['told']: s.draw_word(canvas, w, t, (1, .5, r / 2), size, 0)
    if mode == 'phone': canvas.restore()


PIECES = {'night_plate': draw_plate, 'night_chip': draw_chip, 'night_thing': draw_thing, 'night_card': draw_board}
