"""Amber Glow: every row in its own yellow or white pill, small pictures in diamonds that burn up into sparks, glowing signs beside his head.
For the opening the lamps go down to warm amber and the words glow; the strongest line has a white page with a red glow and a dark red tile."""
from . import amber, props, stages as g, space as s
from .meaning import feel
from .night import plain
from .stages import faults, stage
from .studio import picture_shape

# glow: amber light, words on his chest. photos: warm curtain, words and three diamonds over his head. doubt: white page, red glow, a dark red tile. shot: a given picture over his head. room: his own room as filmed, the words in yellow pills
PARTS = {p: ('low', 1.0, .50, .370) for p in ('glow', 'photos', 'doubt', 'shot', 'room')}
PAGES, NEEDS_WORD, CENTRED = (), (), ()
REACH = {p: .10 for p in PARTS}
STEADY = ALONE = FILMED = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, (), (), ('glow', 'doubt', 'shot')
SOUNDS = {'glow': 'loud', 'photos': 'picture', 'doubt': 'back', 'shot': 'cover', 'room': 'picture'}
ROW, WORD, LEAN, SCRIPT = dict(font='light2', track=-.050), dict(font='swissbold', track=-.060), dict(font='lean', track=-.045), dict(font='script', track=0)
SMALL, TIGHT, SOFT = dict(font='swiss', track=-.03), dict(font='tight', track=-.055), dict(font='caps', track=-.02)
ASKS = set('kya kyu kyun kyunki kaise problem wajah why how what kaun kab doubt sawal'.split())


def arrange(lines, keys, feels, wishes):
    """His own room, the words in pills; the lamps go down for the opening, one page for the strongest line (stages.arrange)."""
    return g.arrange(lines, keys, feels, wishes, 'glow', 'doubt', 'photos')


def compose(film, lines):
    beats, items = film['beats'], film['items']; X = .4565; found = []; turn = 0
    for line in lines: line['on'] = line['part'] in ('photos', 'doubt'); line['chief'] = g.chief_of(line); line['thing'] = props.thing([w[0] for w in line['words']], [line['chief'][0]]); found += [line['thing']] if line['thing'] and line['thing'] not in found else []
    for on, group in g.runs(lines, 'on'):
        a, b = group[0]['start'], group[-1]['until']; heads = [l['head'] for l in group]; cx, cy, rx, ry = (sum(v) / len(heads) for v in zip(*heads)); crown = cy - 1.10 * ry; chin = cy + 1.02 * ry; open_ = a <= film['begin'] + .01; end = group[-1] is lines[-1]
        if not on:
            for line in group:
                low, foot, wide_foot = g.region([line]); low += .015; room = foot - low; asked = {plain(w[0]) for w in line['words']} & ASKS; bad = line['tone'] == 'bad' or feel([w[0] for w in line['words']])[0] == 'bad'
                if line['part'] == 'glow':
                    words = [(f'\u00a0{w[0]}\u00a0', *w[1:]) if len(w) > 3 else w for w in g.dressed(line, SCRIPT, 1.55)]; done, wide, tall = g.lockup(words, line['chief'], .78, min(.44, room), .070, .190, SOFT, LEAN, 1.30); y = low + .01 + tall / 2
                    items.append(dict(kind='marks', start=line['start'] + .30, end=line['until'], head=(cx, cy, rx, ry), sign='!' if bad else '?' if asked else '*')); items.append(dict(kind='dim', front=True, start=line['start'] - .06, end=line['until'] + (.10 if line is not lines[-1] else 9), head=(cx, cy, rx, ry))); items.append(dict(kind='bits', front=True, start=line['start'], end=line['start'] + 1.1, x=X, y=y, w=wide / 2, h=tall / 2, seed=line['line']))
                    big = next(v for v in done if v[5]); items.append(dict(kind='glow', front=True, start=line['start'], end=line['until'], x=X, y=y, rows=done, tone=line['tone'])); beats += [(line['start'] - .04, 'switch'), (line['start'] + .05, 'pop'), (line['start'] + .16, 'wipe'), (line['start'] + .40, 'thud'), (line['start'] + .55, 'glitch')]; film['fast'].append((line['start'] - .02, line['start'] + .95))
                else:                                                          # every row in its pill; a picture or three small ones over them, or signs beside his head
                    at, till = line['start'], line['until']; turn += 1; file = (line['files'] or [None])[0]; mine = list(dict.fromkeys(f for f in (line['thing'], *found) if f))[:3]; under = file or turn % 3 == 2 and mine and not bad
                    done, wide, tall = g.lockup(line['words'], line['chief'], .68, min(.38, room - .02) if not under else min(.24, .60 * room), .060, .125, dict(SMALL, font='swissbold'), dict(WORD, font='black'), 1.62, .046); big = next(v for v in done if v[5]); lift = .024 if any(v[2] < big[2] - .01 for v in done) else 0; done = [(a_, x, v - (lift if v < big[2] - .01 else 0), em, st, b_) for a_, x, v, em, st, b_ in done]; low += lift; y = low + .02 + tall / 2; top = low + .02 + tall + .025; items.append(dict(kind='pills', front=True, start=at, end=till, x=X, y=y, rows=done, tone='bad' if bad else line['tone'])); beats += [(at, 'spin'), (at + .10, 'pop'), (at + .20, 'tick')]; film['fast'].append((at - .02, at + .5))
                    if file: shape = min(1.0, picture_shape(file)); high = min(.72 * shape, wide_foot - top); items.append(dict(kind='frame', front=True, start=at + .06, end=till, x=X, y=top + high / 2, w=high / shape, h=high, file=file))
                    elif under: one = min(.125, (wide_foot - top) / 2.05); mine = [mine[1 % len(mine)], mine[0], mine[-1]]; burn = till - .34 if till - at > 1.35 else None; items.append(dict(kind='diamonds', front=True, start=at + .04, end=till, x=X, y=top + one, one=one, files=mine, burn=burn, apart=2.05 * one)); beats += [(at + .04 + .07 * n, 'pop') for n in range(3)] + ([(burn, 'pour')] if burn else []); film['fast'] += [(burn, till)] if burn else []
                    elif bad or asked or turn % 3 == 0: items.append(dict(kind='marks', start=at + .25, end=till, head=(cx, cy, rx, ry), sign='!' if bad else '?' if asked else '*')); beats += [(at + .32, 'ping')]
                g.say(film, line, [(t.strip(), *v) for t, *v in done], X, y)
            continue
        film['white'].append((-9 if open_ else a - .16, b + (9 if end else 0))); beats += [] if open_ else [(a - .05, 'wipe')]
        for k, line in enumerate(group):
            at, till = line['start'], line['until']; close = line is group[-1] and not end; stop = till - (.22 if close else 0)
            if line['part'] == 'doubt':
                done, wide, tall = g.lockup(line['words'], line['chief'], .76, .40, .078, .150, TIGHT, dict(TIGHT, font='tightbold'), 1.08); y = g.TOP + .115 + tall / 2; figure = next((plain(w[0]) for w in line['words'] if any(c.isdigit() for c in w[0])), ''); items.append(dict(kind='doubt', front=True, start=at - .05, end=till, x=X, y=y, rows=done, tile=min(.99, y + tall / 2 + .22), figure=figure, file=None if figure else line['thing'], tone=line['tone'])); g.say(film, line, done, X, y)
                film['him'].append((at + .1, .05, (0, .05, 1, 0))); beats += [(at - .05, 'wipe'), (at + .22, 'pop'), (at + .30, 'stretch')]; film['fast'] += [(at - .06, at + .60)]; continue
            done, wide, tall = g.lockup(line['words'], line['chief'], .76, .30, .070, .150, ROW, WORD); y = g.TOP + .085 + tall / 2; one = .145; mid = y + tall / 2 + .025 + one; foot = mid + .72 * one; mine = [f for f in (line['thing'], *found) if f]; mine = list(dict.fromkeys(mine))[:3]; mine = [mine[1 % len(mine)], mine[0], mine[-1]] if mine else []; burn = stop - .34 if stop - at > 1.35 else None
            items.append(dict(kind='sign', start=at + .02, end=stop, x=X, y=g.TOP + .030)); items.append(dict(kind='rings', start=at + .05, end=at + 1.0, x=X, y=y, seed=line['line'])); items.append(dict(kind='diamonds', start=at + .04, end=stop, x=X, y=mid, one=one, files=mine, burn=burn)); beats += [(at + .04 + .07 * n, 'pop') for n in range(3)] + ([(burn, 'pour')] if burn else [])
            items.append(dict(kind='rows', start=at, end=stop, x=X, y=y, rows=done, tone=line['tone'])); g.say(film, line, done, X, y); dy = max(.02, foot - .02 - crown); first = open_ and not k; film['him'].append((at - (.14 if not first else 1), .42, (0, dy, 1, 0))); film['fast'].append((at - .14, at + .5)); film['fast'] += [(burn, stop)] if line['part'] == 'photos' and burn else []
        if not end: film['him'].append((b - .36, .32, (0, 0, 1, 0)))
    items.sort(key=lambda v: {'dim': 0, 'bits': 1}.get(v['kind'], 2)); items.append(dict(kind='dawn', front=True, start=-1, end=film['begin'] + .5)); beats.append((film['begin'], 'rise'))


def finish(scene, clips, end): g.finish(scene, clips, end, 'amberglow', compose)
def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
