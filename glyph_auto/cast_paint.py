"""Pieces of Podcast Edit: the slit it opens from, tracking marks round him, a line of light round a word, lilac, hollow and shining letters, the black page with one selected thing, a full picture, his picture out of focus."""
import math, random
from . import space as s
from .ink_paint import _blur, _c, _print, _smooth

TRACE = (.88, .13, .13)          # tracking boxes
RED, LILAC, SKY = (.91, .10, .12), (.80, .70, 1.0), (.80, .92, 1.0)


def letters(canvas, outline, high, alpha, soft, piece, a):
    import skia
    fill = piece['fill']
    if fill == 'hollow':                                                       # one moment as a white outline, then a thin red one that stays round the word
        first = a < .10; canvas.drawPath(outline, skia.Paint(Color=_c((1, 1, 1) if first else (1, .52, .50), alpha), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.016 if first else .007, **soft)); return
    tones = ((1, 1, 1), (.96, .93, 1), LILAC) if fill == 'lilac' else ((1, 1, 1), SKY, (1, 1, 1))
    if fill == 'sheen': q = s.smooth((a - .12) / .30); tones = tuple(tuple(r + (v - r) * q for r, v in zip(RED, tone)) for tone in tones)          # drawn in red, then it shines
    paint = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -high), (0, .04)], [_c(v) for v in tones], [0, .5, 1]), **soft); paint.setAlphaf(alpha)
    if fill == 'sheen': paint.setStyle(skia.Paint.kStrokeAndFill_Style); paint.setStrokeWidth(.014)          # thin handwriting is hard to read on a light shirt
    canvas.drawPath(outline, paint)


def scattered(m, a, k, n):
    """The letters come in a mixed order."""
    order = list(range(n)); random.Random(n * 7 + 3).shuffle(order); b = a - .035 * order[k]; q = s.out(b / .16); return [*m[:7], q if b > 0 else 0, .012 * (1 - q), m[9]]


def draw_slit(canvas, piece, t, view, size, focus):
    """Two black bars that open like an eye."""
    import skia
    W, H = size; q = s.smooth(t / 1.45); half = (.17 + .33 * q) * H; mid = (.40 + .10 * q) * H; black = skia.Paint(Color=_c((0, 0, 0)))
    if mid - half > 0: canvas.drawRect(skia.Rect.MakeWH(W, mid - half), black)
    if mid + half < H: canvas.drawRect(skia.Rect.MakeLTRB(0, mid + half, W, H), black)


def _corners(canvas, x, y, w, h, tone, a, wide=.0024, long=.36):
    """A thin box of which only the corners are drawn."""
    import skia
    path = skia.Path()
    for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)): path.moveTo(x + u * w * (1 - 2 * long), y + v * h); path.lineTo(x + u * w, y + v * h); path.lineTo(x + u * w, y + v * h * (1 - 2 * long))
    canvas.drawPath(path, skia.Paint(Color=_c(tone, a), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=wide))


def _crosses(p, q, head):
    """Does the line between two points run over the face?"""
    cx, cy, rx, ry = head; return any(((p[0] + (q[0] - p[0]) * k / 24 - cx) / rx) ** 2 + ((p[1] + (q[1] - p[1]) * k / 24 - cy) / ry) ** 2 < 1.1 for k in range(25))


def draw_track(canvas, piece, t, view, size, focus):
    """A computer that follows him: white points on what really moves (moving.py), joined by one dashed line, red corner boxes with the place in pixels. Everything jumps in steps and holds."""
    import skia
    from .moving import BEAT
    m = s._plane(piece, view, size); a = t - piece['start']; left = piece['end'] - t; steps = piece.get('spots') or []
    if m is None or a < 0 or left <= 0 or not steps: return
    n = min(len(steps) - 1, int(a / BEAT)); spots = steps[n][:2 + int(a / .06)]; ratio = size[1] / size[0]; cx, cy, rx, ry = head = (piece.get('heads') or [piece['head']] * (n + 1))[n]; alpha = s.clamp(left / .10); canvas.save(); canvas.concat(m)
    # one or two very large boxes round the whole man, they jump too
    big = random.Random(piece['seed'] + n // 5); k = 1 + .10 * big.random(); w = min(.42, 2.5 * rx * k); high = min(.78 * ratio, cy + 5.2 * ry) - (cy - 1.35 * ry); _corners(canvas, min(.94 - w, max(.05 + w, cx + .02 * big.uniform(-1, 1))), cy - 1.35 * ry + high / 2, w, high / 2, TRACE, .90 * alpha, .0026, .22)
    if n // 5 % 2: _corners(canvas, min(.72, max(.28, cx + big.uniform(-.2, .2))), min(.62 * ratio, cy + 3.0 * ry), .20, .24, TRACE, .75 * alpha, .0020, .30)
    line = skia.Paint(Color=_c((1, 1, 1), .80 * alpha), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0024, PathEffect=skia.DashPathEffect.Make([.0085, .0075], 0)); tip = skia.Paint(Color=_c((1, 1, 1), .9 * alpha), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0024)
    for p, q in zip(spots, spots[1:]):
        if _crosses(p, q, head): continue
        canvas.drawLine(p[0], p[1], q[0], q[1], line); way = math.atan2(q[1] - p[1], q[0] - p[0]); x, y = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2; path = skia.Path(); path.moveTo(x + .013 * math.cos(way + 2.6), y + .013 * math.sin(way + 2.6)); path.lineTo(x, y); path.lineTo(x + .013 * math.cos(way - 2.6), y + .013 * math.sin(way - 2.6)); canvas.drawPath(path, tip)
    named = []
    for i, (x, y, w, h, moves) in enumerate(spots):
        canvas.drawCircle(x, y, .0078, skia.Paint(Color=_c((1, 1, 1), alpha), AntiAlias=True))
        if i % 3 == 1 and not moves: continue                                  # some points stay plain
        w, h = w * 1.25 + .012, h * 1.15 + .010; _corners(canvas, x, y, w, h, TRACE, alpha)
        text = f'x: {int(x * 1080)}  y: {int(y * 1080)}'; em = .0200; long = .222; u, v = min(.90 - long / 2, max(.05 + long / 2, x - w + long / 2)), y - h - .010; clear = ((u - cx) / (rx + long / 2)) ** 2 + ((v - cy) / (ry * 1.1)) ** 2 > 1 and not (piece.get('words') and piece['words'][0] < v < piece['words'][1] and .10 < u < .90)          # no small numbers between the words he says
        if clear and all(abs(u - b) > long or abs(v - c) > .024 for b, c in named) and len(named) < 4: named.append((u, v)); _print(canvas, text, u, v, em, (1, 1, 1), alpha=.95 * alpha)
    canvas.restore()


def draw_orbit(canvas, piece, t, view, size, focus):
    """A thin line of light that runs once and a half round the word."""
    import skia
    m = s._plane(piece, view, size); a = t - piece['start']; left = piece['end'] - t
    if m is None or a < 0 or left <= 0: return
    w, h = piece['box']; alpha = s.clamp(a / .10) * s.clamp(left / .30); canvas.save(); canvas.concat(m); canvas.rotate(-3); head = 200 + 560 * s.smooth(a / 1.45)
    for n in range(26):
        q = 1 - n / 26; p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2, h / 2), head - 5.2 * (n + 1), 6.0)
        for wide, strong, blur in ((.016, .30, .010), (.0045, 1, 0)): canvas.drawPath(p, skia.Paint(Color=_c(LILAC if blur else (1, 1, 1), strong * q * q * alpha), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=wide, **({'MaskFilter': _blur(blur)} if blur else {})))
    canvas.restore()


def fill_with(canvas, image, r, grow, alpha=1, blur=0):
    import skia
    k = max(1 / image.width(), r / image.height()) * grow; w, h = image.width() * k, image.height() * k; more = {'ImageFilter': skia.ImageFilters.Blur(blur, blur)} if blur > 0 else {}; canvas.drawImageRect(image, skia.Rect.MakeXYWH(.5 - w / 2, r / 2 - h / 2, w, h), _smooth(), skia.Paint(AntiAlias=True, Alphaf=alpha, **more))


def _dots(r, q):
    """Growing dots from the edges to the middle."""
    import skia
    path = skia.Path(); step = 1 / 13
    for j in range(int(r / step) + 2):
        for i in range(15):
            x, y = (i + (.5 if j % 2 else 0)) * step, j * step; near = min(x, 1 - x) * .9 + min(y, r - y) * .45; size = (q * 1.9 - near * 1.5) * step
            if size > 0: path.addCircle(x, y, min(size, .85 * step))
    return path


def draw_page(canvas, piece, t, footage, size):
    import skia
    W, H = size; r = H / W; a = t - piece['start']; mode = piece['mode']; canvas.save(); canvas.scale(W, W); whole = skia.Rect.MakeWH(1, r)
    if mode == 'close':                                                        # his own picture goes out of focus and dark, only the last words stay clear
        q = s.smooth(a / .55); fill_with(canvas, footage, r, 1 + .05 * q, 1, .016 * q); canvas.drawRect(whole, skia.Paint(Color=_c((0, 0, 0), .50 * q)))
    else:
        if a < .30: canvas.drawImageRect(footage, whole, _smooth(), skia.Paint()); canvas.save(); canvas.clipPath(_dots(r, a / .30), skia.ClipOp.kIntersect, True)
        if mode == 'shot':
            files = piece['files']; image = s._image(files[min(len(files) - 1, int(max(0, a) * 12))]); wide = image.height() / image.width() < .95 * r; k = 1.12 - .05 * s.far_out(a / 1.2) + .008 * a; canvas.drawRect(whole, skia.Paint(Color=_c((0, 0, 0)))); fill_with(canvas, image, r, k, 1, .03 if wide else 0); canvas.drawRect(whole, skia.Paint(Color=_c((0, 0, 0), .55 if wide else .30)))
            if wide: h = image.height() / image.width(); g = (.94 + .06 * s.far_out(a / .7)) * (1 + .008 * a); canvas.save(); canvas.translate(.5, max(.40 * r + h / 2, .54 * r)); canvas.scale(g, g); canvas.drawImageRect(image, skia.Rect.MakeXYWH(-.5, -h / 2, 1, h), _smooth(), skia.Paint(AntiAlias=True)); canvas.restore()          # a wide picture stays whole, its own blurred copy fills the rest
        else:
            canvas.drawRect(whole, skia.Paint(Color=_c((.020, .016, .024)))); pulse = .85 + .15 * math.sin(2.2 * a)
            for x, y, wide, tone, strong in ((.5, .515 * r, .62, (.62, .05, .09), .62), (.16, .80 * r, .50, (.36, .12, .60), .40), (.88, .20 * r, .42, (.36, .12, .60), .30)): canvas.drawRect(whole, skia.Paint(Shader=skia.GradientShader.MakeRadial((x, y), wide, [_c(tone, strong * pulse), _c(tone, 0)])))
            text = piece['ghost']; em = min(.98 / max(.2, s.width(text, 'cond', 0)), .95); high = s.cap('cond') * em; _print(canvas, text, .5, .515 * r + high / 2, em, (1, 1, 1), font='cond', track=0, alpha=.085 * s.clamp(a / .4))
            k = 1 + .55 * (1 - s.far_out(a / .75)) + .010 * a; image = s._image(piece['file']); side = .44 / max(image.width(), image.height()); w, h = image.width() * side, image.height() * side; canvas.save(); canvas.translate(.5, .515 * r + .006 * math.sin(1.7 * a)); canvas.scale(k, k); canvas.drawImageRect(image, skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), _smooth(), skia.Paint(AntiAlias=True, Alphaf=s.clamp(a / .14))); b = t - piece['frame']
            if b > 0:
                g = 1 + .16 * (1 - s.far_out(b / .30)); w, h = (w + .05) * g, (h + .05) * g; on = s.clamp(b / .08); canvas.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), skia.Paint(Color=_c((1, 1, 1), .85 * on), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0028, PathEffect=skia.DashPathEffect.Make([.016, .011], .03 * b)))
                for x in (-1, 0, 1):
                    for y in (-1, 0, 1):
                        if x or y: box = skia.Rect.MakeXYWH(x * w / 2 - .0085, y * h / 2 - .0085, .017, .017); canvas.drawRect(box, skia.Paint(Color=_c((1, 1, 1), on), AntiAlias=True)); canvas.drawRect(box, skia.Paint(Color=_c(RED, on), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0026))
            canvas.restore()
        if a < .30: canvas.restore()
    canvas.scale(1 / W, 1 / W)
    for w in piece['told']: s.draw_word(canvas, w, t, (1, .5, r / 2), size, 0)
    canvas.restore()


PIECES = {'cast_slit': draw_slit, 'cast_track': draw_track, 'cast_orbit': draw_orbit}
