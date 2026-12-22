"""Pieces of Clean White: the white and black pages, pictures as panels, piles and screens, cubes, the dusk behind the speaker, the red bar."""
import math
from functools import lru_cache
from . import space as s

INK, SHEET, BLUE, RED = (.03, .03, .035), (.985, .985, .985), (.10, .46, .93), (.93, .03, .07)


def draw_dusk(canvas, piece, t, view, size, focus):
    """The upper part of the room sinks into black behind him, so that a red word can glow there."""
    import skia
    a = t - piece['start']; q = s.clamp(a / .30); W, H = size
    if a >= 0: canvas.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, .62 * H)], [s._colour((0, 0, 0), .97 * q), s._colour((0, 0, 0), .88 * q), s._colour((0, 0, 0), 0)], [0, .48, 1])))


def draw_bar(canvas, piece, t, view, size, focus):
    """A red bar runs in from the left under the word."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size) if 0 <= a and t < piece['end'] else None
    if m is None: return
    wide, high = piece['box']; p = s.far_out(a / .30); canvas.save(); canvas.concat(m); box = skia.Rect.MakeLTRB(0, -high, wide * p, 0)
    canvas.drawRect(box, skia.Paint(Color=s._colour(RED, .5), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .014))); canvas.drawRect(box, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, 0), (wide, 0)], [s._colour((.74, .0, .04)), s._colour(RED), s._colour((1, .16, .16))]))); canvas.restore()


@lru_cache(maxsize=24)
def two_tone(file):
    """A photo as a flat drawing in few colours: navy shadows, violet, lavender; warm parts orange."""
    import numpy as np, skia
    from PIL import Image, ImageFilter, ImageOps
    image = Image.open(file).convert('RGB'); k = 1100 / max(image.size); image = image.resize((round(image.width * k), round(image.height * k)), Image.LANCZOS); flat = image.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.0)); p = np.asarray(flat, np.float32) / 255; grey = flat.convert('L')
    light = (.55 * np.asarray(ImageOps.equalize(grey), np.float32) + .45 * np.asarray(ImageOps.autocontrast(grey, cutoff=2), np.float32)) / 255; warmth = p[..., 0] - p[..., 2]; warm = (warmth > max(.14, float(np.percentile(warmth, 82)))) & (light > .30) & (light < .85)          # only the warmest parts, never the whole picture
    steps = ((.20, (.095, .065, .40)), (.36, (.235, .155, .60)), (.52, (.52, .36, .77)), (.74, (.765, .590, .870)), (9, (.915, .825, .955))); done = np.full_like(p, 0); low = -9
    for high, tone in steps: done[(light >= low) & (light < high)] = tone; low = high
    done[warm] = np.where(light[warm][:, None] > .5, np.array((.955, .440, .185)), np.array((.72, .22, .20))); near, far = (np.asarray(grey.filter(ImageFilter.GaussianBlur(r)), np.float32) for r in (1.3, 4.5)); ink = np.clip((far - near - 5) / 7, 0, 1)[..., None]; done = done * (1 - ink) + np.array((.075, .05, .33)) * ink          # drawn lines along the edges
    image = Image.fromarray((done * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)); a = np.dstack([np.asarray(image), np.full((image.height, image.width), 255, np.uint8)]); return s.picture_of(a)


@lru_cache(maxsize=24)
def pixels(file, n=30):
    """An icon of large grey pixels, as from an old desktop."""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(file).convert('RGBA').resize((n, n), Image.LANCZOS), np.float32); light = a[..., :3] @ np.array([.3, .59, .11]); inside = a[..., 3] > 110; low, high = np.percentile(light[inside], (4, 96)) if inside.any() else (0, 255)
    grey = 40 + 215 * (np.round(np.clip((light - low) / max(1, high - low), 0, 1) * 4) / 4); done = np.dstack([grey, grey, grey, inside * 255]).astype(np.uint8); done[~inside] = 0; return s.picture_of(done.copy())


def _fill(canvas, picture, box, zoom=1):
    """The picture covers the box, cut at its edges."""
    import skia
    k = max(box.width() / picture.width(), box.height() / picture.height()) * zoom; w, h = picture.width() * k, picture.height() * k
    canvas.drawImageRect(picture, skia.Rect.MakeXYWH(box.centerX() - w / 2, box.centerY() - h / 2, w, h), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True))


EDGES = {1: [(.68, .36)], 2: [(.68, .36), (1.3, 1.02)], 3: [(.46, .20), (.60, .84), (1.3, 1.02)]}          # lower edge of every panel at the left and the right side of the page


def _panels(canvas, piece, t, a, ratio):
    import skia
    files = piece.get('old', []) + piece['files'][:1]; n = len(files); q = s.far_out(a / .40); before = EDGES.get(n - 1, []); now = []
    for k, (l, r) in enumerate(EDGES[n]):
        bl, br = before[k] if k < len(before) else (l + (.75 if n > 1 else -.75), r + (.75 if n > 1 else -.75)); now.append((bl + (l - bl) * q, br + (r - br) * q))
    top = (-.1, -.1); line = skia.Paint(Color=s._colour(INK), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.013); shape = skia.Path()
    for file, (l, r) in zip(files, now):
        path = skia.Path(); path.moveTo(-.02, top[0] * ratio); path.lineTo(1.02, top[1] * ratio); path.lineTo(1.02, r * ratio); path.lineTo(-.02, l * ratio); path.close(); high, low = max(0, min(top)) * ratio, min(1, max(l, r)) * ratio
        canvas.save(); canvas.clipPath(path, skia.ClipOp.kIntersect, True); _fill(canvas, two_tone(file), skia.Rect.MakeLTRB(-.02, high, 1.02, max(low, high + .1)), 1.03 + .02 * a); canvas.restore(); canvas.drawLine(-.02, l * ratio, 1.02, r * ratio, line); shape.addPath(path); top = (l, r)
    return shape


def _pile(canvas, piece, t, a, ratio):
    """One screen after the other falls on the pile, turned a little; at the end the pile flies up."""
    import skia
    files = piece['files']; drops = piece['drops']; drops = drops + [drops[-1] + .22 * (k + 1) for k in range(max(0, len(files) + 1 - len(drops)))]; away = .9 * s.clamp((t - piece['end'] + .16) / .16) ** 2; canvas.save(); canvas.translate(.485, (.455 - away) * ratio)
    for k, at in enumerate(drops):
        b = t - at
        if b < 0: continue
        picture = s._image(files[k % len(files)]); shape = picture.height() / picture.width(); wide = min(.76, .78 / shape); q = s.far_out(b / .26); canvas.save(); canvas.translate(.012 * ((k * 7) % 5 - 2), .016 * ((k * 5) % 7 - 3)); canvas.rotate(((-7, 6, -2, 9, -10, 3)[k % 6]) * (1 + 1.5 * (1 - q))); canvas.scale(1.5 - .5 * q, 1.5 - .5 * q)
        box = skia.Rect.MakeXYWH(-wide / 2, -wide * shape / 2, wide, wide * shape); canvas.drawRoundRect(box.makeOffset(0, .012), .03, .03, skia.Paint(Color=s._colour((0, 0, 0), .30 * q), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .016)))
        clip = skia.Path(); clip.addRoundRect(box, .03, .03); canvas.clipPath(clip, skia.ClipOp.kIntersect, True); paint = skia.Paint(AntiAlias=True); paint.setAlphaf(s.clamp(b / .05)); canvas.drawRect(box, skia.Paint(Color=s._colour((.10, .10, .12), s.clamp(b / .05)))); canvas.drawImageRect(picture, box, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), paint); canvas.restore()
    canvas.restore()


def _laptop(canvas, piece, t, a, ratio):
    """An open laptop comes up from below; a picture or the headline is on its screen."""
    import skia
    q = s.back(a / .42); canvas.translate(0, .9 * (1 - q)); w, h = .70, .455; x, y = .485 - w / 2, .315 * ratio; fill = lambda tone: skia.Paint(Color=s._colour(tone), AntiAlias=True)
    canvas.drawOval(skia.Rect.MakeXYWH(x - .06, y + h + .115, w + .12, .05), skia.Paint(Color=s._colour((0, 0, 0), .28), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .02))); canvas.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), .028, .028, fill((.035, .035, .04))); inner = skia.Rect.MakeXYWH(x + .018, y + .020, w - .036, h - .044)
    canvas.save(); canvas.clipRect(inner); canvas.drawRect(inner, fill((.955, .960, .0) if not piece['files'] else (.10, .10, .12)))
    if piece['files']:
        picture = s._image(piece['files'][0]); shape = picture.height() / picture.width()
        if shape < .85: _fill(canvas, picture, inner, 1.0 + .03 * a)
        else: k = inner.height() / picture.height(); canvas.drawImageRect(picture, skia.Rect.MakeXYWH(inner.centerX() - picture.width() * k / 2, inner.top(), picture.width() * k, inner.height()), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True))
    canvas.restore(); canvas.drawRoundRect(skia.Rect.MakeXYWH(.485 - .05, y + .014, .10, .018), .008, .008, fill((.035, .035, .04))); top = y + h; body = skia.Path(); body.moveTo(x + .005, top); body.lineTo(x + w - .005, top); body.lineTo(x + w + .055, top + .125); body.lineTo(x - .055, top + .125); body.close()
    canvas.drawPath(body, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, top), (0, top + .125)], [s._colour((.36, .36, .39)), s._colour((.52, .52, .55))]))); canvas.drawRoundRect(skia.Rect.MakeXYWH(x - .055, top + .120, w + .11, .018), .009, .009, fill((.30, .30, .33)))
    for j in range(4):                                                          # keys, wider towards the viewer
        v = top + .010 + .016 * j; k = 1 + .145 * (v - top) / .125
        for i in range(13): c = .485 + (i - 6) * .0470 * k; canvas.drawRoundRect(skia.Rect.MakeXYWH(c - .0205 * k, v, .041 * k, .0125), .003, .003, fill((.10, .10, .115)))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(.485 - .10, top + .080, .20, .034), .005, .005, fill((.44, .44, .47)))


def _cube(canvas, x, y, r, tones, edge, wide):
    """A cube seen from above one corner."""
    import skia
    p = [(x + r * math.sin(math.radians(60 * k)), y - r * math.cos(math.radians(60 * k))) for k in range(6)]; middle = (x, y)
    for face, tone in (((p[0], p[1], middle, p[5]), tones[0]), ((p[1], p[2], p[3], middle), tones[1]), ((p[5], middle, p[3], p[4]), tones[2])):
        path = skia.Path(); path.addPoly([skia.Point(*v) for v in face], True); canvas.drawPath(path, skia.Paint(Color=s._colour(tone), AntiAlias=True)); canvas.drawPath(path, skia.Paint(Color=s._colour(*edge), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=wide, StrokeJoin=skia.Paint.kRound_Join))


def _cubes(canvas, piece, t, a, ratio):
    """Dark cubes in the dark, lights run from them to the violet one in the middle with the logo on it."""
    import skia
    from .cards import mark
    cx, cy = .485, .475 * ratio; dim = lambda k: tuple(k * v for v in (.115, .115, .13)); dots = skia.Paint(Color=s._colour((1, 1, 1)), AntiAlias=True)
    for n, (dx, dy, r, k) in enumerate(((-.30, -.20, .088, 1), (.30, -.20, .088, 1), (-.33, .13, .088, .9), (.33, .13, .088, .9), (-.17, .36, .062, .6), (.17, .36, .062, .6), (-.36, .44, .046, .4), (.36, .44, .046, .4))):
        q = s.back((a - .04 * n) / .30) if a > .04 * n else 0
        if q <= 0: continue
        x, y = cx + dx, cy + dy + .008 * math.sin(2 * a + n); canvas.drawLine(x, y, cx, cy, skia.Paint(Color=s._colour((.34, .32, .42), .5 * k), AntiAlias=True, StrokeWidth=.0022)); u = (.9 * a + .37 * n) % 1; canvas.drawCircle(x + (cx - x) * u, y + (cy - y) * u, .0060, dots); _cube(canvas, x, y, r * q, (dim(1.5 * k), dim(.8 * k), dim(1.1 * k)), ((.62, .62, .68), .55 * k), .0024)
    q = max(.05, s.back(a / .36)); r = .172 * q; canvas.drawCircle(cx, cy, 2.1 * r, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((cx, cy), 2.1 * r, [s._colour((.36, .16, 1), .55), s._colour((.36, .16, 1), 0)]))); _cube(canvas, cx, cy, r, ((.46, .26, 1), (.27, .08, .86), (.35, .14, .97)), ((.78, .72, 1), 1), .0036)
    if piece['files']:
        file = piece['files'][0]; picture = mark(piece['logo']) if piece.get('logo') else s._image(file); k = 1.02 * r / max(picture.width(), picture.height()); canvas.drawImageRect(picture, skia.Rect.MakeXYWH(cx - picture.width() * k / 2, cy - picture.height() * k / 2, picture.width() * k, picture.height() * k), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True))


def _dates(canvas, piece, t, a, ratio):
    """A page of a calendar, tilted as in the reel; one day is ringed by hand."""
    import skia
    canvas.save(); canvas.translate(.5, ratio / 2); canvas.rotate(-13); canvas.translate(-.04 * a, 0); line = skia.Paint(Color=s._colour((.60, .78, .42)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0035); step = .30
    for k in range(-5, 6): canvas.drawLine(k * step + .10, -1.6, k * step + .10, 1.6, line); canvas.drawLine(-1.6, k * step + .05, 1.6, k * step + .05, line)
    for j in range(-4, 4):
        for i in range(-3, 3):
            day = (14 + i + 7 * j) % 30 + 1; text = str(day); x = i * step + .13; em = .044
            for outline, _, wide in s.shape(text, 'thin'): canvas.save(); canvas.translate(x + wide * em / 2, j * step + .11); canvas.scale(em, em); canvas.drawPath(outline, skia.Paint(Color=s._colour(INK), AntiAlias=True)); canvas.restore(); x += wide * em
    b = t - piece['mark'] - .1
    if b > 0: canvas.drawArc(skia.Rect.MakeXYWH(.095, -.245, .145, .095), -60, 400 * s.out(b / .35), False, skia.Paint(Color=s._colour((.25, .36, .95)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.007, StrokeCap=skia.Paint.kRound_Cap))
    canvas.restore()


def draw_float(canvas, piece, t, view, size, focus):
    """The thing he talks about: it comes in turning and floats beside the words."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size) if 0 <= a and t < piece['end'] else None
    if m is None: return
    picture = s._image(piece['file']); q = max(.03, s.back(a / .34)); r = piece['size'] / 2 * q; canvas.save(); canvas.concat(m); canvas.translate(0, .010 * math.sin(2.6 * a)); canvas.rotate(-60 * (1 - s.far_out(a / .45)) + 9 * math.sin(1.9 * a))
    canvas.drawImageRect(picture, skia.Rect.MakeLTRB(-r, -r, r, r), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True, ImageFilter=skia.ImageFilters.DropShadow(.006, .014, .014, .014, s._colour((0, 0, 0), .55)))); canvas.restore()


def draw_search(canvas, piece, t, view, size, focus):
    """A white search bar; the word is typed into it, then the round button is pressed."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size) if 0 <= a and t < piece['end'] else None
    if m is None: return
    w, h = piece['box']; w *= .3 + .7 * s.far_out(a / .30); em = piece['em']; canvas.save(); canvas.concat(m); box = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h); canvas.drawRoundRect(box.makeOffset(0, .008), h / 2, h / 2, skia.Paint(Color=s._colour((0, 0, 0), .45), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .014))); canvas.drawRoundRect(box, h / 2, h / 2, skia.Paint(Color=s._colour((1, 1, 1)), AntiAlias=True))
    b = t - piece['tell']; many = 0 if b < 0 else min(len(piece['text']), int(b / .035) + 1); x = -w / 2 + .62 * h
    for outline, _, wide in s.shape(piece['text'][:many], 'bold') if many else (): canvas.save(); canvas.translate(x + wide * em / 2, .35 * em); canvas.scale(em, em); canvas.drawPath(outline, skia.Paint(Color=s._colour(INK), AntiAlias=True)); canvas.restore(); x += (wide - .03) * em
    if int(a * 3) % 2 == 0: canvas.drawRect(skia.Rect.MakeXYWH(x + .006, -.42 * em, .005, .84 * em), skia.Paint(Color=s._colour(INK), AntiAlias=True))
    press = b - .035 * len(piece['text']) - .12; k = .36 * h * (1 - .16 * math.exp(-((press - .05) / .05) ** 2)); cx = w / 2 - .5 * h; canvas.drawCircle(cx, 0, k, skia.Paint(Color=s._colour(INK), AntiAlias=True)); arrow = skia.Path(); arrow.moveTo(cx - .42 * k, .14 * k); arrow.lineTo(cx, -.30 * k); arrow.lineTo(cx + .42 * k, .14 * k); canvas.drawPath(arrow, skia.Paint(Color=s._colour((1, 1, 1)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.16 * k, StrokeCap=skia.Paint.kRound_Cap)); canvas.restore()


def draw_page(canvas, piece, t, footage, size):
    import skia
    W, H = size; ratio = H / W; a = t - piece['start']; mode = piece['mode']; dark = mode in ('giant', 'cubes'); shape = None; ink = skia.Paint(Color=s._colour(INK), AntiAlias=True)
    canvas.save(); canvas.scale(W, W); canvas.clear(s._colour((.0, .0, .0) if dark else SHEET)); view = (1 + .012 * a, .5, ratio / 2)
    if mode == 'grid':                                                          # squares fill the page row after row, bulging a little like a lens; one row makes room for the chief word
        columns, rows = 6, 9; full = max(.25, piece['full'] - piece['start']); shown = columns * rows * s.clamp(a / full)
        for n in range(columns * rows):
            if n > shown: break
            i, j = n % columns, n // columns; u, v = 2 * i / (columns - 1) - 1, 2 * j / (rows - 1) - 1; k = 1 - .07 * (u * u + v * v); x, y = .5 + .36 * u * (1 - .05 * v * v), (.47 + .165 * v * (1 - .07 * u * u)) * ratio; q = min(1, .4 + (shown - n) * .6)
            if piece['hit'] <= t and j == rows // 2 and 0 < i < columns - 1: continue
            canvas.drawRect(skia.Rect.MakeXYWH(x - .026 * k * q, y - .026 * k * q, .052 * k * q, .052 * k * q), ink)
        if t >= piece['hit']:
            p = s.far_out((t - piece['hit']) / .22); wide = piece['pill'] * p; box = skia.Rect.MakeXYWH(.5 - wide / 2, .47 * ratio - .055, wide, .110); canvas.drawRect(box, ink); canvas.drawRect(box, skia.Paint(Color=s._colour(BLUE), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.005))
    elif mode == 'panels' and piece['files']: shape = _panels(canvas, piece, t, a, ratio)
    elif mode == 'full' and piece['files']:                                     # a tall picture over the whole page, darker where the words stand
        from .paper_paint import BEAT
        full = skia.Rect.MakeWH(1, ratio); _fill(canvas, s._image(piece['files'][min(len(piece['files']) - 1, int(a * BEAT))]), full, 1.12 - .08 * s.far_out(a / .5) + .015 * a); canvas.drawRect(full, skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, .18 * ratio), (0, .47 * ratio), (0, .76 * ratio)], [s._colour((0, 0, 0), .12), s._colour((0, 0, 0), .50), s._colour((0, 0, 0), .12)])))
    elif mode == 'pile' and piece['files']: _pile(canvas, piece, t, a, ratio)
    elif mode == 'laptop': canvas.save(); _laptop(canvas, piece, t, a, ratio); canvas.restore()
    elif mode == 'cubes': _cubes(canvas, piece, t, a, ratio)
    elif mode == 'dates': _dates(canvas, piece, t, a, ratio)
    elif mode == 'giant':
        for n, (file, (x, y, k, turn)) in enumerate(zip(piece.get('icons', ()), ((.165, .215, .205, -8), (.800, .290, .175, 10), (.155, .665, .180, 7), (.745, .735, .225, -9)))):
            q = s.back((a - .05 * n) / .28) if a > .05 * n else 0
            if q > 0: canvas.save(); canvas.translate(x, y * ratio + .010 * math.sin(2.2 * a + 2 * n)); canvas.rotate(turn); canvas.drawImageRect(pixels(file), skia.Rect.MakeLTRB(-k * q / 2, -k * q / 2, k * q / 2, k * q / 2), skia.SamplingOptions(skia.FilterMode.kNearest), skia.Paint(AntiAlias=True)); canvas.restore()
    elif mode == 'photo' and piece['files']:                                    # a picture that is just being placed: four black handles at its corners
        from .paper_paint import BEAT
        last = len(piece['files']) - 1; each = piece.get('each', 9); picture = s._image(piece['files'][min(last, int(a * BEAT) if piece.get('film') else int(a / each))]); tallness = picture.height() / picture.width(); wide = min(.78, .72 / tallness); q = 1 + .22 * (1 - s.far_out(a / .35)) - .012 * a; k, h = wide * q, wide * q * tallness; box = skia.Rect.MakeXYWH(.5 - k / 2, .455 * ratio - h / 2, k, h)
        canvas.drawImageRect(picture, box, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True)); gap = .034 * s.far_out(a / .35)
        for x in (box.left() - gap, box.right() + gap):
            for y in (box.top() - gap, box.bottom() + gap): canvas.drawRect(skia.Rect.MakeXYWH(x - .022, y - .022, .044, .044), ink)
    canvas.restore(); lift = piece.get('lift')
    for w in piece['told']:
        if w.get('strip'): continue
        if lift: y = sum(lift[1] * s.far_out((t - at) / .30) for at in lift[0] if t > at); w = {**w, 'spot': (w['spot'][0], w['spot'][1] - y, 0)}
        s.draw_word(canvas, w, t, view, size, 0)
        if shape is not None and len(piece.get('old', ())) == 0:                # beyond the cut the page is white: the same word in black there
            canvas.save(); canvas.save(); canvas.scale(W, W); m = canvas.getTotalMatrix(); canvas.restore(); path = skia.Path(shape); path.transform(m); canvas.clipPath(path, skia.ClipOp.kDifference, True); s.draw_word(canvas, {**w, 'fill': 'soot', 'shade': 0, 'flat': True}, t, view, size, 0); canvas.restore()
    for w in piece['told']:                                                     # small words on a blue strip across the giant one
        if not w.get('strip') or t < w['start']: continue
        wide, high = w['strip']; p = s.far_out((t - w['start']) / .22); m = s._plane(w, view, size); canvas.save(); canvas.concat(m); box = skia.Rect.MakeXYWH(-wide / 2, -.76 * high, wide * p, high); canvas.drawRect(box, skia.Paint(Color=s._colour(BLUE), AntiAlias=True)); canvas.drawRect(box, skia.Paint(Color=s._colour((.45, .75, 1)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.003)); canvas.restore(); s.draw_word(canvas, w, t, view, size, 0)


PIECES = {'dusk': draw_dusk, 'redbar': draw_bar, 'float': draw_float, 'search': draw_search}
