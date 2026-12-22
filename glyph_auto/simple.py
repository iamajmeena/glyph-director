"""Simple Edit: how its one reel is built, line by line. One long quiet shot without cuts; two rows of plain bold words on his chest, the important row orange.
When there is something to see, a panel comes down from above and pushes him down; glowing timeline strips, number tiles and a dark card float before him."""
from . import amber, props, space as s
from .amber import faults                                                      # one face check for every style
from .night import plain
from .paper import VIDEO, frames
from .tutorial import NUMBER, steps

# line: one or two rows. close: the same, the camera a little nearer, for the few strongest lines. count: "three steps", number tiles round his head. bars: two glowing timeline strips under the words
# panel: a picture, or a timeline, comes down from the top. card: a dark card with a logo or a thing. follow: the card with a button that gets clicked
PARTS = {**{p: ('low', .84, .50, .370) for p in ('line', 'count', 'bars', 'card', 'follow')}, 'close': ('low', .84, .50, .375), 'panel': ('low', .84, .50, .520)}
REACH = {**{p: .114 for p in PARTS}, 'close': .142, 'panel': .112}             # measured: his head takes 22-24 % of the height, 28-32 % in the one near moment
QUIET = ('line',)
LOUD_PARTS = tuple(p for p in PARTS if p not in QUIET)
NEEDS_WORD = ('close', 'count')
CENTRED = tuple(PARTS)
COVERED = ('panel',)                                                          # the picture may go down here: the panel hides what is above it
STEADY = ALONE = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, (), (), LOUD_PARTS
SOUNDS = {'close': 'loud', 'count': 'loud', 'bars': 'draw', 'panel': 'cover', 'card': 'picture', 'follow': 'picture'}
WHITE, HOT = dict(font='bold', track=-.055), dict(font='bold', track=-.055, fill='blaze'); GLOW = dict(aura=(1, .34, .02), aura_by=.55)
EDITING = set('timeline video music sound audio edit editing cut cuts clip clips render reel reels track footage voice gaana awaaz podcast'.split())
FOLLOW = set('follow subscribe like comment save share link'.split())
CALM_CAMERA = 6.0                                                              # seconds between two near moments


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins."""
    count = len(lines); shown = [bool(w.get('pictures')) for w in wishes]; begin = [w['words'][0][1] if w.get('words') else 1.2 * i for i, w in enumerate(wishes)]; result, near, seen = [], -9, -9
    for i, words in enumerate(lines):
        last = result[-1][0] if result else ''; has = keys[i] is not None and len(plain(words[keys[i]])) >= 3; own = {plain(w) for w in words}; long = (begin[i + 1] if i + 1 < count else begin[i] + 2) - begin[i]
        if shown[i]: part = 'card' if any(v.get('logo') for v in wishes[i]['pictures']) else 'panel'
        elif steps(words): part = 'count'
        elif own & FOLLOW and i >= count - 2: part = 'follow'
        elif own & EDITING and begin[i] - seen >= 6.0 and long > .8 and i: part = 'bars' if any(p == 'panel' for p, _ in result) and sum(p == 'bars' for p, _ in result) <= sum(p == 'panel' for p, _ in result) else 'panel'
        elif props.thing(words) and begin[i] - seen >= 6.0 and long > .8 and i: part = 'panel'
        elif has and feels[i] and begin[i] - near >= CALM_CAMERA and i: part = 'close'
        else: part = 'line'
        part = wishes[i].get('part') or part
        if part in ('panel', 'bars', 'card', 'count'): seen = begin[i] + long
        if part == 'close': near = begin[i]
        result.append((part, True))
    return result


def rows_of(words, chief):
    """One to three rows: what leads up to the strong word, then the strong word and what follows it."""
    if len(words) == 1: return [words], [words[0] is chief]
    at = next((n for n, w in enumerate(words) if w is chief), None)
    if at is None or not at: cut = max(1, len(words) // 2) if sum(len(w[0]) + 1 for w in words) > 11 else len(words); return [v for v in (words[:cut], words[cut:]) if v], [chief is not None and not at and chief in words[:cut] and cut < len(words) or chief is not None and cut == len(words) and len(words) <= 2, False][:1 + (cut < len(words))]
    if sum(len(w[0]) + 1 for w in words) <= 9: return [words], [False]
    from .reading import rows as even
    lead = even(words[:at], 20, 2); return [*lead, words[at:]], [*[False] * len(lead), True]


def put(L, words, chief, y, middle=.48, room=.70, most=(.066, .094), low=.745):
    """The rows, close under each other; every word slips up from below right, and at the end the letters shrink away one after the other."""
    rows, hot = rows_of(words, chief); size = []; k = 1
    for n, row in enumerate(rows): em = (most[1] if hot[n] or n == len(rows) - 1 else most[0]) if len(rows) > 1 else most[1] * .92; size.append(min(em, room / (sum(s.width(w[0], **WHITE) for w in row) + .20 * (len(row) - 1))))
    high = sum(.90 * em for em in size) / L.ratio; k = min(1, (low - y) / high); done = []; order = 0
    for row, em, warm in zip(rows, size, hot):
        em *= k; wide = sum(s.width(w[0], **WHITE) for w in row) * em + .20 * em * (len(row) - 1); x = middle - wide / 2; y += (.80 if row is rows[0] else .97 if em < size[0] else .88) * em / L.ratio
        for w in row:
            style = HOT if warm and (w is chief or len(row) <= 2 or len(w[0]) > 3) else WHITE; own = s.width(w[0], **WHITE) * em; p = L.text(w, x + own / 2, y, em, .05, 'slip', **style); p.update(shade=.45, sound='thud' if w is chief else 'tick', **(GLOW if style is HOT else {})); p['shrink'] = max(w[1] + .34, L.until - .30 + .035 * order) if L.until - w[1] > .75 else None; done.append(p); x += own + .20 * em; order += 1
    return done, y


def stage(L, part, key, rest, tone, i, mates=()):
    words = L.words; big = [w for w in words if w not in rest]; chief = big[0] if big else None; low = max(L.chin + .030, .530); u = L.u(.04)
    if part == 'panel': L.add(dict(kind='simple_panel', start=max(0, L.start - .10), end=L.until, spot=(0, 0, -.2), files=[], thing='' if {plain(w[0]) for w in words} & EDITING else props.thing([w[0] for w in words]) or '', tracks=2, behind=True, how='', sound='spin')); put(L, words, chief or max(words, key=lambda w: len(w[0])), max(L.chin + .022, .640), most=(.058, .080), low=.755); return
    if part == 'count' and steps([w[0] for w in words]):                          # a wish for tiles on a line without a number becomes a plain line
        many = steps([w[0] for w in words]); said = next((w for w in words if plain(w[0]) in NUMBER), words[0]); others = [w for w in words if w is not said]; em = .170; x = .200; wide = s.width(str(many), **WHITE) * em
        p = L.text((str(many), said[1], said[2]), x, low + .098, em, .06, 'slip', **HOT); p.update(shade=.45, sound='thud', **GLOW); p['shrink'] = None
        if others: rows = [others] if len(others) < 3 else [others[:len(others) // 2], others[len(others) // 2:]]; y = low + (.022 if len(rows) > 1 else .046)
        for n, row in enumerate(rows if others else ()):
            size = min(.080, .52 / (sum(s.width(w[0], **WHITE) for w in row) + .20 * (len(row) - 1))); at = x + wide / 2 + .030; y += .85 * size / L.ratio
            for w in row: own = s.width(w[0], **WHITE) * size; q = L.text(w, at + own / 2, y, size, .05, 'slip', **WHITE); q.update(shade=.45, sound='tick'); at += own + .20 * size
        for n, (px, py, wide) in enumerate(((.115, .485, .125), (.835, .520, .110), (.800, .395, .088), (.150, .350, .080), (.870, .275, .070), (.110, .240, .062))[:many]): L.add(dict(kind='simple_tile', start=max(0, L.start + .12 * n), end=L.until, spot=L.at(px, py, .05 - .02 * n), size=wide * L.u(.05 - .02 * n), number=n + 1, behind=False, how='', sound='pop'))
        return
    if part in ('card', 'follow'):
        file = '' if part == 'follow' else props.thing([w[0] for w in words]) or ''; y = put(L, words, chief or max(words, key=lambda w: len(w[0])), low, most=(.052, .072), low=min(.70, low + .078))[1]; at = next((w[1] for w in words if plain(w[0]) in FOLLOW), words[0][1])
        L.add(dict(kind='simple_card', start=L.start, end=L.until, spot=L.at(.48, y + .022 + .066, .04), box=(.70 * u, .225 * u), file=file, press=min(L.until - .25, at + .55) if part == 'follow' else None, behind=False, how='', sound='pop')); return
    if part == 'bars': y = put(L, words, chief or max(words, key=lambda w: len(w[0])), low, low=low + .100)[1]; L.add(dict(kind='simple_bars', start=max(0, L.start - .05), end=L.until, spot=L.at(.48, max(y + .055, low + .150), .05), box=(.80 * u, .150 * u), seed=i, behind=False, how='', sound='spin')); return
    put(L, words, chief, low, low=min(.745, low + .125))


def finish(scene, clips, end):
    """One shot: nothing is cut. It opens near him; the panels take the pictures that belong to their lines and stay while the next short line is said."""
    pieces, keys = scene['pieces'], scene['keys']; scene.update(grade='simple', push=0, arrive=.42, bad=[], flash=[], haze=[], green=[]); keys[:] = [(at, view, not n) for n, (at, view, _) in enumerate(keys)]; count = 0
    for panel in sorted((p for p in pieces if p['kind'] in ('simple_panel', 'simple_card')), key=lambda p: p['start']):
        group = [p for p in pieces if p['kind'] == 'card' and panel['start'] - .1 <= p['start'] < panel['end']]; pieces[:] = [p for p in pieces if not any(p is g for g in group)]
        if panel['kind'] == 'simple_card': panel['file'] = group[0]['file'] if group else panel['file']; continue
        panel['files'] = frames(group[0]['file']) if group and str(group[0]['file']).lower().endswith(VIDEO) else [p['file'] for p in group][:1]; count += 1; panel['tracks'] = min(5, 1 + count)          # the timeline grows from one time to the next


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
