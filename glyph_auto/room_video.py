"""Writes a reel that is drawn in the 3D room of space.py: helper processes each take a stretch of frames, cut the speaker out and draw it."""
import os
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from .captions import fps_fraction
from .own_video import hd_colours, hd_frame, _copy_sound, cover_frames, draw_matte, helpers, mixed, source_frames, step_back

STRETCH = 8                                                                    # frames per job: small, so that little memory is held


def _ready(scene, plate, size, step):
    import numpy as np
    from .space import picture_of
    global WORK
    step_back(); os.environ.setdefault('OMP_NUM_THREADS', '1')
    WORK = scene, picture_of(np.dstack([plate, np.full(plate.shape[:2], 255, np.uint8)])), size, step


def _sample(job):
    file, begin, number, rate, size = job; step_back()
    (_, picture), = source_frames(file, begin, [number], rate, size); return picture, draw_matte([(number, picture)])[0][1]


def _needs_person(scene, t): return bool(scene.get('grade')) or any(a <= t < a + .15 for a in scene.get('white', ())) or any(p['behind'] and p['start'] - .1 <= t < p['end'] for p in scene['pieces']) or any(a <= t < b for a, b in scene['bad'])


def _draw(job):
    """Finished frames for some numbers: [RGB]. Every second cut-out of a draft is the mean of its neighbours."""
    from . import space
    pictures, draft = job; scene, plate, size, step = WORK; need = [i for i, (_, t, _, cover) in enumerate(pictures) if cover is None and _needs_person(scene, t)]
    masks = dict(draw_matte([(i, pictures[i][2]) for i in need if not (draft and i % 2 and i - 1 in need and i + 1 in need)])) if need else {}
    for i in need:
        if i not in masks: masks[i] = ((masks[i - 1].astype('uint16') + masks[i + 1]) // 2).astype('uint8')
    return [space.frame(scene, t, step, size, plate, picture, masks.get(i), cover) for i, (_, t, picture, cover) in enumerate(pictures)]


def study(file, start, seconds, ratio):
    """Looks at the footage once. Returns touches(a, b): at which side of the picture the speaker leaves it between two times."""
    size = (270, max(2, round(270 * ratio / 2) * 2)); times = [seconds * (i + .5) / 40 for i in range(40)]
    with ProcessPoolExecutor(helpers()) as pool: seen = list(pool.map(_sample, [(file, start + t, 0, 1, size) for t in times], chunksize=4))
    high = int(size[1] * .92); edges = [(t, (m[:high, :3] > 90).sum() > 6, (m[:high, -3:] > 90).sum() > 6) for t, (_, m) in zip(times, seen)]
    def touches(a, b):
        near = [e for e in edges if a - .35 <= e[0] <= b + .35]; return {'left': any(e[1] for e in near), 'right': any(e[2] for e in near)}
    return touches


def plate_of(file, start, seconds, size):
    from . import space
    with ProcessPoolExecutor(min(6, helpers())) as pool: seen = list(pool.map(_sample, [(file, start + seconds * (i + .5) / 18, 0, 1, size) for i in range(18)], chunksize=3))
    return space.empty_room([p for p, _ in seen], [m for _, m in seen], space.ROOM)


def render(scene, clips, file, ctx, target, seconds_in=0, progress=lambda _: None, cancelled=lambda: False, tall=720, broll=(), sounds=(), music=None, level=None):
    import av
    fps, zero = fps_fraction(ctx['fps']), ctx['timeline_start']; step = max(1, round(float(fps) / 30)); rate = fps / step; scale = tall / max(ctx['width'], ctx['height']); size = tuple(max(2, round(ctx[k] * scale / 2) * 2) for k in ('width', 'height'))
    first = max(zero, min(c['start_frame'] for c in clips) - round(fps)); last = min(max(c['end_frame'] for c in clips) + round(fps / 2), ctx.get('content_end', float('inf'))); wanted = range(first, int(last), step); begin = seconds_in + float((first - zero) / fps)
    progress('Looking at the room...'); plate = plate_of(file, seconds_in, float((last - zero) / fps), size); covers = cover_frames(broll, zero, float(fps), step, size, wanted); crew = helpers()
    from . import moving
    moving.fill(scene, file, seconds_in, crew)
    progress(f'Drawing {len(wanted)} frames...')
    with av.open(str(target), 'w') as movie:
        out = movie.add_stream('libx264', rate=rate); out.width, out.height = size; out.pix_fmt = 'yuv420p'; out.options = {'threads': '2' if tall < 1600 else '5'}; hd_colours(out, tall); sound = movie.add_stream('aac', rate=44100, layout='stereo')
        with ProcessPoolExecutor(crew, initializer=_ready, initargs=(scene, plate, size, float(1 / rate))) as pool:
            waiting, batch, done = deque(), [], 0
            def write():
                nonlocal done
                for picture in waiting.popleft().result():
                    done += 1
                    for packet in out.encode(hd_frame(picture)): movie.mux(packet)
                progress(f'Drawing... {100 * done // len(wanted)}%')
            for number, picture in source_frames(file, begin, wanted, rate, size):
                if cancelled(): pool.shutdown(cancel_futures=True); raise InterruptedError('Preview cancelled')
                batch.append((number, float((number - zero) / fps), picture, covers(number)))
                if len(batch) == STRETCH + 1: waiting.append(pool.submit(_draw, (batch, tall <= 720))); batch = []
                if len(waiting) > crew + 2: write()
            if batch: waiting.append(pool.submit(_draw, (batch, tall <= 720)))
            while waiting: write()
        for packet in out.encode(): movie.mux(packet)
        _copy_sound(file, movie, sound, begin, len(wanted) / float(rate), mixed(sounds, music, float((first - zero) / fps), len(wanted) / float(rate), target), level)
    progress('Preview ready.'); return Path(target)
