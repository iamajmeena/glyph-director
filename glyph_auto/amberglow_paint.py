"""Pieces of Amber Glow: amber light, the glowing word, pill, squares and signs, the curtain with diamonds, the white page with the red tile."""
import math, random
from . import space as s, stages_paint as p
from .spot_paint import _pen
from .youtube_paint import _blur, _c, _mix, _round, _smooth

EVEN = True                                                                # the backdrop has no sharp edge
WHITE, YELLOW, ORANGE, LEMON, RED = (1, 1, 1), (1.0, .88, .12), (1.0, .55, .04), (.97, 1.0, .10), (.98, .30, .20)


def backdrop(canvas, film, t, r, where):
    """A warm brown curtain, light from the right."""
    import skia
    whole = skia.Rect.MakeWH(1, r); canvas.drawRect(whole, skia.Paint(Color=_c((.17, .115, .085))))
    for n in range(15): x = n / 14 + .006 * math.sin(.7 * t + n); canvas.drawRect(skia.Rect.MakeLTRB(x - .030, -.05, x + .010, r + .05), _pen(((.30, .215, .165), (.23, .16, .12), (.36, .27, .21))[n % 3], .75, MaskFilter=_blur(.012)))
    canvas.drawRect(skia.Rect.MakeLTRB(.66, -.05, .76, r + .05), _pen((.95, .84, .70), .34, MaskFilter=_blur(.030))); canvas.drawRect(whole, skia.Paint(Shader=skia.GradientShader.MakeRadial((.52, .62), 1.15, [_c((0, 0, 0), 0), _c((.05, .025, .01), .80)], [.25, 1])))


def low(canvas, film, t, r, q):
    import skia
    canvas.drawRect(skia.Rect.MakeLTRB(0, 1.25, 1, r), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 1.25), (0, 1.74)], [_c((.05, .028, .015), 0), _c((.05, .028, .015), .90 * q)])))


def draw_dawn(canvas, v, t, film, where):
    import skia
    q = .60 * (1 - s.smooth((t - film['begin']) / .16)); canvas.drawRect(skia.Rect.MakeWH(1, film['ratio']), skia.Paint(Color=_c(WHITE, q)))


def draw_dim(canvas, v, t, film, where):
    """The lamps go down: only his face stays in the light, the rest is warm and dark."""
    import skia
    q = s.smooth((t - v['start']) / .20) * s.smooth((v['end'] - t) / .16); x, y, rx, ry = v['head']; whole = skia.Rect.MakeWH(1, film['ratio']); full, half, dark = ((1, 1, 1), (.62, .46, .34), (.20, .125, .080)); full, half, dark = (_mix((1, 1, 1), c, q) for c in (full, half, dark))
    canvas.save(); canvas.translate(x, y); canvas.scale(1, 1.15); canvas.drawRect(skia.Rect.MakeLTRB(-1.2, -2, 1.2, 2), skia.Paint(BlendMode=skia.BlendMode.kMultiply, Shader=skia.GradientShader.MakeRadial((0, 0), .86, [_c(full), _c(full), _c(half), _c(dark)], [0, .31, .45, .68]))); canvas.restore()


def draw_bits(canvas, v, t, film, where):
    """Yellow squares that come and go round the words."""
    a = t - v['start']; dice = random.Random(v['seed'] + 3); one = .046
    for n in range(20):
        side = dice.random() < .5; x = v['x'] + (1 if dice.random() < .5 else -1) * (v['w'] + .02 + .09 * dice.random()) if side else v['x'] + (2 * dice.random() - 1) * v['w']; y = v['y'] + (2 * dice.random() - 1) * v['h'] if side else v['y'] + v['h'] + .02 + .10 * dice.random(); born = .02 + .5 * dice.random(); on = s.clamp((a - born) / .04) * s.clamp((born + .32 - a) / .10); x, y = round(x / one) * one, round(y / one) * one
        if on and .02 < x < .90: canvas.drawRect(__import__('skia').Rect.MakeXYWH(x, y, one, one), _pen(_mix(ORANGE, YELLOW, dice.random()), .9 * on))


def _star(one):
    import skia
    path = skia.Path()
    for n in range(16): u = math.pi * n / 8 - math.pi / 2; c = one * (1 if n % 4 == 0 else .34 if n % 2 == 0 else .30); path.moveTo(c * math.cos(u), c * math.sin(u)) if not n else path.lineTo(c * math.cos(u), c * math.sin(u))
    path.close(); return path


def draw_marks(canvas, v, t, film, where):
    """Two glowing signs beside his head, behind him; they sway."""
    import skia
    a, left = t - v['start'], v['end'] - t; x, y, rx, ry = v['head']; q = s.back(a / .45) * s.clamp(left / .12)
    if a <= 0: return
    for side in (-1, 1):
        canvas.save(); canvas.translate(min(.90, max(.10, x + side * (rx + .115))), y - .10 + (.03 if side > 0 else 0) + .16 * (1 - s.far_out(a / .5))); canvas.rotate(side * 14 + 9 * math.sin(2.3 * a + side)); canvas.scale(max(.01, q) * (.86 + .14 * math.cos(2.3 * a + side)), max(.01, q))
        if v['sign'] == '*':
            path = _star(.075)
            for wide, tone, alpha in ((.050, ORANGE, .5), (.016, ORANGE, .7)): canvas.drawPath(path, _pen(tone, alpha, MaskFilter=_blur(wide)))
            canvas.save(); canvas.translate(.006, .008); canvas.drawPath(path, _pen((.85, .36, .02))); canvas.restore(); canvas.drawPath(path, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -.07), (0, .07)], [_c((1, .96, .45)), _c(ORANGE)])))
        else:
            style = dict(font='lean', track=0); em = .185
            for soft, tone, alpha in ((.045, ORANGE, .6), (.014, ORANGE, .8)): p.glyphs(canvas, v['sign'], 0, .066, em, style, tone, alpha, soft)
            for n in range(5, 0, -1): p.glyphs(canvas, v['sign'], .0022 * n, .066 + .0026 * n, em, style, (.80, .34, .02))
            p.glyphs(canvas, v['sign'], 0, .066, em, style, WHITE, 1, 0, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -.72), (0, 0)], [_c((1, .96, .42)), _c((1, .66, .06))])))
        canvas.restore()


def draw_glow(canvas, v, t, film, where):
    import skia
    a, left = t - v['start'], v['end'] - t; fade = s.clamp(left / .08); canvas.translate(v['x'], v['y'])
    for n, (word, x, y, em, style, big) in enumerate(v['rows']):
        if big:
            shapes = s.shape(word, style['font']); track = style['track']; wide = s.width(word, **style) * em; tones = ((1, .42, .22), (.90, .06, .04)) if v['tone'] == 'bad' else ((1, .95, .22), (1, .60, .04)); hot = (1, .16, .04) if v['tone'] == 'bad' else ORANGE; each = min(.055, .34 / max(1, len(shapes)))
            for m, (outline, mid, w) in enumerate(shapes):
                b = a - .14 - each * m; q = s.back(b / .26)
                if b > 0:
                    canvas.save(); canvas.translate(x - wide / 2 + (mid + track * m) * em, y); canvas.scale(em, em); k = max(.02, .35 + .65 * q); canvas.scale(k, k); flash = 1 - s.smooth(b / .35); shown = s.clamp(b / .06) * fade
                    canvas.drawPath(outline, _pen(hot, (.42 + .4 * flash) * shown, MaskFilter=_blur(.17))); canvas.drawPath(outline, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -.74), (0, 0)], [_c(_mix(tones[0], WHITE, .7 * flash), shown), _c(_mix(tones[1], WHITE, .5 * flash), shown)]))); canvas.restore()
            q = s.smooth((a - .10) / .55)                                      # the white line runs ahead of the letters and back under the word
            if 0 < q < 1 or a < 1.1:
                run = lambda u: (x - wide / 2 - .03 + (wide + .06) * (u / .62), y - .30 * em + .02 * math.sin(9 * u)) if u < .62 else (x + wide / 2 + .03 - (wide + .06) * ((u - .62) / .38) , y + .045); head = 1.0 * s.smooth((a - .08) / .80); before = None; gone = 1 - s.smooth((a - .80) / .25)
                for m in range(19):
                    now = run(max(0, head - .20 * (1 - m / 18)))
                    if before and gone > 0 and abs(now[0] - before[0]) < .2: canvas.drawLine(*before, *now, _pen(WHITE, (m / 18) * gone * s.clamp(a / .1), .002 + .008 * m / 18))
                    before = now
            continue
        b = a - .03 * n; e = s.far_out(b / .32); alpha = s.clamp(b / .08) * fade
        if b <= 0: continue
        if style['font'] == 'script':
            half = s.width(word, **style) * em / 2 + .004; h = .33 * em; half *= .3 + .7 * s.back(b / .36); box = _round((x - half, y - .20 * em - h, x + half, y - .20 * em + h), h); canvas.drawRRect(box, _pen(ORANGE, .75 * alpha, MaskFilter=_blur(.026))); canvas.drawRRect(box, _pen(YELLOW, alpha)); p.glyphs(canvas, word, x, y, em, style, (.06, .04, .01), alpha, .008 * (1 - e)); canvas.save(); canvas.translate(x - s.width(word, **style) * em / 2, y); canvas.scale(em, em); canvas.drawPath(p.outline(word, 'script', 0), _pen((.06, .04, .01), alpha, .022)); canvas.restore()
        else: p.glyphs(canvas, word, x, y + .02 * (1 - e), em, style, WHITE, alpha, .012 * (1 - e))


def draw_pills(canvas, v, t, film, where):
    """Every row in its own yellow pill, one after the other."""
    a, left = t - v['start'], v['end'] - t; canvas.translate(v['x'], v['y']); lines = {}
    for w in v['rows']: lines.setdefault(round(w[2], 4), []).append(w)
    for n, (y, row) in enumerate(sorted(lines.items())):
        b = a - .07 * n; q = s.back(b / .36) * (.6 + .4 * s.clamp(left / .10)); em = row[0][3]; big = row[0][5]
        if b <= 0: continue
        half = (max(w[1] + s.width(w[0], **w[4]) * em / 2 for w in row) - min(w[1] - s.width(w[0], **w[4]) * em / 2 for w in row)) / 2 + .034; h = (.60 if big else .70) * em; alpha = s.clamp(b / .07) * s.clamp(left / .08); canvas.save(); canvas.translate(-.08 * (1 - s.far_out(b / .4)) * (1 if n % 2 else -1), y - .345 * em); canvas.scale(max(.01, q), max(.01, q)); box = _round((-half, -h, half, h), min(h, .050)); fill = (1, .36, .22) if v['tone'] == 'bad' and big else YELLOW if big else (1, .985, .90); canvas.drawRRect(box, _pen(fill, alpha))
        for word, x, _, size, style, strong in row: p.glyphs(canvas, word, x, .345 * em, size, style, (.07, .045, .02), alpha)
        canvas.restore()


def draw_rows(canvas, v, t, film, where):
    """Words on the curtain: thin white, the strong one lemon; they race in from the left."""
    a, left = t - v['start'], v['end'] - t; canvas.translate(v['x'], v['y'])
    for n, (word, x, y, em, style, big) in enumerate(v['rows']):
        b = a - .025 * n; e = s.far_out(b / .36)
        if b > 0: p.glyphs(canvas, word, x - .30 * (1 - e) * (1 if big else -1), y, em, style, (1, .45, .28) if big and v['tone'] == 'bad' else LEMON if big else WHITE, s.clamp(b / .10) * s.clamp(left / .08), .014 * (1 - e))


def draw_sign(canvas, v, t, film, where):
    """A thin pill with a line that climbs."""
    import skia
    a, left = t - v['start'], v['end'] - t; alpha = s.clamp(a / .1) * s.clamp(left / .1); q = s.back(a / .4); canvas.translate(v['x'], v['y']); canvas.scale(max(.01, q), max(.01, q)); canvas.drawRRect(_round((-.066, -.030, .066, .030), .030), _pen(WHITE, .9 * alpha, .0036)); path = skia.Path(); path.moveTo(-.034, .012); path.lineTo(-.012, -.004); path.lineTo(.004, .008); path.lineTo(.032, -.013); m = skia.PathMeasure(path, False); part = skia.Path(); m.getSegment(0, m.getLength() * s.smooth((a - .15) / .45), part, True); canvas.drawPath(part, _pen(WHITE, alpha, .0046))
    if a > .55: canvas.drawLine(.018, -.014, .032, -.014, _pen(WHITE, alpha, .0046)); canvas.drawLine(.032, -.014, .032, -.001, _pen(WHITE, alpha, .0046))


def draw_rings(canvas, v, t, film, where):
    """Thin small circles in a grid that flicker once."""
    a = t - v['start']; dice = random.Random(v['seed']); one = .021
    for n in range(16): x, y, born = v['x'] + round((dice.random() - .5) * .80 / (2 * one)) * 2 * one, v['y'] + round((dice.random() - .5) * .34 / (2 * one)) * 2 * one, .45 * dice.random(); on = s.clamp((a - born) / .05) * s.clamp((born + .36 - a) / .12); canvas.drawCircle(x, y, one, _pen(WHITE, .55 * on, .0026)) if on else None


def draw_diamonds(canvas, v, t, film, where):
    """Three pictures in turned squares with a white rim; at the end they shrink, fly up and burn out."""
    import skia
    a = t - v['start']; one = v['one']; burn = v.get('burn'); go = s.smooth((t - burn) / .30) if burn and t > burn else 0
    for n in ((0, 2, 1)):
        b = a - .07 * n; e = s.back(b / .50)
        if b <= 0 or not v['files']: continue
        size = one * (1.0 if n == 1 else .84) * max(.01, e) * (1 - .92 * go); x = v['x'] + (n - 1) * v.get('apart', .285) * (1 + .25 * go) + .04 * math.sin(6 * go + 2 * n) * go; y = v['y'] + (.03 if n != 1 else 0) + .25 * (1 - s.far_out(b / .5)) - .05 * go; canvas.save(); canvas.translate(x, y); turn = 45 * s.far_out(b / .7) + 200 * go; canvas.rotate(turn); side = .74 * size; box = _round((-side, -side, side, side), .30 * side)
        canvas.drawRRect(box, _pen(WHITE, .30, .016, MaskFilter=_blur(.012))); canvas.drawRRect(box, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(-side, -side), (side, side)], [_c(((1, .93, .74), (1, .90, .45), (.74, .90, .96))[n]), _c(((.86, .62, .36), (.98, .62, .16), (.24, .58, .72))[n])]))); canvas.save(); canvas.clipRRect(box, skia.ClipOp.kIntersect, True); canvas.rotate(-turn); image = s._image(v['files'][n]); f = 1.36 * size / max(image.width(), image.height()); w, h = image.width() * f, image.height() * f; canvas.drawImageRect(image, skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), _smooth(), skia.Paint(AntiAlias=True)); canvas.restore(); canvas.drawRRect(box, _pen((1, .99, .95), 1, .0085)); canvas.restore()
    if go:
        dice = random.Random(4)
        for n in range(34): q = s.clamp((t - burn - .10 * dice.random()) / .32); u, far = 6.28 * dice.random(), .05 + .34 * dice.random(); x, y = v['x'] + (dice.random() - .5) * .5 * (1 - go) + far * math.cos(u) * q, v['y'] + far * .30 * math.sin(u) * q; canvas.drawCircle(x, y, .0055 * (1 - q) + .0012, _pen(_mix(YELLOW, (1, .30, .05), q), (1 - q) * min(1, 6 * q)))


def draw_frame(canvas, v, t, film, where):
    import skia
    a, left = t - v['start'], v['end'] - t; q = s.back(a / .45); w, h = v['w'], v['h']; canvas.translate(v['x'], v['y'] + .12 * (1 - s.far_out(a / .4))); canvas.scale(max(.01, .6 + .4 * q), max(.01, .6 + .4 * q)); canvas.rotate(-7 * (1 - s.far_out(a / .5))); alpha = s.clamp(a / .08) * s.clamp(left / .12); box = _round((-w / 2, -h / 2, w / 2, h / 2), .050); canvas.drawRRect(box, _pen(WHITE, .35 * alpha, .022, MaskFilter=_blur(.014))); canvas.save(); canvas.clipRRect(box, skia.ClipOp.kIntersect, True)
    if v.get('file'): image = s._image(v['file']); z = max(w / image.width(), h / image.height()) * (1.10 - .10 * s.far_out(a / .8) + .010 * a); canvas.scale(z, z); canvas.drawImage(image, -image.width() / 2, -image.height() / 2, _smooth(), skia.Paint(AntiAlias=True, Alphaf=alpha))
    canvas.restore(); canvas.drawRRect(box, _pen((1, .99, .95), alpha, .009))


def draw_doubt(canvas, v, t, film, where):
    import skia
    r = film['ratio']; a, left = t - v['start'], v['end'] - t; whole = skia.Rect.MakeWH(1, r); show = s.smooth(a / .14); cy = v['tile']; beat = 1 + .03 * math.sin(3.2 * a); canvas.drawRect(whole, skia.Paint(Color=_c((.995, .99, .985), show))); canvas.save(); canvas.translate(v['x'], cy - .08); canvas.scale(1, 1.30); canvas.drawRect(skia.Rect.MakeLTRB(-1, -2, 1, 2), skia.Paint(Shader=skia.GradientShader.MakeRadial((0, 0), .66 * beat * (.4 + .6 * s.far_out(a / .5)), [_c((.97, .34, .24), .95 * show), _c((.98, .48, .38), .72 * show), _c((1, .8, .75), 0)], [0, .45, 1]))); canvas.restore()
    ink = (.10, .035, .025); x, y = v['x'], v['y'] - max(-w[2] + w[3] for w in v['rows'][:1]) - .055; tag = s.back((a - .05) / .35)
    if tag > 0: canvas.save(); canvas.translate(x, max(.262, y)); canvas.scale(tag, tag); canvas.drawRRect(_round((-.062, -.027, .062, .027), .027), _pen(ink, 1, .0036)); p.glyphs(canvas, '???', 0, .014, .042, dict(font='swissbold', track=.03), ink); canvas.restore()
    for n, (word, wx, wy, em, style, big) in enumerate(v['rows']):
        b = a - .06 - .03 * n; e = s.far_out(b / .36)
        if b > 0: p.glyphs(canvas, word, x + wx, v['y'] + wy + .05 * (1 - e), em, style, ink, s.clamp(b / .10), .010 * (1 - e))
    b = a - .20
    if b <= 0: return
    ring = s.far_out(b / .9); alpha = 1 - s.smooth((b - .5) / .9); path = skia.Path()
    for n in range(97): u = 2 * math.pi * n / 96; c = (.14 + .085 * ring) * (1 + .07 * math.sin(3 * u + 2 * a) + .05 * math.sin(5 * u - 1.5 * a)); path.moveTo(x + c, cy) if not n else path.lineTo(x + c * math.cos(u), cy + c * math.sin(u))
    path.close(); canvas.drawPath(path, _pen((.62, .12, .06), .75 * alpha, .009)); one = .150; q = max(.01, s.back(b / .45)); canvas.translate(x, cy); canvas.scale(q, q); box = _round((-one, -one, one, one), .32 * one); canvas.drawRRect(box, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -one), (0, one)], [_c((.45, .03, .04)), _c((.07, .01, .02)), _c((.30, .02, .02))], [0, .5, 1]))); canvas.save(); canvas.clipRRect(box, skia.ClipOp.kIntersect, True); wave = skia.Path(); wave.moveTo(-one, one)
    for n in range(41): u = n / 40; wave.lineTo(-one + 2 * one * u, .045 + .030 * math.sin(5.2 * u + 1.8 * a) + .045 * u - .015)
    wave.lineTo(one, one); wave.close(); canvas.drawPath(wave, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, 0), (0, one)], [_c((1, .42, .30)), _c((.80, .12, .08))]))); canvas.drawPath(wave, _pen((1, .82, .72), .8, .004)); canvas.restore(); canvas.drawRRect(box, _pen((1, .45, .35), .8, .0045))
    if v['figure']: p.pixels(canvas, v['figure'], 0, -.006, min(.115, .24 / s.width(v['figure'], 'swissbold')), 'swissbold', WHITE)
    elif v['file']: image = s._image(v['file']); f = .165 / max(image.width(), image.height()); w, h = image.width() * f, image.height() * f; canvas.rotate(5 * math.sin(3 * b)); canvas.drawImageRect(image, skia.Rect.MakeXYWH(-w / 2, -h / 2 - .035, w, h), _smooth(), skia.Paint(AntiAlias=True))


DRAW = {'dawn': draw_dawn, 'dim': draw_dim, 'bits': draw_bits, 'marks': draw_marks, 'glow': draw_glow, 'pills': draw_pills, 'rows': draw_rows, 'sign': draw_sign, 'rings': draw_rings, 'diamonds': draw_diamonds, 'frame': draw_frame, 'doubt': draw_doubt}
