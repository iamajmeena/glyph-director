"""A small 3D room round the speaker, as in the Amber Studio reel: every letter, line and card is a flat piece at its own depth; one camera
flies through it. Things nearer than the speaker move faster and go out of focus, things behind him are hidden by his cut-out.

World: x = 0..1 is the width of the footage, y goes down in the same unit, z = 0 is the speaker, + is nearer to the camera.
A view is (zoom, px, py): the world point (px, py) is in the middle of the frame, zoom 1 shows the footage full width.
Zoom under 1 shows more room than was filmed: the empty room is mirrored outwards, the way editors do it."""
import math
from functools import lru_cache

F = 1.5                                    # how strong the perspective is
WHITE, ICE, ORANGE = (1, 1, 1), (.87, .965, 1), (.98, .60, .05)
GOLD = ((.968, .570, .035), (.972, .715, .150), (1, .965, .150))
RED = ((.66, .02, .04), (.86, .06, .07), (1, .24, .16))
CURTAIN = ((.56, .055, .05), (.76, .15, .15), (.58, .06, .05))            # Red Curtain: one soft beam of light down the middle of a flat red word
SCARLET, GREEN = (.86, .06, .09), (.10, .95, .12)
FONTS = {'pop': ('Poppins', 'SemiBold'), 'popbold': ('Poppins', 'Bold'), 'poplean': ('Poppins', 'BoldItalic'), 'soft': ('Montserrat', 'SemiBold'), 'tall': ('Anybody Compact', 'Regular'), 'bold': ('Inter', 'Bold'), 'thin': ('Inter', 'Medium'), 'script': ('Allura', 'Regular'), 'geo': ('Montserrat', 'ExtraBold'), 'caps': ('Montserrat', 'SemiBold'), 'light': ('Montserrat', 'Light'), 'lean': ('Montserrat', 'BlackItalic'), 'heavy': ('Archivo Black', 'Regular'), 'cond': ('Anton', 'Regular'), 'type': ('Inter', 'SemiBold'), 'black': ('Inter', 'Black'), 'swiss': ('Inter', 'Medium'), 'swissbold': ('Inter', 'SemiBold'), 'tight': ('Jakarta Reel', 'Medium'), 'tightlight': ('Jakarta Reel', 'Light'), 'tightbold': ('Jakarta Reel', 'Bold'), 'blocky': ('Outfit Reel', 'Black'), 'round': ('Outfit Reel', 'SemiBold'), 'didone': ('Prata', 'Regular'), 'flare': ('Alegreya Sans', 'Black'), 'steel': ('Six Caps', 'Regular'), 'sign': ('Whisper', 'Regular'), 'label': ('Bebas Neue', 'Regular'), 'light2': ('Inter', 'Light'), 'brush': ('Knewave', 'Regular'), 'dm': ('DM Serif Text', 'Regular'), 'hand': ('Gochi Hand', 'Regular'), 'bent': ('DM Serif Display', 'Italic'), 'gothic': ('UnifrakturCook', 'Bold'), 'typewriter': ('Courier Prime', 'Bold'), 'monte': ('MonteCarlo', 'Regular')}
ROOM = {'left': .26, 'right': .26, 'top': .62, 'bottom': .05}


# ---- time ------------------------------------------------------------------------------------------------------------------------

def clamp(v, a=0, b=1): return a if v < a else b if v > b else v
def out(p): p = clamp(p); return 1 - (1 - p) ** 3
def far_out(p): p = clamp(p); return 1 - (1 - p) ** 5
def back(p): p = clamp(p); return 1 + 2.5 * (p - 1) ** 3 + 1.5 * (p - 1) ** 2
def smooth(p): p = clamp(p); return p * p * (3 - 2 * p)


def move(name, a, k, n):
    """Where one letter is, a seconds after its word came. k, n: which letter of how many. None: not there yet.
    (x, y, z, turn x, turn y, turn z, size, opacity, blur, turn round the circle)"""
    rest = [0, 0, 0, 0, 0, 0, 1, 1, 0, 0]
    if a < 0: return None
    if name == 'box': return rest if a >= .09 else None
    if name == 'slip':                     # the whole word slips up from below right
        p = far_out(a / .42); return [.022 * (1 - p), .034 * (1 - p), 0, 0, 0, 0, 1, clamp(a / .17), 0, 0]
    if name == 'fly':                      # from the camera into its place, out of focus at first
        p = far_out(a / .26); return [.10 * (1 - p), .16 * (1 - p), .62 * (1 - p), 0, 0, -5 * (1 - p), 1, clamp(.25 + a / .10), .10 * (1 - p), 0]
    if name == 'letters':                  # one after the other, growing up from the line
        b = a - .045 * k
        if b < 0: return None
        p = back(b / .24); return [.03 * (1 - out(b / .2)), 0, 0, 0, 0, 0, .18 + .82 * p, clamp(b / .05), 0, 0]
    if name == 'wave':                     # flying in from below left, turning over; then the row still swings a little
        b = a - .038 * k
        if b < 0: return None
        p = far_out(b / .5); q = 1 - p; calm = math.exp(-3.2 * max(0, a - .25))
        return [-.34 * q, .62 * q - .035 * calm * math.sin(7 * a - .75 * k), .55 * q, 70 * q + 16 * calm * math.cos(7 * a - .75 * k), -75 * q + 14 * calm * math.sin(6 * a - .5 * k), -55 * q - 7 * calm * math.cos(7 * a - .75 * k), 1, clamp(b / .06), 0, 0]
    if name == 'orbit':                    # round the circle, a little too far, back
        p = 95 * (1 - far_out(a / .42)) - 9 * math.exp(-((a - .34) / .17) ** 2); return [0, 0, .16 * (1 - out(a / .35)), 0, 0, 0, 1, clamp(a / .07), 0, p]
    if name == 'glide': return [0, 0, .12 * (1 - out(a / .35)), 0, 0, 0, 1, clamp(a / .07), 0, 70 * (1 - far_out(a / .42))]          # the same without going too far: never into the word before it
    if name == 'flip':                     # round the head, edge on at first
        q = 1 - out(a / .45); return [0, 0, 0, 0, 84 * q, 0, 1, clamp(a / .06), 0, -70 * q]
    if name == 'write': return [0, 0, 0, 0, 0, 0, 1, clamp((a - .035 * k) / .09), 0, 0] if a >= .035 * k else None          # like a hand writing it
    if name == 'in':                       # letter after letter from the left, smeared
        b = a - .040 * k
        if b < 0: return None
        q = 1 - far_out(b / .32); return [-.30 * q, 0, 0, 0, 0, 0, 1, clamp(b / .08), .07 * q, 0]
    if name in ('dash', 'dash-'):          # the whole word races in from one side, smeared, and stands
        q = (1 - far_out(a / .34)) * (1 if name == 'dash' else -1); return [-.62 * q, 0, .10 * abs(q), 0, 0, 0, 1, clamp(a / .05), .05 * abs(q), 0]
    if name == 'drop': q = 1 - far_out(a / .32); return [0, -.09 * q, 0, 0, 0, 0, 1, clamp(a / .08), .04 * q, 0]          # a short fall: it starts under the chin, never over the face
    if name in ('sweep', 'sweep-'): q = 1 - far_out(a / .40); return [0, 0, .08 * q, 0, 0, 0, 1, clamp(a / .05), .03 * q, (78 if name == 'sweep' else -78) * q]          # along its circle
    if name == 'spring':                   # the neon sign: letter after letter out of nothing, a little too large, then calm
        b = a - .038 * k
        if b < 0: return None
        return [-.03 * (1 - out(b / .2)), 0, 0, 0, 0, 0, max(.05, back(b / .20)), clamp(b / .03), .02 * (1 - out(b / .16)), 0]
    if name == 'sprout':                   # tall letters shoot up from their middle, in no order
        b = a - .055 * (k * 5 % 7 if n > 3 else k)
        return None if b < 0 else [0, 0, 0, 0, 0, 0, .12 + .88 * far_out(b / .38), clamp(b / .05), 0, 0]
    if name == 'hop':                      # lands from a little above, too low, back; it is clear at once
        return [0, .042 * math.exp(-9 * a) * math.sin(17 * a - 1.1), 0, 0, 0, 0, 1, clamp(.15 + a / .10), 0, 0]
    if name == 'gild':                     # letter after letter out of a golden haze, rising a little
        b = a - .030 * k; q = 1 - out(b / .30); return None if b < 0 else [0, .014 * q, 0, 0, 0, 0, 1, clamp(b / .12), .030 * q, 0]
    if name == 'mist': q = 1 - out(a / .22); return [0, .010 * q, 0, 0, 0, 0, 1, clamp(a / .16), .030 * q, 0]          # comes out of a haze, quietly
    if name == 'fade': return [0, 0, 0, 0, 0, 0, 1, clamp(.30 + a / .10), 0, 0]
    if name == 'slide': q = 1 - far_out(a / .4); return [-.6 * q, 0, 0, 0, -25 * q, 0, 1, 1, 0, 0]
    return rest


# ---- letters ---------------------------------------------------------------------------------------------------------------------

@lru_cache(maxsize=64)
def _face(name):
    import skia, uharfbuzz as hb
    from .engine import font_files
    family, style = FONTS.get(name, (name, 'Regular'))
    path = str(font_files()[(family.lower(), style.lower().replace(' ', ''))]); face = skia.Typeface.MakeFromFile(path)
    return face, skia.Font(face, 1000), hb.Font(hb.Face(hb.Blob.from_file_path(path)))


@lru_cache(maxsize=4000)
def shape(text, font):
    """[(outline, where its middle is, width)] with one em = 1 and the line at y = 0. Letters that belong together (Hindi) stay together."""
    import skia, uharfbuzz as hb
    if not text: return ()
    face, pen, shaper = _face(font)
    if any(0x900 <= ord(c) < 0x980 for c in text) and not all(face.unicharToGlyph(ord(c)) for c in text if not c.isspace()):
        import skia as s, os
        path = next(p for p in ('C:/Windows/Fonts/Nirmala.ttc', 'C:/Windows/Fonts/Nirmala.ttf', 'C:/Windows/Fonts/NirmalaB.ttf') if os.path.exists(p))
        face = s.Typeface.MakeFromFile(path); pen = s.Font(face, 1000); shaper = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
    upm = shaper.face.upem; buffer = hb.Buffer(); buffer.add_str(text); buffer.guess_segment_properties(); hb.shape(shaper, buffer, {'kern': True, 'liga': False, 'lnum': True})
    groups, x = {}, 0; close = .026 * upm if font.startswith('swiss') else 0          # set tight, as headlines are
    for info, at in zip(buffer.glyph_infos, buffer.glyph_positions):
        outline = pen.getPath(info.codepoint) or skia.Path(); m = skia.Matrix(); m.setScaleTranslate(.001, .001, (x + at.x_offset) / upm, -at.y_offset / upm)
        moved = skia.Path(); outline.transform(m, moved); group = groups.setdefault(info.cluster, [skia.Path(), x / upm, 0]); group[0].addPath(moved); go = at.x_advance - close; group[2] += go / upm; x += go
    done = []
    for outline, left, wide in groups.values():
        m = skia.Matrix(); m.setTranslate(-(left + wide / 2), 0); centred = skia.Path(); outline.transform(m, centred); done.append((centred, left + wide / 2, wide))
    return tuple(done)


def width(text, font, track=0):
    letters = shape(text, font); return sum(w for *_, w in letters) + track * max(0, len(letters) - 1)


@lru_cache(maxsize=8)
def cap(font):
    bounds = shape('H', font)[0][0].getBounds(); return -bounds.top()


# ---- pieces: plain dictionaries, so that they can be sent to helper processes ----------------------------------------------------

def word(text, start, end, spot, size, font='bold', fill='white', how='box', turn=(0, 0, 0), behind=False, tall=1, track=-.045, glow=0, circle=None, align=0, order=0, slant=0, shine=False, upper=False, soft=0, step=0):
    """size: em in world units. align: -1 left, 0 middle, 1 right. circle: (radius, middle angle, under) puts it on a circle round `spot`."""
    text = text.upper() if upper else text
    return dict(kind='word', text=text, start=start, end=end, spot=tuple(spot), size=size, font=font, fill=fill, how=how, turn=turn, behind=behind, tall=tall, track=track,
                glow=glow, circle=circle, align=align, order=order, slant=slant, shine=shine, soft=soft, step=step)


def line_of(points, start, end, z=0, wide=.012, grow=.5, fill=ORANGE, glow=0, behind=False, gone=0, profile='leaf'):
    """A line that draws itself. points: world (x, y). gone: seconds after which its tail starts to follow, 0 = it stays."""
    return dict(kind='line', points=[tuple(p) for p in points], start=start, end=end, spot=(0, 0, z), wide=wide, grow=grow, fill=fill, glow=glow, behind=behind, gone=gone, profile=profile)


def _matrix(piece, letter, m, view, size):
    """3 x 3 matrix from the flat letter (one em = 1) to the frame, and its depth."""
    import numpy as np
    zoom, px, py = view; W, H = size; X, Y, Z = piece['spot']; em = piece['size']
    def turn(rx, ry, rz):
        a, b, c = (math.radians(v) for v in (rx, ry, rz)); ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
        return np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]]) @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]) @ np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])
    x, y, own = letter; grow = m[6]; local = turn(m[3], m[4], m[5] + own); middle = -.36 * em * piece['tall']
    shape3 = local @ np.diag([em * grow, em * piece['tall'] * grow, em * grow]); shape3[:, 1] += math.tan(math.radians(piece['slant'])) * -shape3[:, 0]
    at = np.array([x + m[0], y + m[1], m[2]], float)
    if m[3] or m[4] or m[5]: at = at + np.array([0, middle, 0]) - local @ np.array([0, middle * grow, 0])
    whole = turn(*piece['turn']); shape3 = whole @ shape3; at = whole @ at + np.array([X, Y, Z])
    return shape3, at


def _flat(shape3, at, view, size, deep=0):
    import skia
    zoom, px, py = view; W, H = size; c = F / zoom
    rows = []
    for axis, middle, half in ((0, px, W / 2), (1, py, H / 2)):
        rows.append([F * W * shape3[axis][0] - half * shape3[2][0], F * W * shape3[axis][1] - half * shape3[2][1], F * W * (at[axis] + shape3[axis][2] * deep - middle) + half * (c - at[2] - shape3[2][2] * deep)])
    rows.append([-shape3[2][0], -shape3[2][1], c - at[2] - shape3[2][2] * deep])
    if rows[2][2] < .08: return None
    m = skia.Matrix(); m.setAll(*[float(v / rows[2][2]) for row in rows for v in row]); return m


def on_screen(point, view, ratio):
    """World point -> shares of the frame. ratio: frame height / width."""
    zoom, px, py = view; k = F / (F / zoom - point[2]); return ((point[0] - px) * k + .5, ((point[1] - py) * k) / ratio + .5)


def in_world(sx, sy, z, view, ratio):
    zoom, px, py = view; k = F / (F / zoom - z); return ((sx - .5) / k + px, (sy - .5) * ratio / k + py, z)


def unit(z, view): return (F / view[0] - z) / F       # world length of one frame width at that depth


def _colour(rgb, alpha=1):
    import skia
    return skia.Color(*(int(clamp(v) * 255 + .5) for v in rgb), int(clamp(alpha) * 255 + .5))


def letters_of(piece):
    """[(outline, (x, y, own turn), order)] of a word in its own plane."""
    shapes = shape(piece['text'], piece['font']); em, track = piece['size'], piece['track']; total = width(piece['text'], piece['font'], track) * em
    result, x = [], -total / 2 * (1 + piece['align'])
    for i, (outline, _, wide) in enumerate(shapes):
        middle = x + wide * em / 2; x += (wide + track) * em
        if piece['circle']:
            r, centre, under = piece['circle']; angle = centre + math.degrees(middle / r) * (1 if not under else 1); q = math.radians(angle)
            spot = (r * math.sin(q), r * math.cos(q) * (1 if under else -1), -angle if under else angle)
        else: spot = (middle, 0, 0)
        result.append((outline, spot, i + piece['order']))
    return result, total


def at_height(piece, t):
    """A word that keeps getting taller while he speaks: piece['stretch'] = (from, to, height at first); its middle stays where it is."""
    if piece.get('ride'):                                                     # handwriting that lies on the upper edge of such a word goes up with it
        big, above = piece['ride']; now = at_height(big, t); x, _, z = piece['spot']; return {**piece, 'ride': None, 'spot': (x, now['spot'][1] - big['size'] * now['tall'] * cap(big['font']) + above, z)}
    if not piece.get('stretch'): return piece
    a, b, low = piece['stretch']; k = low + (1 - low) * smooth((t - a) / max(.1, b - a)); x, y, z = piece['spot']
    return {**piece, 'tall': piece['tall'] * k, 'spot': (x, y - piece['size'] * piece['tall'] * cap(piece['font']) * (1 - k) / 2, z)}


def draw_word(canvas, piece, t, view, size, focus):
    import skia
    a = t - piece['start']
    if a < 0 or t >= piece['end'] or any(x <= t < y for x, y in piece.get('hide', ())): return
    if piece.get('settle'): from .minimal_paint import settle; piece = settle(piece, t)
    if piece.get('chill'): from .night_paint import chill; piece = chill(piece, a)
    if piece['how'] == 'pixels' and a < .42 and not piece.get('built'): from .night_paint import pixels; return pixels(canvas, piece, t, view, size, focus)
    dim = 1
    for n, pushed in enumerate(piece.get('pushed', ())):                       # a typed line goes up when the next one starts, and out when the one after it does
        q = out((t - pushed) / .22); piece = {**piece, 'spot': (piece['spot'][0], piece['spot'][1] - piece['row'] * q, piece['spot'][2])}; dim *= 1 if piece.get('keep') else 1 - (.62 if not n else 1) * q
    if dim < .02: return
    for knock in piece.get('knocks', ()):                                      # another heavy word has landed beside it
        b = t - knock
        if 0 < b < .5: q = math.exp(-9 * b); piece = {**piece, 'spot': (piece['spot'][0], piece['spot'][1] - .024 * q * math.sin(15 * b), piece['spot'][2])}
    if piece.get('count'):                                                     # a number runs to its value
        low, value, long = piece['count']; piece = {**piece, 'text': str(round(low + (value - low) * out(a / long)))}
    piece = at_height(piece, t); letters, total = letters_of(piece); em = piece['size']; W, H = size; high = cap(piece['font'])
    if piece['how'] == 'box' and a < .09:                                      # the word is a white box for three frames
        shape3, at = _matrix(piece, (-total / 2 * piece['align'], 0, 0), move('', 1, 0, 1), view, size); m = _flat(shape3, at, view, size)
        if m:
            canvas.save(); canvas.concat(m); half = total / em / 2 + .06
            canvas.drawRect(skia.Rect.MakeLTRB(-half, -high - .12, half, .14), skia.Paint(Color=_colour(WHITE, .5), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .12)))
            canvas.drawRect(skia.Rect.MakeLTRB(-half, -high - .12, half, .14), skia.Paint(Color=_colour(WHITE), AntiAlias=True)); canvas.restore()
        return
    bloom = clamp((t - piece['end'] + .18) / .18) if piece.get('bloom') else 0          # it burns out into white light
    everything = []                                                            # nothing fades: a scene ends with a hard cut
    for outline, spot, k in letters:
        m = move(piece['how'], a, k, len(letters))
        if piece['how'] == 'type':                                             # every letter is a wrong one for two frames
            b = a - piece['step'] * k; m = [0, 0, 0, 0, 0, 0, 1, dim, 0, 0] if b >= 0 else None
            if 0 <= b < .07 and len(piece['text']) > 1 and piece['text'].isascii(): outline = shape('sgrthkvejf'[(7 * k + int(b * 30) * 3 + len(letters)) % 10], piece['font'])[0][0]
        if piece['how'] == 'soft': from .minimal_paint import soft as rising; x, y, seen = rising(a, em, 'soft'); m = [x, y, 0, 0, 0, 0, 1, seen, 0, 0]
        if piece['how'] == 'drag': from .minimal_paint import drag; x, y = drag(a); m = [.30 * x * unit(piece['spot'][2], view), .16 * y * unit(piece['spot'][2], view), 0, 0, 0, 0, 1, clamp(a / .08), 0, 0]
        if piece['how'] == 'grow':
            p = .12 + .88 * out(a / .36); left = -total / 2 * (1 + piece['align']); m = [(spot[0] - left) * (p - 1), -em * piece['tall'] * high * (1 - p), 0, 0, 0, 0, p, 1, 0, 0]
        if piece['how'] == 'gather':                                           # the letters lie over each other in the middle and slide apart, the last ones still small
            p = far_out(a / .42); late = k / max(1, len(letters) - 1); m = [-.42 * spot[0] * (1 - p), .05 * em * (1 - p) * (1 if k % 2 else -1), 0, 0, 0, (7 if k % 2 else -7) * (1 - p), 1 - .55 * late * (1 - out(a / .30)), clamp(a / .05), 0, 0]
        if piece['how'] == 'heave':                                            # the whole row is thrown in from below, tilted, and settles
            q = 1 - far_out(a / .36); lean = 24 * q * piece.get('side', 1); m = [.20 * q * piece.get('side', 1), .26 * q + spot[0] * math.tan(math.radians(lean)), 0, 0, 0, lean, 1, clamp(a / .06), .012 * q, 0]
        if piece['how'] == 'toss': q = 1 - back(a / .36); m = [0, .50 * em * q * piece.get('side', 1), 0, 0, 0, 0, 1, clamp(a / .05), .05 * em * max(0, q), 0]          # every word comes from another height
        if m is None: continue
        if piece.get('scatter'): from .cast_paint import scattered; m = scattered(m, a, k, len(letters))
        if piece.get('melt') and piece['end'] - t < .14: q = clamp((piece['end'] - t) / .14); m = [*m[:7], m[7] * q, m[8] + .014 * (1 - q), m[9]]          # it leaves as softly as it came
        if piece['how'] == 'gild': m[8] *= em / .085                            # the haze is as large as the letter
        if piece['how'] == 'sprout': m[1] = -em * piece['tall'] * high * (1 - m[6]) / 2
        if piece.get('shrink'): q = smooth((t - piece['shrink'] - .016 * k) / .15); p = 1 - .62 * q; m = [m[0], m[1] - em * high * (1 - p) / 2, *m[2:6], m[6] * p, m[7] * (1 - q) ** .7, *m[8:]]          # the letters shrink where they stand, the first one first
        if piece.get('leave'): m = [m[0] + 1.15 * piece['leave'] * clamp((t - piece['end'] + .20) / .20) ** 2, *m[1:]]
        if bloom: m = [*m[:8], m[8] + .020 * bloom, m[9]]
        if piece.get('drift'): m = [*m[:2], m[2] + piece['drift'] * min(3, a), *m[3:]]          # comes slowly nearer
        if piece.get('off') and piece['end'] - t < .15:                          # leaves towards the viewer, the nearest word first
            q = (1 - (piece['end'] - t) / .15) ** 2; m = [*m[:2], m[2] + (.45 + 1.6 * piece['spot'][2]) * q, *m[3:8], m[8] + .10 * q, m[9]]
        if m[9] and piece['circle']:
            r, _, under = piece['circle']; q = math.radians((spot[2] if not under else -spot[2]) + m[9]); spot = (r * math.sin(q), r * math.cos(q) * (1 if under else -1), math.degrees(-q if under else q)); m = [*m[:9], 0]
        shape3, at = _matrix(piece, spot, m, view, size); flat = _flat(shape3, at, view, size)
        if flat is None: continue
        distance = F / view[0] - at[2]; blur = piece['soft'] + m[8] + focus * max(0, abs(1 / distance - view[0] / F) - .055) * (1.0 if at[2] > 0 else .35)
        everything.append((outline, spot, shape3, at, flat, m[7], blur / max(em, 1e-6) * unit(at[2], view)))
    if not everything: return
    if bloom:
        for wide, strong in ((.42, .55), (.12, .9)):
            for outline, _, _, _, flat, alpha, blur in everything: canvas.save(); canvas.concat(flat); canvas.drawPath(outline, skia.Paint(Color=_colour(WHITE, strong * bloom * alpha), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, wide * (.4 if piece['font'] == 'steel' else 1)))); canvas.restore()
    if piece['fill'] == 'sky':                                                 # a thin dark lower side
        for n in range(3, 0, -1):
            for outline, _, _, _, flat, alpha, blur in everything: canvas.save(); canvas.concat(flat); canvas.translate(.004 * n, .009 * n / piece['tall']); canvas.drawPath(outline, skia.Paint(Color=_colour((.07, .20, .31), alpha), AntiAlias=True, **({'MaskFilter': skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)} if blur > .004 else {}))); canvas.restore()
    neon = piece['fill'] == 'neon'
    if neon:                                                                   # the wall takes the light; the word itself is flat
        hue = piece['hue']; warm = clamp((t - piece['cool']) / .16) if piece.get('cool') else 0; tint = tuple(c + (1 - c) * warm for c in hue)
        for wide, strong in (((.55, .62), (.22, .55)) if piece.get('grain') else ((.30, .50), (.10, .42))):
            for outline, _, _, _, flat, alpha, blur in everything: canvas.save(); canvas.concat(flat); canvas.drawPath(outline, skia.Paint(Color=_colour(tint, strong * alpha * (1 - .45 * warm)), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, wide))); canvas.restore()
    if piece.get('ember'):                                                     # red light round a red word in the dark
        for outline, _, _, _, flat, alpha, blur in everything: canvas.save(); canvas.concat(flat); canvas.drawPath(outline, skia.Paint(Color=_colour((1, .05, .04), .75 * alpha), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .16))); canvas.restore()
    if piece.get('aura'):                                                      # coloured light round the letters
        for wide, strong in ((.30, .55), (.10, .60)):
            for outline, _, _, _, flat, alpha, blur in everything: canvas.save(); canvas.concat(flat); canvas.drawPath(outline, skia.Paint(Color=_colour(piece['aura'], strong * alpha * piece.get('aura_by', 1)), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, wide))); canvas.restore()
    if piece['glow'] and not neon:
        for outline, _, _, _, flat, alpha, blur in everything:
            canvas.save(); canvas.concat(flat); canvas.drawPath(outline, skia.Paint(Color=_colour(WHITE if piece['fill'] != 'orange' else ORANGE, piece['glow'] * alpha * (.35 if piece['fill'] == 'orange' else 1)), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .13 + blur))); canvas.restore()
    if piece['fill'] in ('curtain', 'steel'):                                  # a thin dark red side, so that the word stands in the room
        steel = piece['fill'] == 'steel'
        for n in range(8 if steel else 6, 0, -1):
            for outline, _, shape3, at, _, alpha, blur in everything:
                side = _flat(shape3, at, view, size, (-.030 if steel else -.022) * n)
                if side: canvas.save(); canvas.concat(side); canvas.drawPath(outline, skia.Paint(Color=_colour((.60 - .035 * n, .07 - .006 * n, .035) if steel else (.27 - .02 * n, .012, .012), alpha), AntiAlias=True, **({'MaskFilter': skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)} if blur > .004 else {}))); canvas.restore()
    for outline, spot, _, _, flat, alpha, blur in everything:
        canvas.save(); canvas.concat(flat); soft = {'MaskFilter': skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)} if blur > .004 else {}
        if piece['fill'] in ('gold', 'red'):
            tones = GOLD if piece['fill'] == 'gold' else RED; l, r = (-total / 2 * (1 + piece['align']) - spot[0]) / em, (total / 2 * (1 - piece['align']) - spot[0]) / em
            if piece['circle']: l, r = -1, 1
            w, h = r - l, high * piece['tall']; gx, gy = w / (w * w + h * h), h * piece['tall'] / (w * w + h * h); long = gx * gx + gy * gy          # one diagonal over the whole word, true on the screen although the letters are stretched
            shader = skia.GradientShader.MakeLinear([(l, -high), (l + gx / long, -high + gy / long)], [_colour(c) for c in tones], [.08, .5, .92])
            paint = skia.Paint(AntiAlias=True, Shader=shader, **soft); paint.setAlphaf(alpha); canvas.drawPath(outline, paint)
            if not blur > .004:
                canvas.save(); canvas.clipPath(outline, skia.ClipOp.kIntersect, True)
                edge = (1, .97, .70) if piece['fill'] == 'gold' else (1, .42, .34)
                light = skia.GradientShader.MakeLinear([(0, -high), (0, 0)], [_colour(edge, .60 * alpha), _colour(edge, .28 * alpha), _colour(edge, .10 * alpha)], [0, .5, 1])
                canvas.drawPath(outline, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.013, Shader=light))
                if piece['shine'] and .22 < a < .75:
                    p = (a - .22) / .53; middle = l + (r - l) * (1.25 - 1.6 * p); half = .16 * (r - l); lean = .25 * (r - l)
                    glare = skia.GradientShader.MakeLinear([(middle - half, 0), (middle + half, lean * .35)], [_colour(WHITE, 0), _colour(WHITE, .95), _colour(WHITE, 0)])
                    canvas.drawPath(outline, skia.Paint(AntiAlias=True, Shader=glare))
                canvas.restore()
        elif piece['fill'] == 'sky':                                           # blue with soft clouds in it
            m = skia.Matrix(); m.setAll(1 / 190, 0, .37 * spot[2] / 90 + spot[0] / em, 0, 1 / 190, -1, 0, 0, 1)
            paint = skia.Paint(AntiAlias=True, Shader=_clouds().makeShader(skia.TileMode.kMirror, skia.TileMode.kMirror, skia.SamplingOptions(skia.FilterMode.kLinear), m), **soft); paint.setAlphaf(alpha); canvas.drawPath(outline, paint)
            canvas.drawPath(outline, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -high), (0, 0)], [_colour((.62, .84, 1), .22 * alpha), _colour((.2, .5, .7), 0), _colour((.05, .22, .36), .34 * alpha)], [0, .5, 1]), **soft))
        elif neon:
            if piece.get('grain'):                                             # one soft beam of white light lies over two letters and wanders on; a dark lower edge
                l, r = (-total / 2 * (1 + piece['align']) - spot[0]) / em, (total / 2 * (1 - piece['align']) - spot[0]) / em; w = r - l; middle = .26 + .05 * min(3, a); pale = tuple(c + (1 - c) * .62 for c in hue); deep = tuple(c * .84 for c in hue)
                canvas.save(); canvas.translate(.014, .030 / piece['tall']); canvas.drawPath(outline, skia.Paint(Color=_colour(tuple(.22 * c for c in hue), .9 * alpha), AntiAlias=True)); canvas.restore()
                paint = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(l, 0), (r, -.12 * w)], [_colour(hue), _colour(pale), _colour(hue), _colour(deep)], [max(0, middle - .20), middle, middle + .20, 1]), **soft)
            else: paint = skia.Paint(Color=_colour(tint), AntiAlias=True, **soft)
            paint.setAlphaf(alpha); canvas.drawPath(outline, paint)
        elif piece['fill'] in ('lime', 'cobalt'):                              # flat paint, lighter to the right, with a thin bright edge
            from .lime_paint import COBALT, LIME
            left, right = LIME if piece['fill'] == 'lime' else COBALT; l, r = (-total / 2 * (1 + piece['align']) - spot[0]) / em, (total / 2 * (1 - piece['align']) - spot[0]) / em
            paint = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(l, 0), (r, -.3)], [_colour(left), _colour(right)]), **soft); paint.setAlphaf(alpha); canvas.drawPath(outline, paint)
            if piece['font'] == 'tall': canvas.clipPath(outline, skia.ClipOp.kIntersect, True); canvas.drawPath(outline, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.020, Shader=skia.GradientShader.MakeLinear([(0, -high), (0, 0)], [_colour((.95, 1, .80), .60 * alpha), _colour((.95, 1, .80), .10 * alpha)])))
        elif piece['fill'].startswith('glass'): from .podcast_paint import glass; glass(canvas, outline, spot[0] / em, total / em, high, alpha, soft, len(piece['text']) + ord(piece['text'][0]), piece['fill'])
        elif piece['fill'] in ('marigold', 'ruby', 'azure'): from .headline_paint import enamel; enamel(canvas, outline, spot[0] / em, total / em, high, alpha, soft, piece['fill'], (t - piece.get('shine', 1e9)) / .50)
        elif piece['fill'] in ('rose', 'jade') and not (piece['how'] == 'gild' and blur > .06): from .silk_paint import satin; satin(canvas, outline, (-total / 2 * (1 + piece['align']) - spot[0]) / em, (total / 2 * (1 - piece['align']) - spot[0]) / em, high, alpha, soft, piece['fill'])
        elif piece['fill'] in ('cyan', 'slate', 'alarm'): from .night_paint import wash; wash(canvas, outline, (-total / 2 * (1 + piece['align']) - spot[0]) / em, (total / 2 * (1 - piece['align']) - spot[0]) / em, high, alpha, soft, piece['fill'], a)
        elif piece['fill'] in ('rich', 'steel'): from .gild_paint import letters as gild_letters; gild_letters(canvas, outline, high, alpha, soft, piece, a)
        elif piece['fill'] in ('fresh', 'warn'): from .fresh_paint import letters as fresh_letters; fresh_letters(canvas, outline, high, alpha, soft, piece, a)
        elif piece['fill'] in ('lilac', 'hollow', 'sheen'): from .cast_paint import letters as cast_letters; cast_letters(canvas, outline, high, alpha, soft, piece, a)
        elif piece['fill'] in ('veil', 'veil_ink'): from .minimal_paint import veil; veil(canvas, outline, high, alpha, soft, piece, a)
        elif piece['fill'] == 'blaze': from .simple_paint import blaze; blaze(canvas, outline, (-total / 2 * (1 + piece['align']) - spot[0]) / em, (total / 2 * (1 - piece['align']) - spot[0]) / em, high, alpha, soft)
        elif piece['fill'] == 'lemon': from .flash_paint import lemon; lemon(canvas, outline, (-total / 2 * (1 + piece['align']) - spot[0]) / em, (total / 2 * (1 - piece['align']) - spot[0]) / em, high, alpha, soft)
        elif piece['fill'] == 'flame':                                         # a burning outline, nearly empty inside
            hot = 1 - .10 * abs(math.sin(23 * a) * math.sin(9.1 * a))
            for wide, strong, tone in ((.16, .55, (1, .30, .02)), (.05, .85, (1, .42, .05))): canvas.drawPath(outline, skia.Paint(Color=_colour(tone, strong * hot * alpha), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=wide * .5, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, wide)))
            canvas.drawPath(outline, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -high), (0, 0)], [_colour((.95, .36, .04), .62 * alpha), _colour((.40, .10, .01), .55 * alpha)]))); canvas.drawPath(outline, skia.Paint(Color=_colour((1, .74, .30), hot * alpha), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.022))
        elif piece['fill'] in ('chrome', 'redchrome'):                         # bent metal: light and dark bands, a bright edge
            red = piece['fill'] == 'redchrome'; bands = [(1, 1, 1), (.80, .80, .83), (.26, .26, .29), (.97, .97, 1), (.60, .60, .64)] if not red else [(1, .62, .60), (.90, .06, .09), (.34, .0, .02), (.96, .16, .18), (.55, .01, .03)]
            for n in range(5, 0, -1): canvas.save(); canvas.translate(.006 * n, .010 * n); canvas.drawPath(outline, skia.Paint(Color=_colour((.10, .10, .11) if not red else (.20, 0, .01), alpha), AntiAlias=True, **soft)); canvas.restore()
            paint = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(-.08, -high), (.10, 0)], [_colour(c) for c in bands], [0, .34, .52, .60, 1]), **soft); paint.setAlphaf(alpha); canvas.drawPath(outline, paint)
            if not blur > .004: canvas.clipPath(outline, skia.ClipOp.kIntersect, True); canvas.drawPath(outline, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.040, Color=_colour((1, 1, 1), .75 * alpha), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .010)))
        elif piece['fill'] == 'steel':                                         # white that turns to grey steel at the foot, a thin bright edge
            paint = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -high), (0, 0)], [_colour((.965, .95, .965)), _colour((.96, .945, .96)), _colour((.645 + .3 * bloom, .635 + .3 * bloom, .65 + .3 * bloom))], [0, .40, .92]), **soft); paint.setAlphaf(alpha); canvas.drawPath(outline, paint)
            if not blur > .004: canvas.clipPath(outline, skia.ClipOp.kIntersect, True); canvas.drawPath(outline, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.007, Color=_colour(WHITE, .8 * alpha)))
        elif piece['fill'] == 'curtain':
            l, r = (-total / 2 * (1 + piece['align']) - spot[0]) / em, (total / 2 * (1 - piece['align']) - spot[0]) / em
            paint = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(l, -high), (r, -high * .4)], [_colour(c) for c in CURTAIN], [.12, .46, .85]), **soft); paint.setAlphaf(alpha); canvas.drawPath(outline, paint)
            if not blur > .004:
                canvas.clipPath(outline, skia.ClipOp.kIntersect, True); canvas.drawPath(outline, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.016, Shader=skia.GradientShader.MakeLinear([(0, -high), (0, 0)], [_colour((1, .45, .42), .75 * alpha), _colour((1, .30, .28), .22 * alpha), _colour((1, .3, .3), .05 * alpha)], [0, .25, 1])))
        else:
            tone = {'black': (.02, .015, .015), 'cream': (.98, .957, .885), 'pale': (.886, .922, .60), 'ink': (.05, .06, .04), 'tag_lime': (.40, .74, .02), 'tag_cobalt': (.12, .32, .98), 'scarlet': SCARLET, 'white': WHITE, 'ice': ICE, 'orange': ORANGE, 'wine': (.46, .0, .035), 'tangerine': (1, .560, .030), 'lamp': (.890, .080, .020), 'signal': (1, .78, .04), 'soot': (.05, .012, .012), 'sun': (.992, .769, .235), 'paint': (.941, .294, .165), 'rose': (.95, .18, .33), 'jade': (.15, .53, .45), 'loss': (.93, .20, .30), 'title': (.05, .60, .92), 'ink_yellow': (.925, .955, .06), 'ink_red': (.86, .03, .09)}.get(piece['fill'], WHITE)
            if piece['how'] == 'gild': from .silk_paint import gilded; tone = gilded(tone, blur)
            tone = piece.get('tint') or tone
            if piece['font'] == 'tall' and piece['fill'] == 'white' and not piece.get('tint'):
                paint = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, -high), (0, .15)], [_colour(WHITE), _colour(WHITE), _colour((.70, .72, .76))], [0, .55, 1]), **soft); paint.setAlphaf(alpha)
            else: paint = skia.Paint(Color=_colour(tone, alpha), AntiAlias=True, **soft)
            if piece.get('rim'): canvas.drawPath(outline, skia.Paint(Color=_colour(WHITE, alpha), AntiAlias=True, Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=piece['rim'], StrokeJoin=skia.Paint.kRound_Join))
            if piece.get('bold'): paint.setStyle(skia.Paint.kStrokeAndFill_Style); paint.setStrokeWidth(piece['bold']); paint.setStrokeJoin(skia.Paint.kRound_Join)
            if piece.get('worn'): from .ink_paint import wear; canvas.saveLayer(); canvas.drawPath(outline, paint); wear(canvas, outline, ord(piece['text'][0]) + round(60 * abs(spot[0]))); canvas.restore()
            elif piece.get('dry'): from .brush_paint import scratches; canvas.saveLayer(); canvas.drawPath(outline, paint); scratches(canvas, outline, int(spot[2]) + ord(piece['text'][0]) + round(40 * spot[0])); canvas.restore()
            else: canvas.drawPath(outline, paint)
        canvas.restore()


# ---- lines, frames, patterns, cards ----------------------------------------------------------------------------------------------

def _plane(piece, view, size, turn=(0, 0, 0), spot=None):
    shape3, at = _matrix({'spot': spot or piece['spot'], 'size': 1, 'tall': 1, 'slant': 0, 'turn': turn}, (0, 0, 0), move('', 1, 0, 1), view, size); return _flat(shape3, at, view, size)


def draw_line(canvas, piece, t, view, size, focus):
    import skia
    a = t - piece['start']
    if a < 0 or t >= piece['end']: return
    m = _plane(piece, view, size)
    if m is None: return
    points = piece['points']; head = far_out(a / piece['grow']) if piece['profile'] != 'comet' else smooth(a / piece['grow']); tail = smooth((a - piece['gone']) / piece['grow']) if piece['gone'] else 0
    if head - tail < piece.get('least', .01): return
    halo = piece['halo'] if piece.get('halo') else (1, .42, .02) if tuple(piece['fill']) != GREEN else GREEN
    n = 72; run = []
    for i in range(n + 1):
        q = (tail + (head - tail) * i / n) * (len(points) - 1); j = min(len(points) - 2, int(q)); f = q - j; run.append((points[j][0] + (points[j + 1][0] - points[j][0]) * f, points[j][1] + (points[j + 1][1] - points[j][1]) * f))
    left, right = [], []
    for i, (x, y) in enumerate(run):
        bx, by = run[max(0, i - 1)]; cx, cy = run[min(n, i + 1)]; dx, dy = cx - bx, cy - by; long = math.hypot(dx, dy) or 1; p = i / n
        share = math.sin(math.pi * clamp(p, .002, .998)) ** .7 if piece['profile'] in ('leaf', 'comet') else 1 if piece['profile'] == 'even' else clamp(.12 + 1.25 * p, 0, 1)          # 'ribbon' starts thin and stays thick
        w = piece['wide'] / 2 * share; left.append((x - dy / long * w, y + dx / long * w)); right.append((x + dy / long * w, y - dx / long * w))
    path = skia.Path(); path.moveTo(*left[0]); [path.lineTo(*p) for p in left[1:] + right[::-1]]; path.close(); canvas.save(); canvas.concat(m)
    if piece['glow']:
        for wide, alpha in ((.030, .55), (.012, .8)): canvas.drawPath(path, skia.Paint(Color=_colour(halo, alpha * piece['glow']), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, wide)))
    canvas.drawPath(path, skia.Paint(Color=_colour(piece['fill']), AntiAlias=True)); canvas.restore()


def draw_frame(canvas, piece, t, view, size, focus):
    """A thin dashed frame that grows with the word."""
    import skia
    a = t - piece['start']
    if a < 0 or t >= piece['end']: return
    m = _plane(piece, view, size)
    if m is None: return
    x0, y0, x1, y1 = piece['box']; p = .12 + .88 * out(a / .36); x1, y1 = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
    canvas.save(); canvas.concat(m); dash = .011
    canvas.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), skia.Paint(Color=_colour(WHITE, .95), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0036, PathEffect=skia.DashPathEffect.Make([dash, dash * .75], -a * .02)))
    canvas.restore()


def draw_ring(canvas, piece, t, view, size, focus):
    """The bright ring with an arrow that lies inside the gold letters (clipped to them)."""
    import skia
    a = t - piece['start'] - .1; w = piece['word']
    if a < 0 or t >= piece['end']: return
    clip = skia.Path()
    for outline, spot, k in letters_of(w)[0]:
        m = _flat(*_matrix(w, spot, move('', 1, 0, 1), view, size), view, size)
        if m: p = skia.Path(); outline.transform(m, p); clip.addPath(p)
    m = _plane(piece, view, size); x, y, r = piece['ring']; p = far_out(a / .5); q = .12 + .88 * out((t - w['start']) / .36); X, Y, _ = w['spot']; Y -= w['size'] * w['tall'] * cap(w['font'])
    if w['how'] == 'grow' and q < 1:                                           # grows out of the corner together with its word
        g = skia.Matrix(); g.setAll(q, 0, X * (1 - q), 0, q, Y * (1 - q), 0, 0, 1); back_ = skia.Matrix(); m.invert(back_); grown = skia.Matrix.Concat(m, g); moved = skia.Path(); clip.transform(skia.Matrix.Concat(grown, back_), moved); clip = moved; m = grown
    canvas.save(); canvas.clipPath(clip, skia.ClipOp.kIntersect, True); canvas.concat(m)
    band = skia.Path(); outer = skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r); inner = skia.Rect.MakeLTRB(x - .62 * r, y - .74 * r, x + .80 * r, y + .80 * r)
    band.addOval(outer); band.addOval(inner); band.setFillType(skia.PathFillType.kEvenOdd)
    tones = skia.GradientShader.MakeLinear([(x - r, y - r), (x + r, y + r)], [_colour((1, .90, .10), .55 * p), _colour((1, 1, .05), .8 * p), _colour((.93, 1, .15), .8 * p)])
    canvas.drawPath(band, skia.Paint(AntiAlias=True, Shader=tones)); arrow = skia.Path(); tip = x - r * (1.0 + .75 * p)
    arrow.moveTo(tip, y + .05 * r); arrow.lineTo(tip + .55 * r, y - .50 * r); arrow.lineTo(tip + .55 * r, y + .60 * r); arrow.close(); canvas.drawPath(arrow, skia.Paint(AntiAlias=True, Color=_colour((1, .97, .05), p))); canvas.restore()


def draw_cracks(canvas, piece, t, view, size, focus):
    """The big word breaks: dark cracks run from one point through its letters."""
    import skia, random
    a = t - piece['start']; w = at_height(piece['word'], t)
    if a < 0 or t >= piece['end']: return
    clip = skia.Path()
    for outline, spot, k in letters_of(w)[0]:
        m = _flat(*_matrix(w, spot, move('', 1, 0, 1), view, size), view, size)
        if m: p = skia.Path(); outline.transform(m, p); clip.addPath(p)
    box = clip.getBounds(); W = size[0]; dice = random.Random(5); grow = far_out(a / .22); canvas.save(); canvas.clipPath(clip, skia.ClipOp.kIntersect, True)
    for cx, cy, count, turned in ((.24, .62, 11, .1), (.74, .40, 12, .3)):
        cx, cy = box.left() + cx * box.width(), box.top() + cy * box.height()
        for i in range(count):
            q = 2 * math.pi * (i + turned + .5 * dice.random()) / count; long = W * (.16 + .46 * dice.random()); path = skia.Path(); path.moveTo(cx, cy); x, y, steps = cx, cy, 7
            for n in range(1, steps + 1):
                q += dice.uniform(-.22, .22); far = long / steps * (1 if n <= grow * steps else 0); x += far * math.cos(q); y += far * math.sin(q); path.lineTo(x, y)
            thick = W * dice.uniform(.0022, .0052)
            for shift, colour, wide in ((.0016 * W, _colour((1, .42, .40), .50), thick), (0, _colour((.045, 0, 0)), thick)): canvas.save(); canvas.translate(shift, shift); canvas.drawPath(path, skia.Paint(Color=colour, AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=wide, StrokeJoin=skia.Paint.kMiter_Join)); canvas.restore()
    canvas.restore()


def draw_cone(canvas, piece, t, view, size, focus):
    """A beam that opens from a word to the edge of the frame, full of dots that wander outwards; some turn orange."""
    import skia
    a = t - piece['start']
    if a < 0 or t >= piece['end']: return
    m = _plane(piece, view, size); (x, y), (ax, ay), (bx, by) = piece['corners']; p = far_out(a / .4); ax, ay, bx, by = x + (ax - x) * p, y + (ay - y) * p, x + (bx - x) * p, y + (by - y) * p
    beam = skia.Path(); beam.moveTo(x, y); beam.lineTo(ax, ay); beam.lineTo(bx, by); beam.close(); canvas.save(); canvas.concat(m)
    canvas.drawPath(beam, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(x, y), (ax, ay)], [_colour((.94, .62, .08)), _colour((.98, .72, .16))]))); canvas.clipPath(beam, skia.ClipOp.kIntersect, True)
    long = math.hypot(ax - x, ay - y) or 1; ux, uy = ((ax + bx) / 2 - x) / long, ((ay + by) / 2 - y) / long; r = piece['dot']; rows = 9
    for i in range(int(long / (1.75 * r)) + 4):
        for j in range(-rows, rows + 1):
            along = (i - 2 + (j % 2) * .5) * 1.95 * r + (a * .05) % (1.95 * r); side = j * 1.72 * r; wob = .30 * r * math.sin(5 * i + 3 * j + 1.6 * a)
            px, py = x + ux * along - uy * (side + wob), y + uy * along + ux * (side + wob); late = ((i * 7 + j * 13) % 11) / 11; turned = late < .22 and a > .5 + 2 * late
            canvas.drawCircle(px + .10 * r, py + .16 * r, .80 * r, skia.Paint(Color=_colour((.45, .22, 0), .30), AntiAlias=True)); canvas.drawCircle(px, py, .80 * r, skia.Paint(Color=_colour((.97, .62, .07) if turned else WHITE), AntiAlias=True))
    canvas.restore()


def draw_plate(canvas, piece, t, view, size, focus):
    """An orange square with a word; it rolls away and becomes a star on the other side."""
    import skia
    a = t - piece['start']
    if a < 0 or t >= piece['end']: return
    x, y, z = piece['spot']; r = piece['size']; late = a - piece['roll'] if piece['roll'] else -1; p = smooth(late / .30) if late > 0 else 0; star = p > .5
    if piece['roll'] and piece.get('to') and late > 0: x, y = x + (piece['to'][0] - x) * p, y + (piece['to'][1] - y) * p - piece.get('arc', .10) * math.sin(math.pi * p)
    arrive = far_out(a / .26); lean = -5 + 5 * math.sin(1.9 * a) + 200 * p * (0 if p >= 1 else 1); m = _plane(piece, view, size, (0, 0, lean if late > 0 and p < 1 else -5 + 5 * math.sin(1.9 * a)), (x, y + .35 * (1 - arrive), z + .35 * (1 - arrive)))
    if m is None: return
    path = skia.Path()
    if star:
        for i in range(10): q = math.pi * i / 5; k = piece.get('point', 1.5) * r * (1 if i % 2 == 0 else .50); (path.moveTo if not i else path.lineTo)(k * math.sin(q), -k * math.cos(q))
        path.close()
    else: path.addRect(skia.Rect.MakeLTRB(-r, -r, r, r))
    canvas.save(); canvas.concat(m); canvas.drawPath(path, skia.Paint(Color=_colour((1, .55, .02), .55), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .16 * r + .15 * (1 - arrive))))
    canvas.drawPath(path, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(-r, -r), (r, r)], [_colour((.95, .57, .02)), _colour((1, .69, .06))])))
    long = width(piece['text'], 'tall', .015); em = min(1.55 * r / max(.3, long), 1.1 * r); left = -long / 2
    for outline, middle, wide in shape(piece['text'], 'tall'):
        canvas.save(); canvas.translate((left + wide / 2) * em, .36 * em * 1.25); canvas.scale(em, em * 1.25); canvas.drawPath(outline, skia.Paint(Color=_colour(WHITE), AntiAlias=True)); canvas.restore(); left += wide + .015
    canvas.restore()


def draw_strip(canvas, piece, t, view, size, focus):
    """Torn paper drawn across the room behind the speaker: a wavy white band with a blue one inside it."""
    import skia
    a = t - piece['start']
    if a < 0 or t >= piece['end']: return
    m = _plane(piece, view, size); x0, x1, y, high = piece['band']; p = far_out(a / .55); edge = x0 + (x1 - x0) * p; n = 90; canvas.save(); canvas.concat(m)
    for grow, tone, seed in ((1.0, (.97, .98, 1), 0), (.62, (.55, .78, .93), 5), (.30, (.80, .92, .99), 9)):
        up, down = [], []
        for i in range(n + 1):
            x = x0 + (edge - x0) * i / n; wave = .22 * high * math.sin(9 * x + seed + .7 * a) + .10 * high * math.sin(23 * x + 2 * seed); torn = .035 * high * math.sin(97 * x + seed) + .03 * high * math.sin(171 * x + 3 * seed)
            up.append((x, y + wave - grow * high / 2 + torn)); down.append((x, y + .8 * wave + grow * high / 2 - .7 * torn))
        path = skia.Path(); path.moveTo(*up[0]); [path.lineTo(*q) for q in up[1:] + down[::-1]]; path.close()
        if not seed: canvas.drawPath(path, skia.Paint(Color=_colour((0, 0, 0), .4), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .012)))
        canvas.drawPath(path, skia.Paint(Color=_colour(tone), AntiAlias=True))
    canvas.restore()


@lru_cache(maxsize=1)
def _clouds():
    """The stuff the blue words are made of; the same every time."""
    import skia, numpy as np
    from PIL import Image
    dice = np.random.default_rng(4); total = np.zeros((384, 384), np.float32)
    for cells, strong in ((5, 1), (11, .7), (26, .45), (64, .22)): total += strong * np.asarray(Image.fromarray(dice.random((cells, cells), np.float32)).resize((384, 384), Image.BICUBIC))
    k = np.clip((total - total.mean()) / (3.4 * total.std()) + .5, 0, 1)[..., None]; tone = np.array([72, 141, 186]) * (1 - k) + np.array([112, 184, 232]) * k
    return skia.Image.fromarray(np.ascontiguousarray(np.dstack([tone.astype(np.uint8), np.full((384, 384), 255, np.uint8)])), colorType=skia.kRGBA_8888_ColorType)


def draw_arrow(canvas, piece, t, view, size, focus):
    """A thin blue curved arrow that draws itself towards a picture."""
    import skia
    a = t - piece['start']
    if a < 0 or t >= piece['end']: return
    m = _plane(piece, view, size)
    if m is None: return
    (ax, ay), (bx, by), (cx, cy) = piece['points']; p = out(a / .35); run = [((1 - q) ** 2 * ax + 2 * (1 - q) * q * bx + q * q * cx, (1 - q) ** 2 * ay + 2 * (1 - q) * q * by + q * q * cy) for q in (p * n / 24 for n in range(25))]; path = skia.Path(); path.moveTo(*run[0]); [path.lineTo(*v) for v in run[1:]]
    if p > .6:
        q = math.atan2(run[-1][1] - run[-4][1], run[-1][0] - run[-4][0]); long = .032 * (p - .6) / .4
        for side in (2.55, -2.55): path.moveTo(*run[-1]); path.lineTo(run[-1][0] + long * math.cos(q + side), run[-1][1] + long * math.sin(q + side))
    canvas.save(); canvas.concat(m); pen = dict(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    canvas.drawPath(path, skia.Paint(Color=_colour((0, 0, 0), .45), StrokeWidth=.011, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .008), **pen)); canvas.drawPath(path, skia.Paint(Color=_colour((.44, .72, .91)), StrokeWidth=.0062, **pen)); canvas.restore()


@lru_cache(maxsize=32)
def _image(file):
    import skia, numpy as np
    from PIL import Image
    return skia.Image.fromarray(np.ascontiguousarray(np.asarray(Image.open(file).convert('RGBA'))), colorType=skia.kRGBA_8888_ColorType)


def draw_card(canvas, piece, t, view, size, focus):
    """A real picture as a card in the room: comes in turned and out of focus, then lies nearly flat."""
    import skia
    a = t - piece['start']
    if a < 0 or t >= piece['end']: return
    picture = _image(piece['file']); p = back(a / .42); q = 1 - out(a / .5); wide = piece['size']; k = wide / picture.width(); high = picture.height() * k; x, y, z = piece['spot']
    rx, ry, rz = piece['turn']; m = _plane(piece, view, size, (rx + 25 * q, ry - 65 * q, rz + 4 * q + 1.2 * math.sin(1.4 * a)), (x, y + .12 * q, z + .25 * q))
    if m is None: return
    canvas.save(); canvas.concat(m); canvas.scale(.4 + .6 * p, .4 + .6 * p); box = skia.Rect.MakeLTRB(-wide / 2, -high / 2, wide / 2, high / 2); alpha = min(1, a / .08)
    canvas.drawRoundRect(box.makeOffset(.006, .016), .03, .03, skia.Paint(Color=_colour((0, 0, 0), .5 * alpha), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .02)))
    paint = skia.Paint(AntiAlias=True); paint.setAlphaf(alpha)
    if q > .05: paint.setImageFilter(skia.ImageFilters.Blur(.02 * q, .02 * q))
    canvas.drawImageRect(picture, box, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), paint)
    if piece.get('rim') and q < .3: canvas.drawRoundRect(box, .031 * wide, .031 * wide, skia.Paint(Color=_colour(piece['rim'], alpha), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=.0055 * wide))
    canvas.restore()


DRAW = {'word': draw_word, 'line': draw_line, 'frame': draw_frame, 'ring': draw_ring, 'cone': draw_cone, 'plate': draw_plate, 'card': draw_card, 'strip': draw_strip, 'cracks': draw_cracks, 'arrow': draw_arrow}


# ---- one frame -------------------------------------------------------------------------------------------------------------------

def picture_of(array):
    """A skia picture of RGBA bytes whose colours are already multiplied by their alpha. Blue first: skia's processor drawing is ten times faster with it."""
    import numpy as np, skia
    return skia.Image.fromarray(np.ascontiguousarray(array[..., [2, 1, 0, 3]]), colorType=skia.kBGRA_8888_ColorType, alphaType=skia.kPremul_AlphaType)


def view_at(keys, t):
    """keys: [(time, view, cut)]. Quick at the start, long soft end, always a trace of movement."""
    now = keys[0][1]; begun = keys[0][0]
    for start, view, cut in keys:
        if t < start: break
        if cut: k = 1 + .10 * math.exp(-(t - start) / .09); now = (view[0] * k, view[1], view[2])
        else:
            now = (now[0] * (1 + .014 * min(4, max(0, start - begun))), *now[1:]); p = far_out((t - start) / .75); now = tuple(a + (b - a) * p for a, b in zip(now, view))          # it sets off from where the slow drift has brought it, without a jerk
        begun = start
    return (now[0] * (1 + .014 * min(4, max(0, t - begun))), now[1], now[2])


CALM = 3.0                                                                 # the owner: a zoom at every line looks like a fault. Two zooms are at least this many seconds apart


def seldom(times, apart=CALM):
    """Those of the wished zoom moments that are far enough from the one before."""
    done = []
    for at in sorted(times):
        if not done or at - done[-1] >= apart: done.append(at)
    return done


def _pushed(scene, t, view):
    """A camera that keeps going in, and that races through the words into some cuts."""
    zoom = view[0]
    if scene.get('push'): begun = max([k for k, _, hard in scene['keys'] if hard and k <= t] or [scene['keys'][0][0]]); zoom *= 1 + scene['push'] * min(4, max(0, t - begun))
    if scene.get('draw'):                                                      # some shots begin nearer to him and draw back: at the times in scene['draws'], never one after the other
        long = scene.get('draw_long', 1.05); begun = max((k for k in scene['draws'] if k <= t), default=None)
        if begun is not None: zoom *= 1 + scene['draw'] * (1 - far_out((t - begun) / long))
    if scene.get('arrive'): zoom *= 1 + scene['arrive'] * (1 - out(t / 1.3))          # it opens near him and draws back
    for at in scene.get('rush', ()):
        if at - .26 < t < at: zoom *= 1 + .75 * ((t - at + .26) / .26) ** 2.4
    half = .5 / max(1, zoom); return (zoom, min(1 - half, max(half, view[1])) if zoom >= 1 else view[1], view[2])          # never past a side of the filmed picture


def _put(canvas, piece, t, view, size, focus):
    DRAW[piece['kind']](canvas, piece, t, view, size, focus)


def paint(canvas, scene, t, size, plate, footage, person, cover=None, moving=False):
    import skia
    whole_ = next((p for p in scene['pieces'] if p['kind'] in ('set', 'page', 'shot') and p['start'] <= t < p['end']), None)
    hung = next((p for p in scene['pieces'] if p['kind'] == 'hung' and p['start'] <= t < p['end']), None)
    if hung and hung.get('by') == 'stages': from .stages_paint import draw_page; return draw_page(canvas, hung, t, footage, size, person)
    if hung and hung.get('by') == 'clean': from .clean_paint import draw_page; return draw_page(canvas, hung, t, footage, size)
    if hung and hung.get('by') == 'flash': from .flash_paint import draw_page; return draw_page(canvas, hung, t, footage, size, person)
    if hung and hung.get('by') == 'ink': from .ink_paint import draw_page; return draw_page(canvas, hung, t, footage, size)
    if hung and hung.get('by') == 'youtube': from .youtube_paint import draw_page; return draw_page(canvas, hung, t, footage, size)
    if hung and hung.get('by') == 'shade': from .shade_paint import draw_page; return draw_page(canvas, hung, t, footage, size, person)
    if hung and hung.get('by') == 'gild': from .gild_paint import draw_page; return draw_page(canvas, hung, t, footage, size)
    if hung and hung.get('by') == 'fresh': from .fresh_paint import draw_page; return draw_page(canvas, hung, t, footage, size)
    if hung and hung.get('by') == 'cast': from .cast_paint import draw_page; return draw_page(canvas, hung, t, footage, size)
    if hung and hung.get('by') == 'minimal': from .minimal_paint import draw_page; return draw_page(canvas, hung, t, footage, size)
    if hung and hung.get('by') == 'tutorial': from .tutorial_paint import draw_page; return draw_page(canvas, hung, t, footage, size)
    if hung and hung.get('by') == 'night': from .night_paint import draw_page; return draw_page(canvas, hung, t, footage, size)
    if hung and hung.get('by') == 'silk': from .silk_paint import draw_page; return draw_page(canvas, hung, t, footage, size)
    if hung: from .noir_paint import draw_hung; return draw_hung(canvas, hung, t, footage, size)          # his running picture is part of a scene on black
    if whole_:
        _put(canvas, whole_, t, None, size, 0)
        for p in scene['pieces']:
            if p['kind'] == 'tear': _put(canvas, p, t, None, size, 0)
        return                   # a full-screen scene: nothing else is seen
    view = view_at(scene['keys'], t); view = _pushed(scene, t, view); W, H = size; m = _plane({'spot': (0, 0, 0)}, view, size); soft = skia.SamplingOptions(skia.FilterMode.kLinear) if moving else skia.SamplingOptions(skia.CubicResampler.Mitchell())
    canvas.save()
    if cover is not None: canvas.drawImage(cover, 0, 0); canvas.concat(m)
    else: canvas.concat(m)
    room, whole, shade = scene['room'], skia.Rect.MakeLTRB(0, 0, 1, H / W), skia.Paint(AntiAlias=True)
    if cover is None:
        canvas.drawImageRect(plate, skia.Rect.MakeLTRB(-room['left'], -room['top'], 1 + room['right'], H / W + room['bottom']), skia.SamplingOptions(skia.FilterMode.kLinear), shade)
        if scene.get('wings') is not None: canvas.drawImageRect(scene['wings'], skia.Rect.MakeLTRB(-WING, 0, 1 + WING, H / W), skia.SamplingOptions(skia.FilterMode.kLinear), shade)
        canvas.drawImageRect(footage, whole, soft, shade)
        if scene.get('raw'):                                                   # the red light opens as a circle over the room as it was filmed
            hole = skia.Path(); hole.addCircle(W / 2, .46 * H, max(1, scene['raw'][2] * W)); canvas.save(); canvas.resetMatrix(); canvas.clipPath(hole, skia.ClipOp.kDifference, True); canvas.concat(m)
            canvas.drawImageRect(scene['raw'][0], skia.Rect.MakeLTRB(-room['left'], -room['top'], 1 + room['right'], H / W + room['bottom']), skia.SamplingOptions(skia.FilterMode.kLinear), shade); canvas.drawImageRect(scene['raw'][1], whole, soft, shade); canvas.restore()
    canvas.restore()
    neon = scene.get('grade') == 'neon'; wash = scene.get('wash', 1)
    for a, b, kind in scene.get('tint', ()):
        if wash and a <= t < b and cover is None: from .lime_paint import light; light(canvas, kind, _dawn(t, a), size)
    dusk = 1
    if scene.get('grade') == 'silk': dusk = .26
    if scene.get('grade') == 'night': dusk = .30
    if scene.get('grade') == 'ink': dusk = .55
    if scene.get('grade') == 'tutorial': dusk = .40
    if scene.get('grade') == 'simple': dusk = .50
    if scene.get('grade') == 'minimal': dusk = .34
    if scene.get('grade') == 'flash': from .flash_paint import red; dusk = .35 + .65 * red(scene, t)
    if scene.get('grade') not in (None, 'lime', 'clear', 'bold') and cover is None:                                   # the light falls off towards the edges of the frame, behind the words
        for stops, a, b in (([_colour((0, 0, 0), 0), _colour((0, 0, 0), .10 * wash if neon else .20 * dusk * wash), _colour((0, 0, 0), (.60 if neon else .86 * dusk) * (.22 + .78 * wash))], 0, 1),):
            canvas.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=skia.GradientShader.MakeRadial((W * .5, H * .40), H * .62, stops, [.18, .52, 1])))
    if scene.get('fade') and wash > .5 and cover is None:                                    # the lower end sinks into black, words stand clear on it
        canvas.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, .60 * H), (0, H)], [_colour((0, 0, 0), 0), _colour((0, 0, 0), .62), _colour((0, 0, 0), .97)], [0, .58, 1])))
        if any(at <= t < at + .13 for at in scene.get('white', ())) and person is not None: canvas.save(); canvas.concat(m); canvas.drawImageRect(person, whole, soft, skia.Paint(AntiAlias=True, ColorFilter=skia.ColorFilters.Blend(_colour((1, 1, .90)), skia.BlendMode.kSrcIn))); canvas.restore()          # it opens on his white shape
    lights = clamp((t - scene['out'][0]) / (scene['out'][1] - scene['out'][0])) if scene.get('out') else 0
    if lights and cover is None: canvas.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=_colour((0, 0, 0), far_out(lights / .45))))          # the room goes dark first, then he does
    pieces = [p for p in scene['pieces'] if p['start'] <= t < p['end']]; order = sorted(pieces, key=lambda p: (p['spot'][2], {'word': 1, 'ring': 2, 'cracks': 2}.get(p['kind'], 0)))
    for p in order:
        if p['behind']: _put(canvas, p, t, view, size, scene['focus'])
    if person is not None and any(a <= t < b for a, b in scene.get('halo', ())):  # a white line of light round him, once
        a, b = next((a, b) for a, b in scene['halo'] if a <= t < b); q = clamp((t - a) / .08) * clamp((b - t) / .45); glow = lambda wide, strong: skia.Paint(AntiAlias=True, ImageFilter=skia.ImageFilters.DropShadowOnly(0, 0, wide, wide, _colour(WHITE, strong * q))); canvas.save(); canvas.concat(m); [canvas.drawImageRect(person, whole, soft, glow(*v)) for v in ((.020, .8), (.006, 1))]; canvas.restore()
    if person is not None and any(a <= t < b for a, b in scene.get('red_rim', ())): from .ink_paint import rim; canvas.save(); canvas.concat(m); rim(canvas, person, whole, soft); canvas.restore()
    if person is not None and (scene.get('grade') or any(p['behind'] for p in pieces)): canvas.save(); canvas.concat(m); canvas.drawImageRect(person, whole, soft, shade); canvas.restore()
    for p in order:
        if not p['behind'] and p['kind'] not in ('squares', 'star', 'tear', 'window', 'cast_slit'): _put(canvas, p, t, view, size, scene['focus'])
    if scene.get('grade') not in (None, 'lime', 'clear', 'bold') and cover is None: canvas.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, .70 * H), (0, H)], [_colour((0, 0, 0), 0), _colour((0, 0, 0), (.45 if neon else .66 * dusk) * (.30 + .70 * wash))])))
    for p in order:
        if p['kind'] in ('squares', 'star', 'tear', 'window', 'cast_slit'): _put(canvas, p, t, view, size, 0)          # over everything, no shade on them
    for at in scene.get('swap', ()):                                           # just before a new picture a strip of the shot turns to ink and yellow
        if at - .125 <= t < at and cover is None:
            q = far_out((t - at + .125) / .07); box = skia.Rect.MakeXYWH(.40 * W, (.60 - .27 * q) * H, .205 * W, .54 * q * H); tones = ((.10, .08, .55), (1, .84, .05)) if t < at - .06 else ((.85, .25, .10), (.98, .72, .95)); light = (.3, .59, .11); rows = [v for i in range(3) for v in (*[3.1 * (tones[1][i] - tones[0][i]) * k for k in light], 0, tones[0][i] - .55 * (tones[1][i] - tones[0][i]))]; canvas.save(); canvas.clipRect(box); canvas.concat(m); canvas.drawImageRect(footage, whole, soft, skia.Paint(AntiAlias=True, ColorFilter=skia.ColorFilters.Matrix([*rows, 0, 0, 0, 1, 0]))); canvas.restore()
    if lights: canvas.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=_colour((0, 0, 0), smooth((lights - .5) / .5))))


def rushing(scene, t, step):
    """Does a page of its own (YouTube Edit) say that its camera moves now?"""
    return any(p['start'] <= t < p['end'] and any(a - step < t < b for a, b in p.get('fast', ())) for p in scene['pieces'])


def busy(scene, t, step):
    """Does something move fast enough to need shutter blur?"""
    if any(-step < t - start < .5 for start, _, _ in scene['keys']): return True
    if any(at - .26 < t < at for at in scene.get('rush', ())): return True
    if rushing(scene, t, step): return True
    return any(p['start'] - step < t < p['start'] + (.55 if p.get('how') != 'wave' else 1.0) for p in scene['pieces'] if p['kind'] != 'word' or p['how'] != 'box')


def swaps(scene, t):
    """When the next word that is simply there takes the place of another: the shutter never holds both."""
    return [w['start'] for p in scene['pieces'] for w in ([p] if p['kind'] == 'word' else p.get('told') or []) if isinstance(w, dict) and w.get('how') == 'cut' and w['start'] > t] + [c for p in scene['pieces'] for c in p.get('cuts', ()) if c > t]          # nor two pictures


def light_of(scene, t):
    """How much of the style's own colours lies on the video at t: 0 = as it was filmed. Only the short spans in scene['lit'], unless the edit asks for the full grade."""
    if not scene.get('own') or any(at <= t < at + .032 for at in scene.get('white') or ()): return 1          # the one white frame of an opening is an effect, not a colour
    return max((min(smooth((t - a) / .22) if a > .05 else 1, smooth((b - t) / .34)) for a, b in scene.get('lit', ()) if a <= t < b), default=0)


def _between(a, b, share):
    import numpy as np, skia
    key = (id(a), id(b), 'between', share)
    if key not in _GREY: x, y = (v.toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32) for v in (a, b)); _GREY[key] = picture_of((x * (1 - share) + y * share).astype(np.uint8))
    return _GREY[key]


def frame(scene, t, step, size, plate, picture, mask, cover=None):
    """RGB picture of the finished frame. cover: a full b-roll picture instead of the shot. picture: footage frame, mask: cut-out of the speaker (both arrays), plate: skia image of the empty room."""
    import numpy as np, skia
    if cover is not None: mask = None; covered = picture_of(np.dstack([cover, np.full(cover.shape[:2], 255, np.uint8)]))
    H, W = picture.shape[:2]; solid = np.dstack([picture, np.full((H, W), 255, np.uint8)]); mood = 0
    for start, end in scene['bad']:
        if start <= t < end: mood = min(1, (t - start) / .14, (end - t) / .12 + .05)
    lit = scene['wash'] = light_of(scene, t); filmed_, bare_ = solid, plate
    if scene.get('grade') and mask is None: mask = np.zeros((H, W), np.uint8)
    if scene.get('grade') and not lit: mood = 0; scene['raw'] = None                    # the video keeps the colours it was filmed in
    elif scene.get('grade'):
        solid = solid.copy(); kind, amount = ('bad', round(mood, 2)) if mood else ('', 0)
        for start, end in scene.get('green', ()):
            if start <= t < end: kind, amount = 'green', round(min(1, (t - start) / .2), 2)
        keep = mask[..., None] / 255; neon = scene['grade'] == 'neon'
        if neon:
            from . import neon_paint
            kind, amount = next(((k, 1) for k, spans in (('bad', scene['bad']), ('dark', scene['dark'])) for a, b in spans if a <= t < b), ('', 0)); solid[..., :3] = neon_paint.person(picture, kind, amount) * keep + neon_paint.room(picture, kind, amount) * (1 - keep)
            if any(at <= t < at + .032 for at in scene.get('white', ())): kind, amount = 'flash', 1; solid[..., :3] = 255 * keep + neon_paint.room(picture, kind, amount) * (1 - keep)          # for one frame he is only a white shape
        elif scene['grade'] == 'lime':
            from . import lime_paint
            kind, amount = next(((k, _dawn(t, a)) for a, b, k in scene['tint'] if a <= t < b), ('', 0)); solid[..., :3] = picture * keep + lime_paint.room(picture, kind, amount) * (1 - keep)
        elif scene['grade'] == 'crimson':
            from . import crimson_paint
            begun, ready = scene['iris']; scene['raw'] = None
            if t < ready: bare = np.dstack([picture, _edges(H, W)]); bare[..., :3] = (bare[..., :3].astype(np.uint16) * bare[..., 3:] // 255).astype(np.uint8); scene['raw'] = (plate, picture_of(bare), 1.25 * smooth((t - begun) / (ready - begun)) if t > begun else 0)
            solid[..., :3] = (255 if t < begun else crimson_paint.person(picture)) * keep + crimson_paint.room(picture, kind, amount) * (1 - keep)
        elif scene['grade'] == 'clear': from .podcast_paint import clear; solid[..., :3] = clear(picture)
        elif scene['grade'] == 'bold': from . import headline_paint; solid[..., :3] = headline_paint.person(picture) * keep + headline_paint.room(picture, kind, amount) * (1 - keep)
        elif scene['grade'] == 'ink': from . import ink_paint; solid[..., :3] = ink_paint.person(picture, ink_paint.skin(scene, t)) * keep + ink_paint.room(picture, kind, amount) * (1 - keep)
        elif scene['grade'] == 'tutorial': from . import tutorial_paint; deep = tutorial_paint.purple(scene, t); kind, amount = ('own', round(1 - deep, 1)) if deep < 1 else ('', 0); solid[..., :3] = tutorial_paint.person(picture) * keep + tutorial_paint.room(picture, kind, amount) * (1 - keep)
        elif scene['grade'] == 'minimal': from . import minimal_paint; solid[..., :3] = minimal_paint.person(picture) * keep + minimal_paint.room(picture) * (1 - keep)
        elif scene['grade'] == 'simple': from . import simple_paint; solid[..., :3] = simple_paint.person(picture) * keep + simple_paint.room(picture) * (1 - keep)
        elif scene['grade'] == 'night': from . import night_paint; solid[..., :3] = night_paint.person(picture) * keep + night_paint.room(picture, kind, amount) * (1 - keep)
        elif scene['grade'] == 'silk': from . import silk_paint; solid[..., :3] = silk_paint.person(picture) * keep + silk_paint.room(picture, kind, amount) * (1 - keep)
        elif scene['grade'] == 'noir':
            from . import noir_paint
            solid[..., :3] = noir_paint.person(picture) * keep + noir_paint.room(picture, kind, amount) * (1 - keep)
        elif scene['grade'] == 'flash':
            from . import flash_paint
            deep = flash_paint.red(scene, t); kind, amount = ('pink', flash_paint.dawn(t)) if flash_paint.dawn(t) else ('own', round(1 - deep, 1)) if deep < 1 else ('', 0); solid[..., :3] = flash_paint.person(picture, flash_paint.skin(t)) * keep + flash_paint.room(picture, kind, amount) * (1 - keep)
        elif scene['grade'] == 'brush':
            from . import brush_paint
            blink = next((k for a, b, k in scene.get('blink', ()) if a <= t < b), ''); solid[..., :3] = (brush_paint.negative(picture, blink == 'white') if blink in ('white', 'grey') else brush_paint.person(picture)) * keep + brush_paint.room(picture, kind, amount) * (1 - keep)
        else: solid[..., :3] = curtain_person(picture) * keep + curtain_room(picture, kind, amount) * (1 - keep)
        plate = plate if scene['grade'] == 'lime' and not kind else _curtained(plate, kind, amount, scene['grade'] if scene['grade'] in ('lime', 'crimson', 'brush', 'noir', 'clear', 'flash', 'bold', 'silk', 'night', 'ink', 'tutorial', 'simple', 'minimal') else neon); mood = 0
        if lit < 1: solid[..., :3] = filmed_[..., :3] * (1 - lit) + solid[..., :3] * lit; plate = _between(bare_, plate, round(lit, 1))
    if mood:
        grey = (picture @ np.array([.3, .59, .11]))[..., None] * .62; keep = 1 if mask is None else (mask[..., None] / 255); flat = picture * (1 - mood) + grey * mood; solid[..., :3] = (picture * keep + flat * (1 - keep)) if mask is not None else picture
        plate = _greyed(plate, round(mood, 2))
    rack = max((.011 * W * min(1, (t - a) / .1 + .3, (b - t) / .16) for a, b in scene['rack'] if a <= t < b), default=0)
    if rack > .3:                                                              # the whole shot goes out of focus behind the opening words
        from PIL import Image, ImageFilter
        solid = np.asarray(Image.fromarray(solid).filter(ImageFilter.GaussianBlur(rack))).copy(); plate = _soft(plate, round(rack / (.0011 * W)) * .0011 * W)
        if mask is not None: mask = np.asarray(Image.fromarray(mask).filter(ImageFilter.GaussianBlur(rack)))
    if scene.get('feather') is None: scene['feather'] = np.full((H, W), 255, np.uint8) if scene.get('sharp') else _edges(H, W)          # sharp: the camera never moves, the picture goes to its very edge
    seam = solid.copy(); seam[..., 3] = scene['feather']
    if scene.get('grade') == 'minimal' and lit > .5 and mask is not None and mask.any(): from .minimal_paint import near; seam[..., 3] = np.minimum(seam[..., 3], near(mask)); plate = _soft(plate, round(.030 * W, 1))          # only he is sharp
    seam[..., :3] = (seam[..., :3].astype(np.uint16) * seam[..., 3:] // 255).astype(np.uint8)
    if any(a <= t < b and k == 'gone' for a, b, k in scene.get('blink', ())): seam[:] = 0; mask = None          # for one frame only the empty room
    footage = picture_of(seam); scene['wings'] = _wings(solid, mask) if scene.get('mirror') and mask is not None and _outside(_pushed(scene, t, view_at(scene['keys'], t))) else None
    person = None
    if mask is not None: cut = solid.astype(np.uint16); cut[..., :3] = cut[..., :3] * mask[..., None] // 255; cut[..., 3] = mask; person = picture_of(cut.astype(np.uint8))
    cut = min([k for k, _, hard in scene['keys'] if hard and k > t] + swaps(scene, t), default=1e9); young = lambda how, long: any(p.get('how') == how and -step < t - p['start'] < long for p in scene['pieces']); total = 0
    many = 1 if not busy(scene, t, step) or scene.get('grade') == 'brush' and (any(p['kind'] == 'tear' and p['start'] <= t < p['end'] for p in scene['pieces']) or not any(p['kind'] == 'card' and p['start'] - step < t < p['start'] + .5 for p in scene['pieces'])) or any(p['kind'] == 'set' and p['start'] <= t < p['end'] for p in scene['pieces']) or young('grow', .36) else 14 if any(p['kind'] == 'star' and p['start'] <= t < p['end'] for p in scene['pieces']) or young('orbit', .24) or young('flip', .24) else 22 if any(p.get('leave') and p['end'] - .2 < t < p['end'] for p in scene['pieces']) else 9 if any(young(how, .16) for how in ('dash', 'dash-', 'drop', 'heave', 'sweep', 'sweep-')) else 18 if rushing(scene, t, step) else 5          # a growing word stays crisp, one that races round a circle is smeared softly; total = 0
    if many == 18:                                                              # as many samples as the move needs: a quick look at a quarter of the size says how far things travel while the shutter is open
        ends = []; small = (size[0] // 4, size[1] // 4)
        for share in (0, .52): surface = skia.Surface(*small); canvas = surface.getCanvas(); canvas.clear(skia.ColorBLACK); paint(canvas, scene, min(t + share * step, cut - 1e-4), small, plate, footage, person, None if cover is None else covered, True); ends.append(surface.toarray(colorType=skia.kBGRA_8888_ColorType)[..., :3].astype(np.int16))
        far = float(np.abs(ends[0] - ends[1]).mean()); many = 4 if far < .9 else 8 if far < 3 else 12 if far < 6 else 18
    full = size
    if many >= 12 and scene.get('light_blur') and size[0] >= 1600: size = (round(full[0] * .6) // 2 * 2, round(full[1] * .6) // 2 * 2)          # everything is smeared anyway: a smaller drawing, far quicker
    for i in range(many):
        surface = skia.Surface(*size); canvas = surface.getCanvas(); canvas.clear(skia.ColorBLACK); paint(canvas, scene, min(t + .55 * step * i / many, cut - 1e-4), size, plate, footage, person, None if cover is None else covered, many > 1)
        array = surface.toarray(colorType=skia.kBGRA_8888_ColorType)[..., 2::-1]
        if many == 1: total = array; break
        total = total + array.astype(np.uint16)
    if any(p['kind'] == 'set' and p['start'] <= t < p['end'] for p in scene['pieces']): from .paper_paint import texture; return texture(total, t)
    done = total if many == 1 else (total // many).astype(np.uint8)
    if size != full: from PIL import Image; size = full; done = np.asarray(Image.fromarray(done).resize(full, Image.BICUBIC))
    for at in scene.get('haze', ()):
        if at - .085 <= t < at + .13:                                          # two scenes change through a short blur
            from PIL import Image, ImageFilter
            q = 1 - abs(t - at) / (.085 if t < at else .13); done = np.asarray(Image.fromarray(done).filter(ImageFilter.GaussianBlur(.022 * size[0] * q)))
    for at in scene['flash']:
        if at - .05 <= t < at + .16:                                           # one over-exposed moment between two scenes
            from PIL import Image, ImageFilter
            q = 1 - abs(t - at) / (.05 if t < at else .16); soft = np.asarray(Image.fromarray(done).filter(ImageFilter.GaussianBlur(.016 * size[0] * q)), np.float32); done = np.clip(soft * (1 + 3.2 * q) + 70 * q, 0, 255).astype(np.uint8)
    if scene.get('grade') == 'ink' and lit > .5 and cover is None: from .ink_paint import film; done = film(done, t)
    for at in scene.get('negative', ()):
        if at - .10 <= t < at + .04: from .night_paint import negative; done = negative(done, clamp((t - at + .10) / .04) if t < at else 1 - (t - at) / .04)
    for at in scene.get('scan', ()):
        if at <= t < at + .24: from .night_paint import scan; done = scan(done, 1 - (t - at) / .24)
    for at in scene.get('leak', ()):
        if at - .10 <= t < at + .34:                                           # warm light runs into the lens
            q = 1 - abs(t - at) / (.10 if t < at else .34); yy, xx = np.mgrid[0:size[1], 0:size[0]]; x, y = xx / size[0], yy / size[1]; warm = np.exp(-((x - .05 - .5 * (1 - q)) / .55) ** 2) + .9 * np.exp(-(((x - .1) / .35) ** 2 + ((y - .95) / .25) ** 2)); light = np.clip(q * warm[..., None] * np.array([1.0, .62, .22]), 0, 1); done = (255 - (255 - done.astype(np.float32)) * (1 - light)).clip(0, 255).astype(np.uint8)
    return done


def _dawn(t, a): return 1.0 if a > 0 else round(clamp((t - .22) / .2), 1)          # the first scene starts as filmed, then its light goes on


def _outside(view): return view[1] - .5 / view[0] < 0 or view[1] + .5 / view[0] > 1          # the camera sees past a side of the filmed picture


WING = .10


def _wings(solid, mask):
    """An arm that leaves the shot goes on a little way, mirrored, and fades softly, instead of ending in the air when the camera is far away. Only he is mirrored, and only close to the edge: no second person in the picture."""
    import numpy as np
    from PIL import Image, ImageFilter
    H, W = solid.shape[:2]; n = max(2, round(WING * W)); around = lambda a: np.asarray(Image.fromarray(np.pad(a, ((0, 0), (n, n), *((0, 0),) * (a.ndim - 2)), 'reflect')).filter(ImageFilter.GaussianBlur(W / 130)), np.float32); x = np.arange(W + 2 * n); far = np.maximum(n - x, x - (n + W - 1)).clip(0, n) / n
    alpha = (around(mask) / 255 * np.clip(1 - far, 0, 1)[None, :] ** 1.3)[..., None]; return picture_of(np.dstack([around(solid[..., :3]) * alpha, alpha * 255]).astype(np.uint8))


def _edges(H, W):
    """The footage fades into the mirrored room over a few points at its left, right and top edge."""
    import numpy as np
    n = max(2, W // 45); x = np.minimum(np.arange(W), np.arange(W)[::-1]) / n; y = np.arange(H) / n; return (np.clip(np.minimum(x[None, :], y[:, None]), 0, 1) * 255).astype(np.uint8)


_GREY = {}


def _soft(plate, amount):
    import numpy as np, skia
    from PIL import Image, ImageFilter
    key = (id(plate), 'soft', amount)
    if key not in _GREY: _GREY[key] = picture_of(np.asarray(Image.fromarray(plate.toarray(colorType=skia.kRGBA_8888_ColorType)).filter(ImageFilter.GaussianBlur(amount))))
    return _GREY[key]


def curtain_room(picture, kind='', amount=0):
    """Red Curtain light on the room: dark, few blues, reds stay warm. 'bad': the colour leaves the room; 'green': the light of a rising chart."""
    import numpy as np
    p = picture.astype(np.float32) / 255; light = p @ np.array([.3, .59, .11], np.float32); low = (light ** 1.35)[..., None]; warm = .45 * p * (light ** .35)[..., None] * np.array([1.15, .55, .50], np.float32) + low * np.array([.52, .085, .075], np.float32)
    if kind: other = low * np.array(([.50, .47, .46] if kind == 'bad' else [.26, .50, .30]), np.float32); warm = warm * (1 - amount) + other * amount
    return np.clip(warm * 255, 0, 255)


def curtain_person(picture):
    import numpy as np
    p = picture.astype(np.float32) / 255; return np.clip((p ** 1.10 * np.array([.97, .92, .90], np.float32)) * 255, 0, 255)


def _curtained(plate, kind, amount, neon=False):
    import numpy as np, skia
    from .neon_paint import room as neon_room
    if neon == 'lime': from .lime_paint import room as neon_room
    if neon == 'clear': from .podcast_paint import clear as neon_room
    if neon == 'flash': from .flash_paint import room as neon_room
    if neon == 'ink': from .ink_paint import room as neon_room
    if neon == 'night': from .night_paint import room as neon_room
    if neon == 'simple': from .simple_paint import room as neon_room
    if neon == 'minimal': from .minimal_paint import room as neon_room
    if neon == 'tutorial': from .tutorial_paint import room as neon_room
    if neon == 'silk': from .silk_paint import room as neon_room
    if neon == 'bold': from .headline_paint import room as neon_room
    if neon == 'noir': from .noir_paint import room as neon_room
    if neon == 'brush': from .brush_paint import room as neon_room
    if neon == 'crimson': from .crimson_paint import room as neon_room
    key = (id(plate), neon if neon in ('lime', 'crimson', 'brush', 'noir', 'clear', 'flash', 'bold', 'silk', 'night', 'ink', 'tutorial', 'simple', 'minimal') else 'neon' if neon else 'curtain', kind, amount)
    if key not in _GREY: b = plate.toarray(colorType=skia.kRGBA_8888_ColorType).copy(); b[..., :3] = (neon_room if neon else curtain_room)(b[..., :3], kind, amount); _GREY[key] = picture_of(b)
    return _GREY[key]


def _greyed(plate, amount):
    import numpy as np, skia
    key = (id(plate), amount)
    if key not in _GREY:
        a = plate.toarray(colorType=skia.kRGBA_8888_ColorType); grey = (a[..., :3] @ np.array([.3, .59, .11]))[..., None] * .62; b = a.copy(); b[..., :3] = a[..., :3] * (1 - amount) + grey * amount; _GREY[key] = picture_of(b)
    return _GREY[key]


def empty_room(frames, masks, room):
    """The filmed room without the speaker (from many frames). Outwards its edge goes on as plain soft wall: nothing in the room is ever shown twice. Returns an RGB array."""
    import numpy as np
    from PIL import Image, ImageFilter
    H, W = frames[0].shape[:2]; stackd = np.stack(frames).astype(np.float32); away = np.stack([np.asarray(Image.fromarray(m).filter(ImageFilter.MaxFilter(9))) for m in masks]) > 20; stackd[away] = np.nan
    import warnings
    with warnings.catch_warnings(): warnings.simplefilter('ignore'); clean = np.nanmedian(stackd, 0)
    hole = np.isnan(clean[..., 0]); clean = np.nan_to_num(clean)
    for sigma in (W / 60, W / 20, W / 7, W / 2.5):                             # where he always sits: colours flow in from the sides (he covers it anyway)
        if not hole.any(): break
        weight = np.asarray(Image.fromarray(((~hole) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sigma)), np.float32)[..., None] / 255
        flow = np.asarray(Image.fromarray(np.where(hole[..., None], 0, clean).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sigma)), np.float32) / np.maximum(weight, 1e-3); ok = hole & (weight[..., 0] > .08); clean[ok] = flow[ok]; hole = hole & ~ok
    l, r, t, b = (round(room[k] * W) for k in ('left', 'right', 'top', 'bottom')); big = np.pad(clean.clip(0, 255), ((t, b), (l, r), (0, 0)), 'edge'); soft = np.asarray(Image.fromarray(big.astype(np.uint8)).filter(ImageFilter.GaussianBlur(W / 9)), np.float32)
    yy, xx = np.mgrid[0:big.shape[0], 0:big.shape[1]]; outside = np.maximum.reduce([(l - xx) / W, (xx - (l + W)) / W, (t - yy) / W, (yy - (t + H)) / W]); mix = np.clip(outside / .05, 0, 1)[..., None]; dark = 1 - .35 * np.clip(outside / .5, 0, 1)[..., None]
    return ((big * (1 - mix) + soft * mix) * dark).clip(0, 255).astype(np.uint8)




def _join(pieces):
    """The pieces of one style. A name may be used once only, or one style would draw the thing of another."""
    twice = DRAW.keys() & pieces.keys()
    if twice: raise ValueError(f'two styles use the same piece name: {sorted(twice)}')
    DRAW.update(pieces)


from .neon_paint import PIECES as _MORE                                     # at the end: those pieces use the helpers above
_join(_MORE)
from .lime_paint import PIECES as _LIME
_join(_LIME)
from .paper_paint import PIECES as _PAPER
_join(_PAPER)
from .crimson_paint import PIECES as _CRIMSON
_join(_CRIMSON)
from .brush_paint import PIECES as _BRUSH
_join(_BRUSH)
from .noir_paint import PIECES as _NOIR
_join(_NOIR)
from .podcast_paint import PIECES as _PODCAST
_join(_PODCAST)
from .sunny_paint import PIECES as _SUNNY
_join(_SUNNY)
from .clean_paint import PIECES as _CLEAN
_join(_CLEAN)
from .flash_paint import PIECES as _FLASH
_join(_FLASH)
from .headline_paint import PIECES as _HEADLINE
_join(_HEADLINE)
from .silk_paint import PIECES as _SILK
_join(_SILK)
from .night_paint import PIECES as _NIGHT
_join(_NIGHT)
from .ink_paint import PIECES as _INK
_join(_INK)
from .tutorial_paint import PIECES as _TUTORIAL
_join(_TUTORIAL)
from .simple_paint import PIECES as _SIMPLE
_join(_SIMPLE)
from .minimal_paint import PIECES as _MINIMAL
_join(_MINIMAL)
from .gild_paint import PIECES as _GILD
_join(_GILD)
from .fresh_paint import PIECES as _FRESH
_join(_FRESH)
from .shade_paint import PIECES as _SHADE
_join(_SHADE)
from .cast_paint import PIECES as _CAST
_join(_CAST)
from .youtube_paint import PIECES as _YOUTUBE
_join(_YOUTUBE)
