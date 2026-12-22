"""See the captions on your own video without DaVinci Resolve: a small preview movie with the real caption engine."""
import os
from collections import deque
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path
from . import camera
from .captions import CaptionError, fps_fraction

LONGEST = 90          # seconds of a video that one preview shows
FUSES = {'captions': 'GlyphMotionsAuto_Captions.fuse'}
_engines = {}


def context_of(file, start=0, longest=LONGEST):
    """The frame size, speed and length of a video, in the form a Resolve timeline has them."""
    import av
    with av.open(str(file)) as video:
        if not video.streams.video: raise CaptionError('This file has no picture. Choose a video file.')
        stream = video.streams.video[0]; frame = next(video.decode(stream), None)
        if frame is None: raise CaptionError('This video could not be read.')
        width, height = frame.width, frame.height
        if _turn(frame, stream) % 180: width, height = height, width
        rate = stream.average_rate or Fraction(30)
        seconds = float(video.duration or 0) / av.time_base or float((stream.duration or 0) * stream.time_base)
        if not video.streams.audio: raise CaptionError('This video has no sound, so there is no speech to caption.')
    if seconds <= 0: raise CaptionError('The length of this video could not be read.')
    seconds = min(seconds - start, longest)
    if seconds <= 0: raise CaptionError('The chosen start is after the end of this video.')
    return {'width': width, 'height': height, 'fps': str(rate), 'timeline_start': 0, 'content_end': int(seconds * rate)}


def _turn(frame, stream):
    return int(getattr(frame, 'rotation', 0) or -float(stream.metadata.get('rotate', 0) or 0))


def read_sound(file, target, seconds=LONGEST, start=0):
    """The first part of the sound as a 16 kHz mono WAV for speech recognition."""
    import av, wave
    with av.open(str(file)) as video, wave.open(str(target), 'wb') as out:
        out.setnchannels(1); out.setsampwidth(2); out.setframerate(16000); left = int(seconds * 16000)
        change = av.AudioResampler('s16', 'mono', 16000)
        if start: video.seek(int(start * av.time_base), backward=True)
        for frame in video.decode(video.streams.audio[0]):
            early = max(0, round((start - (frame.time or 0)) * 16000)) if start else 0
            for part in change.resample(frame):
                samples = part.to_ndarray().reshape(-1); cut = min(early, len(samples)); early -= cut; samples = samples[cut:][:left]; out.writeframes(samples.tobytes()); left -= len(samples)
            if left <= 0: break
    return target


def drawable(plan):
    """Looks made by the caption engines can be drawn here; the older scene and curve looks need Resolve."""
    from .caption_styles import catalog
    known = catalog()
    return all(e['style']['id'] in known and known[e['style']['id']].get('engine') != 'curve'
               for c in plan['clips'] for e in c['scene']['elements'])


def hd_colours(stream, tall=1920):
    """How a finished video is written: colours marked as HD (BT.709), so that every player shows them as they were drawn, and enough data for fine letters."""
    c = stream.codec_context; c.colorspace = 1; c.color_primaries = 1; c.color_trc = 1; c.color_range = 1
    stream.options = {**(stream.options or {}), 'crf': '20' if tall < 1600 else '16', 'preset': 'veryfast' if tall < 1600 else 'fast'}


def hd_frame(picture):
    import av
    from av.video.reformatter import Colorspace, ColorRange
    frame = av.VideoFrame.from_ndarray(picture, 'rgb24').reformat(format='yuv420p', dst_colorspace=Colorspace.ITU709, dst_color_range=ColorRange.MPEG); return frame


def helpers():
    """How many cores a render may use: few while an editor is working in Resolve, most of them otherwise. GLYPH_CORES overrides it."""
    cores = os.cpu_count() or 2; wish = os.environ.get('GLYPH_CORES', '')
    if wish.isdigit() and int(wish): return min(int(wish), cores)
    return max(1, cores // 5) if resolve_open() else max(1, min(cores - 2, 12))


def resolve_open():
    import subprocess, sys
    try:
        if sys.platform == 'win32':
            found = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Resolve.exe', '/NH'], capture_output=True, text=True, timeout=10, creationflags=0x08000000).stdout
            return 'Resolve.exe' in found
        return subprocess.run(['pgrep', '-x', 'Resolve'], capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.SubprocessError): return False


def step_back(thread=False):
    """Let every other program go first."""
    import sys
    try:
        if sys.platform == 'win32':
            import ctypes
            kernel = ctypes.windll.kernel32; kernel.GetCurrentProcess.restype = kernel.GetCurrentThread.restype = ctypes.c_void_p
            if thread: kernel.SetThreadPriority(ctypes.c_void_p(kernel.GetCurrentThread()), -2)
            else: kernel.SetPriorityClass(ctypes.c_void_p(kernel.GetCurrentProcess()), 0x40)      # idle priority
        elif not thread: os.nice(15)
    except (OSError, AttributeError): pass


def draw_clip(job):
    """Every wanted frame of one caption: [(frame, x, y, cropped premultiplied RGBA)]. Runs in a helper process."""
    import numpy as np
    from . import engine
    from .caption_styles import catalog, graph_inputs
    clip, size, fps, frames = job
    out, length = [], clip['scene']['length']
    for element in clip['scene']['elements']:
        key = element['style']['id']; kind = catalog()[key].get('engine', '')
        slot = (kind, size, fps)
        if slot not in _engines:
            fuse = (engine.FUSE.parent / FUSES[kind]).read_text(encoding='utf-8') if kind in FUSES else None
            _engines[slot] = engine.Engine(*size, fps, fuse)
        values = {**engine.style_values(key), **graph_inputs(element, length), 'Size': element['size']}
        def draw(v, t):
            return _engines[slot].frame(v, t, length)
        if clip['scene'].get('mix') is not False and 'camera' in clip and not clip['scene'].get('behind'):
            from .faceguard import keep_off, solid_from
            tries = sorted({max(0, min(length - 1, round(length * part))) for part in (.3, .6, .95)})
            values, changes = keep_off(lambda v: [c for c in (_cropped(draw(v, t)) for t in tries) if c], values, clip['scene'].get('faces') or (), size, solid=solid_from(clip))
        for frame in frames:
            picture = draw(values, frame - clip['start_frame'])
            cut = _cropped(picture)
            if cut: out.append((frame, *cut))
    return out


def _cropped(picture):
    """(x, y, 8-bit picture) of the part of a drawn caption that is not empty, or None."""
    import numpy as np
    ys, xs = np.nonzero(picture[..., 3] > .004)
    if not len(ys): return None
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    return int(x0), int(y0), (np.clip(picture[y0:y1, x0:x1], 0, 1) * 255 + .5).astype(np.uint8)


def draw_matte(job):
    """Person masks for some frames: [(frame, uint8 mask)]. Runs in a helper process."""
    import numpy as np
    from PIL import Image
    from .cutout import matte
    return [(number, (matte(Image.fromarray(picture)) * 255 + .5).astype(np.uint8)) for number, picture in job]


def lay(canvas, x, y, picture):
    import numpy as np
    spot = canvas[y:y + picture.shape[0], x:x + picture.shape[1]]
    spot[:] = np.minimum(255, picture[..., :3] + spot * (255 - picture[..., 3:].astype(np.float32)) / 255).astype(np.uint8)


def through(image, pose, size):
    """A full-frame Pillow image seen through a camera pose (scale, x push, y push)."""
    from PIL import Image
    k, dx, dy = pose; w, h = size
    return image.transform(size, Image.Transform.AFFINE, (1 / k, 0, w / 2 - (w / 2 + dx * w) / k, 0, 1 / k, h / 2 - (h / 2 + dy * h) / k), Image.Resampling.BICUBIC)


def stack(base, layers, person, number, pose, size):
    """One picture from back to front: video, shade, words behind, the speaker, words in front."""
    import numpy as np
    from PIL import Image
    still = pose == camera.WIDE
    canvas = base.copy() if still else np.asarray(through(Image.fromarray(base), pose, size)).copy()
    clean = canvas.copy() if person is not None else None
    def words(back):
        for x, y, text, hold, clip in layers:
            if (person is not None and bool(clip['scene'].get('behind'))) != back: continue
            seen = camera.seen_from(pose, hold)
            if not clip.get('picture') and not back and not (clip['scene'].get('world') and number > clip['start_frame'] + clip['scene'].get('own', 30)):                  # while the camera is still on its way, the letters wait inside the frame
                k, dx, dy = seen; w = size[0]; left, right = ((x - w / 2) * k + w / 2 + dx * w) / w, ((x + text.shape[1] - w / 2) * k + w / 2 + dx * w) / w
                if right - left < .9: seen = (k, dx + max(0, min(.03, x / w) - left) - max(0, right - max(.97, (x + text.shape[1]) / w)), dy)
            if x < 0 or y < 0 or x + text.shape[1] > size[0] or y + text.shape[0] > size[1]:      # a drawn thing larger than the frame: it may slide into view
                k, dx, dy = seen; w, h = size
                lay(canvas, 0, 0, np.asarray(Image.fromarray(np.ascontiguousarray(text), 'RGBa').transform(size, Image.Transform.AFFINE, (1 / k, 0, w / 2 - x - w * (.5 + dx) / k, 0, 1 / k, h / 2 - y - h * (.5 + dy) / k), Image.Resampling.BILINEAR))); continue
            if max(abs(seen[0] - 1), abs(seen[1]), abs(seen[2])) < 1e-4: lay(canvas, x, y, text); continue
            whole = np.zeros((size[1], size[0], 4), np.uint8); whole[y:y + text.shape[0], x:x + text.shape[1]] = text
            lay(canvas, 0, 0, np.asarray(through(Image.fromarray(whole, 'RGBa'), seen, size)))
    if person is not None:
        mask, shade = person
        if shade: canvas[:] = (canvas * (1 - shade)).astype(np.uint8)
        words(True)
        if not still: mask = np.asarray(through(Image.fromarray(mask), pose, size))
        a = mask[..., None].astype(np.float32) / 255
        canvas[:] = (canvas * (1 - a) + clean * a + .5).astype(np.uint8)
    words(False)
    return canvas


def blurred(base, layers, path, number, step, size, person=None, look=None):
    """One frame through the camera: picture and texts move together, with shutter blur while the camera moves."""
    import numpy as np
    from PIL import Image
    if look: base = look(base, person[0] if person else None)
    moving = any(first < number + step and last > number for first, last, _, _ in path)
    total, count = 0, 5 if moving else 1
    for i in range(count):
        pose = camera.at(path, number + .5 * step * i / count)
        canvas = stack(base, layers, person, number, pose, size)
        if count == 1: return canvas
        total = total + canvas.astype(np.uint16)
    return (total // count).astype(np.uint8)


def render(plan, file, ctx, target, seconds_in=0, progress=lambda _: None, cancelled=lambda: False, tall=720, pictures_on_top=(), broll=(), cutouts=None, sounds=(), music=None, level=None):
    """Write the preview movie: the source picture, the captions and the original sound."""
    import av
    if not plan['clips']: raise CaptionError('There are no captions to show.')
    if not drawable(plan): raise CaptionError('This look can only be shown in DaVinci Resolve. Choose a Caption Style look for the preview on your video.')
    fps, zero = fps_fraction(ctx['fps']), ctx['timeline_start']
    step = max(1, round(float(fps) / 30)); rate = fps / step
    scale = tall / max(ctx['width'], ctx['height'])
    size = tuple(max(2, round(ctx[k] * scale / 2) * 2) for k in ('width', 'height'))
    first = max(zero, min(c['start_frame'] for c in plan['clips']) - round(fps))
    last = min(max(c['end_frame'] for c in plan['clips']) + round(fps / 2), first + round(LONGEST * fps), ctx.get('content_end', float('inf')))
    wanted = range(first, int(last), step)
    jobs = [(c, size, float(fps), [f for f in wanted if c['start_frame'] <= f < c['end_frame']]) for c in plan['clips']]
    jobs = [j for j in jobs if j[3]]
    pictures, path = {}, camera.moves(plan['clips'], float(fps))
    cutouts = {} if cutouts is None else cutouts               # frame -> mask; a caller may keep it for the next render of the same video
    begin = seconds_in + float((first - zero) / fps)
    looks, behind = picture_looks(plan['clips'], wanted, float(fps))
    behind.update({f: _shade(j[0], f) for j in jobs if j[0]['scene'].get('behind') for f in j[3]})
    draft = tall <= 720                                         # a sample cuts the speaker out of every second picture and blends the rest
    between = {n for i, n in enumerate(wanted) if i % 2 and n in behind and n - step in behind and n + step in behind}
    crew_size = helpers(); workers = max(1, min(len(jobs) + len(behind) // 8, crew_size))
    progress('Drawing captions...')
    with ProcessPoolExecutor(workers, initializer=step_back) as pool:
        drawn = [pool.submit(draw_clip, job) for job in jobs]
        masks, batch = [], []
        for number, picture in source_frames(file, begin, wanted, rate, size) if behind else ():
            if cancelled(): pool.shutdown(cancel_futures=True); raise InterruptedError('Preview cancelled')
            if number in behind and number not in cutouts and not (draft and number in between): batch.append((number, picture))
            if len(batch) == 8 or batch and number == wanted[-1]: masks.append(pool.submit(draw_matte, batch)); batch = []
        if batch: masks.append(pool.submit(draw_matte, batch))
        for i, (job, result) in enumerate(zip(jobs, drawn)):
            if cancelled(): pool.shutdown(cancel_futures=True); raise InterruptedError('Preview cancelled')
            for frame, x, y, picture in result.result(): pictures.setdefault(frame, []).append((x, y, picture, job[0].get('camera') or camera.WIDE, job[0]))
            progress(f'Drawing captions... {i + 1} of {len(jobs)}')
        for i, result in enumerate(masks):
            if cancelled(): pool.shutdown(cancel_futures=True); raise InterruptedError('Preview cancelled')
            cutouts.update(result.result())
            progress(f'Cutting out the speaker... {i + 1} of {len(masks)}')
        if draft: cutouts.update({n: ((cutouts[n - step].astype('uint16') + cutouts[n + step]) // 2).astype('uint8') for n in between if n not in cutouts and n - step in cutouts and n + step in cutouts})
    from .faceguard import look_over
    wrong = look_over(pictures, size, float(fps), zero)
    for item in pictures_on_top:
        item, over = find_room(item, pictures, wanted, size); place_picture(item, pictures, wanted, size, float(fps))
        if over: wrong.append(((item['start'] - zero) / float(fps), f'the picture {Path(item["file"]).name} {over}'))
    progress('Checked: every text and picture is inside the frame, off the face and off the others.' if not wrong else 'Please look at: ' + '; '.join(f'{at:.1f} s {what}' for at, what in wrong))
    draw_props(plan['clips'], pictures, wanted, size, float(fps))
    covers = cover_frames(broll, zero, float(fps), step, size, wanted)
    people = {number: (cutouts[number], shade) for number, shade in behind.items() if number in cutouts}
    progress('Putting everything on your video...')
    with av.open(str(target), 'w') as movie:
        out = movie.add_stream('libx264', rate=rate); out.width, out.height = size; out.pix_fmt = 'yuv420p'; out.options = {'threads': str(crew_size)}; hd_colours(out, tall)
        sound = movie.add_stream('aac', rate=44100, layout='stereo')
        # numpy and Pillow release Python's lock, so threads keep all cores busy; results stay in order.
        with ThreadPoolExecutor(crew_size, initializer=step_back, initargs=(True,)) as crew:
            waiting = deque()
            def write():
                for packet in out.encode(hd_frame(waiting.popleft().result())): movie.mux(packet)
            for number, picture in source_frames(file, begin, wanted, rate, size):
                if cancelled(): raise InterruptedError('Preview cancelled')
                cover = covers(number)
                if cover is not None: waiting.append(crew.submit(stack, cover, [(x, y, p, camera.WIDE, c) for x, y, p, _, c in pictures.get(number, ()) if not c.get('picture')], None, number, camera.WIDE, size))
                else: waiting.append(crew.submit(blurred, picture, pictures.get(number, ()), path, number, step, size, people.get(number), looks.get(number)))
                if len(waiting) > 48: write()
            while waiting: write()
        for packet in out.encode(): movie.mux(packet)
        _copy_sound(file, movie, sound, begin, len(wanted) / float(rate), mixed(sounds, music, float((first - zero) / fps), len(wanted) / float(rate), target), level)
    progress('Preview ready.')
    return Path(target)


def find_room(item, pictures, wanted, size):
    """(item with x, y and size, what is wrong or ''). Without x and y the picture takes the best free place: off the face, off the words of its line, as large as asked if it can."""
    import numpy as np
    from PIL import Image
    from .faceguard import EDGE, head
    W, H = 90, max(1, round(90 * size[1] / size[0])); words, faces = np.zeros((H, W), bool), np.zeros((H, W), bool)
    for number in wanted[::2]:
        if not item['start'] <= number < item['end']: continue
        for x, y, picture, *_ in pictures.get(number, ()):
            rows, columns = np.nonzero(picture[..., 3] > 60)
            if len(rows): words[np.clip((rows + y) * H // size[1], 0, H - 1), np.clip((columns + x) * W // size[0], 0, W - 1)] = True
    ys, xs = np.mgrid[0:H, 0:W]
    for cx, cy, rx, ry in map(head, item.get('faces') or ()): faces |= (((xs + .5) / W - cx) / (1.08 * rx)) ** 2 + (((ys + .5) / H - cy) / (1.06 * ry)) ** 2 < 1
    grown = words.copy()
    for axis in (0, 1):
        for way in (-2, -1, 1, 2): grown |= np.roll(words, way, axis)
    sums = [np.pad(np.cumsum(np.cumsum(m, 0), 1), ((1, 0), (1, 0))) for m in (grown, faces)]
    image = Image.open(item['file']); turn = np.radians(abs(item['turn'])); w0, h0 = image.size
    ratio = (h0 * np.cos(turn) + w0 * np.sin(turn)) / (w0 * np.cos(turn) + h0 * np.sin(turn))
    def shares(x, y, wide):
        """Shares of the picture that lie on words and on the face."""
        w, h = wide * W, wide * W * ratio; x0, x1, y0, y1 = (int(np.clip(v, 0, top)) for v, top in ((x * W - w / 2, W), (x * W + w / 2, W), (y * H - h / 2, H), (y * H + h / 2, H)))
        return [float(m[y1, x1] - m[y0, x1] - m[y1, x0] + m[y0, x0]) / max(1, w * h) for m in sums]
    if 'x' in item and 'y' in item: best = (item['x'], item['y'], item['size'])
    else:
        left, top, right, bottom = EDGE[size[1] > size[0]]; tried = []
        for wide in (item['size'], .85 * item['size'], .7 * item['size'], .58 * item['size']):
            tall = wide * ratio * W / H
            for x in np.arange(left + wide / 2, right - wide / 2 + .001, .02):
                for y in np.arange(top + tall / 2, bottom - tall / 2 + .001, .02):
                    on_words, on_face = shares(x, y, wide); over = on_words + (0 if item['behind'] else 3 * on_face)
                    near = min((abs(x - (f[0] + f[2]) / 2) + .6 * abs(y - (f[1] + f[3]) / 2) for f in item.get('faces') or ()), default=abs(x - .5) + abs(y - .35))
                    tried.append((round(over, 3) * 20 + 3 * (1 - wide / item['size']) + near, float(x), float(y), float(wide)))
        best = min(tried)[1:] if tried else (.5, .3, item['size'])
    on_words, on_face = shares(*best)
    over = 'covers the face' if on_face > .04 and not item['behind'] else 'covers the words' if on_words > .06 and not item['behind'] else ''
    return {**item, 'x': best[0], 'y': best[1], 'size': best[2]}, over


def place_picture(item, pictures, wanted, size, fps):
    """A PNG or photo that pops in with its line and moves with the camera. x, y: its middle; size: its width (shares of the frame)."""
    import numpy as np
    from PIL import Image
    image = Image.open(item['file']).convert('RGBA').rotate(-item['turn'], expand=True, resample=Image.Resampling.BICUBIC)
    begin = item['start'] + round(item.get('delay', 0) * fps); full = item['size'] * size[0]
    seen = {}
    for number in wanted:
        if not begin <= number < item['end']: continue
        t = min(1, (number - begin + 1) / max(1, .28 * fps)); grow = 1 + 1.9 * (t - 1) ** 3 + .9 * (t - 1) ** 2        # overshoots a little, then rests
        fade = min(1, t * 2.5, (item['end'] - number) / max(1, .1 * fps)); shown = round(max(.05, grow), 3), round(fade, 2)
        if shown not in seen:
            w = max(1, round(full * shown[0])); h = max(1, round(w * image.height / image.width))
            seen[shown] = (np.asarray(image.resize((w, h), Image.Resampling.LANCZOS).convert('RGBa'), np.float32) * shown[1]).astype(np.uint8)
        picture = seen[shown]; h, w = picture.shape[:2]
        x, y = round(item['x'] * size[0] - w / 2), round(item['y'] * size[1] - h / 2)
        left, top = max(0, -x), max(0, -y); picture = picture[top:max(top, size[1] - y), left:max(left, size[0] - x)]
        if picture.size: pictures.setdefault(number, []).append((x + left, y + top, picture, tuple(item['camera']), {'scene': {'behind': item['behind']}, 'picture': True}))


def cover_frames(broll, zero, fps, step, size, wanted):
    """b-roll: number -> full picture, or None. Photos get a slow push; videos play from `start` seconds."""
    import numpy as np
    from PIL import Image, ImageOps
    table = {}
    for item in broll:
        numbers = [n for n in wanted if item['from'] <= (n - zero) / fps < item['to']]
        if Path(item['file']).suffix.lower() in ('.png', '.jpg', '.jpeg', '.webp'):
            photo = ImageOps.fit(Image.open(item['file']).convert('RGB'), size, Image.Resampling.LANCZOS)
            for i, n in enumerate(numbers): table[n] = (photo, 1.02 + .08 * i / max(1, len(numbers)))
        elif numbers: table.update({n: (frame, 1) for n, frame in source_frames(item['file'], item.get('start', 0), numbers, fps / step, size)})
    def look(number):
        if number not in table: return None
        picture, zoom = table[number]
        return picture if zoom == 1 else np.asarray(through(picture, (zoom, 0, 0), size))
    return look


def _shade(clip, frame):
    """How dark the picture behind a word gets: quickly in, quickly out."""
    return clip['scene'].get('dim', 0) * min(1, (frame - clip['start_frame'] + 1) / 7, (clip['end_frame'] - frame) / 5)


def source_frames(file, begin, wanted, rate, size):
    """(frame number, small RGB picture) for every wanted timeline frame of the video."""
    import av
    import numpy as np
    from PIL import Image, ImageOps
    with av.open(str(file)) as video:
        source = video.streams.video[0]; source.thread_type = 'AUTO'
        video.seek(int(begin * av.time_base), backward=True)
        frames = video.decode(source); shown, ahead, last, base = None, next(frames, None), None, None
        for i, number in enumerate(wanted):
            now = begin + float(i / rate) + .001
            while ahead is not None and (shown is None or ahead.time <= now): shown, ahead = ahead, next(frames, None)
            if shown is None: return
            if shown is not last:
                image = shown.to_image(); turn = _turn(shown, source)
                if turn: image = image.rotate(turn, expand=True)
                base = np.asarray(ImageOps.fit(image.convert('RGB'), size, Image.Resampling.BILINEAR)); last = shown
            yield number, base


def sound_track(sounds, offset, seconds, target):
    """Sound effects as one stereo track [2, samples] in time with the movie; also saved beside it as a WAV of its own, with a cue sheet."""
    import wave
    import numpy as np
    from .sounds import cue_sheet, shaped
    track = np.zeros((2, round(float(seconds) * 44100)), np.float32)
    for item in sounds:
        heard, top = shaped(item); at = round((item['at'] - float(offset)) * 44100) - top
        heard = heard[:, max(0, -at):]; at = max(0, at); room = track.shape[1] - at
        if room > 0: track[:, at:at + min(room, heard.shape[1])] += heard[:, :room]
    with wave.open(str(Path(target).with_suffix('')) + ' SFX.wav', 'wb') as out:
        out.setnchannels(2); out.setsampwidth(2); out.setframerate(44100); out.writeframes((np.clip(track, -1, 1).T * 32767).astype('<i2').tobytes())
    cue_sheet(sounds, target, offset)
    return track


def mixed(sounds, music, offset, seconds, target):
    """Everything that is laid over the voice: effects, and music that steps back while someone speaks. None when there is nothing."""
    track = sound_track(sounds, offset, seconds, target) if sounds else None
    if music:
        from .sounds import bed
        under = bed(music, seconds, [(a - offset, b - offset) for a, b in music.get('spoken', ())], music.get('voice', .1))
        track = under if track is None else track + under
    return track


def picture_looks(clips, wanted, fps):
    """What an Edit Style does to the picture itself: ({frame: function(picture, person mask)}, {frame: 0} for frames that need the mask)."""
    from . import effects
    looks, masks, first = {}, {}, {}
    for clip in clips: first.setdefault(clip['scene_id'], clip)
    chain = list(first.values())
    for i, clip in enumerate(chain):
        e = clip['scene'].get('effect') or {}; start = clip['start_frame']
        stop = chain[i + 1]['start_frame'] if i + 1 < len(chain) else float('inf')
        kind, tones = e.get('mood', ''), e.get('colours', {}); person = effects.needs_person(clip)
        same = lambda other: other and (other['scene'].get('effect') or {}).get('mood') == kind
        joined, goes_on = i and same(chain[i - 1]), i + 1 < len(chain) and same(chain[i + 1])
        opens = -1 if not i else start / fps                                  # an opening starts with the movie, not with the first word
        for number in wanted:
            if not (start <= number < stop or not i and number < start): continue
            t = (number - (wanted[0] if opens < 0 else start)) / fps
            parts = []
            if kind:
                amount = 1 if (joined or number - start > .16 * fps or e.get('opening') or not i and number < start) else (number - start + 1) / (.16 * fps)
                if not goes_on and stop != float('inf'): amount = min(amount, (stop - number) / (.14 * fps))
                parts.append(lambda p, m, k=kind, a=min(1, amount), c=tones.get('mood'): effects.mood(k, p, m, a, c))
            if e.get('opening') and t < effects.OPENINGS[e['opening']]: parts.append(lambda p, m, k=e['opening'], t=t, c=tones.get('opening'): effects.opening(k, p, m, t, c))
            if parts: looks[number] = lambda p, m, parts=tuple(parts): [p := part(p, m) for part in parts][-1]
            if person and (parts or effects.PROPS.get(e.get('prop')) == 'back' and number < clip['end_frame']): masks[number] = 0
    return looks, masks


def draw_props(clips, pictures, wanted, size, fps):
    """Things drawn round the head or the words, as extra layers of their line."""
    from . import effects
    for clip in clips:
        e = clip['scene'].get('effect') or {}; kind = e.get('prop')
        if not kind: continue
        back = effects.PROPS[kind] == 'back'; hold = tuple(clip['scene'].get('camera') or camera.WIDE); faces = clip['scene'].get('faces') or clip['scene'].get('head_boxes') or []
        words = [p for n in wanted if clip['start_frame'] <= n < clip['end_frame'] for p in pictures.get(n, ()) if p[4] is clip]
        words = words[len(words) * 2 // 3:]
        box = (min(p[0] for p in words), min(p[1] for p in words), max(p[0] + p[2].shape[1] for p in words), max(p[1] + p[2].shape[0] for p in words)) if words else None
        hero = clip['scene']['elements'][0]; at = 0 if back or hero.get('hero_index') is None else hero['word_frames'][hero['hero_index']][0]
        for i, number in enumerate(n for n in wanted if clip['start_frame'] + at <= n < clip['end_frame']):
            face = faces[min(len(faces) - 1, int(len(faces) * (number - clip['start_frame']) / max(1, clip['end_frame'] - clip['start_frame'])))] if faces else None
            drawn = effects.prop(kind, face, box, size, (number - clip['start_frame'] - at + 1) / fps, (clip['end_frame'] - number) / fps, e['colours']['prop'])
            layer = drawn and (*drawn, hold, {'scene': {'behind': back}, 'picture': True})
            if layer: pictures.setdefault(number, []).insert(0, layer) if back else pictures.setdefault(number, []).append(layer)


def _copy_sound(file, movie, sound, begin, seconds, extra=None, level=None):
    """The video's own sound (silence when it has none), with the sound effects laid over it. level: the voice is made this much louder and peaks are held."""
    import av
    import numpy as np
    total, at, kept = round(seconds * 44100), 0, []
    def write(samples, ready=False):
        nonlocal at
        samples = samples[:, :total - at]
        if not samples.shape[1]: return
        if level is not None and not ready: kept.append(samples); at += samples.shape[1]; return
        if extra is not None and not ready: samples = np.clip(samples + extra[:, at:at + samples.shape[1]], -1, 1)
        part = av.AudioFrame.from_ndarray(np.ascontiguousarray(samples, np.float32), 'fltp', 'stereo'); part.sample_rate = 44100; part.pts = at; at += samples.shape[1]
        for packet in sound.encode(part): movie.mux(packet)
    with av.open(str(file)) as video:
        if video.streams.audio:
            source, change, started = video.streams.audio[0], av.AudioResampler('fltp', 'stereo', 44100, 1024), False
            video.seek(int(begin * av.time_base), backward=True)
            for frame in video.decode(source):
                time = float(frame.time or 0)
                if time + frame.samples / frame.sample_rate <= begin: continue
                if at >= total: break
                for part in change.resample(frame):
                    samples = part.to_ndarray()
                    if not started:                    # the first piece rarely starts exactly at the cut
                        started = True; gap = round((time - begin) * 44100)
                        if gap > 0: write(np.zeros((2, gap), np.float32))
                        elif gap < 0: samples = samples[:, -gap:]
                    write(samples)
    while at < total: write(np.zeros((2, min(1024, total - at)), np.float32))
    if kept:
        from .sounds import limited
        whole = np.concatenate(kept, 1) * level; at = 0
        if extra is not None: whole = whole + extra[:, :whole.shape[1]]
        whole = limited(whole)
        for begin_at in range(0, whole.shape[1], 1024): write(whole[:, begin_at:begin_at + 1024], True)
    for packet in sound.encode(None): movie.mux(packet)


def new_sound(finished, target, clips, file, ctx, seconds_in, sounds, music, level):
    """The pictures of a finished movie, untouched, with the voice, the effects and the music mixed again."""
    import av
    fps, zero = fps_fraction(ctx['fps']), ctx['timeline_start']; first = max(zero, min(c['start_frame'] for c in clips) - round(fps)); offset = float((first - zero) / fps)
    with av.open(str(finished)) as old, av.open(str(target), 'w') as movie:
        seen = old.streams.video[0]; seconds = float(seen.duration * seen.time_base); out = movie.add_stream_from_template(seen); sound = movie.add_stream('aac', rate=44100, layout='stereo')
        for packet in old.demux(seen):
            if packet.dts is not None: packet.stream = out; movie.mux(packet)
        _copy_sound(file, movie, sound, seconds_in + offset, seconds, mixed(sounds, music, offset, seconds, target), level)
    return Path(target)


def make(file, settings, progress=lambda _: None, cancelled=lambda: False):
    """Speech, plan and preview movie for a video file. Resolve is not needed."""
    import time
    from .automatic import _plan_preview, _save_preview_words, timeline_words
    from .runtime import DATA, write_json
    session = DATA / 'sessions' / f'video-{time.time_ns()}'; session.mkdir(parents=True)
    ctx = context_of(file); settings = {**settings, 'source': 'speech'}
    progress('Reading the sound...')
    audio = read_sound(file, session / 'speech.wav')
    words, _ = timeline_words(str(audio), settings, progress, cancelled, session)
    scene = dict(settings.get('scene') or {})
    scene.setdefault('camera', True); scene.setdefault('behind', True)
    if scene.get('mix') and not scene.get('face'):
        from .face import follow
        from .faceguard import typical
        progress('Following the face...'); scene['track'] = follow(file, 0, ctx['content_end'] / float(fps_fraction(ctx['fps'])), (ctx['width'], ctx['height']))
        scene['face'] = typical([p[1:] for p in scene['track']]) if scene['track'] else ()
    plan = _plan_preview(words, ctx, {**settings, 'scene': scene}, {'audio_path': str(audio)})
    write_json(session / 'plan.json', plan); _save_preview_words(session, words)
    return {'movie': render(plan, file, ctx, session / 'preview.mp4', 0, progress, cancelled), 'clips': len(plan['clips']), 'plan': plan}
