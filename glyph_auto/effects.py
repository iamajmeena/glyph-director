"""Picture effects of an Edit Style: the opening of the reel, the mood behind a line, and drawn things round the head or the words.
All plain drawing on numpy pictures; nothing here needs Resolve."""
import math

OPENINGS = {'flicker': .9, 'silhouette': .62, 'flash': .3, '': 0}       # seconds each one lasts
MOODS = ('', 'mono', 'tint', 'ink')
PROPS = {'': None, 'burst': 'back', 'ring': 'back', 'sun': 'back', 'corners': 'front', 'underline': 'front'}


def rgb(colour): return tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))


def needs_person(clip):
    e = clip['scene'].get('effect') or {}
    return e.get('opening') in ('flicker', 'silhouette') or e.get('mood') in ('mono', 'tint') or PROPS.get(e.get('prop')) == 'back'


def _grey(picture):
    import numpy as np
    return (picture @ np.array([.299, .587, .114], np.float32))[..., None] / 255


def _patches(h, w, cells=15, seed=4):
    """Soft blotches 0..1, the same every time."""
    import numpy as np
    from PIL import Image
    small = (np.random.default_rng(seed).random((cells * h // w, cells)) * 255).astype(np.uint8)
    return np.asarray(Image.fromarray(small).resize((w, h), Image.Resampling.BICUBIC), np.float32)[..., None] / 255


def opening(kind, picture, mask, t, colour='#FF3FB4'):
    """The first moments of the reel. t: seconds since the opening began. One change of state after another, never a strobe."""
    import numpy as np
    if t < 0 or t >= OPENINGS.get(kind, 0): return picture
    base = picture.astype(np.float32); h, w = base.shape[:2]
    if kind == 'flash':
        k = (1 - t / OPENINGS[kind]) ** 2
        return np.clip(base * (1 + 1.5 * k) + 150 * k, 0, 255).astype(np.uint8)
    if mask is None: return picture
    a = mask[..., None].astype(np.float32) / 255; grey = _grey(base)
    if kind == 'silhouette':
        if t < .1: out = np.full_like(base, 8) * (1 - a) + (170 + 85 * grey) * a
        else: out = np.array([244, 242, 236], np.float32) * (1 - a) + (4 + 46 * grey ** 1.6) * a
        return np.clip(out, 0, 255).astype(np.uint8)
    tone = np.array(rgb(colour), np.float32); pale = 255 - (255 - tone) * .42; deep = tone * np.array([.86, .5, 1.0], np.float32)
    turned = 1 - grey                                                     # the negative of the picture, in two flat inks
    person = deep + (pale - deep) * np.clip(turned * 1.5 - .25, 0, 1)
    if t < .2: return np.clip((pale * (.72 + .28 * turned)) * (1 - a) + person * a, 0, 255).astype(np.uint8)
    left = np.clip((.62 * grey + .38 * _patches(h, w, 34) - 1.1 * (t - .4) / .46) * 11 + .5, 0, 1) if t > .4 else 1      # the ink leaves the dark parts first
    dark = .55 + .45 * min(1, (t - .2) / .5)
    out = base * dark * (1 - a) + (base * (1 - left) + person * left) * a
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32); cell = w / 54                      # a ring of halftone dots runs outwards
    radius, far = (t - .2) / .42 * .72 * h, np.hypot(xs - w / 2, ys - h * .42)
    strength = np.clip(1 - np.abs(far - radius) / (.085 * h), 0, 1)
    dots = np.clip((strength * cell * .52 - np.hypot(xs % cell - cell / 2, ys % cell - cell / 2)) * 1.4 + .5, 0, 1)[..., None] * (strength > 0)[..., None]
    return np.clip(out + (235 - out) * dots * .8 * (1 - .75 * a), 0, 255).astype(np.uint8)


def mood(kind, picture, mask, amount, colour='#C4161C'):
    """mono: the speaker keeps the colours, everything behind is black and white. tint: everything behind in one deep colour. ink: all black and white."""
    import numpy as np
    if not kind or amount <= 0: return picture
    base = picture.astype(np.float32); grey = _grey(base)
    if kind == 'ink': made, a = np.clip((grey - .5) * 1.22 + .47, 0, 1) * 255, 0
    else:
        if mask is None: return picture
        a = mask[..., None].astype(np.float32) / 255
        if kind == 'mono': made = np.clip(grey * .8, 0, 1) * 255
        else: made = np.array(rgb(colour), np.float32) * (.1 + 1.0 * grey ** .9)
        made = np.broadcast_to(made, base.shape)
    out = base + (made - base) * amount * (1 - a)
    return np.clip(out, 0, 255).astype(np.uint8)


def pop(t, length=.3):
    t = min(1, max(0, t / length)); return max(0, 1 + 2.1 * (t - 1) ** 3 + 1.1 * (t - 1) ** 2)


def _picture(w, h, draw):
    """Premultiplied RGBA of something drawn at twice the size."""
    import numpy as np
    from PIL import Image, ImageDraw
    sheet = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)); draw(ImageDraw.Draw(sheet))
    return np.asarray(sheet.resize((w, h), Image.Resampling.LANCZOS).convert('RGBa'))


def prop(kind, face, words, size, t, left, colour):
    """One drawn thing as (x, y, picture) or None. face: box on the screen; words: box of the letters in pixels; left: seconds until it goes."""
    W, H = size; away = min(1, max(0, left / .12)); ink = (*rgb(colour), 255)
    if kind in ('burst', 'sun', 'ring'):
        if not face: return None
        cx, cy = (face[0] + face[2]) / 2 * W, ((face[1] + face[3]) / 2 - .12 * (face[3] - face[1])) * H
        r = {'burst': 1.12, 'sun': 1.0, 'ring': 1.02}[kind] * (face[3] - face[1]) * H
        r *= pop(t) * (.4 + .6 * away); side = int(r * (1.5 if kind == 'sun' else 1.12)) * 2 + 8
        if r < 4: return None
        m = side                                                            # the middle, in the doubled drawing
        def draw(pen):
            if kind == 'burst':
                n, spin = 15, .12 * t
                pen.polygon([(m + 2 * r * (1 if i % 2 == 0 else .58) * math.cos(math.pi * i / n + spin), m + 2 * r * (1 if i % 2 == 0 else .58) * math.sin(math.pi * i / n + spin)) for i in range(2 * n)], fill=ink)
            elif kind == 'sun':
                pen.ellipse([m - 2 * r, m - 2 * r, m + 2 * r, m + 2 * r], fill=ink)
                for i in range(18):
                    q = math.tau * i / 18 + .1 * t; near, far, wide = 2 * r * 1.1, 2 * r * 1.36, .055
                    pen.polygon([(m + near * math.cos(q - wide), m + near * math.sin(q - wide)), (m + near * math.cos(q + wide), m + near * math.sin(q + wide)), (m + far * math.cos(q), m + far * math.sin(q))], fill=ink)
            else:
                drawn = min(1, t / .45); steps = 140; pts = []
                for i in range(int(steps * drawn) + 1):
                    q = math.tau * i / steps - 1.9; rr = 2 * r * (.94 + .018 * math.sin(5 * q + 3 * t) + .012 * math.sin(9 * q - 2 * t)); pts.append((m + rr * math.cos(q), m + rr * math.sin(q)))
                if len(pts) > 1: pen.line(pts, fill=ink, width=max(4, round(W * .016)), joint='curve')
        return _place(_picture(side, side, draw), round(cx - side / 2), round(cy - side / 2), size)
    if not words: return None
    x0, y0, x1, y1 = words; gap = .018 * W
    if kind == 'corners':
        grow = .5 + .5 * pop(t); s = max(3, round(.012 * W)); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hw, hh = ((x1 - x0) / 2 + gap) * grow, ((y1 - y0) / 2 + gap) * grow
        w, h = int(2 * hw) + 2 * s + 2, int(2 * hh) + 2 * s + 2
        def draw(pen):
            for a in (0, w * 2 - 2 * s - 1):
                for b in (0, h * 2 - 2 * s - 1): pen.rectangle([a, b, a + 2 * s, b + 2 * s], fill=ink)
            if t > .12: pen.rectangle([s, s, w * 2 - s - 1, h * 2 - s - 1], outline=(*ink[:3], 120), width=2)
        return _place((_picture(w, h, draw) * away).astype('uint8'), round(cx - w / 2), round(cy - h / 2), size)
    w, h = max(8, int(x1 - x0)), max(8, round(.03 * W)); drawn = min(1, t / .35)
    def draw(pen):
        n = 60; pts = [(8 + (2 * w - 16) * i / n, h + .5 * h * math.sin(i / n * math.tau * 2.5) * (1 - .4 * i / n)) for i in range(int(n * drawn) + 1)]
        if len(pts) > 1: pen.line(pts, fill=ink, width=max(4, round(W * .014)), joint='curve')
    return _place((_picture(w, h, draw) * away).astype('uint8'), round(x0), round(y1 + .3 * gap), size)


def _place(picture, x, y, size):
    """Kept whole even where it passes the edge of the frame: the camera may still slide it into view."""
    return (x, y, picture) if picture.size else None
