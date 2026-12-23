"""Black Spotlight: a dark glass card in front of his chest, lime squares load and become the strong word, a white line flies round, lime plus signs turn.
The opening stands on a black stage under one lamp; for the strongest line he is gone: a black page with one huge word through which light runs."""
from . import amber, stages as g, space as s
from .stages import faults, stage
from .studio import picture_shape

# lamp: glass card behind him, the sentence over his head. tile: the card is a small tile, a ring opens. page: black page, one huge word. shot: a given picture in the glass card. room: his own room, the glass in front of his chest
PARTS = {p: ('low', 1.0, .50, .370) for p in ('lamp', 'tile', 'page', 'shot', 'room')}
PAGES, NEEDS_WORD, CENTRED = (), (), ()
REACH = {p: .10 for p in PARTS}
STEADY = ALONE = FILMED = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, (), (), ('page', 'shot')
SOUNDS = {'lamp': 'picture', 'tile': 'loud', 'page': 'back', 'shot': 'cover', 'room': 'picture'}
ROW, WORD, SCRIPT = dict(font='light2', track=-.055), dict(font='swissbold', track=-.065), dict(font='script', track=0)


def arrange(lines, keys, feels, wishes):
    """His own room with the dark glass; the black stage only for the opening, the black page for the strongest line (stages.arrange)."""
    return g.arrange(lines, keys, feels, wishes, 'lamp', 'page', 'page')


def compose(film, lines):
    r = film['ratio']; beats, items = film['beats'], film['items']; X = .4565
    for line in lines: line['on'] = line['part'] not in g.ROOM; line['chief'] = g.chief_of(line)
    for on, group in g.runs(lines, 'on'):
        a, b = group[0]['start'], group[-1]['until']; heads = [l['head'] for l in group]; cx, cy, rx, ry = (sum(v) / len(heads) for v in zip(*heads)); crown = cy - 1.10 * ry; chin = cy + 1.02 * ry; open_ = a <= film['begin'] + .01; end = group[-1] is lines[-1]
        if not on:
            for part, same in g.runs(group, 'part'):                           # one dark glass in front of his chest: squares load, words come, a line flies round
                low, foot, wide_foot = g.region(same); t0, t1 = same[0]['start'], same[-1]['until']; shot = part == 'shot' and any(v['files'] for v in same); high = min(.36, foot - low - .125); foot = wide_foot if shot else foot
                if shot: laid = [g.held(v, min(1.0, picture_shape(v['files'][0])) if v['files'] else .5, foot - low, .74, ROW, WORD, .060, g.dressed(v, SCRIPT, 1.4)) for v in same]
                else: laid = [g.lockup(g.dressed(v, SCRIPT, 1.5), v['chief'], .62, high, .072, .160, ROW, WORD, 1.22) for v in same]
                w, h = (.74, max(v[2] for v in laid)) if shot else (max(.56, max(v[1] for v in laid) + .15), max(v[2] for v in laid) + .115); y = min(low + .01 + h / 2, foot - h / 2); glass = dict(kind='glass', front=True, start=t0, end=t1, x=X, y=y, w=w, h=h, dark=True); glass.update(dict(file=same[0]['files'][0], picture=laid[0][3]) if shot and same[0]['files'] else {}); items.append(glass)
                for n, (line, got) in enumerate(zip(same, laid)):
                    at = line['start']; done = got[0]; load = .30 if not shot and line['until'] - at > 1.3 else 0; items.append(dict(kind='rows', front=True, start=at, end=line['until'], x=X, y=y + (.008 if not shot else 0), rows=done, tone=line['tone'], load=load, dot=not shot and max(v[1] for v in laid) < .58)); items.append(dict(kind='comet', front=True, start=at + .05, end=at + 1.15, x=X, y=y, w=w / 2, h=h / 2 + .02)); g.say(film, line, done, X, y)
                    beats += [(at, 'spin' if not n else 'wipe'), (at + load + .12, 'pop' if not n else 'thud'), (at + .45, 'ping')]; film['fast'] += [(at - .02, at + load + .34), (at, at + 1.15)]
                items.append(dict(kind='plus', front=True, start=t0 + .2, end=t1, spots=[(X + w / 2 - .02, y - h / 2 + .01, .042), (X - w / 2 + .03, y + h / 2 - .005, .024)]))
            continue
        film['white'].append((-9 if open_ else a - .16, b + (9 if end else 0))); beats += [] if open_ else [(a - .05, 'switch')]
        for part, same in g.runs([{**l, 'kind_': 'lamp' if l['part'] == 'tile' else l['part']} for l in group], 'kind_'):
            t0, t1 = same[0]['start'], same[-1]['until']; start = open_ and same[0]['start'] == a; close = same[-1]['until'] == b and not end
            if part == 'page':
                for line in same:
                    done, wide, tall = g.lockup(line['words'], line['chief'], .80, .60, .070, .30, ROW, dict(WORD, font='black'), 1.12); y = .72; rows = sorted({round(v[2], 4) for v in done}); big = next(v for v in done if v[5]); done = aligned(done, big); items.append(dict(kind='page', front=True, start=line['start'] - .05, end=line['until'], x=X, y=y, rows=done, wide=s.width(big[0], **big[4]) * big[3], tall=tall, tone=line['tone'])); g.say(film, line, done, X, y)
                    beats += [(line['start'] - .05, 'wipe'), (line['start'] + .10, 'thud'), (line['start'] + .30, 'draw')]; film['fast'].append((line['start'] - .06, line['start'] + .40))
                film['him'].append((t0 + .1, .05, (0, .05, 1, 0)))
            else:
                laid = [g.lockup(g.dressed(line, SCRIPT, 1.5), line['chief'], .68, .44, .070, .200, ROW, WORD, 1.20) for line in same]; tall = max(v[2] for v in laid); roof = g.TOP + (.095 if len(same) > 1 else .075); dy = max(.04, roof + tall + .012 - crown); film['him'] += [(-9, 0, (0, dy + .12, 1.32, .016)), (t0, .60, (0, dy, 1, 0))] if start else [(t0 - .12, .42, (0, dy, 1, 0))]; stop = t1 - (.24 if close else 0); base = crown + dy - .012; shut = same[1]['start'] if len(same) > 1 else None
                items.append(dict(kind='glass', start=t0 - .02 if not start else -1, end=stop, x=X, y=g.TOP - .03 + .56, w=.76, h=1.12, shut=shut, zoom=start)); items.append(dict(kind='plus', start=t0 + .10, end=stop if shut is None else shut + .2, spots=[(.115, roof + .02, .034), (.845, max(roof + .10, base - .20), .064), (.150, base + .20, .022)]))
                items.append(dict(kind='comet', start=t0 + .05, end=t0 + 1.35, x=X, y=roof + .10, w=.40, h=.12))
                if shut: items.append(dict(kind='cursor', start=t0 + .8, end=shut + .55, path=[(.86, roof - .03), (.80, roof + .01), (X + .05, g.TOP + .012)], press=shut - .05)); items.append(dict(kind='ring', start=shut, end=shut + 1.3, x=X, y=base - tall / 2 + .06)); beats += [(shut - .05, 'click'), (shut, 'stretch'), (shut + .12, 'pop')]
                for n, (line, (done, wide, high)) in enumerate(zip(same, laid)):
                    y = base - high / 2; long = line['until'] - line['start']; load = .34 if not n and long > 1.3 else 0; items.append(dict(kind='rows', start=line['start'], end=line['until'] if line is not same[-1] else stop, x=X, y=y, rows=done, tone=line['tone'], load=load, dot=True, leave=line is same[-1] and not end)); g.say(film, line, done, X, y)
                    beats += [(line['start'] + .06 * k, 'tick') for k in range(4)] + [(line['start'] + .36, 'thud')] if load else [(line['start'], 'spin'), (line['start'] + .12, 'thud')]; film['fast'] += [(line['start'] - .02, line['start'] + load + .32), (line['until'] - .30, line['until'])]
                beats += [(t0 + .1, 'wipe'), (t0 + .7, 'ping')]; film['fast'].append((t0, t0 + 1.35))
        if not end: film['him'].append((b - .36, .32, (0, 0, 1, 0)))


def aligned(rows, big):
    """Small rows over the word begin where it begins, rows under it end where it ends."""
    half = s.width(big[0], **big[4]) * big[3] / 2; lines = {}; done = []
    for v in rows: lines.setdefault(round(v[2], 4), []).append(v)
    for y, line in lines.items():
        left = min(v[1] - s.width(v[0], **v[4]) * v[3] / 2 for v in line); right = max(v[1] + s.width(v[0], **v[4]) * v[3] / 2 for v in line); move = 0 if y == round(big[2], 4) else max(-half + .012 - left, -.40 - left) if y < big[2] else min(half - .012 - right, .40 - right); done += [(v[0], v[1] + move, *v[2:]) for v in line]
    out = min(v[1] - s.width(v[0], **v[4]) * v[3] / 2 for v in done), max(v[1] + s.width(v[0], **v[4]) * v[3] / 2 for v in done); shift = max(0, -.40 - out[0]) - max(0, out[1] - .40); return [(v[0], v[1] + shift, *v[2:]) for v in done]


def finish(scene, clips, end): g.finish(scene, clips, end, 'spot', compose)
def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
