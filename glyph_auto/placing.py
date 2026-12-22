"""Which part of the video gets text, how much of it, and where on the frame each text sits."""
import random, re
from .captions import CaptionError, fps_fraction

FILL = {'full': 1.0, 'most': .6, 'some': .34, 'few': .12}
ORDERS = ('turn', 'few', 'pause', 'random')
MIN_AREA = .08


def check_area(area):
    import math
    if len(area) != 4 or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in area): raise CaptionError('Choose a valid text area.')
    x0, y0, x1, y1 = area
    if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1 and x1 - x0 >= MIN_AREA and y1 - y0 >= MIN_AREA):
        raise CaptionError('Text area must stay inside the frame and be at least 8% wide and high.')


def seconds(text):
    """'90', '1:30' or '1:02:03' as seconds."""
    parts = text.strip().split(':')
    if not 1 <= len(parts) <= 3 or not all(re.fullmatch(r'\d+(\.\d+)?', p) for p in parts): raise CaptionError(f'"{text.strip()}" is not a time. Write it like 1:30.')
    total = 0
    for part in parts: total = total * 60 + float(part)
    return total


def parse_ranges(text):
    """'0:00-0:30, 5:00-6:00' as ((0, 30), (300, 360))."""
    out = []
    for piece in filter(str.strip, re.split(r'[,;\n]', text)):
        ends = re.split(r'\s*(?:-|–|to)\s*', piece.strip())
        if len(ends) != 2: raise CaptionError(f'Write each part as start-end, for example 0:30-1:30 (got "{piece.strip()}").')
        a, b = map(seconds, ends)
        if b <= a: raise CaptionError(f'In "{piece.strip()}" the end must be after the start.')
        out.append((a, b))
    if not out: raise CaptionError('Write which part you want, for example 0:00-0:30.')
    return tuple(sorted(out))


def spans(part, ctx):
    """The chosen part as [(start, end)] in seconds from the start of the timeline; None = the whole video."""
    if not part or part[0] == 'all': return None
    rate, origin = float(fps_fraction(ctx['fps'])), ctx.get('timeline_start', 0)
    first = (ctx.get('content_start', origin) - origin) / rate
    last = (ctx['content_end'] - origin) / rate if 'content_end' in ctx else float('inf')
    mode, value = part[0], part[1] if len(part) > 1 else None
    if mode == 'custom': return [(first + a, first + b) for a, b in value]
    if mode == 'marks':
        marks = ctx.get('marks')
        if not marks: raise CaptionError('Set an In point (I) and an Out point (O) on the timeline first, or choose another part.')
        return [((marks[0] - origin) / rate, (marks[1] + 1 - origin) / rate)]
    length = float(value)
    if mode == 'start': return [(first, first + length)]
    if last == float('inf'): raise CaptionError('The length of this video is not known. Choose the part by time.')
    if mode == 'end': return [(max(first, last - length), last)]
    if mode == 'middle':
        centre = (first + last) / 2
        return [(max(first, centre - length / 2), min(last, centre + length / 2))]
    raise CaptionError('Unknown part of the video.')


def keep_part(words, part, ctx):
    chosen = spans(part, ctx)
    if chosen is None: return words
    kept = [w for w in words if any(a - .05 <= w.start < b for a, b in chosen)]
    if not kept: raise CaptionError('Nobody speaks in the part you chose. Choose another part.')
    return kept


def pick(values, share, most=0):
    """Indexes to keep: the best one of every equal stretch, so texts are spread over the whole video."""
    count = len(values) if share >= 1 else max(1, round(len(values) * share))
    if most: count = min(count, most)
    if count >= len(values): return list(range(len(values)))
    cuts = [round(i * len(values) / count) for i in range(count + 1)]
    return [max(range(a, b), key=lambda i: (values[i], -i)) for a, b in zip(cuts, cuts[1:]) if b > a]


def area_turns(starts, ends, count, order, seed=7, fps=30.0):
    """Which area every kept text uses."""
    rng, now, since, out = random.Random(seed), 0, 0, []
    for i in range(len(starts)):
        if i:
            pause = (starts[i] - ends[i - 1]) / fps
            since += 1
            if order == 'random': now = rng.choice([a for a in range(count) if a != now]) if count > 1 else 0; since = 0
            elif order == 'turn' or (order == 'few' and since >= 3) or (order == 'pause' and (pause > .12 or since >= 6)): now = (now + 1) % count; since = 0
        out.append(now)
    return out


def arrange(plan_for, words, ctx, options, value_of):
    """Clips for the chosen amount and areas. plan_for(area or None) plans the whole part in one area."""
    fps = float(fps_fraction(ctx['fps']))
    areas = list(options.text_areas) if len(options.text_areas) > 1 else [None]
    plans = []
    for area in areas:
        scenes = {}
        for clip in plan_for(area): scenes.setdefault(clip.get('scene_id') or clip['caption_id'], []).append(clip)
        plans.append(scenes)
    names = list(plans[0])
    if any(list(p) != names for p in plans): raise CaptionError('These text areas split the words differently. Make the areas more alike in size.')
    keep = pick([value_of(plans[0][n], i) for i, n in enumerate(names)], FILL[options.fill], options.fill_count)
    first = [min(c['start_frame'] for c in plans[0][names[i]]) for i in keep]
    last = [max(c['end_frame'] for c in plans[0][names[i]]) for i in keep]
    turns = area_turns(first, last, len(areas), options.area_order, options.seed, fps)
    limit, clips = ctx.get('content_end', float('inf')), []
    for k, (i, turn) in enumerate(zip(keep, turns)):
        room = min(first[k + 1] if k + 1 < len(keep) else limit, limit) - last[k]
        stay = int(max(0, min(room, round(.5 * fps)))) if len(keep) < len(names) and limit < float('inf') else 0   # nothing follows: stay readable a little longer
        for clip in plans[turn][names[i]]:
            if stay: clip = {**clip, 'end_frame': clip['end_frame'] + stay, 'scene': {**clip['scene'], 'length': clip['scene']['length'] + stay}}
            clips.append(clip)
    return clips
