"""The pieces only Neon Wall has: square pixels, the glass pill, the glowing bar, stars, white squares. Same call as the others in space.DRAW."""
import math, random
from . import space as s


def _glow(canvas, path, hue, wide, alpha):
    import skia
    canvas.drawPath(path, skia.Paint(Color=s._colour(hue, alpha), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, wide)))


def draw_pixels(canvas, piece, t, view, size, focus):
    """run: squares hurry over the wall ahead of the letters. ring: a ring of squares opens behind the pill. type: squares hurry ahead of typed letters."""
    import skia
    a = t - piece['start']
    if a < 0 or t >= piece['end']: return
    m = s._plane(piece, view, size)
    if m is None: return
    x0, y0, x1, y1 = piece['box']; hue, mode = piece['hue'], piece['mode']; tick = int(t * 30); cells = []
    if mode == 'run':
        g = .024; front = x0 + (x1 - x0 + .30) * s.clamp(a / .42) - .02; low = y1 - .30 * (y1 - y0)
        for i in range(int((x1 - x0 + .1) / g)):
            x = x0 + i * g; near = (front - x) / .30
            if not -.35 < near < 1: continue
            for j in range(-2, 6):
                if random.Random(i * 91 + j * 17 + tick // 2 * 7).random() < .50 * (1 - max(0, near)) * (1 - abs(j - 1.5) / 6): cells.append((x, low + j * g, .95 * (1 - max(0, near) ** 2)))
        fade = 1
    elif mode == 'ring':
        g = .028; full = x1; radius = full * s.out(a / 1.0); fade = 1 - s.smooth((a - .55) / .55); n = int(full / g) + 2
        if fade <= 0: return
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                q = math.hypot(i, j) * g; near = abs(q - radius) / g
                if near < 1.25: cells.append((i * g, j * g, (1 if near < .7 else .45) * (.45 + .55 * random.Random(i * 53 + j * 131 + tick // 3).random())))
        for i in range(9):                                                      # a few sparks are thrown out
            dice = random.Random(i + 5); q = dice.uniform(0, 6.283); far = dice.uniform(.10, .42) * s.out(a / .45); cells.append((round(far * math.cos(q) / g) * g, round((far * math.sin(q) * .9 + .22 * a * a) / g) * g, 1 - s.clamp(a / .7)))
    else:
        g = .016; fade = 1; now = next(((w0, w1, n) for n, (w0, w1) in reversed(list(enumerate(piece['told']))) if t >= w0 - .06), None)
        if now is None: return
        total = len(piece['told']); front = x0 + (x1 - x0) * (now[2] + s.clamp((t - now[0]) / max(.1, now[1] - now[0]))) / total; life = 1 - s.clamp((t - piece['told'][-1][1]) / .25); long = min(.20, x1 - front + .03)
        for i in range(max(0, int(long / g))):
            for j in range(-1, int((y1 - y0) / g) + 1):
                if random.Random(i * 31 + j * 77 + tick // 2 * 13).random() < .48 * life * (1 - .5 * abs(j * g / max(.01, y1 - y0) - .5)): cells.append((front + .01 + i * g, y0 + j * g, .9 * life))
    if not cells: return
    canvas.save(); canvas.concat(m); every = skia.Path(); [every.addRect(skia.Rect.MakeXYWH(x, y, g, g)) for x, y, alpha in cells if alpha > .2]; _glow(canvas, every, hue, .030, .55 * fade)
    for x, y, alpha in cells: canvas.drawRect(skia.Rect.MakeXYWH(x, y, g * 1.01, g * 1.01), skia.Paint(Color=s._colour(hue, alpha * fade)))
    canvas.restore()


def draw_pill(canvas, piece, t, view, size, focus):
    """Dark glass: arrives as a white blur, gets sharp, the round button is pressed once."""
    import skia
    a = t - piece['start']
    if a < 0 or t >= piece['end']: return
    m = s._plane(piece, view, size)
    if m is None: return
    w, h = piece['box']; k = 1 + .10 * (1 - s.far_out(a / .30)); young = 1 - s.smooth((a - .03) / .13); box = skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2, h / 2); r = .30 * h; canvas.save(); canvas.concat(m); canvas.scale(k, k); shown = min(1, a / .04)
    whole = skia.Path(); whole.addRoundRect(box, r, r); canvas.save(); canvas.translate(0, .02); _glow(canvas, whole, (0, 0, 0), .030, .55 * shown); canvas.restore()
    paint = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(-w / 2, -h / 2), (w / 2, h / 2)], [s._colour((.40, .42, .43)), s._colour((.27, .28, .29)), s._colour((.36, .38, .39))], [0, .55, 1])); paint.setAlphaf(.93 * shown); canvas.drawPath(whole, paint)
    canvas.drawPath(whole, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0035, Shader=skia.GradientShader.MakeLinear([(0, -h / 2), (0, h / 2)], [s._colour((1, 1, 1), .75 * shown), s._colour((1, 1, 1), .12 * shown), s._colour((1, 1, 1), .28 * shown)], [0, .4, 1])))
    if piece.get('icon'):
        picture = s._image(piece['icon']); side = min(.66 * h, .17 * w); left = -w / 2 + .04 * w; spot = skia.Rect.MakeXYWH(left, -side / 2, side, side); canvas.save(); canvas.clipRRect(skia.RRect.MakeRectXY(spot, .22 * side, .22 * side), skia.ClipOp.kIntersect, True)
        paint = skia.Paint(AntiAlias=True); paint.setAlphaf(shown); canvas.drawImageRect(picture, spot, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), paint); canvas.restore()
    push = t - piece['press']; q = math.exp(-((push - .07) / .06) ** 2) if push > -.2 else 0; x, R = w / 2 - .50 * h, .29 * h * (1 - .14 * q); hue = piece['hue']; ink = (1, 1, 1) if hue[1] < .5 else (.08, .09, 0)
    dot = skia.Path(); dot.addCircle(x, 0, R); _glow(canvas, dot, hue, .02, .55 * shown); canvas.drawPath(dot, skia.Paint(Color=s._colour(hue, shown), AntiAlias=True)); arrow = skia.Path(); arrow.moveTo(x - .42 * R, 0); arrow.lineTo(x + .42 * R, 0); arrow.moveTo(x + .08 * R, -.36 * R); arrow.lineTo(x + .44 * R, 0); arrow.lineTo(x + .08 * R, .36 * R)
    canvas.drawPath(arrow, skia.Paint(Color=s._colour(ink, shown), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.17 * R, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join))
    if 0 < push < .4: canvas.drawCircle(x, 0, R * (.5 + 1.5 * s.out(push / .4)), skia.Paint(Color=s._colour((1, 1, 1), .55 * (1 - push / .4)), AntiAlias=True))
    if young > 0: _glow(canvas, whole, (1, 1, 1), .045, .8 * young); canvas.drawPath(whole, skia.Paint(Color=s._colour((1, 1, 1), .92 * young), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .012)))
    canvas.restore()


def draw_bar(canvas, piece, t, view, size, focus):
    import skia
    a = t - piece['start']
    if a < 0 or t >= piece['end']: return
    m = s._plane(piece, view, size)
    if m is None: return
    w, h = piece['box']; h *= s.back(a / .22) * .85 + .15; path = skia.Path(); path.addRoundRect(skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2, h / 2), w / 2, w / 2); canvas.save(); canvas.concat(m)
    if piece.get('long'):                                                      # a soft shade under the line, so that it also reads on a white shirt
        shade = skia.Path(); shade.addRoundRect(skia.Rect.MakeLTRB(-.01, -.46 * h, piece['long'] + .02, .46 * h), .4 * h, .4 * h); canvas.save(); _glow(canvas, shade, (0, 0, 0), .026, .50 * min(1, a / .15)); canvas.restore()
    _glow(canvas, path, piece['hue'], .060, .60); _glow(canvas, path, piece['hue'], .018, .9); canvas.drawPath(path, skia.Paint(Color=s._colour(piece['hue']), AntiAlias=True)); canvas.drawPath(path, skia.Paint(Color=s._colour((1, 1, 1), .30), AntiAlias=True)); canvas.restore()


def draw_stars(canvas, piece, t, view, size, focus):
    """Four-pointed stars that open, turn a little and twinkle in the dark beside him, in a haze of the same colour."""
    import skia
    a = t - piece['start']
    if a < 0 or t >= piece['end']: return
    m = s._plane(piece, view, size)
    if m is None: return
    x0, y0, x1, y1 = piece['box']; w, h = x1 - x0, y1 - y0; hue = piece['hue']; canvas.save(); canvas.concat(m); cx, cy = x0 + .5 * w, y0 + .60 * h; r = .62 * max(w, h); p = s.smooth(a / .9)
    canvas.drawRect(skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy + r), skia.Paint(Shader=skia.GradientShader.MakeRadial((cx, cy), r, [s._colour(hue, .34 * p), s._colour(hue, .13 * p), s._colour(hue, 0)], [0, .45, 1])))
    for i, (u, v, big) in enumerate(((.70, .10, .8), (.12, .74, 1.7), (.88, .30, .5), (.80, .66, .7), (.42, .90, .8), (.95, .84, .45), (.20, .22, .4), (.62, .80, .4), (.90, .98, .6))):
        b = a - .16 * i
        if b < 0: continue
        k = s.back(b / .30) * (.72 + .28 * math.sin(5.1 * b + 2 * i)); long = .036 * w / .30 * big * k; x, y = x0 + u * w, y0 + v * h - .012 * b
        if long <= .001: continue
        canvas.save(); canvas.translate(x, y); canvas.rotate(12 * math.sin(.9 * b + i)); star = skia.Path()
        for n in range(8): q = math.pi * n / 4; far = long if n % 2 == 0 else .11 * long; (star.lineTo if n else star.moveTo)(far * math.sin(q), -far * math.cos(q))
        star.close(); _glow(canvas, star, hue, .30 * long, .8); canvas.drawCircle(0, 0, .30 * long, skia.Paint(Color=s._colour(hue, .55), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .22 * long))); canvas.drawPath(star, skia.Paint(Color=s._colour(tuple(.45 + .55 * c for c in hue)), AntiAlias=True)); canvas.restore()
    canvas.restore()


def draw_squares(canvas, piece, t, view, size, focus):
    """White squares jump over the frame, denser and denser, then it is white: the cut comes out of it."""
    import skia
    a, left, (W, H) = t - piece['start'], piece['end'] - t, size
    if a < 0 or left <= 0: return
    if left < .067: canvas.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.ColorWHITE)); return
    tick = int(a * 15)
    for n in range(1 + (tick % 3 == 1) + (left < .3)):
        dice = random.Random(tick * 7 + n * 3 + 1); w = dice.uniform(.28, .40) * W; x = dice.choice((-.12, .02, .30, .66, .78)) * W; y = dice.choice((.02, .06, .70, .78, .84)) * H          # above or below the face
        canvas.drawRect(skia.Rect.MakeXYWH(x, y, w, w * dice.uniform(.85, 1.1)), skia.Paint(Color=s._colour((1, 1, 1), 1 if (tick + n) % 3 else .35)))


PIECES = {'pixels': draw_pixels, 'pill': draw_pill, 'bar': draw_bar, 'stars': draw_stars, 'squares': draw_squares}


def _light(p):
    import numpy as np
    return p @ np.array([.3, .59, .11], np.float32)


def room(picture, kind='', amount=0):
    """bad: a close-up without colour, the wall nearly black. dark: nearly black, colours stay. else the filmed room, darker and a little warmer."""
    import numpy as np
    p = picture.astype(np.float32) / 255; base = p ** 1.25 * np.array([.62, .56, .52], np.float32)
    if kind == 'flash': return np.clip(base * 153 + 62, 0, 255)
    if kind: low = _light(p)[..., None] ** 1.5 * .16; other = np.repeat(low, 3, -1) if kind == 'bad' else p ** 1.5 * .20; base = base * (1 - amount) + other * amount
    return np.clip(base * 255, 0, 255)


def person(picture, kind='', amount=0):
    import numpy as np
    p = picture.astype(np.float32) / 255; base = p ** 1.12 * np.array([1.0, .97, .93], np.float32)
    if kind == 'bad': base = base * (1 - amount) + (_light(p) ** 1.12)[..., None] * .96 * amount
    return np.clip(base * 255, 0, 255)
