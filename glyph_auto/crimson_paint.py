"""The pieces only Crimson Room has: slanted label boxes, a glass counter card, a magnifying glass, a shield with a tick, a fan of pictures, a red page
with glass things and large white words, and the red light on the room."""
import math
from . import space as s

BLOOD, BOX = (.545, .070, .035), (.752, .063, 0)                         # measured in the reel: the side of the tall letters, the red label
PAGE = ((.52, .015, .02), (.33, .005, .012), (.20, 0, .008))


def _p(tone, alpha=1, **more):
    import skia
    return skia.Paint(Color=s._colour(tone, alpha), AntiAlias=True, **more)


def _rect(*sides):
    import skia
    return skia.Rect.MakeLTRB(*sides)


def _blur(amount):
    import skia
    return {'MaskFilter': skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, amount)}


def _line(wide):
    import skia
    return dict(Style=skia.Paint.kStroke_Style, StrokeWidth=wide, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)


def _fade(points, stops, places=None):
    import skia
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(points, [s._colour(c, a) for c, a in stops], places))


def _open(canvas, piece, t, view, size, turn=(0, 0, 0), shift=(0, 0)):
    x, y, z = piece['spot']; m = s._plane(piece, view, size, turn, (x + shift[0], y + shift[1], z))
    if m is None: return False
    canvas.save(); canvas.concat(m); return True


def gone(piece, t):
    """How far a label has slid out before its scene ends."""
    return 1.15 * piece['leave'] * s.clamp((t - piece['end'] + .20) / .20) ** 2 if piece.get('leave') else 0


def draw_slab(canvas, piece, t, view, size, focus):
    """A slanted box under its words; it races in with the first one and grows with every other."""
    a = t - piece['start']
    if a < 0 or t >= piece['end']: return
    way = s.move(piece['race'], a, 0, 1)
    if not _open(canvas, piece, t, view, size, piece['turn'], (way[0] + gone(piece, t), 0)): return
    x0, y0, x1, y1 = piece['box']; edge = x0
    for at, right in piece['told']: edge += (right - edge) * s.far_out((t - at) / .12) if t >= at else 0
    canvas.save(); canvas.translate(.002, .008); canvas.drawRect(_rect(x0, y0, edge, y1), _p((0, 0, 0), .45, **_blur(.012))); canvas.restore(); canvas.drawRect(_rect(x0, y0, edge, y1), _p(piece['fill'])); canvas.restore()


def glass(canvas, box, round_, strong=1, tint=(1, .72, .72)):
    """A plate of clear glass: a breath of light in it, a bright rim, a second thinner one inside."""
    import skia
    l, t, r, b = box; rect = _rect(*box); high = b - t; wide = r - l
    canvas.save(); canvas.translate(.01, .03); canvas.drawRoundRect(rect, round_, round_, _p((.08, 0, 0), .38 * strong, **_blur(.025))); canvas.restore()
    canvas.drawRoundRect(rect, round_, round_, _fade([(l, t), (r, b)], [(tint, .26 * strong), (tint, .10 * strong), (tint, .20 * strong)]))
    rim = _fade([(l, t), (r, b)], [((1, .96, .95), .95 * strong), ((1, .8, .78), .30 * strong), ((1, .96, .95), .75 * strong)]); rim.setStyle(skia.Paint.kStroke_Style); rim.setStrokeWidth(.0035); canvas.drawRoundRect(rect, round_, round_, rim)
    d = min(.014, .08 * min(wide, high)); rim.setStrokeWidth(.0014); canvas.drawRoundRect(_rect(l + d, t + d, r - d, b - d), max(0, round_ - d), max(0, round_ - d), rim)


def words_of(canvas, text, font, em, x, y, tone, track=0, align=0, alpha=1):
    """Plain letters in the plane of the piece."""
    at = x - s.width(text, font, track) * em / 2 * (1 + align)
    for outline, _, wide in s.shape(text, font): canvas.save(); canvas.translate(at + wide * em / 2, y); canvas.scale(em, em); canvas.drawPath(outline, _p(tone, alpha)); canvas.restore(); at += (wide + track) * em


def draw_meter(canvas, piece, t, view, size, focus):
    """A frosted glass card behind him: what is counted, the number that runs to its value, a line that goes the same way."""
    import skia
    a = t - piece['start']
    if a < 0 or t >= piece['end']: return
    w, h = piece['box']; p = s.back(a / .40); m = s._plane(piece, view, size, (0, -10 + 4 * math.sin(.9 * a), -3))
    if m is None: return
    under = canvas.getSurface().makeImageSnapshot() if canvas.getSurface() else None; canvas.save(); canvas.concat(m); canvas.scale(.25 + .75 * p, .25 + .75 * p); box = _rect(-w / 2, -h / 2, w / 2, h / 2)
    canvas.save(); canvas.clipRRect(skia.RRect.MakeRectXY(box, .035, .035), skia.ClipOp.kIntersect, True); canvas.save(); canvas.resetMatrix()
    if under is not None: paint = skia.Paint(); paint.setImageFilter(skia.ImageFilters.Blur(.022 * size[0], .022 * size[0])); canvas.drawImage(under, 0, 0, skia.SamplingOptions(), paint)
    canvas.restore(); canvas.drawRect(box, _fade([(0, -h / 2), (0, h / 2)], [((.20, .05, .06), .80), ((.55, .20, .20), .55), ((.95, .42, .38), .45)], [0, .45, 1])); canvas.restore()
    rim = _fade([(-w / 2, -h / 2), (w / 2, h / 2)], [((1, .9, .9), .35), ((1, .75, .72), .95)]); rim.setStyle(skia.Paint.kStroke_Style); rim.setStrokeWidth(.004); canvas.drawRoundRect(box, .035, .035, rim)
    b = t - piece['tell']; left = -w / 2 + .075 * w
    if piece['label']: words_of(canvas, piece['label'], 'thin', .15 * h, left, -h / 2 + .22 * h, (1, 1, 1), -.02, -1, .85 * s.clamp((t - piece['said']) / .12))
    if b >= 0:
        value = round(piece['low'] + (piece['value'] - piece['low']) * s.out(b / .85)); text = piece['before'] + f'{value:,}' + piece['after']; em = min(.36 * h, .82 * w / s.width(text, 'type', -.03)); words_of(canvas, text, 'type', em, left, -h / 2 + .60 * h, (1, 1, 1), -.03, -1, s.clamp(b / .08))
    q = s.out(a / 1.1); down = piece['value'] < piece['low']; n = max(2, int(40 * q)); path = skia.Path()
    for i in range(n): u = i / 39; v = .20 - .20 * u + .05 * math.sin(9 * u) * (1 - u); v = .20 - v if down else v; x, y = left + w * (.36 + .46 * u), h * (-.10 + v); (path.lineTo if i else path.moveTo)(x, y)
    canvas.drawPath(path, _p((1, 1, 1), .95, **_line(.006))); canvas.drawCircle(x, y, .011, _p((1, 1, 1))); canvas.restore()


def draw_lens(canvas, piece, t, view, size, focus):
    """A magnifying glass over the words: what lies under it is a little larger."""
    import skia
    a = t - piece['start']
    if a < 0 or t >= piece['end']: return
    r = piece['size']; q = 1 - s.far_out(a / .5); m = s._plane(piece, view, size, (0, 0, 0), (piece['spot'][0] + .16 * q + .010 * math.sin(1.1 * a), piece['spot'][1] + .10 * q + .006 * math.cos(1.3 * a), piece['spot'][2])); alpha = s.clamp(a / .14)
    if m is None: return
    under = canvas.getSurface().makeImageSnapshot() if canvas.getSurface() else None; canvas.save(); canvas.concat(m); ring = skia.Path(); ring.addCircle(0, 0, r)
    canvas.save(); canvas.translate(.008, .018); canvas.drawPath(ring, _p((0, 0, 0), .45 * alpha, **_blur(.018), **_line(.02))); canvas.restore()
    canvas.save(); canvas.clipPath(ring, skia.ClipOp.kIntersect, True)
    if under is not None:
        middle = m.mapXY(0, 0); canvas.save(); canvas.resetMatrix(); canvas.translate(middle.x(), middle.y()); canvas.scale(1.06, 1.06); canvas.translate(-middle.x(), -middle.y()); paint = skia.Paint(); paint.setAlphaf(alpha); canvas.drawImage(under, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear), paint); canvas.restore()
    canvas.drawPath(ring, _fade([(-r, -r), (r, r)], [((1, 1, 1), .26 * alpha), ((1, 1, 1), .02), ((1, 1, 1), .12 * alpha)])); canvas.restore()
    canvas.save(); canvas.rotate(42); g = 1.0 * r                               # neck and handle
    canvas.drawRoundRect(_rect(g, -.05 * r, 1.30 * r, .05 * r), .02 * r, .02 * r, _fade([(0, -.05 * r), (0, .05 * r)], [((.95, .95, .97), alpha), ((.45, .45, .5), alpha)])); body = _rect(1.26 * r, -.105 * r, 2.20 * r, .105 * r)
    canvas.drawRoundRect(body, .09 * r, .09 * r, _fade([(0, -.105 * r), (0, .105 * r)], [((.42, .42, .45), alpha), ((.05, .05, .06), alpha), ((.02, .02, .02), alpha)], [0, .35, 1])); canvas.drawRoundRect(_rect(1.26 * r, -.115 * r, 1.36 * r, .115 * r), .03 * r, .03 * r, _fade([(0, -.1 * r), (0, .1 * r)], [((.98, .98, 1), alpha), ((.5, .5, .55), alpha)])); canvas.restore()
    steel = _fade([(-r, -r), (r, r)], [((.98, .98, 1), alpha), ((.45, .45, .50), alpha), ((.92, .92, .95), alpha), ((.40, .40, .44), alpha)]); steel.setStyle(skia.Paint.kStroke_Style); steel.setStrokeWidth(.085 * r); canvas.drawPath(ring, steel); inner = skia.Path(); inner.addCircle(0, 0, .955 * r); canvas.drawPath(inner, _p((.15, .15, .17), .6 * alpha, **_line(.012 * r)))
    canvas.drawOval(_rect(-.62 * r, -.66 * r, -.40 * r, -.46 * r), _p((1, 1, 1), .75 * alpha)); canvas.drawCircle(-.66 * r, -.34 * r, .045 * r, _p((1, 1, 1), .7 * alpha)); canvas.restore()


def shield(r):
    import skia
    path = skia.Path(); path.moveTo(0, -r); path.cubicTo(.35 * r, -.74 * r, .62 * r, -.68 * r, .86 * r, -.66 * r); path.cubicTo(.90 * r, .10 * r, .62 * r, .72 * r, 0, r); path.cubicTo(-.62 * r, .72 * r, -.90 * r, .10 * r, -.86 * r, -.66 * r); path.cubicTo(-.62 * r, -.68 * r, -.35 * r, -.74 * r, 0, -r); path.close(); return path


def tick(r):
    import skia
    path = skia.Path(); path.moveTo(-.36 * r, .02 * r); path.lineTo(-.08 * r, .30 * r); path.lineTo(.40 * r, -.26 * r); return path


def draw_shield(canvas, piece, t, view, size, focus):
    """Good news: a thick green shield with a tick, beside his head."""
    a = t - piece['start']
    if a < 0 or t >= piece['end']: return
    p = s.back(a / .42)
    if not _open(canvas, piece, t, view, size, (0, 22 - 40 * (1 - s.out(a / .5)) + 5 * math.sin(1.2 * a), -8)): return
    r = piece['size'] * max(.05, p); path = shield(r); alpha = s.clamp(a / .10); canvas.save(); canvas.translate(.01, .02); canvas.drawPath(path, _p((0, 0, 0), .5 * alpha, **_blur(.02))); canvas.restore()
    for n in range(7, 0, -1): canvas.save(); canvas.translate(-.016 * r * n, .006 * r * n); canvas.drawPath(path, _p((.03, .33 + .02 * (7 - n), .05), alpha)); canvas.restore()
    canvas.drawPath(path, _fade([(-r, -r), (r, r)], [((.36, .88, .30), alpha), ((.10, .62, .12), alpha)])); canvas.drawPath(shield(.84 * r), _p((.55, 1, .50), .55 * alpha, **_line(.03 * r)))
    canvas.save(); canvas.translate(.02 * r, .04 * r); canvas.drawPath(tick(r), _p((0, .25, .02), .5 * alpha, **_line(.20 * r))); canvas.restore(); canvas.drawPath(tick(r), _p((1, 1, 1), alpha, **_line(.20 * r))); canvas.restore()


def draw_fan(canvas, piece, t, view, size, focus):
    """Real pictures as a turning fan of cards behind his head."""
    import skia
    a = t - piece['start']
    if a < 0 or t >= piece['end'] or not _open(canvas, piece, t, view, size): return
    files, r, wide = piece['files'], piece['radius'], piece['size']; high = 1.55 * wide; step = math.degrees((wide * 1.13) / r); many = max(5, len(files)); q = 1 - s.far_out(a / .7); turned = -26 * q + 5.5 * a
    for n in range(-(many // 2) - 1, many // 2 + 2):
        angle = n * step + turned
        if abs(angle) > 80: continue
        picture = s._image(files[n % len(files)]); canvas.save(); canvas.rotate(angle); canvas.translate(0, -r); box = _rect(-wide / 2, -high / 2, wide / 2, high / 2); alpha = s.clamp((a - .04 * abs(n)) / .14)
        canvas.save(); canvas.translate(.004, .012); canvas.drawRoundRect(box, .016, .016, _p((0, 0, 0), .5 * alpha, **_blur(.014))); canvas.restore(); canvas.clipRRect(skia.RRect.MakeRectXY(box, .016, .016), skia.ClipOp.kIntersect, True)
        w, h = picture.width(), picture.height(); k = min(w / wide, h / high); part = skia.Rect.MakeXYWH((w - wide * k) / 2, (h - high * k) / 2, wide * k, high * k); paint = skia.Paint(AntiAlias=True); paint.setAlphaf(alpha); canvas.drawImageRect(picture, part, box, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), paint); canvas.restore()
    canvas.restore()


# ---- the red page ----------------------------------------------------------------------------------------------------------------

def rows_of(words, most=13):
    """Words of a page in short rows; the key word gets one of its own."""
    rows = []
    for w in words:
        long = sum(len(v[0]) + 1 for v in rows[-1]) if rows else 0
        if not rows or w[2] or rows[-1][-1][2] or long + len(w[0]) > most: rows.append([w])
        else: rows[-1].append(w)
    return rows


def _tiles(canvas, a, ratio, top):
    """Little glass things of an editor's day: a picture, a play button, a heart, a message, an empty plate."""
    import skia
    for n, (x, y, w, h, lean, kind) in enumerate(((.30, .00, .25, .30, -9, 'picture'), (.55, -.10, .17, .13, 6, 'play'), (.76, .00, .17, .17, 14, ''), (.70, .15, .12, .11, -6, 'heart'), (.62, .06, .15, .10, 5, 'talk'), (.24, .33, .19, .22, -14, ''), (.70, .36, .24, .28, 8, 'picture'), (.12, .07, .05, .07, 20, ''))):
        p = s.back((a - .05 * n) / .55)
        if a < .05 * n: continue
        canvas.save(); canvas.translate(.5 + (x - .5) * (.4 + .6 * p), top + y + .012 * math.sin(1.1 * a + 2 * n)); canvas.rotate(lean + 5 * math.sin(.8 * a + n) + 40 * (1 - p)); canvas.scale(max(.05, p), max(.05, p)); glass(canvas, (-w / 2, -h / 2, w / 2, h / 2), .025); white = (1, .93, .92)
        if kind == 'play': path = skia.Path(); path.moveTo(-.022, -.030); path.lineTo(.034, 0); path.lineTo(-.022, .030); path.close(); canvas.drawPath(path, _p(white, .92))
        if kind == 'heart': path = skia.Path(); path.moveTo(0, .026); path.cubicTo(-.055, -.010, -.024, -.040, 0, -.014); path.cubicTo(.024, -.040, .055, -.010, 0, .026); path.close(); canvas.drawPath(path, _p(white, .92))
        if kind == 'talk': [canvas.drawCircle(.030 * k, 0, .008, _p(white, .92)) for k in (-1, 0, 1)]
        if kind == 'picture':
            path = skia.Path(); path.moveTo(-.38 * w, .22 * h); path.lineTo(-.12 * w, -.10 * h); path.lineTo(.04 * w, .08 * h); path.lineTo(.16 * w, -.02 * h); path.lineTo(.38 * w, .22 * h); path.close(); canvas.drawPath(path, _p(white, .80)); canvas.drawCircle(.20 * w, -.18 * h, .06 * w, _p(white, .9)); canvas.drawCircle(-.34 * w, -.38 * h, .05 * w, _p(white, .9))
            for k in (0, 1): canvas.drawLine(-.22 * w, (-.41 + .06 * k) * h, (.12 - .1 * k) * w, (-.41 + .06 * k) * h, _p(white, .8, **_line(.005)))
        canvas.restore()


def _slab(canvas, a, box):
    """A large plate of glass with thick melted corners and two round drops at its edges."""
    import skia
    l, t, r, b = box; p = s.back(a / .55); x, y = (l + r) / 2, (t + b) / 2; canvas.translate(x, y); canvas.scale(.55 + .45 * p, .55 + .45 * p); canvas.skew(.012 * math.sin(.9 * a), .016 * math.cos(.7 * a)); canvas.translate(-x, -y)
    for cx, cy, far in ((r, t + .16, .075), (l, b - .16, .060)): canvas.drawCircle(cx, cy, far, _fade([(cx - far, cy - far), (cx + far, cy + far)], [((1, .8, .8), .34), ((1, .7, .7), .10)])); canvas.drawCircle(cx, cy, far, _p((1, .9, .9), .55, **_line(.0022)))
    glass(canvas, box, .05, 1); c = .20
    for sx, sy, x0, y0 in ((1, 1, l, t), (-1, 1, r, t), (1, -1, l, b), (-1, -1, r, b)):
        path = skia.Path(); path.moveTo(x0 + sx * .02, y0 + sy * c); path.cubicTo(x0 + sx * .02, y0 + sy * .10, x0 + sx * .09, y0 + sy * .13, x0 + sx * .11, y0 + sy * .08); path.cubicTo(x0 + sx * .13, y0 + sy * .03, x0 + sx * .16, y0 + sy * .02, x0 + sx * c, y0 + sy * .016); canvas.drawPath(path, _p((1, .92, .9), .80, **_line(.0034))); path.lineTo(x0 + sx * .03, y0 + sy * .03); path.close(); canvas.drawPath(path, _p((1, .8, .8), .10))


def draw_page(canvas, piece, t, view, size, focus):
    """The room is gone for one thought: red wall with soft window light, glass, large white words that turn from glass to white."""
    import skia
    a = t - piece['start']; W, H = size; ratio = H / W
    if a < 0 or t >= piece['end']: return
    canvas.save(); canvas.scale(W, W); canvas.drawRect(_rect(0, 0, 1, ratio), _fade([(0, 0), (1, ratio)], [(PAGE[2], 1), (PAGE[1], 1), (PAGE[0], 1)], [0, .45, 1]))
    for n, (y, wide, alpha) in enumerate(((.42, .10, .55), (.80, .05, .30), (1.18, .16, .60), (1.60, .08, .35))):          # light through a window
        path = skia.Path(); y += .015 * math.sin(.5 * a + n); path.moveTo(-.2, y - wide); path.lineTo(1.2, y + .62 - wide); path.lineTo(1.2, y + .62 + wide); path.lineTo(-.2, y + wide); path.close(); canvas.drawPath(path, _p((.72, .06, .03), alpha, **_blur(.055)))
    rows = rows_of(piece['words']); file = piece.get('file'); left, right = (.115, .885) if not (file or piece.get('slab')) else (.165, .835); room = (.300, .715) if not file else (.545, .715)
    canvas.save(); drift = 1 + .010 * a; canvas.translate(.5, ratio / 2); canvas.scale(drift, drift); canvas.translate(-.5, -ratio / 2)
    if file or piece.get('slab'):
        canvas.save(); _slab(canvas, a, (.10, .150 * ratio, .90, .755 * ratio))
        if file:
            picture = s._image(file); wide, high = .70, .70 * picture.height() / picture.width(); most = .30 * ratio
            if high > most: wide *= most / high; high = most
            box = skia.Rect.MakeXYWH(.5 - wide / 2, .355 * ratio - high / 2, wide, high); q = s.out((a - .12) / .3); paint = skia.Paint(AntiAlias=True); paint.setAlphaf(q); canvas.drawRoundRect(box.makeOffset(0, .015), .02, .02, _p((0, 0, 0), .5 * q, **_blur(.02))); canvas.save(); canvas.clipRRect(skia.RRect.MakeRectXY(box, .018, .018), skia.ClipOp.kIntersect, True); canvas.drawImageRect(picture, box, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), paint); canvas.restore()
        canvas.restore()
    else: _tiles(canvas, a, ratio, .30 * ratio)
    ems = []
    for row in rows:
        text = ' '.join(show(w) for w in row); ems.append(min(.195 if row[0][2] else .118, (right - left) / s.width(text, 'bold', -.02)))
    tall = sum(1.02 * e for e in ems); k = min(1, (room[1] - room[0]) * ratio / tall); y = ((room[0] + room[1]) / 2) * ratio - tall * k / 2
    for row, em in zip(rows, ems):
        em *= k; y += 1.02 * em; text = ' '.join(show(w) for w in row); x = .5 - s.width(text, 'bold', -.02) * em / 2; count = 0
        for w in row:
            for outline, _, wide in s.shape(show(w), 'bold'):
                b = t - w[1] - .022 * count; middle = x + wide * em / 2; x += (wide - .02) * em; count += 1
                if b < 0: continue
                q = 1 - s.far_out(b / .34); canvas.save(); canvas.translate(middle + .30 * q * em * (1 + .25 * count), y - .16 * em); canvas.scale(em * (1 - .45 * q), em * (1 - .45 * q)); canvas.translate(0, .16); white = s.clamp((b - .10) / .16)
                canvas.save(); canvas.translate(.02, .05); canvas.drawPath(outline, _p((.12, 0, 0), .55 * min(1, b / .1), **_blur(.045))); canvas.restore()
                canvas.drawPath(outline, _p((1, .85, .84), .30 * min(1, b / .08))); canvas.drawPath(outline, _p((1, .95, .94), .9 * (1 - white), **_line(.014)))
                if white: paint = _fade([(0, -.75), (0, .05)], [((1, 1, 1), white), ((1, .93, .92), white), ((.90, .74, .73), white)], [0, .6, 1]); canvas.drawPath(outline, paint)
                canvas.restore()
            x += (s.width(' ', 'bold') + .01) * em
    canvas.restore(); canvas.drawRect(_rect(0, 0, 1, ratio), skia.Paint(Shader=skia.GradientShader.MakeRadial((.5, .45 * ratio), .62 * ratio, [s._colour((0, 0, 0), 0), s._colour((.03, 0, 0), .55)], [.45, 1]))); canvas.restore()


def show(w): return w[0].upper() if w[2] else w[0]


def room(picture, kind='', amount=0):
    """Everything behind him in one red: black stays black, light parts glow. Trouble turns the light down."""
    import numpy as np
    p = picture.astype(np.float32) / 255; light = .45 * (p @ np.array([.3, .59, .11], np.float32)) + .55 * p.max(2); k = .54 * (1 - np.exp(-(light / .40) ** 1.45))
    if kind == 'bad': k = k * (1 - .42 * amount)
    return np.dstack([k, .135 * k * (.35 + k), .055 * k]) * 255 + np.array([10, 0, 0], np.float32)


def person(picture):
    import numpy as np
    p = picture.astype(np.float32) / 255; return np.clip(p ** .96 * np.array([1.03, 1.0, .99], np.float32) * 255, 0, 255)


PIECES = {'slab': draw_slab, 'meter': draw_meter, 'lens': draw_lens, 'shield': draw_shield, 'fan': draw_fan, 'page': draw_page}
