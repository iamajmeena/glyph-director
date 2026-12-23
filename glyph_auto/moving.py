"""Where does the picture move? Real points on hands, sleeves and edges for the tracking dots of Podcast Edit
(measured in research/reel-lessons/podcast-edit.md): looked at 8 times a second, the largest moving areas first."""
import math

BEAT = .125          # everything jumps in these steps and holds in between
MANY = 7


def spots_of(frames, head, ratio, before=()):
    """frames: two grey pictures (earlier, now), 0-255 floats. [(x, y, half width, half height, moves)] in picture widths, in a steady order. Never on the face."""
    import numpy as np
    from PIL import Image, ImageFilter
    old, now = frames; H, W = now.shape; soft = lambda a, r: np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32)
    move = soft(np.abs(now - old) * 3, W * .012); gy, gx = np.gradient(soft(now, 1.2)); edge = soft(np.hypot(gx, gy) * 8, W * .008); yy, xx = np.mgrid[0:H, 0:W]; X, Y = (xx + .5) / W, (yy + .5) / W; cx, cy, rx, ry = head
    free = (((X - cx) / (1.25 * rx)) ** 2 + ((Y - cy) / (1.20 * ry)) ** 2 > 1) & (X > .06) & (X < .92) & (Y > .11 * ratio) & (Y < .80 * ratio); found = []
    for field, low, most, moves in ((move, 26, MANY, True), (edge, 30, 4, False)):          # first what moves; a still moment falls back on strong edges
        field = np.where(free, field, 0)
        while len(found) < most:
            at = int(field.argmax()); v, u = divmod(at, W); top = field[v, u]
            if top < low: break
            x, y = (u + .5) / W, (v + .5) / W; near = (np.abs(X - x) < .11) & (np.abs(Y - y) < .11) & (field > .45 * top); half = lambda d, a: float(min(.10, max(.022, 1.5 * d[near].std() if near.any() else a)))
            found.append((float(x), float(y), half(X, .03), half(Y, .03), moves)); field = np.where((X - x) ** 2 + (Y - y) ** 2 < .15 ** 2, 0, field)
    # a steady order: whoever stands where a point stood keeps its place in the line
    left, order = list(found), []
    for p in before:
        q = min(left, key=lambda v: math.dist(v[:2], p[:2]), default=None)
        if q and math.dist(q[:2], p[:2]) < .14: order.append(q); left.remove(q)
    while left: last = order[-1] if order else (0, 0); q = min(left, key=lambda v: math.dist(v[:2], last[:2])); order.append(q); left.remove(q)
    return order


def _look(job):
    """One stretch of the film, seen in steps."""
    import numpy as np
    from .own_video import source_frames, step_back
    file, begin, seconds, heads, ratio = job; step_back(); W = 240; size = (W, max(2, round(W * ratio / 2) * 2)); count = int(seconds / BEAT) + 2; rate = 1 / BEAT; grey = []
    for _, picture in source_frames(file, max(0, begin - BEAT), range(count), rate, size): grey.append(np.asarray(picture, np.float32) @ np.array([.3, .59, .11], np.float32))
    result, before = [], ()
    for n, (old, now) in enumerate(zip(grey, grey[1:])): before = spots_of((old, now), heads[min(n, len(heads) - 1)], ratio, before); result.append(before)
    return result


def heads_of(piece, faces, ratio):
    """Where his face is at every step of a piece: he leans about, one place for the whole line is not enough. faces: [(second, left, top, right, bottom)]."""
    steps = [piece['start'] + BEAT * n for n in range(int((piece['end'] - piece['start']) / BEAT) + 2)]
    if not faces: return [piece['head']] * len(steps)
    done = []
    for t in steps: near = [f for f in faces if abs(f[0] - t) < .30] or [min(faces, key=lambda f: abs(f[0] - t))]; a, b, c, d = (min(f[1] for f in near), max(f[3] for f in near), min(f[2] for f in near), max(f[4] for f in near)); done.append(((a + b) / 2, (c + d) / 2 * ratio, (b - a) / 2, (d - c) / 2 * ratio))
    return done


def fill(scene, file, start, workers=6):
    """Gives every tracking piece of a scene the places that move while it is seen."""
    from concurrent.futures import ProcessPoolExecutor
    pieces = [p for p in scene['pieces'] if p['kind'] == 'cast_track' and 'spots' not in p]
    if not pieces: return
    for p in pieces: p['heads'] = heads_of(p, scene.get('faces'), scene['ratio'])
    with ProcessPoolExecutor(min(workers, len(pieces))) as pool:
        for p, spots in zip(pieces, pool.map(_look, [(file, start + p['start'], p['end'] - p['start'], p['heads'], scene['ratio']) for p in pieces])): p['spots'] = spots
