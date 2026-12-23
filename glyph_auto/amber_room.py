"""Amber Studio, laid out like its reel: short phrases as they are spoken; two to four big designs gather
round the speaker in one scene and stay; the camera starts near him and draws back while they arrive; then a hard cut. Only white, ice, gold and orange.
Everything of a scene is laid out on the whole filmed picture, then the camera frames what has just been said: never wider than filmed."""
import math
from . import reading, space as s
from .amber import BOTTOM, EDGE, LEFT, RIGHT, SOUNDS, TOP, WALL, Stage, curve
from .faceguard import during, head, typical

# scenes in the order of the reel; every name is one spoken phrase
SCENES = (('hero', 'swing'), ('halo', 'block', 'swing'), ('side', 'pair', 'smile', 'smile'), ('tilt',), ('halo', 'ribbon', 'ellipse'), ('tiny', 'wave', 'grow'), ('cone', 'swing'), ('ribbon', 'swing', 'wave'), ('stack',))
KEYED = ('hero', 'wave', 'cone', 'grow', 'side', 'pair', 'block', 'ellipse')
BEHIND, DEEP = ('hero', 'wave', 'cone', 'side'), ('hero', 'wave', 'grow')
NEAR = {'hero': 1.0, 'halo': 1.34, 'tiny': 1.34, 'block': 1.20, 'side': 1.24, 'pair': 1.14, 'tilt': 1.24, 'ribbon': 1.16, 'ellipse': 1.08, 'cone': 1.10, 'wave': 1.08, 'grow': 1.08, 'swing': 1.0, 'smile': 1.0, 'stack': 1.10}
JOIN = ('swing', 'stack', 'tilt')                                   # a quick phrase may be continued on the same design by the next one
FLOW, STAY = .085, 1.15                                                        # the words of a phrase follow each other this fast; the last design of a scene stands at least this long


def plan(lines, usable, begins, wishes, last):
    """[(part, starts a scene)]: the scenes of the reel, put over his phrases so that a design that needs a strong word gets one and nothing is cut away too soon."""
    n = len(lines); free = lambda i: not (wishes[i].get('part') or 'scene' in wishes[i]); begin = [*begins, last]
    if not any(free(i) for i in range(n)): return [(wishes[i].get('part') or 'swing', bool(wishes[i].get('scene')) or not i) for i in range(n)]
    pictured = lambda i: any(not v.get('logo') for v in wishes[i].get('pictures', ()))
    def bad(part, i, at):
        words = lines[i]; cost = 0
        if part in KEYED: cost += 2.5 * (part == 'block' and (usable[i] if usable[i] is not None else words.index(max(words, key=len))) != len(words) - 1) + (1.6 if part in ('side', 'pair', 'block') and max(map(len, words)) > 3 else 6) if usable[i] is None else 0 + (max(0, 7 - len(words[usable[i]])) * .8 if part in ('hero', 'wave') else 0)          # his head hides the middle of a short word
        if part == 'wave' and i and any(v.get('logo') for v in wishes[i - 1].get('pictures', ())): cost += 4
        if part in ('smile', 'tilt', 'swing', 'halo') and len(words) < 2: cost += 1.5
        if part in ('swing', 'halo') and len(' '.join(words)) > 24: cost += 1
        if pictured(i): cost += 0 if part in ('halo', 'tiny') else 9             # a picture stands on his chest: the phrase goes over the hair or beside him
        if wishes[i].get('part'): cost += 0 if part == wishes[i]['part'] else 30
        if wishes[i].get('scene') is not None: cost += 0 if bool(wishes[i]['scene']) == (at == 0) else 30
        return cost
    states = [dict() for _ in range(n + 1)]; states[0][(-1, (0,) * len(SCENES))] = (0, None, ())
    for i in range(n):
        for (one, used), (cost, *_rest) in sorted(states[i].items(), key=lambda v: v[1][0])[:160]:          # the most promising ways so far
            for k, scene in enumerate([('stack',), *SCENES] if not i else SCENES):
                k = k - 1 if not i else k; opening = not i and k == -1
                if opening: k = 8
                for many in range(1, len(scene) + 1):
                    for more in (0, 1):
                        j = i + many + more
                        if j > n or more and (scene[many - 1] not in JOIN or opening): continue
                        parts = [*scene[:many], *([scene[many - 1]] if more else [])]; total = cost + sum(bad(p, i + a, a) for a, p in enumerate(parts))
                        if any(pictured(i + a) for a in range(len(parts) - 1)) and any(p in ('swing', 'smile', 'ribbon', 'ellipse', 'grow', 'stack', 'pair') for a, p in enumerate(parts) if any(pictured(i + b) for b in range(a))): total += 9
                        if more and len(lines[j - 1]) + len(lines[j - 2]) > 6: total += 3
                        if more and scene[many - 1] == 'swing' and len(' '.join(lines[j - 2] + lines[j - 1])) > 22: total += 5          # one curve with so many letters would be small
                        stay = begin[j] - begin[j - 1 - more]; total += 5 * max(0, STAY - stay) * (not opening) + .8 * max(0, begin[j] - begin[i] - 4.2) + .5 * more
                        total += (3 if k == one else 0) + (0 if k == 8 else 1.5 * used[k]) + (0 if one < 0 or k == (0 if one == 8 else one + 1) % 8 else 1.0) + (1.2 if many == 1 and len(scene) > 1 else 0) + (.5 if many < len(scene) else 0)
                        if k == 8 and not opening: total += -4 if j == n else 6          # the growing stack opens and closes the reel
                        if opening: total -= 4
                        key = (k, tuple(v + (a == k) for a, v in enumerate(used)))
                        if key not in states[j] or total < states[j][key][0]: states[j][key] = (total, (i, (one, used)), parts)
    at = n; key = min(states[n], key=lambda v: states[n][v][0]); done = []
    while at:
        _, back, parts = states[at][key]; done = [(p, a == 0) for a, p in enumerate(parts)] + done; at, key = back
    return [(wishes[i].get('part') or p, new) for i, (p, new) in enumerate(done)]


class Room(Stage):
    """One phrase, laid out on the whole filmed picture."""
    def __init__(self, track, ratio, words, until, start=None):
        self.words, self.ratio, self.until, self.start = words, ratio, until, words[0][1]; boxes = during(track, words[0][1] - .1, words[-1][2] + .3) if track else []
        cx, cy, rx, ry = head(typical(boxes)) if boxes else (.5, .30, .14, .12); self.head = (cx, cy * ratio, rx, ry * ratio); self.pieces = []; self.look_from((1, .5, ratio / 2))

    def steps(self, words, x, y, em, wide, z=.05, lean=.30):
        """Tiny words like stairs, each a little further to the right."""
        if not words: return y
        long = [s.width(w[0], 'thin', -.06) for w in words]; push = [lean * n for n in range(len(words))]; em = min(em, wide / max(a + b for a, b in zip(long, push)))
        for n, (w, v, p) in enumerate(zip(words, long, push)): self.text(w, x + (p + v / 2) * em, y + n * .84 * em / self.ratio, em, z, font='thin', track=-.06, glow=.42)
        return y + (len(words) - 1) * .84 * em / self.ratio

    def fly(self, words, y, low, first, z=.10, grow=1.16, wide=.90, shift=0, key=None):
        """Heavy white words out of the camera, one under the other, each larger and over the last."""
        sizes = [min(first * grow ** n, wide / s.width(w[0], 'bold', -.055)) for n, w in enumerate(words)]; r = self.ratio; tall = sum(.70 * v for v in sizes); k = min(1, (low - y) * r / tall)
        for n, (w, v) in enumerate(zip(words, sizes)):
            em = v * k; y += .70 * em / r; half = s.width(w[0], 'bold', -.055) * em / 2; side = shift * (-1 if n % 2 == 0 else 1); x = min(RIGHT - half, max(LEFT + half, .5 + side))
            self.text(w, x, y, em, z + .035 * n, 'fly', track=-.055, glow=.30, fill='orange' if w is key and len(words) > 1 else 'white')['off'] = True


def rows_of(words):
    """Two rows, about equally long."""
    if len(words) < 2: return [words]
    long = [len(w[0]) + 1 for w in words]; cut = min(range(1, len(words)), key=lambda n: abs(sum(long[:n]) - .85 * sum(long[n:]))); return [words[:cut], words[cut:]]


def lay(L, part, key, mates, before, following, opening=False):
    """Put one phrase into the room. mates: the parts of its scene; before: the parts already there; following: when the next phrase of the scene starts, or None."""
    words, r = L.words, L.ratio; big = words[key] if key is not None else max(words, key=lambda w: len(w[0])); at = words.index(big); first, after = words[:at], words[at + 1:]; rest = first + after
    wall = max(.24, L.x - L.rx - .02 - LEFT); chest = min(.60, L.chin + .015)
    if part == 'stack':
        L.fly(words, chest + .005 if not opening else chest, BOTTOM, .15, shift=0 if len(words) < 3 else .03, key=big if key is not None else None)
    elif part == 'ribbon':                                                     # three heavy words dive out of the camera; a yellow band runs under them
        if 'halo' not in mates:
            a, b, c, d = L.at(-.06, chest - .02, .02), L.at(.22, chest, .02), L.at(.30, .80, .02), L.at(.34, 1.05, .02); L.add(s.line_of(curve([a[:2], b[:2], c[:2], d[:2]]), L.start - .02, L.until, z=.02, wide=.085, grow=.8, fill=(.985, .70, .10), profile='ribbon'))
        L.fly(words, chest, BOTTOM, .15, z=.14, grow=1.2, shift=.02, key=big if key is not None else None)
    elif part == 'hero':
        top = max(TOP + .055, min(L.crown - .02, .30)); low = min(.72, max(top + .30, L.chin + .17)); z = -.10
        piece, y = L.gold([big], WALL + .015, top, 1 - 2 * WALL - .03, low - top, z, 'grow', 'gold', align=-1, behind=True, shine=True); L.add(dict(kind='ring', word=piece, start=big[1], end=L.until, spot=(0, 0, z), ring=(*L.at(L.x, L.y - .02, z)[:2], 1.6 * L.head[2]), behind=True))
        a, b = L.at(WALL - .006, top - .012, z - .001), L.at(1 - WALL + .006, y + .014, z - .001); L.add(dict(kind='frame', start=big[1], end=L.until, spot=(0, 0, z - .001), box=(*a[:2], *b[:2]), behind=True))
        if rest: L.row(rest, WALL + .03, 1 - WALL - .03, top - .020, .074, z, spread=True)
    elif part == 'swing':
        under = any(p in before for p in ('block', 'cone')); size, radius, x, middle = (.118, .56, .40, 24) if under else (.150, .435, .475, 34); text = ' '.join(w[0] for w in words); total = s.width(text, 'bold', -.045) + .2 * (len(words) - 1); most = 1.60 if under else 2.70; size = min(size, most * radius / total)
        if under:                                                              # both ends stay inside the frame
            x, inside = .40, lambda m, em: x + radius * math.sin(math.radians(m) - .5 * total * em / radius) >= LEFT + .045 and x + radius * math.sin(min(math.pi / 2, math.radians(m) + .5 * total * em / radius)) <= RIGHT - .045
            while not any(inside(m, size) for m in range(24, -7, -2)): size *= .96
            middle = next(m for m in range(24, -7, -2) if inside(m, size))
        y = BOTTOM - .012 - radius / r; fills = {at: 'orange'} if rest and key is not None else {}
        if not before: x, middle = .5, 0                                        # alone it stands round the middle
        L.circle(words, x, y, radius, middle, size, .10, fills=fills, glow=.80)
        if under or not before:
            c = L.at(x, y, .09); q = (radius + .040) * L.u(.09); L.add(s.line_of([(c[0] + q * math.sin(math.radians(v)), c[1] + q * math.cos(math.radians(v))) for v in range(100, -75, -5)], L.start + .25, L.until, z=.09, wide=.020, grow=.80, fill=(1, .62, .12), glow=.9, gone=.60, profile='comet'))
    elif part == 'halo':
        radius = max(L.rx * 1.42, L.ry * r * 1.14); text = ' '.join(w[0] for w in words); size = min(.082, 2.5 * radius / (s.width(text, 'bold', -.045) + .2 * len(words))); radius = min(radius, max(.10, (L.y - TOP + .012) * r - .75 * size))
        L.circle(words, L.x, L.y, radius, 0, size, -.02, under=False, how='flip', fills={at: 'orange'}, glow=.36)
    elif part == 'tiny':
        n = 'wave' in mates; L.steps(words, LEFT + .03, max(TOP + .06, L.crown + .035), .098, wall - .02)
    elif part == 'side':
        z = -.08; top = max(TOP + .012, L.crown + .012); _, foot = L.gold([big], LEFT, top, wall + .02, .15, z, 'slide', 'gold', align=-1, behind=True); em = .090
        L.steps(rest, LEFT + .05, foot + .85 * em / r, em, wall - .05)
    elif part == 'pair':
        x0 = .53; em = min(.110, .36 / max(.3, s.width(' '.join(w[0] for w in rest) or 'a', 'bold', -.045))); y = chest + .62 * em / r if rest else chest - .01; low = 'smile' in mates
        if rest: L.text((' '.join(w[0] for w in rest), rest[0][1]), RIGHT - .01, y, em, .06, 'box', fill='ice' if not low else 'white', align=1, glow=.45)
        L.gold([big], x0, y + .012, RIGHT - x0, .105 if low else .16, .08, 'grow', 'gold', align=-1, shine=True)
    elif part == 'smile':
        again = 'smile' in before; rows = [words] if again or mates.count('smile') > 1 else rows_of(words); radius = .85 if 'pair' in before else .60
        if not again: a, b = L.at(-.12, L.chin + .045, -.05), L.at(1.12, L.chin + .045, -.05); L.add(dict(kind='strip', start=L.start - .02, end=L.until, spot=(0, 0, -.05), band=(a[0], b[0], a[1], .15 * L.u(-.05)), behind=True))
        for n, row in enumerate(rows):
            n += again; text = ' '.join(w[0] for w in row); size = min(((.112 if 'pair' in before else .125), .150)[min(n, 1)], .84 / (s.width(text, 'bold', -.045) + .2 * (len(row) - 1))); low = (BOTTOM - .012) - (0 if n or len(rows) == 1 and not mates.count('smile') > 1 else .088 * 1)
            L.circle(row, .5, low - radius / r, radius, 0, size, .10 + .04 * n, how='orbit', glow=.50)
    elif part == 'tilt':                                                       # curves that lie down like a floor, out of the camera
        rows = reading.rows(words, 1, 3) if len(words) > 2 else rows_of(words); room = (BOTTOM - .01 - chest) * r; radius = .50; size = [min(.165 + .012 * n, .80 / (s.width(' '.join(w[0] for w in row), 'bold', -.045) + .2 * (len(row) - 1))) for n, row in enumerate(rows)]; k = min(1, room / (.80 * sum(size) + .06)); y = chest
        for n, (row, em) in enumerate(zip(rows, size)): em *= k; y += .80 * em / r; L.circle(row, .5, y + .03 - radius / r, radius, 0, em, .10 + .04 * n, how='orbit', turn=(-26, 0, 0), glow=.5)
    elif part == 'block':
        y = max(TOP + .02, L.crown + .03) if first else L.y; wide = min(.44, wall + .06); z = .08; em = min(.215, wide / max(s.width(w[0], 'tall', -.02) for w in first)) if first else 0; push = (0, .22, .06)
        for n, w in enumerate(first[-3:] if len(first) < 4 else first):
            y += (.98 if n else .86) * em * 1.35 * .80 / r; half = s.width(w[0], 'tall', -.02) * em; L.text(w, min(LEFT + push[n % 3] * wide, LEFT + wide - half) if half < wide else LEFT, y, em, z + .03 * n, 'fly', font='tall', tall=1.35, track=-.02, align=-1)
        half = min(.135, wide * .36); c = L.at(LEFT + .03 + half, y + .018 + half / r, z + .1); far = L.at(max(min(RIGHT - 1.2 * half, .80), .5 + 1.2 * half), max(TOP + 1.3 * half / r, L.chin - .005), z + .1); roll = following + .30 - big[1] if following else 0
        L.add(dict(kind='plate', text=big[0], start=big[1], end=L.until, spot=c, size=half * L.u(z + .1), roll=roll if roll and L.until - big[1] - roll > .4 else 0, to=far[:2], behind=False, point=1.2, arc=-.30))
        L.steps(after, LEFT + .05, y + .018 + 2 * half / r + .050, .080, wide - .06, z)
    elif part == 'wave':
        top = max(TOP + .012, L.crown - .025); _, foot = L.gold([big], .5, top, 1 - 2 * WALL, .17, -.06, 'wave', 'gold', behind=True); right = 'tiny' in before
        if right: x = min(.80, L.x + L.rx + .02); L.steps(rest, x, foot + .040, .080, RIGHT - x)
        else: L.steps(rest, LEFT + .05, foot + .045, .090, wall - .05)
        if right:
            for p in before['tiny']: p['spot'] = (p['spot'][0], p['spot'][1] + max(0, (foot + .045 - max(TOP + .06, L.crown + .035)) * r), p['spot'][2])
    elif part == 'cone':
        z = -.06; top = max(TOP + .02, L.crown - .005); piece, y = L.gold([big], LEFT, top, min(.46, wall), .13, z, 'wave', 'gold', align=-1, behind=True); wide = s.width(piece['text'], 'tall', .022) * piece['size'] / L.u(z); x = LEFT + wide + .012; mid = (top + y) / 2 + .02
        up, down, a = L.at(1.10, mid - .150, z), L.at(1.10, mid + .110, z), L.at(x, mid, z); begin = rest[0][1] - .1 if rest and rest[0][1] > big[1] else big[1] + .25
        L.add(dict(kind='cone', start=begin, end=L.until, spot=(0, 0, z), corners=(a[:2], up[:2], down[:2]), dot=.021 * L.u(z), behind=True)); L.steps(rest, LEFT + .04, y + .050, .090, wall - .05)
    elif part == 'grow':
        top = max(chest + (.050 if first else .02), (box_of(before['tiny'], (1, .5, r / 2), r)[3] + .015 + (.045 if first else 0)) if 'tiny' in before else 0); high = min(.155, BOTTOM - top - (.045 if after else .01)); _, y = L.gold([big], .5, top, 1 - 2 * EDGE + .05, high, .08, 'letters', 'gold'); L.row(first, EDGE, 1 - EDGE, top - .014, .078, .08, spread=True); L.row(after, EDGE, 1 - EDGE, y + .042, .078, .08, middle=True)
    elif part == 'ellipse':
        z = .06; pts = curve([L.at(.03, L.y - .02, z)[:2], L.at(-.04, L.chin, z)[:2], L.at(.12, L.chin + .085, z)[:2], L.at(.50, L.chin + .185, z)[:2], L.at(1.08, L.chin + .32, z)[:2]])
        L.add(s.line_of(pts, L.start, L.until, z=z, wide=.032, grow=.55, fill=(.965, .53, .02), profile='ribbon')); em = L.fit(big[0], 'bold', .56, .24); L.text(big, .5, L.chin + .165, em, z + .04, 'fly', turn=(0, 0, 19), slant=14, glow=.45)
        L.row(first, .46, RIGHT - .03, L.chin + .035, .080, .06, middle=True); L.row(after, LEFT + .02, .80, min(BOTTOM - .01, L.chin + .30), .100, .06, middle=True)


def box_of(pieces, view, ratio):
    """What the settled words and plates of a phrase cover on the screen, seen from this view: (left, top, right, bottom), or None."""
    size = (900, round(900 * ratio)); xs, ys = [], []
    for p in pieces:
        if p['kind'] == 'word':
            for outline, spot, _ in s.letters_of(p)[0]:
                m = s._flat(*s._matrix(p, spot, s.move('', 1, 0, 1), view, size), view, size); b = outline.getBounds()
                if m: some = [m.mapXY(x, y) for x in (b.left(), b.right()) for y in (b.top(), b.bottom())]; xs += [q.x() / size[0] for q in some]; ys += [q.y() / size[1] for q in some]
        elif p['kind'] in ('plate', 'card'):
            half = p['size'] * (1 if p['kind'] == 'plate' else .5); tall = half * p.get('shape_', 1)
            for dx, dy in ((-half, -tall), (half, tall)): x, y = s.on_screen((p['spot'][0] + dx, p['spot'][1] + dy, p['spot'][2]), view, ratio); xs.append(x); ys.append(y)
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


def framed(L, near, behind, others=()):
    """The nearest view, up to `near`, in which this phrase and his face are inside the free part of the frame, what already stands in the scene is not cut, and nothing beside the filmed picture is seen."""
    r = L.ratio; flat = box_of(L.pieces, (1, .5, r / 2), r); cx, cy, rx, ry = L.head
    if not flat: return (1, .5, r / 2)
    x0, y0, x1, y1 = min(flat[0], cx - rx), min(flat[1] * r, cy - ry), max(flat[2], cx + rx), max(flat[3] * r, cy + .9 * ry); alone = abs((flat[0] + flat[2]) / 2 - .5) < .05; zoom = near
    while zoom > 1.005:
        half, tall = .5 / zoom, .5 * r / zoom; px = min(1 - half, max(half, .5 if alone else (x0 + x1) / 2)); low, high = y1 - (BOTTOM - .5) * r / zoom, y0 + (.5 - TOP) * r / zoom; py = min(r - tall, max(tall, (low + high) / 2)); view = (zoom, px, py); now = box_of(L.pieces, view, r)
        more = box_of(others, view, r) if others else None
        if (not more or more[0] >= .015 and more[2] <= .985 and more[1] >= .08) and now and now[0] >= (LEFT if not behind else .02) - .002 and now[2] <= (RIGHT if not behind else .98) + .002 and now[1] >= TOP - .02 and now[3] <= BOTTOM + .012: return view
        zoom -= .02
    return (1, .5, r / 2)


def build(edit, touches=lambda a, b: {}):
    """The whole reel as one scene description for space.frame, and one plain clip per line for sounds and checks."""
    from . import amber, cards, mixing
    from .captions import Word
    from .meaning import marks, reason
    from .scenes import Options, _english_words, score
    cards.dress(edit); accent = mixing.EDITS['amber'].get('accent') or '#FFB52E'; rim = tuple(int(accent[n:n + 2], 16) / 255 for n in (1, 3, 5)); ctx = edit['context']; ratio = ctx['height'] / ctx['width']; fps = float(amber.eval_fps(ctx['fps'])); lines, keys, usable = [], [], []; wishes = edit['lines']
    for line in wishes:
        begin = line['words'][0][1]; words = [(str(t).strip(), min(a, begin + FLOW * n) if n else a, b) for n, (t, a, b) in enumerate(line['words'])]; lines.append(words); worth = [score(Word(*w), 0, Options()) + (.9 if w[0].lower() in _english_words() else 0) for w in words]          # in Hinglish the English word carries the idea
        key = line['key'] if isinstance(line.get('key'), int) else worth.index(max(worth)) if max(worth) >= .5 else None; keys.append(key); usable.append(key if key is not None and 3 <= len(words[key][0]) <= 12 else None)
    guessed = marks([[w[0] for w in line] for line in lines]); feels = [wish.get('feel', guess) for wish, guess in zip(wishes, guessed)]; begins = [line[0][1] for line in lines]; finish = lines[-1][-1][2] + .7
    chosen = plan([[w[0] for w in line] for line in lines], usable, begins, wishes, finish)
    if len(lines) > 1 and chosen[0][0] == 'stack' and chosen[1][1]:             # a quick opening is all there at once, and the next scene waits a moment for it: it must be read
        lines[0] = [(w, min(a, begins[0] + .04 * n), b) for n, (w, a, b) in enumerate(lines[0])]; wait = min(.16, max(0, begins[0] + .84 - begins[1])); lines[1] = [(w, max(a, begins[1] + wait + .05 * n) if wait else a, max(b, begins[1] + wait + .05 * n + .05)) for n, (w, a, b) in enumerate(lines[1])]; begins[1] = lines[1][0][1]
    scene = dict(pieces=[], keys=[], rack=[], bad=[], flash=[], ratio=ratio, room=s.ROOM, focus=.10, mirror=False); clips = []; there = {}; lit = -9
    for i, (line, wish) in enumerate(zip(lines, wishes)):
        part, new = chosen[i]; start = max(n for n in range(i + 1) if chosen[n][1]); after = next((n for n in range(i + 1, len(lines)) if chosen[n][1]), None); until = begins[after] - .03 if after is not None else finish; mates = [chosen[n][0] for n in range(start, after if after is not None else len(lines))]; more = not new and part in JOIN and chosen[i - 1][0] == part
        if after is not None and begins[after] - lines[after - 1][-1][2] > 1.6: until = lines[after - 1][-1][2] + 1.1
        if new: there = {}
        if part == 'ribbon' and i + 1 < len(lines) and not chosen[i + 1][1] and chosen[i + 1][0] != 'ribbon': until = begins[i + 1] + .10          # the camera dives on, past these words
        following = begins[i + 1] if i + 1 < len(lines) and not chosen[i + 1][1] else None
        if more:                                                               # the same curve or stack goes on: laid out again with both phrases, the first words stay where they come
            old = there[part]; joined = [*lines[i - 1], *line]; scene['pieces'] = [p for p in scene['pieces'] if not any(p is q for q in old)]; there.pop(part); L = Room(edit.get('track') or [], ratio, joined, until); lay(L, part, None, mates, there, following, i == 1)
            for p in L.pieces:
                if p['kind'] == 'word' and part in ('swing', 'tilt') and p['text'] in [w[0] for w in line] and p is not next((q for q in L.pieces if q['kind'] == 'word' and q['text'] == p['text'] and p['text'] in [w[0] for w in lines[i - 1]]), None): p['start'] = begins[i]; p['how'] = 'glide'
        else:
            span = wish.get('span', 1); said = line
            if span > 1 and keys[i] is not None and part in KEYED: some = line[keys[i]:keys[i] + span]; said = [*line[:keys[i]], (' '.join(w[0] for w in some), some[0][1], some[-1][2]), *line[keys[i] + span:]]          # two words as the big one
            L = Room(edit.get('track') or [], ratio, said, until); lay(L, part, keys[i], mates, there, following, not i)
        for picture in wish.get('pictures', ()):
            logo = bool(picture.get('logo')); shape = amber.card_shape(picture['file']); wide = min(picture.get('size', .74 if not logo else .30), 1 - 2 * LEFT); beside = logo and 'x' not in picture and 1 - L.x - L.rx > .20
            if beside: wide = min(wide, RIGHT - L.x - L.rx + .05)
            wide = min(wide, (BOTTOM - L.chin - .03) * ratio / shape) if not beside else wide; high = wide * shape / ratio; x, y = picture.get('x', RIGHT - wide / 2 if beside else .5), picture.get('y', max(TOP + high / 2, L.y + .02 + high / 2) if beside else L.chin + .035 + high / 2)
            L.add(dict(kind='card', file=picture['file'], start=line[0][1] + picture.get('delay', .05), end=until, spot=L.at(x, y, .10), size=wide * L.u(.10), turn=(0, 0, picture.get('turn', 0)), behind=False, shape_=shape, rim=rim if not logo and cards.opaque(picture['file']) else None))
        others = [p for some in there.values() for p in some if p['end'] > begins[i] + .3]; view = framed(L, NEAR[part] if edit.get('camera', True) else 1, part in BEHIND, others)
        if not new and view[0] > scene['keys'][-1][1][0]: view = scene['keys'][-1][1] if scene['keys'][-1][1][0] <= 1.005 else framed(L, scene['keys'][-1][1][0], part in BEHIND, others)          # inside a scene the camera only draws back
        there[part] = L.pieces if part not in there else there[part] + L.pieces; scene['pieces'] += L.pieces; scene['keys'].append((max(0, begins[i] - (.03 if new else .10)), view, new and i > 0))
        if not i and part == 'stack': scene['rack'].append((begins[0], until))
        if new and i and (wish.get('opening') == 'flash' or chosen[i - 1][0] == 'tilt' and begins[i] - lit > 8): scene['flash'].append(begins[i] - .03); lit = begins[i]
        at = round(begins[i] * fps); key = keys[i]; clips.append({'line': i, 'part': part, 'feel': feels[i], 'why': reason([w[0] for w in line])[2] if feels[i] else '', 'sound': SOUNDS.get(part), 'shape': part, 'place': 'behind' if part in BEHIND else 'front', 'opens': new, 'text': ' '.join(w[0] for w in line), 'hero': line[key][0] if key is not None else '', 'loud': part in ('hero', 'wave', 'grow', 'cone'),
            'scene_id': f'scene_{i + 1:04d}', 'caption_id': f'scene_{i + 1:04d}_r1', 'row': 0, 'shot': part, 'start_frame': at + ctx['timeline_start'], 'end_frame': max(at + 2, round(until * fps)) + ctx['timeline_start'], 'scene': {'behind': part in BEHIND, 'length': 1, 'elements': [{'hero_index': 0, 'word_frames': [[round(line[key or 0][1] * fps) - at, round(line[key or 0][2] * fps) - at]]}], 'effect': {'opening': 'flash'} if wish.get('opening') else {}}})
    amber.rescue(scene, edit, lines); scene['own'] = edit.get('grade') != 'style'; scene['lit'] = []; amber.small_sounds(scene, clips, fps); return scene, clips
