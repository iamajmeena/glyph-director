"""Camera moves for Edit Styles: one eased move per line, and the text moves with the picture.

A pose is (zoom, dx, dy): the picture is enlarged about the middle of the frame and then pushed by dx, dy (shares of the frame,
y down). The picture always covers the frame, so |dx| and |dy| never pass (zoom - 1) / 2. Moves blend two poses with a smoothstep,
which is exactly one Bezier segment, so the preview and Fusion's keyframes follow the same curve.
Measured on the reference reel: a move lasts 0.6-0.9 s, one per line, 1.15-1.5x zoom, no drift between moves."""

WIDE = (1.0, 0.0, 0.0)
MOVE, EARLY = .75, .2          # seconds a move lasts; how long before the first word it starts


def pose_for(face, zoom, x=None, y=None):
    """The pose that brings the middle of the face to (x, y), as far as the picture reaches."""
    if not face or zoom <= 1: return (max(1.0, zoom), 0.0, 0.0)
    room = (zoom - 1) / 2
    def push(middle, wish): return 0.0 if wish is None else max(-room, min(room, wish - .5 - (middle - .5) * zoom))
    return (zoom, push((face[0] + face[2]) / 2, x), push((face[1] + face[3]) / 2, y))


def moved(box, pose):
    """Where a box of the picture is on the screen."""
    z, dx, dy = pose
    return tuple((v - .5) * z + .5 + d for v, d in zip(box, (dx, dy, dx, dy)))


def moves(clips, fps):
    """[(first frame, last frame, pose before, pose after)] for clips that carry the pose of their line."""
    out, now = [], WIDE
    for clip in clips:
        pose = tuple(clip.get('camera') or now)
        if pose == now: continue
        first = clip['start_frame'] - round(EARLY * fps); last = first + max(2, round(MOVE * fps))
        if out and first < out[-1][1]:
            first = out[-1][1]; last = max(first + max(2, round(.3 * fps)), last)
        out.append((first, last, now, pose)); now = pose
    return out


def at(path, frame):
    pose = WIDE
    for first, last, before, after in path:
        if frame <= first: break
        t = min(1, (frame - first) / (last - first)); t = t * t * (3 - 2 * t)
        pose = tuple(a + (b - a) * t for a, b in zip(before, after))
    return pose


def seen_from(pose, hold):
    """How a text that stands still at `hold` looks from `pose`: (scale, x push, y push)."""
    k = pose[0] / hold[0]
    return (k, pose[1] - hold[1] * k, pose[2] - hold[2] * k)


def _spline(name, keys):
    """A Fusion BezierSpline whose segments ease in and out like the smoothstep above."""
    rows = []
    for i, (frame, value) in enumerate(keys):
        parts = ['%.6f' % value]
        if i: parts.append('LH = { %.4f, %.6f }' % (frame - (frame - keys[i - 1][0]) / 3, value))
        if i + 1 < len(keys): parts.append('RH = { %.4f, %.6f }' % (frame + (keys[i + 1][0] - frame) / 3, value))
        rows.append('[%s] = { %s }' % (frame, ', '.join(parts)))
    return '%s = BezierSpline { SplineColor = { Red = 183, Green = 255, Blue = 50 }, KeyFrames = { %s } }' % (name, ', '.join(rows))


def transform(name, source, path, start, length, hold=WIDE, port='Output'):
    """Fusion tools for frames [start, start + length): a Transform with keyframes. Empty string when nothing moves."""
    near = [m for m in path if m[0] < start + length and m[1] > start]
    if not near and at(path, start) == tuple(hold): return ''
    # Every segment starts and ends on a still pose, so keys outside the clip keep the exact curve inside it.
    keys = {}
    for first, last, before, after in near:
        keys[first - start] = before; keys[last - start] = after
    if not keys: keys[0] = at(path, start)
    rows = [(frame, seen_from(keys[frame], hold)) for frame in sorted(keys)]
    size, x, y = ([(f, v[i]) for f, v in rows] for i in range(3))
    return ',\n'.join([
        f'{name} = Transform {{ NameSet = true, Inputs = {{ Input = Input {{ SourceOp = "{source}", Source = "{port}" }}, '
        f'Size = Input {{ SourceOp = "{name}Size", Source = "Value" }}, Center = Input {{ SourceOp = "{name}Path", Source = "Value" }}, '
        'MotionBlur = Input { Value = 1 }, Quality = Input { Value = 4 } } }',
        _spline(name + 'Size', size),
        f'{name}Path = XYPath {{ Inputs = {{ X = Input {{ SourceOp = "{name}X", Source = "Value" }}, Y = Input {{ SourceOp = "{name}Y", Source = "Value" }} }} }}',
        _spline(name + 'X', [(f, .5 + v) for f, v in x]), _spline(name + 'Y', [(f, .5 - v) for f, v in y])])


def video_comp(path, start, length):
    """The composition for one video clip under the captions, or '' when the camera stands still at the full picture."""
    body = transform('GMA_Camera', 'MediaIn1', path, start, length)
    if not body: return ''
    return ('{ Tools = ordered() {\nMediaIn1 = MediaIn { Inputs = { Index = Input { Value = "0" } } },\n' + body +
            ',\nMediaOut1 = MediaOut { Inputs = { Index = Input { Value = "0" }, Input = Input { SourceOp = "GMA_Camera", Source = "Output" } } }\n} }\n')
