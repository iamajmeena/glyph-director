"""The full-screen scenes of Paper Story: a photo, an old computer with notes, ribbons, a notebook on a cutting mat, a black screen, a swinging frame.
Each scene is one piece {'kind': 'set', 'set': name, 'words': [(text, start, is the key word)], 'files': [...]}; it moves twelve times a second, like paper
moved by hand, and gets grain and soft colour edges at the end. Unit of length: the width of the frame."""
import math, random
from functools import lru_cache
from . import space as s

CREAM, PALE, GREEN, ORANGE, RED, DEEP_RED, INK = (.93, .93, .925), (.84, .87, .55), (.19, .30, .21), (.80, .50, .04), (.85, .015, .015), (.70, .015, .02), (.07, .08, .07)          # measured in the reel
RIBBONS = ((.63, .20, .23), (.66, .41, .06), (.57, .70, .08)); BEAT = 12; FONT, TRACK = 'flare', -.035; SIZE = .72 / s.cap(FONT); WIDE = 1.03 * SIZE          # heavy capitals with flared ends, as high as .72 em


def step(t): return math.floor(t * BEAT + 1e-6) / BEAT


def _p(tone, alpha=1, **more):
    import skia
    return skia.Paint(Color=s._colour(tone, alpha), AntiAlias=True, **more)


def _rect(*sides):
    import skia
    return skia.Rect.MakeLTRB(*sides)


def _blur(amount):
    import skia
    return {'MaskFilter': skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, amount)}


def _fall(stops, a, b):
    import skia
    return {'Shader': skia.GradientShader.MakeLinear([a, b], [s._colour(c[:3], c[3] if len(c) > 3 else 1) for c in stops])}


GAP = .24                                                                # between two words, in em


def long(text): words = text.upper().split(); return sum(s.width(w, FONT, TRACK) for w in words) * WIDE + GAP * max(0, len(words) - 1)


def letters(canvas, text, x, y, em, tone, side=None, rim=None, alpha=1, deep=.035, tick=0):
    """Heavy capitals, every letter cut a little differently. x: middle, y: foot of the line."""
    import skia
    at = -long(text) / 2; dice = random.Random(text); drawn = []
    for outline, _, wide in s.shape(text.upper(), FONT):
        k = 1 + dice.uniform(-.035, .045); m = skia.Matrix(); m.setTranslate((at + wide * WIDE / 2), dice.uniform(-.012, .012)); m.preRotate(dice.uniform(-1.4, 1.4)); m.preScale(WIDE * k, SIZE * k); path = skia.Path(); outline.transform(m, path); drawn.append(path); at += (wide + TRACK) * WIDE
    canvas.save(); canvas.translate(x, y); canvas.scale(em, em); canvas.rotate(.35 * math.sin(2.1 * tick + len(text)))
    if side:
        for n in range(4, 0, -1):
            for path in drawn: canvas.save(); canvas.translate(deep * n / 4, 1.5 * deep * n / 4); canvas.drawPath(path, _p(side, alpha)); canvas.restore()
    if rim:
        for path in drawn: canvas.drawPath(path, _p(rim, alpha, Style=skia.Paint.kStroke_Style, StrokeWidth=.12, StrokeJoin=skia.Paint.kRound_Join))
    for path in drawn: canvas.drawPath(path, _p(tone, alpha, Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=.022, StrokeJoin=skia.Paint.kRound_Join))
    canvas.restore()


def rows_of(words, wide, high=9):
    """Words in rows of about the same length, as large as the box (wide x high) allows; the key word takes a row of its own when it is long. Returns [(em of the row for width `wide`, words)]."""
    total = sum(long(w[0]) + .3 for w in words); best = None
    for count in range(1, min(5, len(words)) + 1):
        rows, row, limit = [], [], total / count * 1.08
        for w in words:
            if row and (long(' '.join(v[0] for v in row + [w])) > limit and len(rows) < count - 1): rows.append(row); row = []
            row.append(w)
        rows.append(row); em = min(wide / long(' '.join(w[0] for w in r)) for r in rows); em = min(em, .205); score = min(em, high / (.9 * len(rows)))
        if not best or score > best[0] * 1.02: best = (score, em, rows)
    _, em, rows = best
    return [(min(em * (1.24 if any(w[2] for w in r) else 1), wide / long(' '.join(w[0] for w in r)), .24), r) for r in rows]


def lay(words, box):
    """[(word, x, foot, em)] in the middle of box = (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box; rows = rows_of(words, x1 - x0, y1 - y0); high = sum(.86 * em for em, _ in rows); k = min(1, (y1 - y0) / high); y = (y0 + y1) / 2 - high * k / 2; out = []
    for em, row in rows:
        em *= k; y += .86 * em; whole = long(' '.join(w[0] for w in row)) * em; x = (x0 + x1) / 2 - whole / 2; gap = GAP * em
        for w in row: half = long(w[0]) * em / 2; out.append((w, x + half, y - .06 * em, em)); x += 2 * half + gap
    return out


def put(canvas, words, box, t, tone=CREAM, key=PALE, side=None, rim=None, after=None, last=0, glow=False):
    """key: colour of the key word; after: colour of the words behind it (`last` = only that many at the end, when there are at least three)."""
    first = next((n for n, w in enumerate(words) if w[2]), len(words)); tail = [w[1] for w in words[first + 1:]]; tail = (tail[-last:] if len(tail) >= 3 else []) if last else tail
    for w, x, y, em in lay(words, box):
        a = t - w[1]
        if a < -.001: continue
        if glow and any(c.isdigit() for c in w[0]) and len(w[0]) > 2: half = long(w[0]) * em / 2; canvas.drawRoundRect(_rect(x - half, y - .62 * em, x + half, y - .06 * em), .2 * em, .2 * em, _p((1, .97, .88), .75 * min(1, a / .2), **_blur(.20 * em)))          # an amount shines
        k = 1 + .13 * math.exp(-a / .055); canvas.save(); canvas.translate(x, y - .3 * em); canvas.scale(k, k); canvas.translate(-x, -y + .3 * em); letters(canvas, w[0], x, y + .05 * em * math.exp(-a / .06), em, key if w[2] else after if after and w[1] in tail else tone, side, rim, .6 if a < .05 else 1, tick=t); canvas.restore()


def cover(canvas, file, box, push=1, shift=(0, 0), alpha=1, paint=None):
    """A picture that fills the box."""
    import skia
    picture = s._image(file); x0, y0, x1, y1 = box; k = max((x1 - x0) / picture.width(), (y1 - y0) / picture.height()) * push; w, h = picture.width() * k, picture.height() * k; x, y = (x0 + x1 - w) / 2 + shift[0], (y0 + y1 - h) / 2 + shift[1]; paint = paint or skia.Paint(AntiAlias=True)
    canvas.save(); canvas.clipRect(skia.Rect.MakeLTRB(*box)); canvas.drawImageRect(picture, skia.Rect.MakeXYWH(x, y, w, h), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), paint); canvas.restore()


@lru_cache(maxsize=32)
def _grey(file):
    import numpy as np
    from PIL import Image
    with Image.open(file) as picture: return np.asarray(picture.convert('L').resize((90, 160)), 'f') / 255


@lru_cache(maxsize=4)
def _shape_of(file):
    """What is bright in a dark picture, as a mask: the words go behind it."""
    import numpy as np, skia
    from PIL import Image, ImageFilter
    with Image.open(file) as picture: light = np.asarray(picture.convert('L').filter(ImageFilter.GaussianBlur(3)), 'f') / 255
    k = np.clip((light - .16) / .10, 0, 1); k = (k * k * (3 - 2 * k) * 255).astype('uint8'); return skia.Image.fromarray(np.ascontiguousarray(np.dstack([k * 0, k * 0, k * 0, k])), colorType=skia.kRGBA_8888_ColorType)


def calm(file, ratio):
    """(box for the words, is it dark there, may they go behind things): the quieter one of the upper and the lower part of a photo."""
    grey = _grey(file); best = None
    for name, a, b in (('top', .15, .40), ('low', .50, .74)):
        part = grey[int(a * 160):int(b * 160), 6:84]; rough = float(abs(part[1:] - part[:-1]).mean() + abs(part[:, 1:] - part[:, :-1]).mean()) + .10 * float(part.std()) + (.012 if name == 'low' else 0)
        if not best or rough < best[0]: best = (rough, name, a, b, min(float(part.mean()), .5 if (part < .3).mean() > .12 else 1), float((part > .2).mean()))          # dark things in a light place: cream words with a shade read on both
    _, name, a, b, light, busy = best; edge = .075 if name == 'top' else .135
    return (edge, a * ratio, 1 - edge, b * ratio), light < .52, light < .20 and busy < .30


def above(file, box, ratio):
    """Words that stand behind a thing end shortly under its upper edge, so that they can still be read."""
    grey = _grey(file); x0, y0, x1, y1 = box
    for n in range(int(y0 / ratio * 160) + 12, int(y1 / ratio * 160)):
        if (grey[n, 14:76] > .2).mean() > .10: return x0, y0, x1, min(y1, n / 160 * ratio + .035)
    return box


def photo(canvas, piece, t, ratio):
    import skia
    a = t - piece['start']; files = piece['files']; file = files[min(len(files) - 1, int(a * BEAT))]; box, dark, behind = calm(files[0], ratio); push = 1.03 + .13 * math.exp(-a / .45) + .008 * a; box = above(files[-1], box, ratio) if behind else box; cover(canvas, file, (0, 0, 1, ratio), push)
    if dark and _grey(files[0])[int(box[1] / ratio * 160):int(box[3] / ratio * 160), 6:84].mean() > .30: canvas.drawRoundRect(skia.Rect.MakeLTRB(0, box[1] + .04, 1, box[3] - .04), .1, .1, _p((0, 0, 0), .55, **_blur(.09)))
    if dark: canvas.drawRect(skia.Rect.MakeWH(1, ratio), skia.Paint(**_fall([(0, 0, 0, .30), (0, 0, 0, .06), (0, 0, 0, .30)], (0, box[1] - .2), (0, box[3] + .2))))
    canvas.saveLayer(); put(canvas, piece['words'], box, t, CREAM if dark else GREEN, RED if piece.get('bad') else CREAM if dark else GREEN, glow=dark, side=(.10, .11, .09) if dark else (.05, .10, .07))
    if behind: _hide(canvas, file, push, ratio)
    canvas.restore()


def _hide(canvas, file, push, ratio):
    import skia
    picture = _shape_of(file); k = max(1 / picture.width(), ratio / picture.height()) * push; w, h = picture.width() * k, picture.height() * k
    canvas.drawImageRect(picture, skia.Rect.MakeXYWH((1 - w) / 2, (ratio - h) / 2, w, h), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(BlendMode=skia.BlendMode.kDstOut))


def note(canvas, text, x, y, size, tone, turned):
    import skia
    canvas.save(); canvas.translate(x, y); canvas.rotate(turned); box = skia.Rect.MakeLTRB(-size / 2, -size / 2, size / 2, size / 2); canvas.drawRect(box.makeOffset(.004, .010), _p((0, 0, 0), .5, **_blur(.010))); canvas.drawRect(box, skia.Paint(AntiAlias=True, **_fall([tuple(.92 * c for c in tone), tone], (0, -size / 2), (0, size / 2))))
    words = text.split()[:2]; em = min(.36 * size, *(.84 * size / max(.2, s.width(w, 'hand')) for w in words)); foot = -.44 * em * (len(words) - 1) + .28 * em
    for n, w in enumerate(words): _plain(canvas, w, 0, foot + .88 * em * n, em, 'hand', (.10, .11, .12))
    canvas.restore()


def _plain(canvas, text, x, y, em, font, tone, track=0):
    at = -s.width(text, font, track) / 2; canvas.save(); canvas.translate(x, y); canvas.scale(em, em)
    for outline, _, wide in s.shape(text, font): canvas.save(); canvas.translate(at + wide / 2, 0); canvas.drawPath(outline, _p(tone)); canvas.restore(); at += wide + track
    canvas.restore()


def screen(canvas, piece, t, ratio):
    """An old computer on a desk; the words, or a real screenshot, stand on its screen, notes with other words of the script stick round it."""
    import skia
    a = t - piece['start']; k = 1.02 + .20 * math.exp(-a / .40) + .010 * a; canvas.drawRect(skia.Rect.MakeWH(1, ratio), skia.Paint(**_fall([(.20, .15, .11), (.42, .34, .26), (.16, .11, .08)], (0, 0), (1, .9)))); canvas.save(); canvas.translate(.5, .80); canvas.scale(k, k); canvas.translate(-.5, -.80); dice = random.Random(3)
    for n in range(16): x, y, w = dice.uniform(-.1, 1), dice.uniform(-.05, .52), dice.uniform(.10, .22); canvas.save(); canvas.rotate(dice.uniform(-3, 3), x, y); canvas.drawRect(skia.Rect.MakeXYWH(x, y, w, w * dice.uniform(.8, 1.3)), _p(dice.choice([(.72, .66, .55), (.55, .49, .40), (.78, .72, .62), (.62, .50, .30)]), .30, **_blur(.022))); canvas.restore()
    canvas.drawRect(skia.Rect.MakeLTRB(-.3, 1.13, 1.3, 2.2), skia.Paint(**_fall([(.34, .21, .12), (.50, .32, .18), (.20, .12, .07)], (0, 1.13), (0, 1.9))))
    for n in range(26): y = 1.14 + .032 * n; canvas.drawLine(-.3, y + .01 * math.sin(n), 1.3, y + .02 * math.sin(2 * n), _p((.16, .09, .05), .35, StrokeWidth=.0022))
    beige, shade = (.80, .75, .63), (.50, .45, .36); canvas.drawOval(skia.Rect.MakeLTRB(.06, 1.17, .94, 1.31), _p((0, 0, 0), .6, **_blur(.03))); canvas.drawRoundRect(skia.Rect.MakeLTRB(.30, 1.10, .70, 1.25), .02, .02, skia.Paint(AntiAlias=True, **_fall([shade, tuple(.7 * c for c in shade)], (0, 1.10), (0, 1.25))))
    body = skia.Rect.MakeLTRB(.085, .42, .915, 1.17); canvas.drawRoundRect(body.makeOffset(0, .02), .03, .03, _p((0, 0, 0), .6, **_blur(.03))); canvas.drawRoundRect(body, .030, .030, skia.Paint(AntiAlias=True, **_fall([(.90, .86, .75), beige, (.62, .57, .46)], (0, .42), (0, 1.17)))); canvas.drawRoundRect(body, .030, .030, _p((1, .98, .90), .5, Style=skia.Paint.kStroke_Style, StrokeWidth=.003))
    canvas.drawRoundRect(skia.Rect.MakeLTRB(.135, .47, .865, 1.045), .025, .025, skia.Paint(AntiAlias=True, **_fall([(.33, .30, .24), (.66, .61, .50)], (0, .47), (0, 1.045)))); glass = skia.Rect.MakeLTRB(.160, .495, .840, 1.02); canvas.save(); canvas.clipRRect(skia.RRect.MakeRectXY(glass, .035, .035), skia.ClipOp.kIntersect, True); canvas.drawRect(glass, skia.Paint(**_fall([(.12, .13, .125), (.065, .07, .068)], (.2, .5), (.8, 1.0))))
    shown = piece['files'][min(len(piece['files']) - 1, int(a * BEAT))] if piece['files'] else None
    if shown: picture = s._image(shown); high = min(.525, .68 * picture.height() / picture.width()); cover(canvas, shown, (.16, .7575 - high / 2, .84, .7575 + high / 2), 1 + .02 * a)
    else: put(canvas, piece['words'], (.20, .53, .80, .985), t, CREAM, RED if piece.get('bad') else PALE, after=ORANGE, last=2)
    canvas.drawRect(glass, skia.Paint(Shader=skia.GradientShader.MakeLinear([(.16, .49), (.62, .92)], [s._colour((1, 1, 1), .13), s._colour((1, 1, 1), .02), s._colour((1, 1, 1), 0)], [0, .4, 1]))); canvas.restore(); canvas.drawCircle(.80, 1.105, .012, _p((.35, .62, .22))); canvas.drawRoundRect(skia.Rect.MakeLTRB(.62, 1.095, .74, 1.115), .006, .006, _p(shade))
    canvas.drawRoundRect(skia.Rect.MakeLTRB(.10, 1.31, .90, 1.55), .02, .02, _p((0, 0, 0), .5, **_blur(.02))); canvas.drawRoundRect(skia.Rect.MakeLTRB(.10, 1.29, .90, 1.53), .018, .018, skia.Paint(AntiAlias=True, **_fall([beige, shade], (0, 1.29), (0, 1.55))))
    for j in range(4):
        for i in range(13): canvas.drawRoundRect(skia.Rect.MakeXYWH(.122 + .0585 * i, 1.308 + .052 * j, .050, .042), .006, .006, _p((.88, .84, .74) if (i + j) % 5 else (.60, .56, .47)))
    places = ((.108, .64, -5), (.892, .59, 4), (.104, .85, 3), (.896, .82, -4), (.125, 1.09, 5), (.880, 1.06, -3)); tones = ((.95, .85, .22), (.40, .78, .80), (.45, .80, .82), (.94, .84, .25), (.93, .84, .20), (.95, .28, .60))
    for n, (text, (x, y, q), tone) in enumerate(zip(piece.get('notes', ()), places, tones)):
        if a > .06 * n: note(canvas, text, x, y, .135, tone, q + .8 * math.sin(2 * t + n))
    canvas.restore()
    if shown: put(canvas, piece['words'], (.09, .20 * ratio * .78, .91, .395), t, CREAM, PALE, side=(.12, .10, .08))


def ribbon(canvas, piece, t, ratio):
    """Up to three ribbons cross a dark sheet; every one carries some words along its curve."""
    import skia
    canvas.drawRect(skia.Rect.MakeWH(1, ratio), _p((.115, .115, .112))); words = piece['words']; count = min(3, len(words)); share = [words[round(i * len(words) / count):round((i + 1) * len(words) / count)] for i in range(count)]
    curves = (((-.25, 1.24), (.10, .68), (1.25, .56)), ((-.25, .36), (.95, .30), (1.25, 1.20)), ((-.25, 1.48), (.62, 1.44), (1.25, .84)))
    for n, row in enumerate(share):
        a = t - row[0][1] + .10
        if a <= 0: continue
        p0, p1, p2 = curves[2 * n if count == 2 else n]; run = [((1 - q) ** 2 * p0[0] + 2 * (1 - q) * q * p1[0] + q * q * p2[0], (1 - q) ** 2 * p0[1] + 2 * (1 - q) * q * p1[1] + q * q * p2[1]) for q in (i / 120 for i in range(121))]
        far = [0]; [far.append(far[-1] + math.hypot(u[0] - v[0], u[1] - v[1])) for v, u in zip(run, run[1:])]; whole = far[-1]; head = whole * s.far_out(a / .62)
        def at(d):
            d = min(max(0, d), whole - 1e-4); i = next(i for i, f in enumerate(far) if f > d) - 1; q = (d - far[i]) / (far[i + 1] - far[i]); return run[i][0] + (run[i + 1][0] - run[i][0]) * q, run[i][1] + (run[i + 1][1] - run[i][1]) * q, math.degrees(math.atan2(run[i + 1][1] - run[i][1], run[i + 1][0] - run[i][0]))
        path = skia.Path(); path.moveTo(*run[0]); [path.lineTo(*at(head * i / 60)[:2]) for i in range(1, 61)]; pen = dict(Style=skia.Paint.kStroke_Style, StrokeWidth=.215, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
        canvas.save(); canvas.translate(.006, .016); canvas.drawPath(path, _p((0, 0, 0), .55, **pen, **_blur(.016))); canvas.restore(); canvas.drawPath(path, _p(RIBBONS[n], **pen))
        text = ' '.join(w[0] for w in row).upper(); em = min(.125, (.56 if count == 3 and n == 0 else .78) / long(text)); d = whole * ((.45, .42, .46)[n] if count == 3 else (.50, .47)[n]) - (whole - head) * .85 - long(text) * em / 2 + .012 * a; place = 0          # the line rides on the ribbon and comes to rest in the middle of the frame
        for w in row:
            for outline, _, wide in s.shape(w[0].upper(), FONT):
                if 0 < d < head: x, y, q = at(d + wide * WIDE * em / 2); canvas.save(); canvas.translate(x, y); canvas.rotate(q); canvas.scale(em * WIDE, em * SIZE); canvas.translate(0, .5 * s.cap(FONT)); canvas.drawPath(outline, _p(CREAM if t >= w[1] - .02 else RIBBONS[n], 1 if t >= w[1] - .02 else 0)); canvas.restore()
                d += (wide + TRACK) * WIDE * em
            d += (GAP - TRACK * WIDE) * em


def sheet(canvas, piece, t, ratio):
    """A page of a notebook lands on a green cutting mat; the words lie on torn green paper."""
    import skia
    a = t - piece['start']; canvas.drawRect(skia.Rect.MakeWH(1, ratio), _p((.10, .47, .27)))
    for n in range(-1, 24): canvas.drawLine(.0535 * n, 0, .0535 * n, ratio, _p((.72, .88, .62), .75, StrokeWidth=.0024)); canvas.drawLine(0, .0535 * 2 * n / 2, 1, .0535 * n, _p((.72, .88, .62), .75, StrokeWidth=.0024))
    for n in range(24, 36): canvas.drawLine(0, .0535 * n, 1, .0535 * n, _p((.72, .88, .62), .75, StrokeWidth=.0024))
    q = math.exp(-a / .11); canvas.save(); canvas.translate(.5, ratio / 2); canvas.rotate(1.0 + 9 * q + .25 * math.sin(3 * t)); canvas.translate(-.10 * q, .30 * q); page = skia.Rect.MakeLTRB(-.445, -.70, .445, .70); canvas.drawRect(page.makeOffset(.012, .020), _p((0, 0, 0), .5, **_blur(.018))); canvas.drawRect(page, skia.Paint(AntiAlias=True, **_fall([(.90, .90, .885), (.835, .835, .82)], (-.4, -.7), (.4, .7))))
    for n in range(27): y = -.675 + .052 * n; canvas.drawCircle(-.415, y, .0095, _p((.12, .12, .11))); canvas.drawLine(-.415, y, -.458, y - .006, _p((.10, .10, .10), 1, StrokeWidth=.0065, StrokeCap=skia.Paint.kRound_Cap))
    canvas.translate(-.5, -ratio / 2); box = (.150, .30 * ratio, .850, .66 * ratio); spots = lay(piece['words'], box); lines = {}          # the paper grows with the words
    for w, x, y, em in (v for v in spots if v[0][1] <= t + .02): half = long(w[0]) * em / 2; row = lines.setdefault(round(y, 4), [x - half, x + half, em]); row[0], row[1] = min(row[0], x - half), max(row[1], x + half)
    if lines:                                                                 # torn paper: a rough outline round the rows
        left, right = [], []
        for y, (x0, x1, em) in sorted(lines.items()):
            dice = random.Random(int(y * 1e4))
            for v in (y - .74 * em, y + .10 * em): left.append((x0 - dice.uniform(.012, .034), v + dice.uniform(-.008, .008))); right.append((x1 + dice.uniform(.012, .034), v + dice.uniform(-.008, .008)))
        path = skia.Path(); points = left[::-1] + right; path.moveTo(*points[0]); [path.lineTo(*v) for v in points[1:]]; path.close(); canvas.save(); canvas.translate(.004, .008); canvas.drawPath(path, _p((0, 0, 0), .35, **_blur(.007))); canvas.restore(); canvas.drawPath(path, _p(GREEN))
    put(canvas, piece['words'], box, t, CREAM, RED if piece.get('bad') else CREAM, rim=(.04, .05, .04)); canvas.restore()


def void(canvas, piece, t, ratio):
    """Nothing but the words."""
    canvas.clear(s._colour((.012, .012, .012))); a = t - piece['start']; canvas.save(); k = .97 + .012 * a; canvas.translate(.5, .45 * ratio); canvas.scale(k, k); canvas.translate(-.5, -.45 * ratio); put(canvas, piece['words'], (.155, .30 * ratio, .845, .60 * ratio), t, CREAM, DEEP_RED if piece.get('bad') else ORANGE, after=DEEP_RED if piece.get('bad') else None); canvas.restore()


def frame(canvas, piece, t, ratio):
    """A golden frame swings under a lamp; the words lie across the picture."""
    import skia
    a = t - piece['start']; canvas.clear(s._colour((.07, .004, .008)))
    for j in range(16):
        for i in range(9): x, y = .125 * i + (.0625 if j % 2 else 0), .125 * j; canvas.drawCircle(x, y, .046, _p((.30, .02, .03), .30, Style=skia.Paint.kStroke_Style, StrokeWidth=.006)); canvas.drawCircle(x, y, .016, _p((.30, .02, .03), .30))
    canvas.drawRect(skia.Rect.MakeWH(1, ratio), skia.Paint(Shader=skia.GradientShader.MakeRadial((.5, .75), 1.0, [s._colour((.40, .02, .03), .55), s._colour((.10, 0, .01), .25), s._colour((0, 0, 0), .88)], [0, .45, 1])))
    swing = 8.5 * math.exp(-a / 1.7) * math.cos(4.4 * a) + 1.2 * math.sin(2.2 * a); canvas.save(); canvas.translate(.5, -.15); canvas.rotate(swing); canvas.translate(-.5, .15); dark = dict(StrokeWidth=.006, Style=skia.Paint.kStroke_Style)
    canvas.drawLine(.5, -.3, .5, .15, _p((.10, .10, .11), 1, StrokeWidth=.010)); x0, y0, x1, y1 = .205, .43, .795, 1.20
    for side in (-1, 1):
        for n in range(13): q = n / 12; x, y = .5 + side * (.05 + .19 * q), .25 + .19 * q; canvas.drawOval(skia.Rect.MakeLTRB(x - .008, y - .008, x + .008, y + .008), _p((.42, .40, .38), 1, StrokeWidth=.0035, Style=skia.Paint.kStroke_Style))
    canvas.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1).makeOffset(.014, .03), _p((0, 0, 0), .75, **_blur(.025)))
    for inset, tones in ((0, ((.95, .74, .30), (.55, .36, .08))), (.020, ((.45, .28, .06), (.88, .66, .24))), (.040, ((.98, .82, .42), (.62, .42, .12))), (.056, ((.28, .17, .04), (.50, .33, .10)))): canvas.drawRect(skia.Rect.MakeLTRB(x0 + inset, y0 + inset, x1 - inset, y1 - inset), skia.Paint(AntiAlias=True, **_fall([*tones, tones[0]], (x0, y0), (x1, y1))))
    for n in range(27):
        for y in (y0 + .010, y1 - .010): canvas.drawCircle(x0 + .012 + n * (x1 - x0 - .024) / 26, y, .0046, _p((1, .86, .50), .8))
    for n in range(35):
        for x in (x0 + .010, x1 - .010): canvas.drawCircle(x, y0 + .012 + n * (y1 - y0 - .024) / 34, .0046, _p((1, .86, .50), .8))
    inner = (x0 + .064, y0 + .064, x1 - .064, y1 - .064); canvas.drawRect(skia.Rect.MakeLTRB(*inner), _p((.075, .06, .06) if piece.get('logo') else (.90, .89, .87)))
    if piece['files']:
        shown = piece['files'][min(len(piece['files']) - 1, int(a * BEAT))]; picture = s._image(shown); logo = piece.get('logo'); grey = [.42, .84, .16, 0, -.18] * 3 + [0, 0, 0, 1, 0]; paint = skia.Paint(AntiAlias=True) if logo else skia.Paint(AntiAlias=True, ColorFilter=skia.ColorFilters.Matrix(grey))
        if logo: side = inner[2] - inner[0] - .12; canvas.drawImageRect(picture, skia.Rect.MakeXYWH(.5 - side / 2, inner[1] + .06, side, side * picture.height() / picture.width()), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), paint)
        else: cover(canvas, shown, inner, 1.02, paint=paint)
    box = (.185, .845, .815, 1.10) if piece['files'] else (.29, .56, .71, 1.08); put(canvas, piece['words'], box, t, CREAM if piece['files'] else INK, RED, side=(.03, .02, .02) if piece['files'] else None)
    hood = skia.Path(); hood.moveTo(.33, .235); hood.cubicTo(.35, .165, .43, .165, .455, .115); hood.lineTo(.545, .115); hood.cubicTo(.57, .165, .65, .165, .67, .235); hood.close(); canvas.drawPath(hood, skia.Paint(AntiAlias=True, **_fall([(.20, .21, .22), (.55, .56, .56), (.16, .17, .18)], (.33, 0), (.67, 0)))); canvas.drawRoundRect(skia.Rect.MakeLTRB(.462, .055, .538, .125), .010, .010, _p((.24, .25, .26)))
    canvas.drawCircle(.5, .250, .16, _p((1, .78, .32), .40, **_blur(.075))); canvas.drawCircle(.5, .250, .034, _p((1, .93, .62), 1, **_blur(.006))); canvas.restore()


SETS = {'photo': photo, 'screen': screen, 'ribbon': ribbon, 'sheet': sheet, 'void': void, 'frame': frame}


def draw_set(canvas, piece, t, view, size, focus):
    import skia
    if not piece['start'] <= t < piece['end']: return
    W, H = size; ratio = H / W; t = max(piece['start'], step(t - piece['start']) + piece['start']); canvas.save(); canvas.scale(W, W); SETS[piece['set']](canvas, piece, t, ratio)
    if piece['set'] not in ('void', 'ribbon', 'sheet'): canvas.drawRect(skia.Rect.MakeWH(1, ratio), skia.Paint(**_fall([(0, 0, 0, 0), (0, 0, 0, .55), (0, 0, 0, .96)], (0, .70 * ratio), (0, ratio))))
    canvas.restore()


@lru_cache(maxsize=2)
def _grain(H, W):
    import numpy as np
    from PIL import Image
    dice = np.random.default_rng(8); fine = dice.normal(0, 1, (H + 64, W + 64)).astype('f'); soft = np.asarray(Image.fromarray(dice.normal(0, 1, ((H + 64) // 3, (W + 64) // 3)).astype('f')).resize((W + 64, H + 64), Image.BICUBIC)); return (3.4 * fine + 3.8 * soft).astype('f')


def texture(picture, t):
    """Paper and film: soft colour edges, grain that changes with every step, a few specks of dust."""
    import numpy as np
    H, W = picture.shape[:2]; n = max(1, round(W * .0016)); tick = int(t * BEAT); dice = random.Random(tick); a = picture.astype('f'); edge = a.copy(); edge[:, n:, 0] = a[:, :-n, 0]; edge[:, :-n, 2] = a[:, n:, 2]; edge[..., 1] = a[..., 1]; soft = (a + np.roll(a, n, 0) + np.roll(a, n, 1)) / 3; done = .55 * edge + .45 * soft
    x, y = dice.randrange(64), dice.randrange(64); noise = _grain(H, W)[y:y + H, x:x + W, None]; light = done.mean(-1, keepdims=True) / 255; done += noise * (.35 + 1.1 * light)
    for _ in range(dice.randrange(1, 5)): px, py, r = dice.randrange(W - 4), dice.randrange(H - 4), dice.randrange(1, max(2, W // 300) + 1); done[py:py + r, px:px + r] += 70
    return np.clip(done, 0, 255).astype('uint8')


def draw_haze(canvas, piece, t, view, size, focus):
    """A soft shade under small words, so that they also read on a white shirt."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size) if 0 <= a and t < piece['end'] else None
    if m is None: return
    x0, y0, x1, y1 = piece['box']; canvas.save(); canvas.concat(m); canvas.drawRoundRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), .05, .05, _p((0, 0, 0), .46 * s.smooth(a / .25), **_blur(.045))); canvas.restore()


PIECES = {'set': draw_set, 'haze': draw_haze}
