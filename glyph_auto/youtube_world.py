"""The four large pictures of YouTube Edit that make an opening (measured in the first 62 seconds of the studied video). They live from real things that move: finished videos play inside the cards.
studio: logos and a sentence, then real videos rise below it; then the whole page draws back and is the picture inside an editing programme in which a hand adds layer after layer.
ring: one logo in a pale blue light, videos all round it, thin arrows run from them into the middle.
play: one to three finished videos, large, on white; each can be ticked or crossed.
journey: his shot becomes a card, a line runs from thing to thing and the camera travels with it, up to the window of an app: a hand drops a file into it, the camera goes close, the order is typed and sent.
Every card of every picture can play a video: "icon" may be an .mp4 / .mov, "from" is the second it begins at."""
import functools, hashlib, math, os, subprocess
from pathlib import Path
from . import space as s
from . import youtube_paint as y
from . import youtube_more as m

PAGES = ('studio', 'ring', 'play', 'journey')
MOST = {'studio': 4, 'ring': 8, 'play': 3, 'journey': 3}
SOUNDS = {p: 'cover' for p in PAGES}
FPS, HIGH = 25, 860
DARK, PANEL, LINE, PALE = (.055, .058, .066), (.090, .094, .106), (.17, .175, .195), (.62, .64, .69)
TRACKS = ((.46, .36, .78), (.27, .58, .45), (.80, .42, .36), (.30, .50, .82), (.80, .58, .26), (.62, .36, .58))
CORAL = (.89, .45, .36)
MENU = 'File  Edit  Trim  Timeline  Clip  Mark  View  Playback  Fusion  Color  Fairlight  Workspace  Help'.split('  ')


# ---- videos inside cards ------------------------------------------------------------------------------------------------------------

def is_video(file): return str(file or '').lower().endswith(('.mp4', '.mov', '.m4v', '.webm', '.mkv'))


def film(file, begin, seconds):
    """The frames of a piece of video as small pictures in a folder of the app's data; made once."""
    from .runtime import DATA
    from .direct_voice import ffmpeg_exe
    path = Path(file); state = path.stat(); name = hashlib.sha1(f'{path}|{state.st_size}|{state.st_mtime_ns}|{begin:.2f}|{seconds:.2f}|{HIGH}'.encode()).hexdigest()[:16]; folder = Path(DATA) / 'cache' / 'films' / name; done = folder / 'done'
    if not done.is_file():
        folder.mkdir(parents=True, exist_ok=True); subprocess.run([str(ffmpeg_exe()), '-nostdin', '-v', 'error', '-y', '-ss', f'{max(0, begin):.3f}', '-t', f'{seconds:.3f}', '-i', str(path), '-an', '-vf', f"fps={FPS},scale=-2:'min({HIGH},ih)'", '-q:v', '3', str(folder / '%05d.jpg')], check=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)); done.write_text(str(len(list(folder.glob('*.jpg'))))); tidy(folder.parent)
    return dict(folder=str(folder), count=int(done.read_text()), start=0)


def playing(items, start, end):
    """Cards whose picture is a video get its frames."""
    for v in items:
        if is_video(v.get('picture')): v['film'] = {**film(v['picture'], float(v.get('from') or 0), max(.5, end - min(start, v['start']) + .5)), 'start': start}; v['picture'] = frame(v['film'], start)
    return items


def tidy(folder, most=60):
    """Old films leave the cache."""
    import shutil
    for old in sorted(folder.iterdir(), key=lambda f: f.stat().st_mtime)[:-most]: shutil.rmtree(old, ignore_errors=True)


def frame(film_, t): return os.path.join(film_['folder'], f"{min(film_['count'], max(1, int((t - film_['start']) * FPS + 1e-6) + 1)):05d}.jpg")
def now(p, t):
    """Before a picture is drawn: every playing card shows its frame of this moment."""
    for v in (*p.get('items', ()), p.get('item') or {}):
        if v.get('film'): v['picture'] = frame(v['film'], t)


def ease(p):
    """Long and soft at both ends: the move of a heavy camera."""
    p = s.clamp(p); return 16 * p ** 5 if p < .5 else 1 - (2 - 2 * p) ** 5 / 2


def glide(p):
    """A pan: soft at both ends, never so fast that the picture tears."""
    p = s.clamp(p); return 4 * p ** 3 if p < .5 else 1 - (2 - 2 * p) ** 3 / 2


# ---- places and times ---------------------------------------------------------------------------------------------------------------

def plan(part, p, items, words, wish, start, end, r):
    items = items[:MOST[part]]; n = len(items); p.update(items=items, title=wish.get('title') or '', icon=wish.get('icon'), told=[]); full = wish.get('text') or ' '.join(w[0] for w in words); said = lambda v, d=0.: max(v['start'], start + d)
    if part == 'studio':
        text = full.replace('|', ' ').split(); times = [words[min(k * len(words) // len(text), len(words) - 1)][1] for k in range(len(text))]; first = min(start + .30, times[0]); times = [min(a, first + .13 * k) for k, a in enumerate(times)]          # the sentence stands before one has to hurry after it
        parts = [v.split() for v in full.split('|')]; p['rows'] = []; k = 0; em = min([.050, *(.80 / s.width(' '.join(v), 'swissbold') for v in parts)])
        for row in parts: p['rows'].append([(w, times[k + j]) for j, w in enumerate(row)]); k += len(row)
        p.update(em=em, logos=[str(v) for v in wish.get('logos') or ([wish['icon']] if wish.get('icon') else [])], strike=wish.get('strike'), strong=wish.get('strong', ''), hand=wish.get('hand', 'AI'), app=wish.get('app', ''), timeline=wish.get('timeline', 'Timeline 1'), layers=wish.get('layers') or ['Tight cut', 'Voice', 'Captions', 'Motion graphics', 'Sound effects'], hand_icon=wish.get('hand_icon'), project=wish.get('project', 'New project'))
        rise = min((v['start'] for v in items), default=end); p['rise'] = rise = max(rise, start + .8); p['shrink'] = shrink = wish.get('shrink') or (max(rise + 1.3, start + .58 * (end - start)) if wish.get('app') and end - rise > 2.4 else end + 9); wide, gap = .150, .022; high = .255; left = .5 - (n * wide + (n - 1) * gap) / 2
        for j, v in enumerate(items): v['start'] = rise + .10 * j; v['box'] = (left + j * (wide + gap), .255, left + j * (wide + gap) + wide, .255 + high)
        pace = max(.16, min(.40, (end - shrink - .95) / max(1, len(p['layers'])))); p['added'] = [shrink + .75 + pace * j for j in range(len(p['layers']))]; p['fast'] = [(start, start + .6), (shrink, shrink + 1.1)]
        p['beats'] = [(start + .05, 'pop')] + [(row[0][1], 'tick') for row in p['rows']] + ([(wish["strike"], "click")] if wish.get("strike") else []) + [(v['start'], 'spin' if not j else 'pop') for j, v in enumerate(items)] + ([(shrink, 'wipe')] + [(a, 'click') for a in p['added']] if shrink < end else [])
    elif part == 'ring':
        for j, v in enumerate(items): q = math.radians(-90 + 360 * j / max(1, n)); v['start'] = start + .42 + .075 * j; v['mid'] = (.5 + .375 * math.cos(q), .5 * r + .182 * math.sin(q))
        p['flow'] = start + .42 + .075 * n + .25; p['fast'] = [(start, start + 1.3)]; p['beats'] = [(start, 'pop'), (start + .35, 'spin')] + [(v['start'], 'pop') for v in items[::2]] + [(p['flow'], 'draw')]
    elif part == 'play':
        shape = [.5625 if (v.get('film') and _shape_of(v) < 1) or n > 1 else 1.70 for v in items]; high = .425; wide = [high * q if q < 1 else .62 for q in shape]; tall = [high if q < 1 else .62 / q for q in shape]; gap = .045; x = .5 - (sum(wide) + gap * (n - 1)) / 2
        for v, w, h in zip(items, wide, tall): v['start'] = said(v, .05); v['box'] = (x, .5 * r - h / 2 - .022, x + w, .5 * r + h / 2 - .022); x += w + gap
        p['fast'] = [(v['start'], v['start'] + .5) for v in items]; p['beats'] = [(start, 'spin')] + [(v['start'], 'pop') for v in items] + [(v["mark"], "click") for v in items if v.get("mark")]
    elif part == 'journey':
        me = (.07, .5 * r - .128, .07 + .455, .5 * r + .128); p['me'] = me; x = me[2]; gap = .085; p['camera'] = [(start, .5, 1.0)]
        for j, v in enumerate(items):
            up = bool(v.get('film') and _shape_of(v) < 1); w, h = (.215, .382) if up else (.375, .211) if v['picture'] and m_opaque(v['picture']) else (.200, .200); x += gap; v['start'] = max(v['start'], start + .85 + .3 * j); v['box'] = (x, .5 * r - h / 2, x + w, .5 * r + h / 2); v['chip_at'] = wish_times(v, start); x += w; near = p['camera'][-1]
            if j or x > 1.0: p['camera'].append((v['start'] - .30, v['box'][0] + .5 * w - (.10 if j < n - 1 else .06), 1.06))
        app = wish.get('app'); p['app'] = app; p['label'] = wish.get('label', '')
        if app:
            into = wish.get('into') or end - 3.2; x += gap; box = (x, .5 * r - .215, x + .76, .5 * r + .215); p.update(box=box, into=into, greeting=wish.get('greeting') or f'{app}', ask=wish.get('ask') or '', hello=wish.get('app_icon'), file=wish.get('file') or 'video.mp4', folder=wish.get('folder') or 'My project', model=wish.get('model') or ''); grab = into + .45; drop = wish.get('dropped') or grab + .75; p.update(grab=grab, dropped=drop, type=(drop + .30, min(end - .75, drop + .30 + .055 * len(p['ask'])))); p['press'] = p['type'][1] + .22
            p['camera'] += [(into - .15, x + .20, 1.0), (grab + .15, x + .38, 1.06), (drop + .05, x + .38, 1.42)]
        p['fast'] = [(start, start + .8)] + [(at + .10, at + 1.25) for at, *_ in p['camera'][1:]] + ([(p['grab'] - .45, p['dropped'] + .1)] if app else []); p['beats'] = [(start + .05, 'spin')] + [b for v in items for b in ((v['start'] - .24, 'draw'), (v['start'] + .04, 'pop'), *((c[1], 'pop') for c in v['chip_at']))] + ([(into - .10, 'draw'), (into + .06, 'pop'), (grab, 'click'), (drop, 'pop'), *((p['type'][0] + .12 * k, 'keys') for k in range(int((p['type'][1] - p['type'][0]) / .12))), (p['press'], 'click')] if app else [])


def wish_times(v, start):
    """Small signs under a card: [{'text', 'icon', 'at'}] or plain words."""
    return [(c if isinstance(c, dict) else {'text': str(c)}, (c.get('at') if isinstance(c, dict) else None) or v['start'] + .5 + .3 * k) for k, c in enumerate(v.get('chips') or [])]


@functools.lru_cache(maxsize=256)
def _size(file):
    from PIL import Image
    with Image.open(file) as image: return image.size
def _shape_of(v): w, h = _size(v['picture']); return w / h
def m_opaque(file):
    from .cards import opaque
    return opaque(file)


# ---- drawing ------------------------------------------------------------------------------------------------------------------------

def screen(canvas, file, box, corner, a=1):
    """A picture or a frame of video that fills its card to the rim."""
    import skia
    image = s._image(file); x0, y0, x1, y1 = box; z = max((x1 - x0) / image.width(), (y1 - y0) / image.height()); w, h = (x1 - x0) / z, (y1 - y0) / z
    canvas.save(); canvas.clipRRect(y._round(box, corner), skia.ClipOp.kIntersect, True); canvas.drawImageRect(image, skia.Rect.MakeXYWH((image.width() - w) / 2, (image.height() - h) / 2, w, h), skia.Rect.MakeLTRB(*box), y._smooth(), skia.Paint(AntiAlias=True, Alphaf=s.clamp(a))); canvas.restore()


def tile(canvas, v, box, corner=.014, shade=.26, clock=None):
    """A thick card that is the video itself: a white rim, a side one sees, a long soft shadow to the lower left. A logo stands on white. clock: how far the video has run."""
    import skia
    x0, y0, x1, y1 = box; z = min(1, (x1 - x0) / .15); d = .0042 * z
    for away, blur, dark in ((5.2, .0150, .30), (2.2, .0050, .26)): canvas.drawRRect(y._round((x0 - away * d, y0 + away * .9 * d, x1 - .5 * d, y1 + away * d), corner), skia.Paint(Color=y._c((.05, .06, .09), dark * (.6 + shade)), MaskFilter=y._blur(blur * z)))
    for n in range(4, 0, -1): canvas.drawRRect(y._round((x0 - n * d / 4 - d / 2, y0 + n * d / 5 - d / 2, x1 - n * d / 4 + d / 2, y1 + n * d / 5 + d / 2), corner + d / 2), m.paint((.80, .81, .83)))
    canvas.drawRRect(y._round((x0 - d / 2, y0 - d / 2, x1 + d / 2, y1 + d / 2), corner + d / 2), m.paint((1, 1, 1)))
    if not v['picture']: return
    if m_opaque(v['picture']): screen(canvas, v['picture'], box, corner)
    else: w, h = (box[2] - box[0]), (box[3] - box[1]); g = .30 * min(w, h); x, at = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2; y.picture(canvas, v['picture'], (x - g, at - g, x + g, at + g))
    if clock is not None and v.get('film'):
        em = .0145 * z; clock += float(v.get('from') or 0); text = f'0:{int(clock) % 60:02d}'; wide = s.width(text, 'swissbold') * em; at = y1 - .014 * z; path = skia.Path(); u = x1 - .012 * z - wide - .013 * z; path.moveTo(u, at - .72 * em); path.lineTo(u + .62 * em, at - .36 * em); path.lineTo(u, at); path.close()
        canvas.drawRect(skia.Rect.MakeLTRB(x0, y1 - .05 * z, x1, y1 - corner), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, y1 - .05 * z), (0, y1)], [y._c((0, 0, 0), 0), y._c((0, 0, 0), .45)]))); canvas.drawPath(path, m.paint((1, 1, 1), 1, .0016 * z)); y.say(canvas, text, x1 - .012 * z, at, em, (1, 1, 1), 1, 'swissbold', 1)


def sign(canvas, x, at, text, icon, q, em=.021, tone=(1, 1, 1), ink=y.INK):
    """A small pill with a logo in it."""
    wide = s.width(text, 'swissbold') * em + 1.7 * em + (1.55 * em if icon else 0); box = (x - wide / 2, at - .98 * em, x + wide / 2, at + .98 * em)
    def face():
        y.card(canvas, box, .98 * em, tone, shade=.20, edge=None if tone != (1, 1, 1) else (.86, .885, .925))
        if icon: y.picture(canvas, icon, (box[0] + .75 * em, at - .56 * em, box[0] + 1.87 * em, at + .56 * em))
        y.say(canvas, text, box[2] - .85 * em, at + .35 * em, em, ink, 1, 'swissbold', 1)
    y.grown(canvas, box, q, face); return wide


def hand(canvas, x, at, name, press=0, icon=None, tone=CORAL):
    """A mouse pointer with the name of who holds it."""
    m.cursor(canvas, x, at, .024, press)
    if name:
        em = .0165; z = .020 if icon else 0; wide = s.width(name, 'swiss') * em + .024 + z; box = (x + .018, at + .026, x + .018 + wide, at + .054); y.card(canvas, box, .014, tone, shade=.3, edge=None)
        if icon: canvas.drawCircle(box[0] + .015, at + .040, .0098, m.paint((1, 1, 1))); y.picture(canvas, icon, (box[0] + .0080, at + .0330, box[0] + .0220, at + .0470))
        y.say(canvas, name, box[2] - .012, at + .0458, em, (1, 1, 1), 1, 'swiss', 1)


def _sheet(canvas, p, t, a, r):
    """The white page of studio: logos, sentence, videos."""
    import skia
    y.paper(canvas, r); up = ease((t - p['rise'] + .45) / 1.25); rows = p['rows']; em = p['em'] * (1 - .30 * up); lead = 1.18 * em; high = lead * (len(rows) - 1); mid = .545 * r + (.166 - .545 * r) * up - high / 2 + .010; z = .043 * (1 - .22 * up); logos = p['logos']; whole = max(.5, p['rise'] + .8 - p['start']); k = 1.20 - .20 * s.smooth(a / whole) - .010 * max(0, a - whole)
    canvas.save(); canvas.translate(.5, .5 * r); canvas.scale(k, k); canvas.translate(-.5, -.5 * r); top = mid - .80 * em - z - .020
    for n, file in enumerate(logos): q = s.clamp((a - .02 - .10 * n) / .50); x = .5 + (n - (len(logos) - 1) / 2) * 2.9 * z; e = max(.02, s.back(q)); canvas.save(); canvas.translate(x, top); canvas.rotate(-150 * (1 - s.far_out(q)) + 9 * a); y.picture(canvas, file, (-z * e, -z * e, z * e, z * e), a=q * 5); canvas.restore()
    for j, row in enumerate(rows):
        whole = s.width(' '.join(w for w, _ in row), 'swiss') * em; x = .5 - whole / 2; at = mid + lead * j; space = s.width('a a', 'swiss') - 2 * s.width('a', 'swiss')
        for w, start in row:
            wide = s.width(w, 'swissbold') * em; q = (t - start) / .34; strong = w.strip('.,?!') in p['strong'].split()
            if q > 0: e = s.far_out(q); y.say(canvas, w, x + wide / 2, at + .55 * em * (1 - e), em, y._mix((.66, .69, .75), m.RED if strong else y.INK, s.smooth(q * .8)), q, 'swissbold')
            if strong and p['strike'] and t > p['strike']: q = s.smooth((t - p['strike']) / .28); canvas.drawLine(x - .10 * em, at - .30 * em, x - .10 * em + (wide + .20 * em) * q, at - .30 * em, m.paint(m.RED, 1, .085 * em))
            x += wide + space * em
        if t > p['added'][min(2, len(p['added']) - 1)] and p['shrink'] < t: box_ = (.5 - whole / 2 - .004, at - .80 * em, .5 + whole / 2 + .004, at + .22 * em); canvas.drawRect(skia.Rect.MakeLTRB(*box_), m.paint((.90, .25, .25), 1, .0016)); [canvas.drawRect(skia.Rect.MakeXYWH(u - .003, w_ - .003, .006, .006), m.paint((.90, .25, .25))) for u in (box_[0], box_[2]) for w_ in (box_[1], box_[3])]          # the hand has picked the words
    for n, v in enumerate(p['items']):
        b = t - v['start']; q = s.far_out(b / .62)
        if b > 0: canvas.save(); canvas.translate(0, .26 * (1 - q)); y.grown(canvas, v['box'], b / .50, lambda v=v: tile(canvas, v, v['box'], .013, clock=t - p['start'])); canvas.restore()
    canvas.restore()


VIEW = (.318, .0615, .800, .0615 + .482 * .5625)


def _icon(canvas, kind, x, at, z, tone, wide=.0011):
    """Small signs of a cutting programme."""
    import skia
    ink, solid = m.paint(tone, 1, wide), m.paint(tone); path = skia.Path()
    if kind == 'play': path.addPoly([skia.Point(x - .7 * z, at - z), skia.Point(x + z, at), skia.Point(x - .7 * z, at + z)], True); canvas.drawPath(path, solid)
    elif kind == 'back': path.addPoly([skia.Point(x + .7 * z, at - z), skia.Point(x - z, at), skia.Point(x + .7 * z, at + z)], True); canvas.drawPath(path, solid)
    elif kind == 'stop': canvas.drawRect(skia.Rect.MakeLTRB(x - .8 * z, at - .8 * z, x + .8 * z, at + .8 * z), solid)
    elif kind in ('next', 'prev'):
        w = 1 if kind == 'next' else -1; path.addPoly([skia.Point(x - w * z, at - z), skia.Point(x + w * .5 * z, at), skia.Point(x - w * z, at + z)], True); canvas.drawPath(path, solid); canvas.drawLine(x + w * .9 * z, at - z, x + w * .9 * z, at + z, m.paint(tone, 1, .0018))
    elif kind == 'loop': canvas.drawRRect(y._round((x - 1.3 * z, at - .8 * z, x + 1.3 * z, at + .8 * z), .8 * z), ink)
    elif kind == 'arrow': [(path.lineTo if n else path.moveTo)(x + u * z, at + v * z) for n, (u, v) in enumerate(((-.6, -1), (-.6, .8), (-.1, .35), (.6, .3)))]; path.close(); canvas.drawPath(path, solid)
    elif kind == 'blade': canvas.drawRRect(y._round((x - z, at - .55 * z, x + z, at + .55 * z), .2 * z), ink); canvas.drawLine(x - .5 * z, at, x + .5 * z, at, ink)
    elif kind == 'magnet': path.addArc(skia.Rect.MakeLTRB(x - .8 * z, at - .9 * z, x + .8 * z, at + .7 * z), 180, 180); path.moveTo(x - .8 * z, at - .1 * z); path.lineTo(x - .8 * z, at + .9 * z); path.moveTo(x + .8 * z, at - .1 * z); path.lineTo(x + .8 * z, at + .9 * z); canvas.drawPath(path, m.paint(tone, 1, 1.6 * wide))
    elif kind == 'link': canvas.drawRRect(y._round((x - z, at - .45 * z, x + .1 * z, at + .45 * z), .45 * z), ink); canvas.drawRRect(y._round((x - .1 * z, at - .45 * z, x + z, at + .45 * z), .45 * z), ink)
    elif kind == 'lock': canvas.drawRect(skia.Rect.MakeLTRB(x - .7 * z, at - .1 * z, x + .7 * z, at + .9 * z), ink); path.addArc(skia.Rect.MakeLTRB(x - .45 * z, at - .9 * z, x + .45 * z, at + .5 * z), 180, 180); canvas.drawPath(path, ink)
    elif kind == 'flag': path.addPoly([skia.Point(x - .5 * z, at - z), skia.Point(x + .8 * z, at - .5 * z), skia.Point(x - .5 * z, at)], True); canvas.drawPath(path, solid); canvas.drawLine(x - .5 * z, at - z, x - .5 * z, at + z, ink)
    elif kind == 'bars': [canvas.drawLine(x + u * z, at - h * z, x + u * z, at + h * z, ink) for u, h in ((-.9, .3), (-.45, .8), (0, 1), (.45, .6), (.9, .35))]
    elif kind == 'node': canvas.drawRect(skia.Rect.MakeLTRB(x - z, at - .8 * z, x - .2 * z, at), ink); canvas.drawRect(skia.Rect.MakeLTRB(x + .2 * z, at, x + z, at + .8 * z), ink); canvas.drawLine(x - .2 * z, at - .4 * z, x + .2 * z, at + .4 * z, ink)
    elif kind == 'wheel': canvas.drawCircle(x, at, .9 * z, ink); [canvas.drawLine(x, at, x + .9 * z * math.cos(q), at + .9 * z * math.sin(q), ink) for q in (0, 2.09, 4.19)]
    elif kind == 'rocket': path.addPoly([skia.Point(x - .8 * z, at + .2 * z), skia.Point(x + .9 * z, at - .9 * z), skia.Point(x + .1 * z, at + .9 * z), skia.Point(x - .1 * z, at + .3 * z)], True); canvas.drawPath(path, ink)
    else: canvas.drawRRect(y._round((x - z, at - .7 * z, x + z, at + .7 * z), .15 * z), ink); kind == 'film' and [canvas.drawLine(x + u * z, at - .7 * z, x + u * z, at + .7 * z, ink) for u in (-.5, .5)]


def _timecode(sec, hour=1): n = max(0, int(sec * 25)); return f'{hour:02d}:{n // 1500:02d}:{n // 25 % 60:02d}:{n % 25:02d}'


def _programme(canvas, p, t, r):
    """The edit page of a real cutting programme, drawn after the owner's own screen. Returns nothing; the picture in its viewer is drawn later."""
    import skia
    rect = lambda a, b, c, d, tone: canvas.drawRect(skia.Rect.MakeLTRB(a, b, c, d), m.paint(tone)); put = lambda text, x, at, em=.0098, tone=PALE, font='swiss', way=-1, q=1: y.say(canvas, text, x, at, em, tone, q, font, way); BACK, HEAD, EDGE, WHITE, DIM = (.110, .114, .127), (.135, .140, .155), (.050, .052, .060), (.90, .91, .93), (.44, .455, .50); b = t - p['shrink']; code = _timecode(4.2 + max(0, b))
    rect(-.3, -.3, 1.3, r + .3, EDGE); rect(0, 0, 1, .0165, (.075, .078, .088)); x = .020; canvas.drawCircle(.010, .0083, .0042, m.paint((.80, .82, .86), 1, .0012))
    for name in ('DaVinci Resolve', *MENU): put(name, x, .0115, .0098, WHITE if name == 'DaVinci Resolve' else (.72, .74, .78), 'swissbold' if name == 'DaVinci Resolve' else 'swiss'); x += s.width(name, 'swiss') * .0098 + .0115
    rect(0, .0175, 1, .0375, HEAD); x = .014
    for name, icon in (('Media Pool', 'film'), ('Effects', 'node'), ('Index', 'box'), ('Sound Library', 'bars')): tone = WHITE if name == 'Media Pool' else DIM; _icon(canvas, icon, x, .0275, .0042, tone); put(name, x + .009, .0310, .0100, tone); x += .024 + s.width(name, 'swiss') * .0100
    put(p['project'], .50, .0313, .0112, WHITE, 'swissbold', 0); x = .988
    for name, icon in (('Inspector', 'wheel'), ('Metadata', 'box'), ('Mixer', 'bars'), ('Quick Export', 'rocket')): tone = WHITE if name == 'Inspector' else DIM; wide = s.width(name, 'swiss') * .0100; put(name, x, .0310, .0100, tone, way=1); _icon(canvas, icon, x - wide - .009, .0275, .0042, tone); x -= wide + .026
    low = VIEW[3] + .0215                                                      # media pool
    rect(0, .0385, .072, low, BACK); rect(.073, .0385, .306, low, BACK); rect(0, .0385, .306, .0530, HEAD); put('Bins', .010, .0490, .0100, WHITE, 'swissbold'); put('Master', .083, .0490, .0100, WHITE, 'swissbold'); rect(0, .0575, .072, .0720, (.20, .21, .235)); put('Master', .014, .0681, .0100, WHITE)
    for n, name in enumerate(('Footage', 'Logos', 'SFX')): put(name, .014, .0860 + .0150 * n, .0098, DIM)
    put('Smart Bins', .010, .2050, .0098, WHITE); put('Keywords', .018, .2200, .0094, DIM); put('Power Bins', .010, .2450, .0098, WHITE); put('Master', .018, .2600, .0094, DIM); [_icon(canvas, k, .245 + .016 * n, .0458, .0036, DIM) for n, k in enumerate(('box', 'film', 'bars', 'link'))]
    for n, v in enumerate(p['items'][:6]):
        u, w = .086 + .073 * (n % 3), .066 + .095 * (n // 3); rect(u, w, u + .062, w + .062, (.02, .02, .024)); v['picture'] and screen(canvas, v['picture'], (u + .0145, w, u + .0475, w + .062), .001); canvas.drawRect(skia.Rect.MakeLTRB(u, w, u + .062, w + .062), m.paint((.86, .33, .30) if not n else (.26, .27, .30), 1, .0014)); put(m_name(v, n), u + .031, w + .0745, .0096, (.80, .82, .86), way=0)
    rect(.307, .0385, .811, low, (.030, .031, .036)); rect(.307, .0385, .811, .0530, HEAD); put('43%', .316, .0490, .0098, DIM); put(p['timeline'], .559, .0490, .0104, WHITE, 'swissbold', 0); put(code, .802, .0490, .0104, WHITE, 'swissbold', 1)      # viewer
    [_icon(canvas, k, .559 + .021 * (n - 2.5), low - .0105, .0042, WHITE if k == 'play' else (.62, .64, .69)) for n, k in enumerate(('prev', 'back', 'stop', 'play', 'next', 'loop'))]
    rect(.812, .0385, 1, low, BACK); rect(.812, .0385, 1, .0530, HEAD); put(p['timeline'], .906, .0490, .0098, WHITE, way=0)                              # inspector
    for n, name in enumerate(('Video', 'Audio', 'Effects', 'Transition', 'Image')): put(name, .831 + .0375 * n, .0675, .0088, WHITE if not n else DIM, way=0)
    rect(.820, .0720, .843, .0732, (.86, .33, .30)); at = .0880
    for n, (name, value, part) in enumerate((('Transform', None, 0), ('Zoom', '1.000', .5), ('Position X', '0.000', .5), ('Position Y', '0.000', .5), ('Rotation', '0.000', .5), ('Cropping', None, 0), ('Dynamic Zoom', None, 0), ('Composite', None, 0), ('Opacity', '100.00', 1.0), ('Speed Change', None, 0), ('Stabilization', None, 0))):
        if value is None: canvas.drawCircle(.8245, at - .0033, .0030, m.paint((.86, .33, .30) if n in (0, 7) else (.36, .37, .41))); put(name, .832, at, .0098, WHITE)
        else: put(name, .870, at, .0092, DIM, way=1); canvas.drawLine(.880, at - .0033, .950, at - .0033, m.paint((.30, .31, .35), 1, .0014)); canvas.drawCircle(.880 + .070 * part, at - .0033, .0026, m.paint((.80, .82, .86))); rect(.957, at - .0085, .992, at + .0022, (.075, .078, .088)); put(value, .9745, at, .0088, (.80, .82, .86), way=0)
        at += .0212
    top = low + .001; rect(0, top, 1, r + .3, BACK); rect(0, top, 1, top + .0150, HEAD)                                                                       # timeline
    [_icon(canvas, k, .345 + .0215 * n, top + .0076, .0044, (.90, .35, .31) if k == 'arrow' else WHITE if k in ('magnet', 'link') else (.60, .62, .67)) for n, k in enumerate(('arrow', 'film', 'blade', 'box', 'bars', 'magnet', 'link', 'lock', 'flag', 'node'))]; canvas.drawLine(.640, top + .0076, .720, top + .0076, m.paint((.30, .31, .35), 1, .0014)); canvas.drawCircle(.690, top + .0076, .0030, m.paint(WHITE))
    head = .148; ruler = top + .0150; rect(0, ruler, head, r + .3, HEAD); put(code, .074, ruler + .0115, .0140, WHITE, 'swissbold', 0); span = 1 - head
    for n in range(41): u = head + span * n / 40; canvas.drawLine(u, ruler + (.004 if n % 5 == 0 else .0095), u, ruler + .0135, m.paint((.36, .37, .41), 1, .0008)); n % 5 == 0 and put(_timecode(6 * n / 5), u + .003, ruler + .0085, .0078, DIM)
    row = ruler + .0140; high = .0205; order = (3, 2, 0, 1, 4); tone = {0: (.27, .45, .62), 1: (.20, .52, .36), 2: (.52, .40, .72), 3: (.78, .50, .25), 4: (.20, .52, .36)}; clips = {0: ((.0, .165), (.167, .20), (.202, .345), (.347, .39), (.392, .47), (.472, .515), (.517, .64), (.642, .76), (.762, .86)), 2: ((.01, .10), (.115, .20), (.21, .33), (.35, .46), (.48, .58), (.60, .74), (.765, .855)), 3: ((.075, .20), (.215, .345), (.395, .515), (.52, .64), (.665, .76)), 4: ((.075, .11), (.17, .20), (.215, .25), (.35, .38), (.395, .43), (.52, .56), (.65, .68), (.765, .80))}; clips[1] = clips[0]; p['spots'] = {}
    for k, n in enumerate(order):
        at = row + k * (high + .0012) + (.0045 if k > 2 else 0); rect(0, at, head - .001, at + high, (.120, .124, .138)); rect(head, at, 1, at + high, (.098, .101, .113)); sound = n in (1, 4); badge = f"A{1 if n == 1 else 2}" if sound else f'V{3 - k}'; canvas.drawRRect(y._round((.007, at + .0050, .0225, at + .0155), .0018), m.paint((.86, .33, .30) if n == 0 else (.30, .31, .35))); put(badge, .0147, at + .0133, .0090, WHITE, 'swissbold', 0); put(p['layers'][n] if n < len(p['layers']) else '', .030, at + .0137, .0100, (.80, .82, .86)); [_icon(canvas, i, .118 + .012 * j, at + .0103, .0030, DIM) for j, i in enumerate(('lock', 'link'))]
        if n >= len(p['layers']): continue
        since = t - p['added'][n]; p['spots'][n] = (head + span * (.10 + .13 * n), at + high * .6)
        for j, (u0, u1) in enumerate(clips[n]):
            q = s.far_out((since - .030 * j) / .30)
            if q <= 0: continue
            a, c = head + span * u0, head + span * u1; c = a + (c - a) * q; canvas.save(); canvas.clipRRect(y._round((a, at + .0008, c - .0008, at + high - .0008), .0018), skia.ClipOp.kIntersect, True); rect(a, at, c, at + high, tone[n]); show = p['items'][j % len(p['items'])] if n == 3 and p['items'] else (p['items'][0] if p['items'] else None)
            if n == 0 and show and show['picture']: [screen(canvas, show['picture'], (a + .0215 * i, at, a + .0215 * (i + 1), at + high * .70), 0) for i in range(int((c - a) / .0215) + 1)]
            if sound: ink = skia.Path(); [(ink.moveTo(a + .0016 * i, at + high * .45 - h), ink.lineTo(a + .0016 * i, at + high * .45 + h)) for i in range(int((c - a) / .0016) + 1) for h in [high * .36 * abs(math.sin(1.7 * i + 3 * j) * math.sin(.43 * i + j) * (.55 + .45 * math.sin(.11 * i)))]]; canvas.drawPath(ink, m.paint((.62, .92, .74), .9, .0009))
            rect(a, at + high * .70, c, at + high, y._mix(tone[n], (0, 0, 0), .22)) if n != 3 else None; label = {0: 'reel 1.mov', 1: 'reel 1.mov', 2: 'Caption', 3: 'Motion', 4: 'SFX'}[n]; put(label, a + .004, at + high * (.92 if n != 3 else .62), .0082, (1, 1, 1)); canvas.restore()
    play = head + span * min(.84, .10 + .16 * max(0, b)); canvas.drawLine(play, ruler + .006, play, r + .3, m.paint((.88, .30, .27), 1, .0013)); path = skia.Path(); path.addPoly([skia.Point(play - .0045, ruler + .0015), skia.Point(play + .0045, ruler + .0015), skia.Point(play + .0045, ruler + .0070), skia.Point(play, ruler + .0115), skia.Point(play - .0045, ruler + .0070)], True); canvas.drawPath(path, m.paint((.88, .30, .27)))
    rect(0, r - .0175, 1, r + .3, (.075, .078, .088)); put('DaVinci Resolve Studio 21', .012, r - .0055, .0098, (.80, .82, .86)); [(_icon(canvas, k, .392 + .036 * n, r - .0090, .0045, WHITE if n == 2 else (.50, .52, .57)), n == 2 and rect(.392 + .036 * n - .012, r - .0020, .392 + .036 * n + .012, r - .0008, (.86, .33, .30))) for n, k in enumerate(('film', 'blade', 'box', 'node', 'wheel', 'bars', 'rocket'))]


def studio(canvas, p, t, a, r, footage):
    import skia
    q = ease((t - p['shrink']) / 1.05)
    if t <= p['shrink']: _sheet(canvas, p, t, a, r); return
    b = t - p['shrink']; w = VIEW[2] - VIEW[0]; near = 1 / w; z = near + (1 - near) * q; z *= 1 + .012 * s.smooth(b / 2.5) * q; cx, cy = (VIEW[0] + VIEW[2]) / 2, (VIEW[1] + VIEW[3]) / 2; fx, fy = cx + (.5 - cx) * q, cy + (.5 * r - cy) * q                          # one camera: it stood right before the viewer and now sees the whole programme
    canvas.translate(.5, .5 * r); canvas.scale(z, z); canvas.translate(-fx, -fy); _programme(canvas, p, t, r); canvas.save(); canvas.clipRect(skia.Rect.MakeLTRB(*VIEW)); canvas.translate(VIEW[0], VIEW[1]); canvas.scale(w, w); _sheet(canvas, p, t, a, r); canvas.restore()
    spots = [p['spots'][n] for n in range(len(p['layers'])) if n in p['spots']]; first = (VIEW[0] + .30, VIEW[3] - .02); track = [(p['shrink'] + .30, first)] + [(at, spot) for at, spot in zip(p['added'], spots)]; x, down = first
    for (t0, here), (t1, there) in zip(track, track[1:]): go = ease((t - t0) / max(.08, t1 - t0)); x += (there[0] - here[0]) * go; down += (there[1] - here[1]) * go
    press = max((1 - abs(t - at) / .07 for at in p['added']), default=0); q > .35 and hand(canvas, x, down, p['hand'], max(0, press), p['hand_icon'], (.20, .46, .93) if p['hand_icon'] else CORAL)


def m_name(v, n): return (v.get('text') or f'clip {n + 1}')[:16]


def ring(canvas, p, t, a, r, footage):
    import skia
    far = ease(.5 + .5 * s.clamp(a / 1.25)); k = (2.3 - 1.3 * far) * (1 + .012 * a); y.paper(canvas, r); canvas.translate(.5, .5 * r); canvas.scale(k, k); canvas.translate(-.5, -.5 * r); cx, cy = .5, .5 * r; beat = .5 + .5 * math.sin(2.6 * a)
    for z, dark in ((.155, .20), (.232, .34), (.276, .55)): canvas.drawCircle(cx, cy, z + .003 * beat, m.paint((.62, .72, .80), dark, .0010))
    canvas.drawRect(skia.Rect.MakeLTRB(cx - .2, cy - .2, cx + .2, cy + .2), skia.Paint(Shader=skia.GradientShader.MakeRadial((cx, cy), .165 + .006 * beat, [y._c((.80, .89, 1)), y._c((.84, .91, 1), .85), y._c((.9, .95, 1), 0)], [0, .55, 1])))
    for n, v in enumerate(p['items']):
        q = s.smooth((t - p['flow'] - .05 * n) / .45); x, at = v['mid']; dx, dy = cx - x, cy - at; long = math.hypot(dx, dy); ux, uy = dx / long, dy / long; begin, stop = min(.052 / max(.01, abs(ux)), .079 / max(.01, abs(uy))) + .012, .108
        if q > 0 and long > begin + stop + .015: side = (.034, -.030, .038, -.034)[n % 4]; path = skia.Path(); path.moveTo(x + ux * begin, at + uy * begin); g = long - stop; third = (g - begin) / 3; path.cubicTo(x + ux * (begin + third) - uy * side, at + uy * (begin + third) + ux * side, x + ux * (begin + 2 * third) + uy * side, at + uy * (begin + 2 * third) - ux * side, x + ux * g, at + uy * g); y.run(canvas, path, q, y.BLUE, .0024, .011)
    for n, v in enumerate(p['items']):
        b = t - v['start']; x, at = v['mid']; at += .003 * math.sin(1.3 * t + n); box = (x - .0365, at - .0649, x + .0365, at + .0649)
        if v['picture'] and m_opaque(v['picture']) and _shape_of(v) > 1: box = (x - .064, at - .036, x + .064, at + .036)
        canvas.save(); canvas.translate(x, at); canvas.rotate((3, -4, 2, -3, 4, -2, 3, -4)[n % 8]); canvas.translate(-x, -at); y.grown(canvas, box, b / .40, lambda v=v, box=box: tile(canvas, v, box, .008)); canvas.restore()
    q = s.clamp(a / .42); z = .058 * max(.02, s.back(q)); p['icon'] and y.picture(canvas, p['icon'], (cx - z, cy - z - (.012 if p['title'] else 0), cx + z, cy + z - (.012 if p['title'] else 0)), a=q * 4); p['title'] and y.say(canvas, p['title'], cx, cy + .078, m.fit(p['title'], .0245, .20, 'swissbold'), y.INK, (a - .3) / .3, 'swissbold')


def play(canvas, p, t, a, r, footage):
    y.paper(canvas, r, .55 * s.smooth(a / .5), t); k = 1 + .016 * a; canvas.translate(.5, .5 * r); canvas.scale(k, k); canvas.translate(-.5, -.5 * r)
    for v in p['items']:
        b = t - v['start']; x0, y0, x1, y1 = v['box']; done = s.smooth((t - v['mark']) / .25) if v.get('mark') else 0; bad = v['tone'] == 'bad'; tone = m.RED if bad else y.BLUE
        def face(v=v, box=v['box'], done=done, tone=tone, bad=bad): tile(canvas, v, box, .018, .30, t - p['start']); done and canvas.drawRRect(y._round(box, .018), m.paint(tone, done, .0042)); m.mark(canvas, box[2] - .004, box[1] + .004, .019, (t - (v.get('mark') or 1e9)) / .28, tone, bad)
        y.grown(canvas, v['box'], b / .45, face); second = v.get('note') and v.get('mark') and t > v['mark'] - .02; x = (x0 + x1) / 2
        if not second: v['text'] and sign(canvas, x, y1 + .040, v['text'], v.get('logo'), (b - .22) / .32, .024)
        else: sign(canvas, x, y1 + .040, v['note'], None, (t - v['mark'] + .06) / .28, .024, tone, (1, 1, 1))


def _look(keys, t, r):
    """Where the camera is: it glides from key to key and never quite stands still."""
    x, z = keys[0][1:]
    for at, u, k in keys[1:]: q = glide((t - at) / 1.35); x += (u - x) * q; z += (k - z) * q
    return x, z * (1 + .010 * (t - keys[0][0]) / 3)


def app(canvas, p, t, r):
    """The window of the app, drawn after the owner's own screen: greeting, field, the file that was dropped, the order that is typed."""
    import skia
    x0, y0, x1, y1 = p['box']; mid = (x0 + x1) / 2; BACK, WHITE, DIM = (.024, .025, .028), (.95, .955, .965), (.52, .535, .58)
    canvas.drawRRect(y._round((x0 - .012, y0 + .014, x1 + .004, y1 + .024), .018), skia.Paint(Color=y._c((.05, .06, .09), .42), MaskFilter=y._blur(.016))); canvas.drawRRect(y._round(p['box'], .016), m.paint(BACK)); canvas.save(); canvas.clipRRect(y._round(p['box'], .016), skia.ClipOp.kIntersect, True); canvas.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y0 + .034), m.paint((.066, .068, .075))); canvas.restore(); canvas.drawRRect(y._round(p['box'], .016), m.paint((.20, .21, .23), 1, .0012))
    p['hello'] and y.picture(canvas, p['hello'], (x0 + .016, y0 + .009, x0 + .032, y0 + .025)); y.say(canvas, p['app'], x0 + .040, y0 + .0218, .0145, WHITE, 1, 'swissbold', -1); y.say(canvas, 'New Conversation', mid, y0 + .0215, .0135, DIM, 1, 'swiss'); u = x1 - .020; ink = m.paint(DIM, 1, .0013); canvas.drawLine(u - .004, y0 + .013, u + .004, y0 + .021, ink); canvas.drawLine(u + .004, y0 + .013, u - .004, y0 + .021, ink); canvas.drawRect(skia.Rect.MakeLTRB(u - .026, y0 + .013, u - .018, y0 + .021), ink); canvas.drawLine(u - .048, y0 + .017, u - .040, y0 + .017, ink)
    if p['hello']: z = .027; y.picture(canvas, p['hello'], (mid - z, y0 + .058, mid + z, y0 + .058 + 2 * z))
    y.say(canvas, p['greeting'], mid, y0 + .158, m.fit(p['greeting'], .034, x1 - x0 - .10), WHITE, (t - p['into'] - .25) / .45, 'swiss')
    field = (x0 + .050, y0 + .222, x1 - .050, y1 - .030); inside = t > p['dropped'] - .05; near = p['grab'] + .30 < t < p['dropped'] + .25; at = field[1] - .013; u = field[0] + .012
    for name, icon in (('This Computer', 'box'), (p['folder'], 'film'), ('Local Checkout', 'box')): _icon(canvas, icon, u, at - .0040, .0052, DIM); y.say(canvas, name, u + .012, at, .0140, DIM, 1, 'swiss', -1); u += .012 + s.width(name, 'swiss') * .0140 + .010; tick = skia.Path(); tick.moveTo(u - .003, at - .006); tick.lineTo(u, at - .003); tick.lineTo(u + .003, at - .006); canvas.drawPath(tick, ink); u += .024
    canvas.drawRRect(y._round(field, .015), m.paint((.078, .080, .090))); canvas.drawRRect(y._round(field, .015), m.paint(y.SKY if near else (.23, .24, .27), 1, .0028 if near else .0013)); left = field[0] + .020; row = field[1] + (.082 if inside else .040)
    if inside:
        chip = (left - .006, field[1] + .012, left + .180, field[1] + .056); v = p['items'][-1]
        def face(): canvas.drawRRect(y._round(chip, .008), m.paint((.150, .154, .172))); v['picture'] and screen(canvas, v['picture'], (chip[0] + .007, chip[1] + .005, chip[0] + .0265, chip[3] - .005), .003); y.say(canvas, p['file'], chip[0] + .036, chip[1] + .0205, m.fit(p['file'], .0170, .135, 'swissbold'), WHITE, 1, 'swissbold', -1); y.say(canvas, 'MOV · Video', chip[0] + .036, chip[1] + .0360, .0125, DIM, 1, 'swiss', -1)
        y.grown(canvas, chip, (t - p['dropped'] + .05) / .30, face)
    a, b = p['type']; seen = p['ask'][:round(len(p['ask']) * s.clamp((t - a) / max(.05, b - a)))] if t > a else ''; em = .0255
    if seen: y.say(canvas, seen, left, row + .010, em, WHITE, 1, 'swiss', -1)
    elif t < a: y.say(canvas, 'Ask anything, @ to mention, / for actions', left, row + .009, .0190, (.42, .435, .48), 1, 'swiss', -1)
    if inside and (t < b or (t * 2.2) % 1 < .6): x = left + s.width(seen, 'swiss') * em + .003; canvas.drawLine(x, row - .011, x, row + .014, m.paint((1, 1, 1), 1, .0016))
    low = field[3] - .022; canvas.drawLine(left - .001, low, left + .013, low, m.paint(PALE, 1, .0016)); canvas.drawLine(left + .006, low - .007, left + .006, low + .007, m.paint(PALE, 1, .0016)); star = skia.Path(); cx = left + .036; z = .0070; star.moveTo(cx, low - z)
    for (u, v) in ((z, 0), (0, z), (-z, 0), (0, -z)): star.quadTo(cx, low, cx + u, low + v)
    canvas.drawPath(star, m.paint((.40, .62, 1))); p['model'] and y.say(canvas, p['model'], left + .049, low + .005, .0148, PALE, 1, 'swiss', -1); cx = field[2] - .030; k = .0150 * (1 - .14 * max(0, 1 - abs(t - p['press']) / .10)); ready = bool(seen); canvas.drawCircle(cx, low, k, m.paint((1, 1, 1) if ready else (.24, .25, .28))); up = skia.Path(); up.moveTo(cx, low + .0065); up.lineTo(cx, low - .0060); up.moveTo(cx - .0050, low - .0010); up.lineTo(cx, low - .0062); up.lineTo(cx + .0050, low - .0010); canvas.drawPath(up, m.paint((.03, .03, .04) if ready else DIM, 1, .0020))
    cx -= .040; canvas.drawRRect(y._round((cx - .0032, low - .0080, cx + .0032, low + .0015), .0032), ink); mic = skia.Path(); mic.addArc(skia.Rect.MakeLTRB(cx - .0060, low - .0060, cx + .0060, low + .0052), 0, 180); mic.moveTo(cx, low + .0052); mic.lineTo(cx, low + .0085); canvas.drawPath(mic, ink)


def journey(canvas, p, t, a, r, footage):
    import skia
    y.paper(canvas, r); q = s.smooth(a / .66); x, z = _look(p['camera'], t, r); canvas.translate(.5, .5 * r); canvas.scale(z, z); canvas.translate(-x, -.5 * r); mid = .5 * r; box = tuple(u + (v - u) * q for u, v in zip((0, 0, 1, r), p['me'])); left = p['me'][2]; stops = [(v['box'], v['start']) for v in p['items']] + ([(p['box'], p['into'])] if p['app'] else [])
    for far, start in stops:
        path = skia.Path(); path.moveTo(left, mid); path.lineTo(far[0] - .003, mid); y.run(canvas, path, s.smooth((t - start + .30) / .34), y.BLUE, .0032, .014)
        if t > start - .30: canvas.drawCircle(left, mid, .0065, m.paint(y.BLUE))
        left = far[2]
    for v in p['items']:
        b = t - v['start']; x0, y0, x1, y1 = v['box']; y.grown(canvas, v['box'], b / .45, lambda v=v: tile(canvas, v, v['box'], .015, .28, t - v['start'])); chips = [(c, at) for c, at in v['chip_at']]; name = (y0 - .036) if y0 > .10 else None
        if name and v['text']: sign(canvas, (x0 + x1) / 2, name, v['text'], None, (b - .22) / .32, .023)
        elif v['text']: sign(canvas, (x0 + x1) / 2, y0 + .002, v['text'], None, (b - .22) / .32, .023, y.BLUE, (1, 1, 1))
        for k, (c, at) in enumerate(chips):                                     # who worked on it: signs that hang on the side of the card
            sign(canvas, x1 + .004, y0 + .235 + .058 * k, c['text'], c.get('icon'), (t - at) / .32, .0215)
    y.card(canvas, box, .016 * q, shade=.30 * q, edge=None); canvas.save(); canvas.clipRRect(y._round(box, .016 * q), skia.ClipOp.kIntersect, True); canvas.drawImageRect(footage, skia.Rect.MakeLTRB(*box), y._smooth(), skia.Paint(AntiAlias=True)); canvas.restore()
    if p['label']: sign(canvas, (box[0] + box[2]) / 2, p['me'][3] + .040, p['label'], None, (a - .55) / .35, .023)
    if not p['app']: return
    y.grown(canvas, p['box'], (t - p['into']) / .45, lambda: app(canvas, p, t, r)); v = p['items'][-1]; g, d = p['grab'], p['dropped']; x0, y0, x1, y1 = v['box']
    if t > g - .45 and p['press'] + .5 > t:
        a0 = ((x0 + x1) / 2, mid); a1 = (p['box'][0] + .20, p['box'][1] + .285); go = s.smooth((t - g) / (d - g)); come = s.smooth((t - g + .45) / .40); x, at = a0[0] + (a1[0] - a0[0]) * go, a0[1] + (a1[1] - a0[1]) * go - .03 * math.sin(math.pi * go)
        if g <= t < d + .02: w, h = .055, .098; z = 1 + .10 * math.sin(math.pi * go); canvas.save(); canvas.translate(x, at); canvas.rotate(-7 * math.sin(math.pi * go)); canvas.scale(z, z); y.grown(canvas, (-w, -h, w, h), (t - g + .05) / .15, lambda: tile(canvas, v, (-w, -h, w, h), .008, .45)); sign(canvas, 0, h + .024, p['file'], None, (t - g) / .2, .0150); canvas.restore()
        if t > d + .12: away = s.smooth((t - d - .12) / max(.1, p['press'] - d - .20)); end = (p['box'][2] - .078, p['box'][3] - .050); x, at = a1[0] + (end[0] - a1[0]) * away, a1[1] + (end[1] - a1[1]) * away
        hand(canvas, x + .10 * (1 - come), at + .16 * (1 - come), '', max(0, 1 - min(abs(t - g), abs(t - d), abs(t - p['press'])) / .09))


PAGE = {'studio': studio, 'ring': ring, 'play': play, 'journey': journey}
