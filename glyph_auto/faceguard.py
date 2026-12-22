"""Text never lies on the speaker's face. The drawn letters themselves are checked against the face where it really is while the
line is on screen; a text that touches it is moved, or made smaller, before the movie is written."""

TOP, BOTTOM, SIDES = .133, .7, (.03, .885)      # where a moved text may go on a tall video (shares of the frame)


def head(box):
    """The head as an ellipse (middle x, middle y, half width, half height); the detector's box stops at the forehead."""
    w, h = box[2] - box[0], box[3] - box[1]
    return ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2 - .12 * h, .56 * w, .66 * h)


def during(track, a, b):
    """Face boxes between two times; the nearest one when the face was not seen then. track: [(seconds, x0, y0, x1, y1)]."""
    seen = [tuple(p[1:]) for p in track if a <= p[0] <= b]
    if not seen and track: seen = [tuple(min(track, key=lambda p: min(abs(p[0] - a), abs(p[0] - b)))[1:])]
    return seen


def around(boxes):
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def typical(boxes):
    return tuple(sorted(v)[len(boxes) // 2] for v in zip(*boxes))


def touched(pictures, boxes, size):
    """The largest share of a head that letters cover. pictures: [(x, y, RGBA)] in pixels."""
    import numpy as np
    worst = 0
    for x, y, picture in pictures:
        solid = picture[..., 3] > 90; rows = np.arange(y, y + solid.shape[0])[:, None] + .5; columns = np.arange(x, x + solid.shape[1])[None] + .5
        for cx, cy, rx, ry in map(head, boxes):
            inside = ((columns / size[0] - cx) / rx) ** 2 + ((rows / size[1] - cy) / ry) ** 2 < 1
            worst = max(worst, float((solid & inside).sum()) / (3.1416 * rx * ry * size[0] * size[1]))
    return worst


EDGE = {True: (.02, .1, .9, .76), False: (.02, .03, .98, .97)}      # beyond this, a phone app's own buttons lie over the text


def solid_from(clip):
    """From which opacity a pixel counts as a letter: light rays may leave the frame, letters may not."""
    return 235 if clip.get('shape') in ('BlueRays', 'LightRays') else 90


def _inside(draw, values, size, solid=90):
    """Moved, and if needed made smaller, until all letters are in the safe part of the frame."""
    values, edge = dict(values), EDGE[size[1] > size[0]]
    for count in range(8):
        parts = [(x + c[0], y + r[0], x + c[-1] + 1, y + r[-1] + 1) for x, y, p in draw(values) for c, r in [((p[..., 3] > solid).any(0).nonzero()[0], (p[..., 3] > solid).any(1).nonzero()[0])] if len(c)]
        if not parts: return values, count
        box = around(parts); box = (box[0] / size[0], box[1] / size[1], box[2] / size[0], box[3] / size[1])
        if box[0] >= edge[0] and box[1] >= edge[1] and box[2] <= edge[2] and box[3] <= edge[3]: return values, count
        shrink = min(1, .97 * (edge[2] - edge[0]) / (box[2] - box[0]), .97 * (edge[3] - edge[1]) / (box[3] - box[1]))
        for name in ('Size', 'FitWidth', 'FitHeight', 'ArcRadius') if shrink < 1 else ():
            if values.get(name): values[name] *= shrink
        px, py = values['Position'][0], 1 - values['Position'][1]
        x0, x1, y0, y1 = px + (box[0] - px) * shrink, px + (box[2] - px) * shrink, py + (box[1] - py) * shrink, py + (box[3] - py) * shrink
        dx = max(edge[0] + .005 - x0, 0) or min(edge[2] - .005 - x1, 0); dy = max(edge[1] + .005 - y0, 0) or min(edge[3] - .005 - y1, 0)
        dx += .05 * (int(box[0] < .004) - int(box[2] > .996))      # cut by the frame: how much is missing is not seen, so go further
        values['Position'] = [px + dx, 1 - (py + dy)]
    return values, 8


def keep_off(draw, values, boxes, size, least=.004, tries=7, solid=90):
    """Change Position, Size and the fit of a caption until its letters are clear of the face. draw(values) -> [(x, y, RGBA)].
    Returns (values, how many changes were needed)."""
    boxes = [b for b in boxes if b[2] > b[0] and b[3] > b[1]]
    if 'Position' not in values: return values, 0
    tall = size[1] > size[0]
    values, count = _inside(draw, values, size, solid)
    if not boxes: return values, count
    top, bottom = (TOP, BOTTOM) if tall else (.08, .92)
    crown, chin = min(head(b)[1] - head(b)[3] for b in boxes) - .012, max(head(b)[1] + head(b)[3] for b in boxes) + .012
    values = dict(values)
    for count in range(count, count + tries):
        pictures = draw(values)
        if touched(pictures, boxes, size) <= least: return values, count
        x0, x1 = min(p[0] for p in pictures) / size[0], max(p[0] + p[2].shape[1] for p in pictures) / size[0]
        y0, y1 = min(p[1] for p in pictures) / size[1], max(p[1] + p[2].shape[0] for p in pictures) / size[1]
        if values.get('ArcRadius') and count < 2 and y1 > crown:       # a curved line round the head: a wider circle first
            wider = values['ArcRadius'] * 1.13
            if values['Position'][0] - wider * .8 > SIDES[0] and values['Position'][0] + wider * .8 < SIDES[1] and y0 - .13 * values['ArcRadius'] * size[0] / size[1] > top - .02:
                values['ArcRadius'] = wider; continue
        bands = [(a, b) for a, b in ((top, crown), (chin, bottom)) if b - a > .03] or [(chin, max(chin + .05, min(.95, chin + .16)))]
        middle = (y0 + y1) / 2
        low, high = min(bands, key=lambda band: 3 * max(0, (y1 - y0) / (band[1] - band[0]) - 1) + abs((band[0] + band[1]) / 2 - middle))
        shrink = min(1, .96 * (high - low) / (y1 - y0))
        if shrink < 1:
            for name in ('Size', 'FitWidth', 'FitHeight', 'ArcRadius'):
                if values.get(name): values[name] *= shrink
            px, py = values['Position'][0], 1 - values['Position'][1]                  # everything shrinks towards the text's own position
            x0, x1, y0, y1 = px + (x0 - px) * shrink, px + (x1 - px) * shrink, py + (y0 - py) * shrink, py + (y1 - py) * shrink
        dy = max(low - y0, 0) or min(high - y1, 0); dx = max(SIDES[0] - x0, 0) or min(SIDES[1] - x1, 0) if tall else 0
        values['Position'] = [values['Position'][0] + dx, values['Position'][1] - dy]
        if values.get('ArcRadius') is not None and shrink == 1 and not dy and not dx: values['Size'] *= .85
    return _inside(draw, values, size, solid)[0], tries


def look_over(pictures, size, fps, first=0):
    """Own check of a finished edit before it is written: letters outside the safe part of a tall frame, a line on top of another line, a line on a face.
    pictures: {frame: [(x, y, RGBA, hold pose, clip)]}. Returns [(second, what is wrong)], one entry per line and problem."""
    tall, found = size[1] > size[0], {}
    for number in sorted(pictures)[::max(1, round(fps / 6))]:
        words = [p for p in pictures[number] if p[4].get('text') and not p[4].get('picture')]
        for i, (x, y, text, hold, clip) in enumerate(words):
            solid = text[..., 3] > solid_from(clip)                # rays of light may leave the frame, letters may not
            if not solid.any(): continue
            columns, rows = solid.any(0).nonzero()[0], solid.any(1).nonzero()[0]
            box = ((x + columns[0]) / size[0], (y + rows[0]) / size[1], (x + columns[-1] + 1) / size[0], (y + rows[-1] + 1) / size[1])
            edge = EDGE[tall]
            say = lambda what: found.setdefault((clip['scene_id'], what), []).append(((number - first) / fps, f'"{clip["text"]}" {what}'))
            if box[0] < edge[0] or box[1] < edge[1] or box[2] > edge[2] or box[3] > edge[3]: say('leaves the safe area')
            if not clip['scene'].get('behind') and touched([(x, y, text)], clip['scene'].get('faces') or [], size) > .02: say('touches the face')
            for x2, y2, other, _, clip2 in words[i + 1:]:
                if clip2 is clip or clip2['scene'].get('behind') != clip['scene'].get('behind'): continue
                left, top, right, bottom = max(x, x2), max(y, y2), min(x + text.shape[1], x2 + other.shape[1]), min(y + text.shape[0], y2 + other.shape[0])
                if right <= left or bottom <= top: continue
                both = solid[top - y:bottom - y, left - x:right - x] & (other[top - y2:bottom - y2, left - x2:right - x2, 3] > 90)
                if both.sum() > .03 * min(solid.sum(), (other[..., 3] > 90).sum()): say(f'lies on "{clip2["text"]}"')
    return sorted(seen[0] for seen in found.values() if len(seen) > 2)      # a word that flies in from the edge for a moment is no fault
