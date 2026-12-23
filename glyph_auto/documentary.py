"""Documentary: a told story (voice + a story file) becomes a film of maps, towns in 3D, old photographs, newspapers, a board with strings. Made for 16:9, plays in 9:16 too.
    python -m glyph_auto.documentary render STORY.json [--out FILE] [--height 1080] [--tall] [--from S --to S]
    python -m glyph_auto.documentary still STORY.json OUT.jpg SECOND SECOND ... [--tall]
A story file: {"folder": pictures and voice, "lines": [{"voice": file, "words": [[word, from, to], ...], "gap": seconds after it}], "scenes": [{"kind", "start", ...}], "sounds": [...], "music": {...}}.
Any time may be written as "@LINE.WORD", "@LINE.WORD+.3", "@LINE.end": the picture follows the spoken word. docs/documentary.md says which picture fits which sentence."""
import argparse, json, math, os, re, subprocess, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
from . import documentary_paint as d, space as s

FPS, SOFT, TAIL = 24, .34, 2.6
FILES = ('file', 'photo', 'thing', 'person', 'picture', 'voice')


def story(file):
    """The story with every time as seconds and every file with its folder."""
    e = json.loads(Path(file).read_text(encoding='utf-8')); home = Path(file).parent / e.get('folder', '.'); at = e.get('lead', .7); e['spoken'] = []
    for line in e['lines']: line['at'] = at; line['words'] = [[w, a + at, b + at] for w, a, b in line['words']]; e['spoken'].append((line['words'][0][1], line['words'][-1][2])); at = line['words'][-1][2] + line.get('gap', .45)
    e['long'] = at - e['lines'][-1].get('gap', .45) + e.get('tail', TAIL)

    def when(v):
        m = re.fullmatch(r'@(\d+)\.(\d+|end)([+-][\d.]+)?', v)
        if not m: return v
        words = e['lines'][int(m[1])]['words']; return (words[-1][2] if m[2] == 'end' else words[int(m[2])][1]) + float(m[3] or 0)

    def walk(v, key=''):
        if isinstance(v, dict): return {k: walk(x, k) for k, x in v.items()}
        if isinstance(v, list): return [walk(x) for x in v]
        if isinstance(v, str): return when(v) if v.startswith('@') else str(home / v) if key in FILES and not Path(v).is_absolute() else v
        return v
    for key in ('scenes', 'sounds', 'lines'): e[key] = walk(e.get(key, []))
    for scene in e['scenes']:
        if scene['kind'] == 'earth': from .documentary_data import ground; scene['ground'] = ground(scene['area'][0], scene['area'][2], scene['area'][3], scene['area'][1])
    e['scenes'].sort(key=lambda v: v['start']); starts = [v['start'] for v in e['scenes']] + [e['long']]
    for scene, end in zip(e['scenes'], starts[1:]): scene['end'] = end
    e['quick'] = _quick(e); return e


def _quick(e):
    """Times in which something flies: those frames are drawn several times and mixed (the blur of a real shutter)."""
    out = [(v['start'] - .2, v['start'] + .2) for v in e['scenes'][1:] if v.get('how', 'zoom') != 'cut']
    for v in e['scenes']:
        out += [(a[0], b[0]) for a, b in zip(v.get('cam', ()), v.get('cam', ())[1:]) if b[0] - a[0] < .95] + [(at - .22, at + .2) for at, _ in v.get('stops', ())[1:]] + [(x['at'], x['at'] + .3) for x in v.get('sheets', ()) if 'at' in x]
        if 'shut' in v: out.append((v['shut'], v['shut'] + .55))
    return out


# ---- one frame -------------------------------------------------------------------------------------------------------------------

def _scene(canvas, p, t, W, H): canvas.save(); d.SCENES[p['kind']](canvas, p, t, W, H); canvas.restore(); d.over(canvas, p, t, W, H)


def _ragged(q, W, H, seed):
    """The part of the picture an ink stain has covered."""
    import skia
    path = skia.Path(); dice = np.random.default_rng(seed); far = math.hypot(W, H) * 1.25
    for n in range(7): big = far * s.clamp(q * 1.6 - .08 * n) * (.55 + .45 * dice.random()); m = skia.Matrix(); m.setScaleTranslate(big, big, W * (.5 + (dice.random() - .5) * .9), H * (.5 + (dice.random() - .5) * .9)); one = skia.Path(); d._spill(n + seed).transform(m, one); path.addPath(one)
    return path


_CARD = None


@lru_cache(2)
def _sheet(w, h):
    """What is drawn on: memory of the graphics card when this process has one, else plain memory."""
    import skia
    on = _CARD and skia.Surface.MakeRenderTarget(_CARD, skia.Budgeted.kNo, skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), 8, None)
    return on or skia.Surface.MakeRaster(skia.ImageInfo.Make(w, h, skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType))


def drawn(e, t, size):
    """The film at one moment, without grain: [H, W, 4], blue first."""
    import skia
    w, h = size; k = min(w, h) / 1080; W, H = w / k, h / k; surface = _sheet(w, h); canvas = surface.getCanvas(); canvas.save(); canvas.clear(skia.ColorBLACK); canvas.scale(k, k); scenes = e['scenes']
    n = max((i for i, v in enumerate(scenes) if v['start'] <= t), default=0); near = next((i for i in (n, n + 1) if 0 < i < len(scenes) and abs(t - scenes[i]['start']) < SOFT / 2 and scenes[i].get('how', 'zoom') != 'cut'), None)
    if near is None: _scene(canvas, scenes[n], t, W, H)
    else:
        old, new = scenes[near - 1], scenes[near]; q = s.clamp((t - new['start']) / SOFT + .5); how = new.get('how', 'zoom')
        if how == 'ink':
            _scene(canvas, old, t, W, H)
            if q < .5: canvas.drawPath(_ragged(q * 2, W, H, near), d._pen(d.RED))
            else: _scene(canvas, new, t, W, H); canvas.save(); canvas.clipPath(_ragged((1 - q) * 2, W, H, near + 9), skia.ClipOp.kIntersect, True); canvas.drawColor(d._c(d.RED)); canvas.restore()
        else:
            if how == 'leak': _scene(canvas, old if q < .5 else new, t, W, H)
            elif how == 'dip': _scene(canvas, old if q < .5 else new, t, W, H); canvas.drawColor(d._c((0, 0, 0), 1 - abs(2 * q - 1)))
            else:
                e_ = s.smooth(q); canvas.save(); canvas.translate(W / 2, H / 2); canvas.scale(1 + .9 * q * q, 1 + .9 * q * q); canvas.translate(-W / 2, -H / 2); _scene(canvas, old, t, W, H); canvas.restore(); canvas.saveLayer(None, skia.Paint(Alphaf=e_)); canvas.translate(W / 2, H / 2); z = 1 + .30 * (1 - q) ** 2; canvas.scale(z, z); canvas.translate(-W / 2, -H / 2); _scene(canvas, new, t, W, H); canvas.restore()
            if how == 'leak':
                a = 1 - abs(2 * q - 1); x = W * (-.2 + 1.4 * q)
                for off, far, tone, much in ((0, .75, (1, .16, .04), 1), (.12, .42, (1, .56, .10), 1), (.05, .20, (1, .95, .75), .9)): canvas.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeRadial((x + off * W, H * .42), far * W, [d._c(tone, much * a), d._c(tone, 0)])))
    canvas.restore(); a = np.empty((h, w, 4), np.uint8); surface.readPixels(skia.ImageInfo.Make(w, h, skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType), a, w * 4, 0, 0); return a


@lru_cache(2)
def _film(w, h):
    """Grain (several sheets) and the darker corners."""
    dice = np.random.default_rng(1); y, x = np.mgrid[0:h, 0:w].astype(np.float32); far = ((x / w - .5) ** 2 + (y / h - .5) ** 2) * 2; corner = (1 - .34 * np.clip(far - .12, 0, 1) ** 1.1)[..., None]
    from PIL import Image
    sheets = []
    for _ in range(6): g = dice.normal(0, 1, (h // 2 + 40, w // 2 + 40)).astype(np.float32); sheets.append(np.asarray(Image.fromarray(g).resize((w + 80, h + 80), Image.BILINEAR)))
    return sheets, corner.astype(np.float32)


CURVE = (np.linspace(0, 1, 256) + .055 * np.sin((np.linspace(0, 1, 256) * 2 - 1) * np.pi)).clip(0, 1).astype(np.float32) * 255


def frame(e, n, size):
    """Frame n, finished: [H, W, 3], blue first."""
    t = n / FPS; many = 6 if any(a <= t <= b for a, b in e['quick']) else 1
    if many == 1: a = drawn(e, t, size)[..., :3]
    else: a = sum(drawn(e, t + (i / many - .5) * .55 / FPS, size)[..., :3].astype(np.float32) for i in range(many)) / many
    sheets, corner = _film(*size); dice = np.random.default_rng(n); x, y = dice.integers(0, 80, 2); w, h = size; a = CURVE[a] if a.dtype == np.uint8 else np.interp(a, np.arange(256), CURVE).astype(np.float32)
    a = a * corner * (1 + .012 * math.sin(n * 1.7) * dice.random()) + (5.2 * sheets[n % 6][y:y + h, x:x + w])[..., None]; a[..., 0] *= .985; first = s.clamp(t / .5) * s.clamp((e['long'] - t) / .7); return np.clip(a * first, 0, 255).astype(np.uint8)


# ---- sounds: every picture brings its own ------------------------------------------------------------------------------------------

SAAS, WAVE, SPECIAL, REAL, PAPER = 'SaaS-sound-design/', 'UIWAVE/', 'vidxvisuals-SFX/Special (Saas)/', 'vidxvisuals-SFX/Detail SFX/IRL/', 'vidxvisuals-SFX/General Sfx/Paper Sound Effects/PAPER_SOUND_EFFECTS_'
BED = {'parts': [{'sound': 'vidxvisuals-SFX/Ambience SFX/Deep Bass Drone 1', 'level': .040}]}


def heard_in(e):
    """The sound list of a story: the large hits from the favourites, a small one for whatever else moves, real things for real things (paper, pen, glass, clock)."""
    out, papers = [], 0
    def put(at, sound, why, level, **more): out.append(dict(at=round(at, 3), sound=sound, why=why, level=level, **more))
    def paper(at, why):
        nonlocal papers
        put(at, PAPER + ('009', '010', '016', '006', '030')[papers % 5], why, .20); papers += 1
    for n, p in enumerate(e['scenes']):
        k, at = p['kind'], p['start']; how = p.get('how', 'zoom')
        if n:
            if how == 'leak': put(at, SPECIAL + 'Whoosh Deep Light 2', 'light runs over the cut', .30)
            elif how == 'ink': put(at, REAL + 'Splatter', 'ink over the picture', .34); put(at, SAAS + 'Warps', 'ink over the picture', .20)
            elif how == 'zoom': put(at, SPECIAL + ('Whoosh Deep Short', 'Whoosh 3')[n % 2], 'the camera flies on', .24)
        cam = [v for v in p.get('cam', ()) if v[0] < p['end']]
        for a, b in zip(cam, cam[1:]):
            if b[0] - a[0] < .95 and a[0] > at + .5: put(b[0] - .1, SPECIAL + 'ui whoosh', 'quick camera', .16)
        one = p.get('type')
        if one: put(one['at'], REAL + 'Keyboard Typing 1', 'the date is typed', .22, hit=False, long=.06 * len(one['text']), fade=.05)
        one = p.get('tag')
        if one: put(one['at'], SPECIAL + 'UI ping', 'label', .15)
        for key in ('stamp', 'title'):
            if p.get(key): put(p[key]['at'], SAAS + 'Impact, Bass' if key == 'stamp' else SAAS + 'Hit', p[key]['text'], .46 if key == 'stamp' else .38, long=3, fade=1.5)
        for land in p.get('lands', ()): put(land['at'] + .1, WAVE + 'Ground Pulse', land['name'] + ' fills', .34, long=3, fade=1.5)
        for spot in p.get('dots', ()): put(spot['at'], SPECIAL + 'Select', spot['text'], .18)
        if p.get('route'): put(p['route']['at'], WAVE + 'Sand Shift', 'the route is drawn', .24, hit=False, long=p['route']['long'] + .2, fade=.5)
        if k == 'city':
            if p['at'] > at: put(p['at'], WAVE + 'Ground Crack', 'the building rises', .42, long=3, fade=1.5)
            if 'alarm' in p: put(p['alarm'], SAAS + 'Bass Dive', 'red', .34, long=3, fade=1.5)
            if p.get('searchers'): put(p['searchers']['at'], SAAS + 'Granular', 'the searchers appear', .26)
        if 'gone' in p: put(p['gone'], WAVE + 'Shield Flicker', 'the picture is gone', .32, long=2, fade=1)
        if 'rings' in p and k == 'wall':
            for i in range(len(p['hooks'])): put(p['rings'] + i * .22, REAL + 'Marker Pencil Write', 'red ring', .16, hit=False, long=.3, fade=.1)
        if p.get('counter'): put(p['counter']['at'], REAL + 'Clock Ticking', 'hours pass', .42, hit=False, long=max(1.5, p['end'] - p['counter']['at']), fade=.6)
        for sheet in p.get('sheets', ()):
            if 'at' in sheet: paper(sheet['at'] + .22, 'paper lands')
            for box, when, *_ in list(sheet.get('marks', ())) + list(sheet.get('rings', ())): put(when, REAL + 'Marker Pencil Write', 'marker', .24, hit=False, long=.7, fade=.15)
        for box, when, *_ in p.get('marks', ()): put(when, REAL + 'Marker Pencil Write', 'marker', .24, hit=False, long=.7, fade=.15)
        for when, _ in p.get('stops', ())[1:]: put(when, REAL + 'Old Book Page', 'next drawing', .24)
        for _, _, when in p.get('strings', ()): put(when + .2, SPECIAL + 'Stretching', 'string', .13, long=.6)
        for card in p.get('cards', ()):
            if 'ring' in card: put(card['ring'], REAL + 'Marker Pencil Write', 'ring', .24, hit=False, long=.6, fade=.15)
            if 'cross' in card: put(card['cross'], REAL + 'Marker Pencil Write', 'crossed out', .30, hit=False, long=.5, fade=.1); put(card['cross'] + .12, SPECIAL + 'Negative', 'crossed out', .22)
        if k == 'reveal': put(at, SAAS + 'Impact, Bass', 'the person', .56, long=4, fade=2); put(at + .1, REAL + 'Splatter', 'ink behind the person', .24); [put(v, SAAS + 'Hit', 'name', .34, long=2, fade=1) for v in p['at'][1:]]
        if k == 'glass': put(p['at'], SAAS + 'Ripple Textures', 'the pane slides in', .30)
        if k == 'trunk': put(p['shut'] + .5, SPECIAL + 'Break  (Drop,  Fall)', 'the lid falls shut', .42); [put(when, REAL + 'Old Book Page', year, .22) for year, when in p['years']]
        if k == 'photo' and p.get('inside'): put(p['inside']['at'], SPECIAL + 'Up riser', 'into the picture', .24)
        if k == 'close': [put(line[1], SAAS + ('Hit' if i + 1 < len(p['lines']) else 'Impact, Bass'), line[0], .34 + .2 * (i + 1 == len(p['lines'])), long=5, fade=3) for i, line in enumerate(p['lines'])]
    return sorted(out + e.get('sounds', []), key=lambda v: v['at'])


# ---- the movie -------------------------------------------------------------------------------------------------------------------

_E = None


def _begin(file, size):
    global _E, _CARD
    from . import card
    from .own_video import step_back
    step_back(); _CARD = card.begin(); _E = story(file), size


def _one(n): return frame(_E[0], n, _E[1]).tobytes()


@lru_cache(64)
def _heard(file, rate=48000):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(file), '-f', 'f32le', '-ac', '2', '-ar', str(rate), '-'], capture_output=True, check=True).stdout; return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def sound(e, target, library):
    """Voice, sounds and music. Leaves `target SFX.wav` and the cue sheet beside the movie and gives the mix as a file."""
    import wave
    rate = 48000; n = int(e['long'] * rate); voice, extra, music = (np.zeros((n, 2), np.float32) for _ in range(3)); cues = ['# Sounds', '', '| Second | Sound | Why | Level |', '|---|---|---|---|']; missing = []
    def lay(track, a, at, gain):
        i = max(0, int(at * rate)); a = a[max(0, -int(at * rate)):][:n - i]; track[i:i + len(a)] += a * gain
    for line in e['lines']: lay(voice, _heard(line['voice']), line['at'], 1)
    loud = np.sqrt(np.mean(voice[np.abs(voice).max(1) > .01] ** 2)); voice *= .125 / max(1e-6, loud)
    for c in heard_in(e):
        file = next((f for x in ('.wav', '.mp3', '.aac') if (f := Path(library) / (c['sound'] + x)).exists()), None)
        if not file: missing.append(c['sound']); continue
        a = _heard(file).copy(); high = np.abs(a).max(); live = np.flatnonzero(np.abs(a).max(1) > .04 * high); a = a[max(0, live[0] - 200):]; top = int(np.argmax(np.abs(a).max(1))) if c.get('hit', True) else 0; top = min(top, int(1.5 * rate)); a = a[:int(c.get('long', 6) * rate)]; fade = min(len(a), int(c.get('fade', .3) * rate)); a[-fade:] *= np.linspace(1, 0, fade)[:, None]
        lay(extra, a / max(1e-6, high), c['at'] - top / rate, c.get('level', .3)); cues.append(f"| {c['at']:.2f} | {c['sound']} | {c.get('why', '')} | {c.get('level', .3)} |")
    m = e.get('music', BED)
    if m:
        for part in m['parts']:
            file = next(f for x in ('.wav', '.mp3') if (f := Path(library) / (part['sound'] + x)).exists()); a = _heard(file); a = np.tile(a, (1 + n // len(a), 1))[:n] / max(1e-6, np.sqrt(np.mean(a ** 2))); q = np.arange(n) / rate; from_, till = part.get('from', 0), part.get('till', e['long']); a = a[:n] * (np.clip((q - from_) / 1.2, 0, 1) * np.clip((till - q) / 1.2, 0, 1))[:, None]; music += a * part.get('level', .03); cues.append(f"| {from_:.2f} | {part['sound']} | bed | {part.get('level', .03)} |")
        env = np.zeros(n, np.float32)
        for a, b in e['spoken']: env[int((a - .15) * rate):int((b + .2) * rate)] = 1
        k = int(.125 * rate); run = np.concatenate([[0], np.cumsum(env, dtype=np.float64)]); i = np.arange(n); env = ((run[np.minimum(i + k, n)] - run[np.maximum(i - k, 0)]) / (2 * k)).astype(np.float32); music *= (1 - .45 * env)[:, None]
    base = str(Path(target).with_suffix(''))
    def save(file, a):
        with wave.open(file, 'wb') as out: out.setnchannels(2); out.setsampwidth(2); out.setframerate(rate); out.writeframes((np.clip(a, -1, 1) * 32767).astype('<i2').tobytes())
    save(base + ' SFX.wav', extra); save(base + ' mix.wav', np.tanh((voice + extra + music) * .8) / .8 * .9); Path(base + ' SFX cues.md').write_text('\n'.join(cues) + ('\n\nNot found: ' + ', '.join(missing) if missing else '') + '\n', encoding='utf-8'); return base + ' mix.wav', missing


def render(file, target, height=1080, tall=False, start=0, stop=None, progress=print, library=None):
    from concurrent.futures import ProcessPoolExecutor
    e = story(file); size = (height, height * 16 // 9 // 2 * 2) if tall else (height * 16 // 9 // 2 * 2, height); stop = min(stop or e['long'], e['long']); wanted = range(round(start * FPS), round(stop * FPS)); library = library or os.environ.get('GLYPH_SOUNDS', '')
    mix, missing = sound(e, target, library); from . import card; most = int(os.environ.get('GLYPH_CORES') or max(2, (os.cpu_count() or 4) - 2)); cores = min(most, 6) if card.begin() else most; progress('Drawing on ' + (card.name() or 'the processor'))
    if missing: progress('Sounds not found: ' + ', '.join(missing))
    out = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{size[0]}x{size[1]}', '-r', str(FPS), '-i', '-', '-ss', str(start), '-i', mix, '-t', str(len(wanted) / FPS), '-af', 'loudnorm=I=-14:TP=-1.2:LRA=9', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '18M', '-bufsize', '36M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', str(target)], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(cores, initializer=_begin, initargs=(file, size)) as pool:
        for i, picture in enumerate(pool.map(_one, wanted, chunksize=4)):
            out.stdin.write(picture)
            if i % 120 == 0: progress(f'{i} of {len(wanted)} frames')
    out.stdin.close()
    if out.wait(): raise RuntimeError('ffmpeg could not write the movie')
    Path(mix).unlink(missing_ok=True); progress('Ready: ' + str(target)); return target


def _still(n): from PIL import Image; return Image.fromarray(np.ascontiguousarray(frame(_E[0], n, _E[1])[..., ::-1]))


def main(argv=None):
    parser = argparse.ArgumentParser(prog='glyph_auto.documentary'); sub = parser.add_subparsers(dest='do', required=True)
    r = sub.add_parser('render'); r.add_argument('story'); r.add_argument('--out'); r.add_argument('--height', type=int, default=1080); r.add_argument('--tall', action='store_true'); r.add_argument('--from', dest='start', type=float, default=0); r.add_argument('--to', type=float); r.add_argument('--sounds')
    i = sub.add_parser('still'); i.add_argument('story'); i.add_argument('out'); i.add_argument('at', nargs='+', type=float); i.add_argument('--tall', action='store_true'); i.add_argument('--height', type=int, default=360); i.add_argument('--across', type=int, default=5)
    a = parser.parse_args(argv)
    if a.do == 'render': render(a.story, a.out or str(Path(a.story).with_suffix('.mp4')), a.height, a.tall, a.start, a.to, library=a.sounds); return
    from concurrent.futures import ProcessPoolExecutor
    from PIL import Image
    size = (a.height, a.height * 16 // 9) if a.tall else (a.height * 16 // 9, a.height); sheet = Image.new('RGB', (size[0] * min(a.across, len(a.at)), size[1] * -(-len(a.at) // a.across)))
    with ProcessPoolExecutor(int(os.environ.get('GLYPH_CORES') or 6), initializer=_begin, initargs=(a.story, size)) as pool:
        for n, picture in enumerate(pool.map(_still, [round(t * FPS) for t in a.at])): sheet.paste(picture, (n % a.across * size[0], n // a.across * size[1]))
    sheet.save(a.out, quality=92)


if __name__ == '__main__': main()
