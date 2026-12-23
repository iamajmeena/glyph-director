"""Blue Card: a blue glass card with a warm glow in front of his chest, a tile, a key and a flying line; bad news stands in a dark square whose arrow turns down while the light becomes red.
The opening plays in a deep blue studio; the strongest line has a page of its own: the arrow on black, or a green page with a mossy globe round which the subjects collect."""
from . import amber, stages as g, space as s
from .stages import faults, stage
from .meaning import feel
from .studio import picture_shape, subject

# card: tall blue card behind him. arrow: black page, an arrow turns in a glass square. globe: green page, a globe with cards round it. shot: a given picture on the card. room: his own room, a blue card in front of his chest
PARTS = {p: ('low', 1.0, .50, .370) for p in ('card', 'arrow', 'globe', 'shot', 'room')}
PAGES, NEEDS_WORD, CENTRED = (), (), ()
REACH = {p: .10 for p in PARTS}
STEADY = ALONE = FILMED = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, (), (), ('arrow', 'globe', 'shot')
SOUNDS = {'card': 'picture', 'arrow': 'back', 'globe': 'cover', 'shot': 'cover', 'room': 'picture'}
ROW, WORD, SCRIPT, INK = dict(font='swiss', track=-.055), dict(font='black', track=-.055), dict(font='script', track=0), dict(font='swissbold', track=-.05)
PLACES = ((.205, .850, .29), (.715, .865, .29), (.180, .995, .26), (.738, 1.010, .26), (.215, 1.138, .28), (.705, 1.152, .28))


def arrange(lines, keys, feels, wishes):
    """His own room with the blue card; the blue studio only for the opening, one page for the strongest line (stages.arrange). The globe needs four subjects."""
    return g.arrange(lines, keys, feels, wishes, 'card', 'arrow', 'globe' if len({subject(l, k) for l, k in zip(lines, keys)} - {''}) >= 4 else 'arrow')


def compose(film, lines):
    beats, items = film['beats'], film['items']; X = .4565; stamps = {}
    for line in lines: line['on'] = line['part'] not in g.ROOM; line['wrong'] = 'bad' if (line['tone'] == 'bad' or feel([w[0] for w in line['words']])[0] == 'bad') and line['part'] == 'room' else ''; line['chief'] = g.chief_of(line)
    for line in lines:
        name = subject([w[0] for w in line['words']], line['words'].index(line['chief']))
        if name and len(name) < 13: stamps.setdefault(name, line['start'])
    for on, group in g.runs(lines, 'on'):
        a, b = group[0]['start'], group[-1]['until']; heads = [l['head'] for l in group]; cx, cy, rx, ry = (sum(v) / len(heads) for v in zip(*heads)); crown = cy - 1.10 * ry; chin = cy + 1.02 * ry; open_ = a <= film['begin'] + .01; end = group[-1] is lines[-1]
        if not on:
            for (part, wrong), same in g.runs([{**v, 'look': (v['part'], v['wrong'])} for v in group], 'look'):
                low, foot, wide_foot = g.region(same); t0, t1 = same[0]['start'], same[-1]['until']; shot = part == 'shot' and any(v['files'] for v in same); foot = wide_foot if shot else foot
                if wrong:                                                      # bad news: a dark glass square, its arrow turns down and the light becomes red
                    for line in same:
                        at, till = line['start'], line['until']; done, wide, tall = g.lockup(line['words'], line['chief'], .64, min(.32, foot - low - (.150 if foot > g.BOTTOM - .02 else .195)), .062, .130, ROW, WORD, 1.14); h = .145 + tall + .045; done = [(a_, x, v - h / 2 + .145 + tall / 2, em, st, big) for a_, x, v, em, st, big in done]; w = max(.58, wide + .12); y = min(low + .01 + h / 2, foot + (.045 if foot > g.BOTTOM - .02 else 0) - h / 2); items.append(dict(kind='arrow', room=True, front=True, start=at, end=till, x=X, y=y, w=w, h=h, rows=done, tone='bad', turn=min(at + .55, at + .35 * (till - at)))); g.say(film, line, done, X, y); beats += [(at, 'spin'), (at + .12, 'pop'), (at + .50, 'switch')]; film['fast'] += [(at - .02, at + .40), (at + .45, at + .95)]
                    continue
                if shot: laid = [g.held(v, min(1.0, picture_shape(v['files'][0])) if v['files'] else .5, foot - low, .74, ROW, WORD, .060) for v in same]
                else: laid = [g.lockup(v['words'], v['chief'], .60, min(.36, foot - low - .115), .070, .150, ROW, WORD, 1.18) for v in same]
                w, h = (.74, max(v[2] for v in laid)) if shot else (max(.56, max(v[1] for v in laid) + .14), max(v[2] for v in laid) + .12); y = min(low + .01 + h / 2, foot - h / 2); card = dict(kind='card', front=True, start=t0, end=t1, x=X, y=y, w=w, h=h); card.update(dict(file=same[0]['files'][0], picture=laid[0][3]) if shot and same[0]['files'] else {}); items.append(card); kicks = [v['start'] for v in same[1:]]
                for n, (line, got) in enumerate(zip(same, laid)):
                    at = line['start']; items.append(dict(kind='rows', front=True, start=at + (.04 if not n else 0), end=line['until'], x=X, y=y + (0 if shot else .012), rows=got[0], tone=line['tone'], glow=True)); items.append(dict(kind='comet', front=True, start=at + .05, end=at + 1.10, x=X, y=y, w=w / 2, h=h / 2 + .02)); g.say(film, line, got[0], X, y); beats += [(at, 'spin' if not n else 'wipe'), (at + .14, 'pop' if not n else 'thud'), (at + .40, 'draw')]; film['fast'] += [(at - .02, at + .34), (at, at + 1.10)]
                items.append(dict(kind='tile', front=True, start=t0 + .22, end=t1, x=X + w / 2 - .015, y=y - h / 2 + .005, one=.062, turn=12, kicks=kicks)); items.append(dict(kind='key', front=True, start=t0 + .30, end=t1, x=X - w / 2 + .02, y=y + h / 2 - .01, kicks=kicks))
            continue
        film['white'].append((-9 if open_ else a - .16, b + (9 if end else 0))); beats += [] if open_ else [(a - .05, 'wipe')]; parts = g.runs(group, 'part')
        for k, (part, same) in enumerate(parts):
            t0, t1 = same[0]['start'], same[-1]['until']; start = open_ and same[0] is group[0]; close = same[-1] is group[-1] and not end; after = parts[k + 1][0] if k + 1 < len(parts) else ''
            if part in ('arrow', 'globe'):
                for line in same:
                    at, till = line['start'] - .05, line['until']
                    if part == 'arrow':
                        done, wide, tall = g.lockup(line['words'], line['chief'], .60, .34, .062, .125, ROW, WORD, 1.18); side = max(.66, wide + .12); h = .25 + tall + .10; y = .72; low = -h / 2 + .25 + tall / 2 + .02; done = [(t, x, v + low, em, st, big) for t, x, v, em, st, big in done]
                        items.append(dict(kind='arrow', front=True, start=at, end=till, x=X, y=y, w=side, h=h, rows=done, tone=line['tone'] or ('bad' if feel([w[0] for w in line['words']])[0] == 'bad' else ''), turn=min(at + .55, at + .35 * (till - at)))); beats += [(at, 'wipe'), (at + .12, 'pop'), (at + .50, 'switch' if feel([w[0] for w in line['words']])[0] == 'bad' else 'rise')]; film['fast'] += [(at - .02, at + .40), (at + .45, at + .95)]
                    else:
                        done, wide, tall = g.lockup(g.dressed(line, SCRIPT, 1.6), line['chief'], .76, .34, .066, .110, ROW, WORD, 1.20); y = g.TOP + .02 + tall / 2; names = [v for v, _ in sorted(stamps.items(), key=lambda v: abs(v[1] - line['start']))][:len(PLACES)]; names.sort(key=stamps.get); gap = min(.17, .55 * (till - at) / max(1, len(names))); cards = [dict(at=at + .42 + gap * n, text=v[:1].upper() + v[1:], note=f'{int(stamps[v] // 60)}:{int(stamps[v] % 60):02d}', x=p[0], y=p[1], w=p[2]) for n, (v, p) in enumerate(zip(names, PLACES))]
                        items.append(dict(kind='globe', front=True, start=at, end=till, x=X, y=y, rows=done, tone=line['tone'], cards=cards, glitch=at + .42 + gap * len(names) + .12)); beats += [(at, 'rise'), (at + .06, 'spin')] + [(c['at'], 'pop') for c in cards] + [(at + .42 + gap * len(names) + .14, 'glitch')]; film['fast'] += [(at - .02, at + .5)] + [(c['at'], c['at'] + .2) for c in cards]
                    g.say(film, line, done, X, y)
                film['him'].append((t0 + .1, .05, (0, .05, 1, 0))); continue
            laid = [g.lockup(line['words'], line['chief'], .61, .42, .070, .180, ROW, WORD, 1.18) for line in same]; tall = max(v[2] for v in laid); roof = g.TOP + .105; dy = max(.04, roof + tall + .012 - crown); film['him'] += [(-9, 0, (0, dy + .08, 1.22, .010)), (t0, .60, (0, dy, 1, 0))] if start else [(t0 - .12, .42, (0, dy, 1, 0))]; stop = t1 - (.24 if close else 0); base = crown + dy - .012; fly = after in ('arrow', 'globe')
            items.append(dict(kind='card', tall=True, start=t0 - .02 if not start else -1, end=stop, x=X, y=g.TOP - .045 + .62, w=.80, h=1.24, zoom=start, bare=t1 - .72 if fly else None)); items.append(dict(kind='curl', start=t0 + .12, end=stop, x=X, y=g.TOP + .062))
            items.append(dict(kind='tile', start=t0 + .10, end=stop, x=.862, y=roof - .010, one=.074, turn=12, kicks=[l['start'] for l in same[1:]])); items.append(dict(kind='key', start=t0 + .18, end=stop, x=.115, y=max(roof + .22, base - .02), kicks=[l['start'] for l in same[1:]])); film['fast'].append((t0 - .02, t0 + .6)); items.append(dict(kind='melt', front=True, start=t0 - .10, end=t0 + .55, y=crown + dy)) if start or k else None
            for n, (line, (done, wide, high)) in enumerate(zip(same, laid)): y = base - high / 2; items.append(dict(kind='rows', start=line['start'], end=line['until'] if line is not same[-1] else stop, x=X, y=y, rows=done, tone=line['tone'], glow=True)); g.say(film, line, done, X, y); beats += [(line['start'], 'spin'), (line['start'] + .10, 'thud')]; film['fast'].append((line['start'] - .02, line['start'] + .32))
            beats += [(t0 + .15, 'draw'), (t0 + .24, 'pop')]
            if fly: items.append(dict(kind='line', front=True, start=t1 - .72, end=t1 + .10)); beats.append((t1 - .70, 'wipe')); film['fast'].append((t1 - .72, t1 + .1))
        if not end: film['him'].append((b - .36, .32, (0, 0, 1, 0)))


def finish(scene, clips, end): g.finish(scene, clips, end, 'blue', compose)
def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
