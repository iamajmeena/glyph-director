"""Pieces of White Studio: the white room, the lime card with its black blob, the wheel."""
import math
from functools import lru_cache
from . import space as s, stages_paint as p
from .youtube_paint import _blur, _c, _mix, _round, _smooth

EVEN = True                                                                # the backdrop has no sharp edge
INK = (.055, .060, .045)
GLOW = {'': ((.79, 1.0, .06), (.93, .985, .78)), 'good': ((.79, 1.0, .06), (.93, .985, .78)), 'bad': ((1.0, .40, .26), (1.0, .88, .82))}


def backdrop(canvas, film, t, r, where):
    import skia
    canvas.drawRect(skia.Rect.MakeWH(1, r), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, r)], [_c((.835, .842, .828)), _c((.885, .890, .878)), _c((.862, .867, .855))], [0, .55, 1])))
    if where[3] > .001: canvas.drawRect(skia.Rect.MakeWH(1, r), skia.Paint(Shader=skia.GradientShader.MakeRadial((.3, .55 * r), .9, [_c((1, 1, 1), .35 * min(1, where[3] / .012)), _c((1, 1, 1), 0)])))


def low(canvas, film, t, r, q):
    """The white floor rises like mist: chair, cables and cut-off arms end in it."""
    import skia
    canvas.drawRect(skia.Rect.MakeLTRB(0, .80 * r, 1, r), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, .80 * r), (0, r)], [_c((.872, .877, .865), 0), _c((.872, .877, .865), .62 * q), _c((.872, .877, .865), q), _c((.872, .877, .865), q)], [0, .45, .85, 1])))


@lru_cache(maxsize=40)
def _liquid(step):
    """Lime streams on the card that run dry: an image for one twentieth of the way."""
    import numpy as np, skia
    y, x = np.mgrid[0:150, 0:150] / 150 * 7.0; a = step * .16; u = x + 1.1 * np.sin(y * 1.3 + a) + .5 * np.sin(y * 2.9 - a); v = y + 1.1 * np.sin(x * 1.1 - a) + .5 * np.sin(x * 2.3 + 2 * a); f = np.sin(u * 1.5) * np.cos(v * 1.35) + .45 * np.sin(2.1 * u + v); f = f / 1.45
    k = np.clip((f - (-.25 + 1.3 * step / 20)) / .06, 0, 1); image = np.zeros((150, 150, 4), np.uint8); image[..., 3] = k * 255; image[..., 0] = k * .82 * 255; image[..., 1] = k * 1.0 * 255; image[..., 2] = 0
    return skia.Image.fromarray(image, colorType=skia.kRGBA_8888_ColorType)


def _eyes(canvas, x, y, one, t, look=(0, 0), tone=(1, 1, 1)):
    """Two upright eyes that blink."""
    import skia
    shut = max(0, 1 - abs((t * .62 + x * .3) % 1 - .5) / .035); tall = one * (1 - .90 * shut)
    for side in (-1, 1): canvas.save(); canvas.translate(x + side * .82 * one + look[0], y + look[1]); canvas.rotate(-9); canvas.drawRRect(_round((-.36 * one, -.78 * tall, .36 * one, .78 * tall), .34 * min(one, tall * 2)), skia.Paint(Color=_c(tone), AntiAlias=True)); canvas.restore()


def _words(canvas, face, t, a=1):
    for word, x, y, em, style, big in face['rows']:
        if big and any(c.isdigit() for c in word): p.pixels(canvas, word, x, y, em, style['font'], INK, a)
        else: p.glyphs(canvas, word, x, y, em, style, INK, a)


def draw_card(canvas, v, t, film, where):
    import skia
    faces = v['faces']; n = max([i for i, f in enumerate(faces) if f['start'] <= t], default=0); face = faces[n]; a = t - v['start']; left = v['end'] - t; w, h = v['w'], v['h']; at = t - face['start']; turn = 0; k = 1; grow = 1; y = v['y']
    if faces[0]['how'] in ('turn', '') and v['start'] > 0: q = s.back(a / .40); k = .55 + .45 * q; turn = (-24 if v.get('front') else 90) * (1 - s.far_out(a / .5)); y += (.10 if v.get('front') else .16) * (1 - s.far_out(a / .4))
    if faces[0]['how'] == 'grow': grow = s.far_out(a / .42)
    last = v.get('last')
    if left < .16 and not last: k *= .5 + .5 * s.clamp(left / .16); y -= .12 * (1 - s.clamp(left / .16))
    coming = next((f for f in faces if f['how'] == 'blob' and -.40 <= t - f['start'] < .75), None)
    if coming: b = t - coming['start']; turn += 90 * s.smooth((b + .30) / .95) if not v.get('front') else 5 * math.sin(math.pi * s.clamp((b + .30) / .80)) * (1 if n % 2 else -1)
    if where[3] > .001: return
    tone = _mix_tones(faces, n, at); round_ = v.get('corner', .20 * min(w, h)); canvas.translate(v['x'], y); alpha = s.clamp(a / .06) if v['start'] > 0 else 1
    if (coming or n) and not v.get('front'):                                     # thin corners that close in round the card
        b = t - (coming or face)['start'] - .18
        if b > 0:
            e = s.far_out(b / .55); reach = w / 2 * (1.55 - .33 * e); arm = .026; pen = skia.Paint(Color=_c((.42, .43, .40), .9 * s.clamp(b / .12) * s.clamp(left / .1)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0022)
            for sx in (-1, 1):
                for sy in (-1, 1): path = skia.Path(); path.moveTo(sx * reach, sy * (reach - arm)); path.lineTo(sx * reach, sy * reach); path.lineTo(sx * (reach - arm), sy * reach); canvas.drawPath(path, pen)
    canvas.scale(max(.01, k), max(.01, k * grow)); canvas.save(); canvas.rotate(turn); box = _round((-w / 2, -h / 2, w / 2, h / 2), round_); middle, edge = tone; canvas.drawRRect(box, skia.Paint(AntiAlias=True, Alphaf=alpha, Shader=skia.GradientShader.MakeRadial((0, .04 * h), .60 * max(w, h), [_c(middle), _c(_mix(middle, edge, .45)), _c(edge)], [0, .46, 1]))); canvas.restore()
    if v.get('file') and grow > .6:
        x0, y0, x1, y1 = v['picture']; image = s._image(v['file']); z = max((x1 - x0) / image.width(), (y1 - y0) / image.height()); near = 1.10 - .10 * s.far_out(a / .8) + .010 * a; canvas.save(); canvas.clipRRect(_round((x0, y0, x1, y1), .036), skia.ClipOp.kIntersect, True); canvas.translate((x0 + x1) / 2, (y0 + y1) / 2); canvas.scale(z * near, z * near); canvas.drawImage(image, -image.width() / 2, -image.height() / 2, _smooth(), skia.Paint(AntiAlias=True, Alphaf=s.smooth((a - .10) / .14))); canvas.restore()
    show = s.smooth((a - .08) / .14) if faces[0]['how'] in ('turn', '', 'grow') and v['start'] > 0 else 1; _words(canvas, face, t, show)
    if face['how'] == 'liquid' and t < film['begin'] + .85:
        step = int(20 * s.clamp((t - film['begin'] + .05) / .80)); canvas.save(); canvas.clipRRect(box, skia.ClipOp.kIntersect, True); canvas.drawImageRect(_liquid(step), skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2, h / 2), _smooth(), skia.Paint(AntiAlias=True)); canvas.restore()
    if coming and b < .42:                                                     # the blob: in from the left, over everything, out to the right
        go = s.smooth((b + .40) / .36) - 1 if b < 0 else s.smooth((b - .04) / .36) ** 1.2; size = w * .60; x = go * 1.32 * w; yy = abs(go) * .40 * w * (.4 if v.get('front') else 1); canvas.save(); canvas.rotate(turn); canvas.clipRRect(box, skia.ClipOp.kIntersect, True); canvas.rotate(-turn); canvas.drawRRect(_round((x - size, yy - size, x + size, yy + size), .86 * size), skia.Paint(Color=_c(INK), AntiAlias=True)); _eyes(canvas, x + (.10 if go <= 0 else -.06) * w - go * .34 * w, yy - .12 * w, .092 * w, t + .3); canvas.restore()
    if v.get('front') and a > .42 and left > .1:                               # the black fellow looks over the edge of the card
        e = s.back((a - .42) / .3); one = .040; x0 = w / 2 - .105; canvas.save(); canvas.clipRect(skia.Rect.MakeLTRB(-1, -1, 1, -h / 2)); canvas.drawRRect(_round((x0 - one, -h / 2 - 1.25 * one * e, x0 + one, -h / 2 + one), .8 * one), skia.Paint(Color=_c(INK), AntiAlias=True)); _eyes(canvas, x0, -h / 2 - 1.25 * one * e + .62 * one, .36 * one, t); canvas.restore()
    if last and at > .25:                                                      # two short strokes beside the last card
        e = s.smooth((at - .25) / .4)
        for side in (-1, 1): path = skia.Path(); path.addArc(skia.Rect.MakeLTRB(-w * .56, -h * .56, w * .56, h * .56), 200 if side < 0 else 20, -38 * e); canvas.drawPath(path, skia.Paint(Color=_c((.42, .43, .40), .9), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0045, StrokeCap=skia.Paint.kRound_Cap))


def _mix_tones(faces, n, at):
    now = GLOW[faces[n]['tone']]
    return now if not n else tuple(_mix(a, b, s.smooth((at + .1) / .2)) for a, b in zip(GLOW[faces[n - 1]['tone']], now))


def _face(canvas, x, y, one, tone, shape, a, t):
    """A small coloured fellow with two eyes: round, square, pointed, wavy, six-sided."""
    import skia
    pen = skia.Paint(Color=_c(tone, a), AntiAlias=True)
    if shape in (0, 1): canvas.drawRRect(_round((x - one, y - one, x + one, y + one), one * (1 if not shape else .55)), pen)
    else:
        path = skia.Path(); many = 60
        for n in range(many): q = 2 * math.pi * n / many; k = one * {2: 1.02 - .22 * math.cos(3 * q + math.pi / 2 * 3 + math.pi), 3: 1 + .11 * math.cos(6 * q), 4: 1 + .05 * math.cos(4 * q)}[shape]; u, v = x + k * math.cos(q), y + k * math.sin(q); path.moveTo(u, v) if not n else path.lineTo(u, v)
        path.close(); canvas.drawPath(path, pen)
    canvas.saveLayer(None, skia.Paint(Alphaf=a)); _eyes(canvas, x, y - .04 * one, .36 * one, t); canvas.restore()


def draw_wheel(canvas, v, t, film, where):
    import skia
    a, left = t - v['start'], v['end'] - t; come = 1 - s.smooth(a / .60); go = s.smooth(1 - left / .26) if left < .26 else 0; stops = v['stops']; now = stops[0][1] - 1.6
    for at, goal in stops: now += (goal - now) * s.smooth((t - at + .10) / .46)
    R, hub, y, step = 1.02, 1.55, v['y'], 7.6; canvas.translate(-.95 * come + .10 * go, 0); canvas.translate(.60, y); canvas.scale(1 - .72 * go, 1 - .72 * go); canvas.translate(-.60, -y); many = len(v['labels']); em = .060; style = dict(font='tightbold', track=-.04)
    for n in range(math.floor(now) - 3, math.ceil(now) + 4):
        d = n - now; alpha = s.clamp(1.12 - abs(d) / 2.9) * (1 - go)
        if alpha <= 0: continue
        word, tone, shape = v['labels'][n % many]; angle = d * step; here = s.clamp(1 - abs(d) / .42); canvas.save(); canvas.translate(hub, y); canvas.rotate(-angle); one = .034 + .008 * here; wide = s.width(word, **style) * em; right = -R - .064
        if here > 0: canvas.drawRRect(_round((right - wide - .030, -.050, right + .024, .050), .042), skia.Paint(Color=_c((1, 1, 1), here * alpha), AntiAlias=True))
        soft = .0026 * max(0, abs(d) - 1.2); p.glyphs(canvas, word, right - wide / 2, .33 * em, em, style, _mix((.44, .45, .43), INK, here), alpha, soft); _face(canvas, -R, 0, one, tone, shape, alpha, t + .37 * n); canvas.restore()
    canvas.drawRRect(_round((hub - R + .065, y - .012, hub - R + .125, y + .012), .012), skia.Paint(Color=_c(INK, 1 - go), AntiAlias=True))


def draw_text(canvas, v, t, film, where):
    """The sentence above the wheel: each row slides in from a blur."""
    a, left = t - v['start'], v['end'] - t; q = s.far_out((a + .02) / .36); out = s.clamp(left / .10); lines = sorted({w[2] for w in v['rows']})
    for word, x, y, em, style, big in v['rows']:
        e = s.far_out((a + .02 - .05 * lines.index(y)) / .36)
        if e > 0: p.glyphs(canvas, word, v['x'] + x - .06 * (1 - e), v['y'] + y, em, style, (.80, .16, .08) if big and v['tone'] == 'bad' else INK, e * out, .010 * (1 - e))


DRAW = {'card': draw_card, 'wheel': draw_wheel, 'text': draw_text}
