"""Keep captions off the speaker's face: find faces in a few source frames (offline) and choose a free text area."""
import math
from .runtime import ROOT

MODEL = ROOT / 'assets/face/face_detection_yunet_2023mar.onnx'
SIDE = 640
SAMPLES, SPAN = 6, 40.0      # pictures looked at, and the seconds of the clip they are spread over
GAP = .02                    # room between face and text, share of the frame height


def find_faces(image, session=None, least=.7):
    """Faces in a picture as (x0, y0, x1, y1), shares of the picture."""
    import numpy as np
    from PIL import Image
    session = session or load()
    scale = SIDE / max(image.size)
    small = image.convert('RGB').resize((max(1, round(image.width * scale)), max(1, round(image.height * scale))), Image.Resampling.BILINEAR)
    sheet = np.zeros((SIDE, SIDE, 3), np.float32)
    sheet[:small.height, :small.width] = np.asarray(small)[..., ::-1]
    names = [o.name for o in session.get_outputs()]
    out = dict(zip(names, session.run(None, {session.get_inputs()[0].name: sheet.transpose(2, 0, 1)[None]})))
    found = []
    for stride in (8, 16, 32):
        side = SIDE // stride
        score = np.sqrt(np.clip(out[f'cls_{stride}'][0, :, 0], 0, 1) * np.clip(out[f'obj_{stride}'][0, :, 0], 0, 1))
        for i in np.nonzero(score >= least)[0]:
            row, column = divmod(int(i), side)
            dx, dy, w, h = (float(v) for v in out[f'bbox_{stride}'][0, i])
            cx, cy, w, h = (column + dx) * stride, (row + dy) * stride, math.exp(w) * stride, math.exp(h) * stride
            found.append((float(score[i]), cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    kept = []
    for box in sorted(found, reverse=True):
        if all(overlap(box[1:], other) < .3 for other in kept): kept.append(box[1:])
    clip = lambda v: max(0.0, min(1.0, v))
    return [(clip(a / small.width), clip(b / small.height), clip(c / small.width), clip(d / small.height)) for a, b, c, d in kept]


def overlap(a, b):
    w, h = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    if w <= 0 or h <= 0: return 0
    return w * h / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - w * h)


def load():
    import onnxruntime
    options = onnxruntime.SessionOptions(); options.log_severity_level = 3
    return onnxruntime.InferenceSession(str(MODEL), options, providers=['CPUExecutionProvider'])


def free_area(faces, width, height):
    """The text area under the faces, or above them when there is no room below. None: no face, or no room on either side."""
    from .scenes import SAFE, _orient
    faces = [f for f in faces if f[3] - f[1] >= .04]      # people far in the background do not matter
    if not faces: return None
    orient = _orient(width, height)
    x0, x1, top, bottom = SAFE[orient]
    if orient == 'portrait': bottom = .80                 # the lower band the app already uses on reels
    head = min(f[1] - .25 * (f[3] - f[1]) for f in faces) - GAP      # the detector stops at the forehead: leave room for hair
    chin = max(f[3] for f in faces) + GAP
    need = .13 if orient == 'portrait' else .18
    if bottom - chin >= need: return (x0, max(top, chin), x1, bottom)
    if head - top >= need: return (x0, top, x1, head)
    return None


def look_at_video(progress=lambda _: None):
    """Read pictures from the first clip of the open timeline and return {'area', 'faces', 'pictures'}."""
    from .runtime import run_worker
    progress('Looking for faces in your video...')
    source = run_worker({'action': 'frame_source'}, progress=progress)
    size = int(source['context']['width']), int(source['context']['height'])
    return look_at_file(source['file'], source['seconds'], size)


def look_at_file(file, seconds, size):
    import av
    from PIL import ImageOps
    session, faces, pictures = load(), [], 0
    with av.open(str(file)) as video:
        stream = video.streams.video[0]
        length = float(stream.duration * stream.time_base) if stream.duration else seconds + SPAN
        span = max(0, min(SPAN, length - seconds - .2))
        for i in range(SAMPLES):
            video.seek(int((seconds + span * i / (SAMPLES - 1)) * av.time_base), backward=True)
            frame = next(video.decode(stream), None)
            if frame is None: continue
            image = frame.to_image(); turn = int(float(stream.metadata.get('rotate', 0)))
            if turn: image = image.rotate(-turn, expand=True)
            image.thumbnail((1280, 1280)); scale = max(size) / 1280
            image = ImageOps.fit(image, (max(1, round(size[0] / scale)), max(1, round(size[1] / scale))))
            faces += find_faces(image, session); pictures += 1
    middle = [sorted(values)[len(faces) // 2] for values in zip(*faces)] if faces else []
    return {'area': free_area(faces, *size), 'face': [round(v, 4) for v in middle], 'faces': len(faces), 'pictures': pictures}


def follow(file, start, seconds, size, every=.25):
    """Where the speaker's face is over time: [[second, x0, y0, x1, y1]] counted from `start`. The same person is followed when others appear."""
    from .own_video import source_frames
    small = tuple(max(2, round(v * 640 / max(size) / 2) * 2) for v in size)
    session, track, before = load(), [], None
    for i, picture in source_frames(file, start, range(int(seconds / every) + 1), 1 / every, small):
        from PIL import Image
        found = [f for f in find_faces(Image.fromarray(picture), session, .6) if f[3] - f[1] >= .04]
        if not found: continue
        area = lambda f: (f[2] - f[0]) * (f[3] - f[1])
        best = max(found, key=lambda f: area(f) + (2 * area(f) * overlap(f, before) if before else 0)); before = best
        track.append([round(i * every, 3), *(round(v, 4) for v in best)])
    return track
