"""White Studio: a rounded lime card in front of his chest carries the sentence; a black blob with two eyes runs across it and wipes in the next one.
For the opening and the strongest line the room becomes a bright white studio and the card hangs behind his head, or a wheel of the things he speaks of turns beside him."""
from . import amber, stages as g, space as s
from .stages import faults, stage
from .night import plain
from .youtube import WEAK

# card: the lime card behind his head. wheel: a turning wheel of the subjects, he stands blurred at the side. shot: a given picture on the card. room: his own room, the card in front of his chest
PARTS = {p: ('low', 1.0, .50, .370) for p in ('card', 'wheel', 'shot', 'room')}
PAGES, NEEDS_WORD, CENTRED = (), (), ()
REACH = {p: .10 for p in PARTS}
STEADY = ALONE = FILMED = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, (), (), ('wheel', 'shot')
SOUNDS = {'card': 'picture', 'wheel': 'cover', 'shot': 'cover', 'room': 'picture'}
ROW, WORD, FIGURE = dict(font='tight', track=-.045), dict(font='tightbold', track=-.055), dict(font='tightbold', track=-.02)
FACES = ((.95, .16, .55), (.13, .48, .96), (.47, .24, .93), (.06, .78, .55), (1.0, .62, .06), (.96, .34, .07), (.06, .06, .07), (.60, .42, .28))


def subject(words, key):
    """The one word of a line for the wheel, or nothing when it says too little."""
    w = plain(words[key]) if key is not None else ''
    return w if len(w) >= 4 and w not in WEAK else next((plain(v) for v in sorted(words, key=len, reverse=True) if len(plain(v)) >= 4 and plain(v) not in WEAK), '')


def arrange(lines, keys, feels, wishes):
    """His own room; the white studio only for the opening and the strongest line (stages.arrange). The wheel needs five different subjects."""
    return g.arrange(lines, keys, feels, wishes, 'card', 'card', 'wheel' if len({subject(l, k) for l, k in zip(lines, keys)} - {''}) >= 5 else 'card')


def compose(film, lines):
    r = film['ratio']; beats, items = film['beats'], film['items']
    for line in lines: line['on'] = line['part'] not in g.ROOM; line['chief'] = g.chief_of(line)
    names = [subject([w[0] for w in line['words']], line['words'].index(line['chief'])) for line in lines]; faces = {}
    for name in filter(None, names): faces.setdefault(name, len(faces))
    for on, group in g.runs(lines, 'on'):
        a, b = group[0]['start'], group[-1]['until']; heads = [l['head'] for l in group]; cx, cy, rx, ry = (sum(v) / len(heads) for v in zip(*heads)); crown = cy - 1.10 * ry; chin = cy + 1.02 * ry
        if not on:
            for part, same in g.runs(group, 'part'):                           # one card in front of his chest, the next sentence is wiped in by the black fellow
                low, foot, wide_foot = g.region(same); t0, t1 = same[0]['start'], same[-1]['until']
                if part == 'shot' and any(v['files'] for v in same):
                    for line in same:
                        file = (line['files'] or [None])[0]; done, w, h, box = g.held(line, min(1.0, picture_shape(file)) if file else .5, wide_foot - low, .74, ROW, WORD, .034); y = low + h / 2; items.append(dict(kind='card', front=True, start=line['start'], end=line['until'], x=.4565, y=y, w=w, h=h, corner=.055, faces=[dict(start=line['start'], rows=done, tone=line['tone'], how='grow')], file=file, picture=box)); g.say(film, line, done, .4565, y); beats += [(line['start'], 'spin'), (line['start'] + .22, 'pop')]; film['fast'].append((line['start'] - .02, line['start'] + .45))
                    continue
                pad = .055; laid = [g.lockup(v['words'], v['chief'], .62, min(.38, foot - low - 2 * pad), .068, .150, ROW, WORD) for v in same]; w, h = max(.52, max(v[1] for v in laid) + 2 * pad + .03), max(v[2] for v in laid) + 2 * pad; y = min(low + .02 + h / 2, foot - h / 2); card = dict(kind='card', front=True, start=t0, end=t1, x=.4565, y=y, w=w, h=h, faces=[]); items.append(card)
                for n, (line, (done, _, _)) in enumerate(zip(same, laid)):
                    at = line['start']; card['faces'].append(dict(start=at, rows=done, tone=line['tone'], how='blob' if n else '')); g.say(film, line, done, .4565, y); beats += [(at - .36, 'stretch'), (at - .06, 'tick'), (at + .10, 'spin')] if n else [(at, 'spin'), (at + .16, 'pop'), (at + .52, 'tick')]; film['fast'].append((at - .40, at + .50) if n else (at - .02, at + .34))
            continue
        first = a <= film['begin'] + .01; film['white'].append((-9 if first else a - .16, b + (9 if group[-1] is lines[-1] else 0))); beats += [] if first else [(a, 'wipe')]
        for part, same in g.runs(group, 'part'):
            t0, t1 = same[0]['start'], same[-1]['until']; opening = same[0] is group[0]
            if part == 'wheel':
                film['him'].append((t0 - .12, .62, (.44, .30, 1, .013))); y = 1.0; labels = list(faces); stops = [(line['start'], faces.get(name, 0)) for line, name in zip(lines, names) if line in same]; film['fast'] += [(t0 - .14, t0 + .5), (t1 - .26, t1)]
                items.append(dict(kind='wheel', start=t0 - .12, end=t1, y=y, labels=[(v[:1].upper() + v[1:], FACES[n % len(FACES)], n % 5) for v, n in faces.items()], stops=stops)); beats += [(t0, 'spin')]
                for (at, n), line in zip(stops, same):
                    done, wide, tall = g.lockup(line['words'], line['chief'], .78, .30, .064, .115, ROW, WORD); shift = min((x - s.width(t, **st) * em / 2 for t, x, _, em, st, _ in done)); done = left(done); y0 = g.TOP + .03 + tall / 2; items.append(dict(kind='text', start=at, end=line['until'] - (.24 if line is group[-1] and line is not lines[-1] else 0), x=.065, y=y0, rows=done, tone=line['tone'])); g.say(film, line, done, .065, y0)
                    beats += [(at + .08 * k, 'tick') for k in range(3)] + [(at + .34, 'click')]; film['fast'].append((at, at + .4))
            else:
                side = .57; y = g.TOP + .005 + side / 2; dy = max(.02, g.TOP + side - .045 - crown); film['him'].append((t0 - (.12 if t0 > film['begin'] + .01 else 1), .40, (0, dy, 1, 0))); card = dict(kind='card', start=t0 + .06 if t0 > film['begin'] + .01 else -9, end=t1 - (.26 if same[-1] is group[-1] and group[-1] is not lines[-1] else 0), x=.4565, y=y, w=side, h=side, faces=[], last=same[-1] is lines[-1]); items.append(card)
                for n, line in enumerate(same):
                    done, wide, tall = g.lockup(line['words'], line['chief'], side - .10, side - .13, .064, .150, ROW, WORD); done = [(t, x, v - .012, em, st, big) for t, x, v, em, st, big in done]; how = ('liquid' if t0 <= film['begin'] + .01 else 'turn') if not n else 'blob'
                    card['faces'].append(dict(start=line['start'], rows=done, tone=line['tone'], how=how)); g.say(film, line, done, .4565, y); at = line['start']; beats += {'liquid': [(at + .05, 'pour'), (at + .30, 'pop')], 'turn': [(at, 'spin'), (at + .22, 'pop')], 'blob': [(at - .36, 'stretch'), (at - .06, 'tick'), (at + .10, 'spin'), (at + .62, 'click')]}[how]; film['fast'].append((at - .40, at + .50) if how == 'blob' else (at - .02, at + .4))
        if group[-1] is not lines[-1]: film['him'].append((b - .36, .32, (0, 0, 1, 0)))          # he is back where he was filmed before his room comes back


def left(rows):
    """A block whose rows all begin at x = 0."""
    lines = {}
    for v in rows: lines.setdefault(round(v[2], 4), []).append(v)
    return [(t, x - min(u[1] - s.width(u[0], **u[4]) * u[3] / 2 for u in line), y, em, st, big) for line in lines.values() for t, x, y, em, st, big in line]


def picture_shape(file):
    return amber.card_shape(file)


def finish(scene, clips, end): g.finish(scene, clips, end, 'studio', compose)
def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
