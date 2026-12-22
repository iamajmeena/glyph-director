"""Pieces of Podcast Edit: the slit it opens from, tracking marks round him, a line of light round a word, lilac, hollow and shining letters, the black page with one selected thing, a full picture, his picture out of focus."""
import math, random
from . import space as s
from .ink_paint import _blur, _c, _print, _smooth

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


def draw_track(canvas, piece, t, view, size, focus):
    """Marks as if a computer followed him: points beside him, dashed lines, thin red boxes, small numbers. Nothing lies on his face."""
    import skia
    m = s._plane(piece, view, size); a = t - piece['start']; left = piece['end'] - t
    if m is None or a < 0 or left <= 0: return
    cx, cy, rx, ry = piece['head']; dice = random.Random(piece['seed']); alpha = s.clamp(a / .12) * s.clamp(left / .16); rate = int(a * 12); sway = lambda n: .004 * math.sin(3.1 * a + 2 * n); canvas.save(); canvas.concat(m); points = []
    for n, (dx, dy) in enumerate(((-1.75, -.55), (-1.45, .45), (-2.0, 1.55), (1.60, -.75), (1.85, .35), (1.50, 1.45))): points.append((min(.93, max(.05, cx + dx * rx + sway(n))), cy + (dy + dice.uniform(-.12, .12)) * ry + sway(n + 3)))
    line = skia.Paint(Color=_c((1, 1, 1), .62 * alpha), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0016, PathEffect=skia.DashPathEffect.Make([.010, .008], .02 * a))
    for n, k in ((0, 1), (1, 2), (3, 4), (4, 5)): canvas.drawLine(*points[n], *points[k], line) if a > .10 + .05 * n else None
    for n, (x, y) in enumerate(points):
        if a < .05 * n: continue
        canvas.drawCircle(x, y, .0052, skia.Paint(Color=_c((1, 1, 1), alpha), AntiAlias=True))
        if n in (1, 3): canvas.drawRect(skia.Rect.MakeXYWH(x - .030, y - .030, .060, .060), skia.Paint(Color=_c(RED, alpha), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0026))
        if n in (0, 4): wide = .125; _print(canvas, f'x: {int(x * 1080) + rate % 3} y: {int(y * 1080) - rate % 4}', min(.94 - wide / 2, max(.05 + wide / 2, x)), y - .018, .020, (1, 1, 1), alpha=.85 * alpha)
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
