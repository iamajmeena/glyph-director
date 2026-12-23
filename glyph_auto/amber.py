"""Amber Studio: how its one reel is built, line by line. Decides which piece every line becomes, where it
stands in the room and how the camera looks at it. Drawing is in space.py. Everything is measured from the speaker's head, so it fits any footage."""
import math
from . import space as s
from .faceguard import during, head, typical

# part: (which place it takes, zoom, where the head goes on the screen)
PARTS = {'stack': ('low', .84, .52, .40), 'hero': ('top', .78, .50, .51), 'swing': ('low', .78, .46, .43), 'halo': ('top', .98, .50, .40), 'block': ('side', .84, .72, .42), 'tiny': ('side', .92, .68, .42),
         'side': ('side', .84, .70, .42), 'pair': ('side', .84, .70, .42), 'smile': ('low', .88, .50, .37), 'tilt': ('low', .98, .52, .36), 'wave': ('top', .78, .52, .50), 'cone': ('top', .78, .50, .53), 'grow': ('low', .90, .50, .36),
         'ellipse': ('low', .86, .56, .39), 'ribbon': ('low', .80, .58, .40)}
NEEDS_WORD = ('hero', 'wave', 'cone', 'grow', 'side', 'pair', 'block', 'ellipse')
TONES, DEEP, BEHIND, LOUD = {'bad': 'red', '': 'gold'}, ('hero', 'wave', 'grow'), ('hero', 'wave', 'cone'), ('hero', 'wave', 'grow', 'cone')
SOUNDS = {'hero': 'back', 'wave': 'roll', 'cone': 'dots', 'ribbon': 'draw', 'ellipse': 'draw', 'block': 'prop', 'grow': 'loud', 'pair': 'loud'}   # see sounds.ROLES; bad news gets the deep dive
LEFT, RIGHT, TOP, BOTTOM = .045, .955, .140, .750                        # the same edge left and right: Instagram's buttons never push words aside (owner, 23 Dec 2026)
EDGE = .135                                                              # words that stand in the middle keep this much on BOTH sides: smaller, never pushed aside or tilted because of the free part
WALL = .045                                                               # huge words BEHIND the speaker are scenery: they run almost from edge to edge (the owner: a wide side margin squeezes them)
CENTRED = ('stack', 'hero', 'swing', 'halo', 'smile', 'tilt', 'wave', 'grow', 'ellipse')


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins."""
    order = ['stack', '|', 'hero', 'swing', '|', 'halo', 'block', '|', 'tiny', 'side', 'smile', '|', 'tilt', '|', 'halo', 'ellipse', '|', 'cone', '|', 'tiny', 'wave', 'grow', '|', 'ribbon', '|', 'hero', 'swing', '|', 'pair', 'smile', '|', 'wave', 'ellipse', '|']
    result, at, fresh, taken, recent = [], 0, True, set(), []
    for i, words in enumerate(lines):
        while order[at % len(order)] == '|': fresh = True; at += 1
        part, count = order[at % len(order)], len(words); has = keys[i] is not None and 3 <= len(words[keys[i]]) <= 12
        if feels[i] and has and part not in ('hero', 'wave', 'grow', 'cone'): part = next(p for p in ('hero', 'wave', 'grow') if p not in recent[-2:])
        if part in NEEDS_WORD and not has: part = next(p for p in ('tilt', 'smile', 'ribbon', 'tiny', 'swing', 'halo') if p not in recent[-3:] and not (p in ('smile', 'tilt') and count < 2))
        if part == 'cone' and count < 3: part = 'wave'
        if part in ('smile', 'tilt') and count < 2: part = 'swing'
        if part in recent[-1:]: part = next(p for p in ('swing', 'tiny', 'halo', 'ribbon') if p not in recent[-2:])
        if has and part in ('side', 'pair', 'tiny', 'block') and any(not v.get('logo') for v in wishes[i].get('pictures', ())): part = 'hero' if recent[-1:] != ['hero'] else 'wave'          # words beside him would end under the picture
        part = wishes[i].get('part') or part; zone = {PARTS[part][0]} | ({'side'} if part == 'hero' or part == 'wave' and count > 1 else set()); new = wishes[i].get('scene', fresh) or not i or bool(zone & taken) or part in ('smile', 'tilt') and 'side' in taken          # curved rows would run through the words beside him
        taken = zone if new else taken | zone; result.append((part, bool(new))); recent.append(part); fresh = False; at += 1
    return result


HEADROOM = .18                                                                # a huge word behind his head needs a little wall over him: the picture moves this far down at most (share of the width), a plain dark strip comes in above


class Stage:
    """One line: its words, its view and helpers that think in shares of the frame."""
    def __init__(self, track, ratio, words, part, until, touches, camera, held=None, parts=PARTS, centred=CENTRED, wall=None, nearer=1.14, exact=0, filmed=False, reach=0, far=0, above=0):
        self.words, self.ratio, self.until, self.start = words, ratio, until, words[0][1]
        boxes = during(track, words[0][1] - .1, words[-1][2] + .3) if track else []; cx, cy, rx, ry = head(typical(boxes)) if boxes else (.5, .30, .14, .12)
        self.head = (cx, cy * ratio, rx, ry * ratio); zone, zoom, sx, sy = parts[part]; zoom = max(1, zoom); room = dict(left=0, right=0, top=above, bottom=0)          # the owner: never further away than the video was filmed. A wider view would need a wall that was never there
        size = 2 * self.head[3] * zoom / ratio                             # a speaker who fills the frame is seen from further away, a small one from nearer
        zoom = min(1.6, max(.76, zoom * min(1.5, max(.86, .245 / size)) if size < .2 or size > .32 else zoom)); free = {k: (0 if touches.get(k) else room[k]) for k in ('left', 'right')}; zoom = max(zoom, 1 / (1 + free['left'] + free['right']))
        if camera and held is None and part in centred:                                         # he sits off the middle of the footage and one side ends there: go a little nearer, so that he comes to the middle
            for off, side in ((1 - cx, 'right'), (cx, 'left')): zoom = max(zoom, min(nearer, .47 / max(.2, off + free[side])))
        if exact and camera: zoom = min(2.4, max(1, exact * ratio / self.head[3])); sx = .43 - rx * zoom if part == 'close' else sx; held = None          # a close-up: his head at the left edge or in the middle, the camera may slide
        if reach and far: reach *= max(1, self.head[3] / ratio / far)           # near and far keep their distance to each other: the farthest view of the style is the whole filmed picture
        if reach and camera: zoom = min(1.6, max(1, 1 / (1 + free['left'] + free['right']), reach * ratio / self.head[3], min(1.06, max(.5 / max(.3, cx + free['left']), .5 / max(.3, 1 - cx + free['right'])))))          # a style whose camera really goes far out and close: his head gets this share of the frame's height, as far as the room reaches
        if wall is not None: zoom = min(zoom, wall[1])
        if camera and held is not None: zoom = max(zoom, min(1.2, .5 / max(.3, min(held + free['left'], 1 + free['right'] - held))))      # near enough that the picture still reaches both sides: otherwise the camera, and all words with it, would slide sideways
        half = .5 / zoom          # an arm that leaves the filmed picture must not end in the air
        px = cx - (sx - .5) / zoom if held is None else held; low, high = -free['left'] + half, 1 + free['right'] - half; px = (low + high) / 2 if low > high else min(high, max(low, px)); py = self.head[1] - (sy - .5) * ratio / zoom; tall = .5 * ratio / zoom; py = wall[0] + .35 * (py - wall[0]) if wall is not None else py          # a huge word stands behind him: the camera barely tilts, so that the word stays under the top of the screen. Inside a scene the camera only goes nearer, further, up and down: what stood in the middle stays there
        self.view = (zoom, px, min(ratio + room['bottom'] - tall, max(-room['top'] + tall, py))) if camera else (1, .5, ratio / 2)
        if filmed and camera:                                                  # the shot as it was filmed, a little nearer at most: never past the edge of the footage
            zoom = max(1, parts[part][1]); half, tall = .5 / zoom, .5 * ratio / zoom; self.view = (zoom, min(1 - half, max(half, cx)), min(ratio - tall, max(tall, self.head[1] - (sy - .5) * ratio / zoom)))
        x, y = s.on_screen((cx, self.head[1], 0), self.view, ratio); self.x, self.y, self.rx, self.ry = x, y, rx * zoom, self.head[3] * zoom / ratio
        self.crown, self.chin = self.y - 1.08 * self.ry, self.y + 1.02 * self.ry; self.pieces = []; self.slot = None

    def look_from(self, view):
        """The shot goes on: this line is laid out for the camera that already stands there, so its words stay in the middle."""
        cx, cy, rx, ry = self.head; self.view = view; x, y = s.on_screen((cx, cy, 0), view, self.ratio); self.x, self.y, self.rx, self.ry = x, y, rx * view[0], ry * view[0] / self.ratio; self.crown, self.chin = self.y - 1.08 * self.ry, self.y + 1.02 * self.ry

    def at(self, x, y, z=0): return s.in_world(x, y, z, self.view, self.ratio)
    def u(self, z=0): return s.unit(z, self.view)
    def fit(self, text, font, wide, most, track=-.045): return min(most, wide / max(.05, s.width(text, font, track)))
    def add(self, piece): self.pieces.append(piece); return piece

    def text(self, word, x, y, size, z=0, how='box', **more):
        """x, y: where its line stands (shares of the frame); size: em as a share of the frame's width."""
        return self.add(s.word(word[0], word[1], self.until, self.at(x, y, z), size * self.u(z), how=how, **more))

    def gold(self, words, x, top, wide, high, z=0, how='letters', tone='gold', align=0, **more):
        """A tall word that fills wide x high (shares of the frame's width and height)."""
        text = ' '.join(w[0] for w in words).upper(); em = wide / s.width(text, 'tall', .022); most = 5.6 * wide / max(3, len(text)); high = min(high, most / self.ratio); tall = min(3.4, max(1.0, high * self.ratio / (em * s.cap('tall')))); em = min(em, high * self.ratio / s.cap('tall'))          # letters never get thinner than in the reel (5.6 : 1): long words stay lower
        y = top + em * tall * s.cap('tall') / self.ratio
        return self.add(s.word(text, words[0][1], self.until, self.at(x, y, z), em * self.u(z), font='tall', fill=tone, how=how, tall=tall, track=.022, align=align, **more)), y

    def circle(self, words, x, y, r, middle, size, z=0, under=True, how='orbit', fills=None, font='bold', together=True, turn=(0, 0, 0), **more):
        """Words on a circle; r as a share of the frame's width. They start together unless told otherwise."""
        wide = [s.width(w[0], font, -.045) * size for w in words]; gap = .22 * size; total = sum(wide) + gap * (len(words) - 1); at = -total / 2
        for n, (w, long) in enumerate(zip(words, wide)):
            angle = middle + math.degrees((at + long / 2) / r); at += long + gap
            self.add(s.word(w[0], self.start if together else w[1], self.until, self.at(x, y, z), size * self.u(z), font=font, how=how, circle=(r * self.u(z), angle, under), fill=(fills or {}).get(n, 'white'), turn=turn, **more))
        return total

    def row(self, words, x0, x1, y, size, z=0, spread=False, middle=False):
        """Small words side by side, each comes when it is said."""
        wide = [s.width(w[0], 'thin', -.07) * size for w in words]; gap = .26 * size
        if not words: return
        k = min(1, (x1 - x0) / (sum(wide) + gap * (len(words) - 1))); wide = [v * k for v in wide]
        if spread and len(words) > 1: gap = (x1 - x0 - sum(wide)) / (len(words) - 1)
        x = (x0 + x1 - sum(wide) - gap * (len(words) - 1)) / 2 if middle or spread and len(words) == 1 else x0
        for w, v in zip(words, wide): self.text(w, x + v / 2, y, size * k, z, font='thin', track=-.07, glow=.38); x += v + gap

    def column(self, words, x, y, em, wide, z=0):
        """Rows of two or three words beside him, straight under each other and as large as the free wall allows: a whole sentence to read, not a staircase of single words."""
        if not words: return
        from .reading import rows
        long = lambda row: sum(s.width(w[0], 'type', -.05) for w in row) + .24 * (len(row) - 1); lines = max((rows(words, 1, n) for n in range(1, 5)), key=lambda some: round(min(1.4 * em, wide / max(long(v) for v in some)), 3) - .002 * len(some)); size = min(1.4 * em, wide / max(long(v) for v in lines))
        for n, row in enumerate(lines):
            at = x
            for w in row: v = s.width(w[0], 'type', -.05) * size; self.text(w, at + v / 2, y + n * .98 * size / self.ratio, size, z, font='type', track=-.05); at += v + .24 * size


def stage(L, part, key, rest, tone, i, mates=()):
    """Put the pieces of one line into the room."""
    words, big, r = L.words, [w for n, w in enumerate(L.words) if w not in rest], L.ratio; side = (LEFT, max(LEFT + .2, L.x - L.rx - .035)); before = [w for w in rest if w[1] < big[0][1]] if big else []; after = [w for w in rest if w not in before]
    if part in ('stack', 'ribbon'):                                              # words near the camera, each larger than the last
        count = len(words); room = BOTTOM - L.chin - .05; size = [1.32 ** n for n in range(count)]; k = min(room * r / (sum(size) * .80), min(.80 / s.width(w[0], 'bold', -.055) / v for w, v in zip(words, size))); y = L.chin + .02; z0 = .10
        if part == 'ribbon':
            a, b = L.at(-.06, L.chin - .02, .02), L.at(.33, 1.03, .02); mid = L.at(.22, L.chin + .0, .02); L.add(s.line_of(curve([a[:2], mid[:2], L.at(.29, .85, .02)[:2], b[:2]]), L.start - .02, L.until, z=.02, wide=.075, grow=.8, fill=(.985, .70, .10), profile='ribbon'))
        for n, (w, v) in enumerate(zip(words, size)):
            em = k * v; y += .74 * em / r + (.035 * em if n else 0); half = s.width(w[0], 'bold', -.055) * em / 2; x = min(RIGHT - half, max(LEFT + half, .5))
            L.text(w, x, y, em, z0 + .05 * n, 'fly', track=-.055, glow=.45)['off'] = True; y += .015 * em
    elif part == 'hero':
        top = max(TOP + .045, min(L.crown - .13, .30)); low = min(.70, max(top + .30, L.chin + .16)); z = -.10; rows = [[w] for w in big] if len(big) > 1 else [big]; each = (low - top - .012 * (len(rows) - 1)) / len(rows); gone = top
        for row in rows: piece, y = L.gold(row, WALL + .02, gone, 1 - 2 * WALL - .04, each, z, 'grow', tone, align=-1, behind=True, shine=True); gone = y + .012; L.add(dict(kind='ring', word=piece, start=row[0][1], end=L.until, spot=(0, 0, z), ring=(*L.at(L.x, L.y - .02, z)[:2], 1.6 * L.head[2]), behind=True)) if tone == 'gold' else None
        a, b = L.at(WALL, top - .012, z - .001), L.at(1 - WALL, y + .014, z - .001); L.add(dict(kind='frame', start=big[0][1], end=L.until, spot=(0, 0, z - .001), box=(*a[:2], *b[:2]), behind=True))
        low_mate = any(PARTS[m][0] == 'low' for m in mates) or bool(getattr(L, 'shows', False)); L.row(rest if low_mate else before, EDGE, 1 - EDGE, top - .022, .062, z, spread=True)
        if not low_mate: L.row(after, EDGE, 1 - EDGE, max(y + .056, L.chin + .075), .066, .06, middle=True)
    elif part == 'swing':
        radius = min(.41, .50 * (BOTTOM - L.y) * r + .10); y = BOTTOM - radius / r - .012; total = s.width(' '.join(w[0] for w in words), 'bold', -.045); size = min(.150, 2.55 * radius / total); fills = {words.index(big[0]): 'orange'} if big and rest else {}
        L.circle(words, .5, y, radius, 0, size, .10, fills=fills, glow=.85); c = L.at(.5, y, .09); q = (radius + .035) * L.u(.09)
        L.add(s.line_of([(c[0] + q * math.sin(math.radians(v)), c[1] + q * math.cos(math.radians(v))) for v in range(100, -75, -5)], L.start + .30, L.until, z=.09, wide=.016, grow=.75, fill=(1, .62, .12), glow=.9, gone=.55, profile='comet'))
    elif part == 'halo':
        radius = max(L.rx * 1.44, L.ry * r * 1.12); text = ' '.join(w[0] for w in words); size = min(.066, 2.2 * radius / s.width(text, 'bold', -.045)); n = words.index(big[0]) if big else 0
        L.circle(words, L.x, L.y, radius, 0, size, -.02, under=False, how='flip', fills={n: 'orange'}, glow=.36)
    elif part in ('tiny', 'side', 'pair', 'block'):
        x0, x1 = side; wide = x1 - x0; y = max(TOP + .08, L.y - .10) + (.10 if 'halo' in mates and part != 'tiny' else 0)
        if part == 'tiny':
            em = min(.082, .88 * wide / max(2.2, max(s.width(w[0], 'thin', -.07) for w in words) + .8))
            L.column(words, x0 + .02, y, em, wide - .03, .06)
        elif part == 'side':
            _, foot = L.gold(big, x0, y - .055, min(.62, wide + .45 * L.rx), .13, -.08, 'slide', tone, align=-1, behind=True); em = min(.058, .70 * wide / (max((s.width(w[0], 'thin', -.07) for w in rest), default=1) + .8))
            L.column(rest, x0 + .02, foot + 1.35 * em / r, em, wide - .03, .05)
        elif part == 'pair':
            em = L.fit(' '.join(w[0] for w in rest) or 'a', 'bold', .8 * wide, .105)
            below = rest and rest[0][1] > big[0][1]; _, foot = L.gold(big, x0, y - .02 if below else y + .018, wide + .03, .13, .08, 'grow', tone, align=-1, shine=True)
            if rest: L.text((' '.join(w[0] for w in rest), rest[0][1]), x1, foot + 1.08 * em / r if below else y, em, .06, 'box', fill='ice', align=1, glow=.45)
        else:
            y -= .05; z = .08; em = min(.17, .82 * wide / max(s.width(w[0], 'tall', -.02) for w in before)) if before else .1
            for n, w in enumerate(before[:3]): y += (1.02 if n else .85) * em * 1.35 * .86 / r; L.text(w, x0 + (0, .20, .08)[n] * wide, y, em, z + .03 * n, 'fly', font='tall', tall=1.35, track=-.02, align=-1)
            half = .27 * wide; c = L.at(x0 + .18 * wide + half, y + .025 + half / r, z + .1); far = L.at(min(.80, L.x + .02), BOTTOM - .06, z + .1); stay = L.until - big[0][1]
            L.add(dict(kind='plate', text=big[0][0], start=big[0][1], end=L.until, spot=c, size=half * L.u(z + .1), roll=.75 if stay > 1.25 else 0, to=None if any(PARTS[m][0] == 'low' for m in mates) else far[:2], behind=False)); em = .06
            L.column(after, x0 + .02, y + .025 + 2 * half / r + .052, em, wide - .03, z)
    elif part in ('smile', 'tilt'):
        rows = [words[:max(1, len(words) // 2)], words[max(1, len(words) // 2):]] if part == 'smile' or len(words) < 3 else [words[:-2], [words[-2]], [words[-1]]] if len(words) > 3 else [[w] for w in words]
        if part == 'smile': a, b = L.at(-.12, L.chin + .02, -.05), L.at(1.12, L.chin + .02, -.05); L.add(dict(kind='strip', start=L.start - .02, end=L.until, spot=(0, 0, -.05), band=(a[0], b[0], a[1], .15 * L.u(-.05)), behind=True))
        rows = [v for v in rows if v]; count = len(rows); room = (BOTTOM - .015 - L.chin - .01) * r; radius = .46; turn = (-30, 0, 0) if part == 'tilt' else (0, 0, 0)
        for n, row in enumerate(rows):
            text = ' '.join(w[0] for w in row); size = min((.10 + .025 * n), (1 - 2 * EDGE) / s.width(text, 'bold', -.045), room / count * 1.15); R = radius; low = L.chin + .012 + (room * (n + 1) / count - .10 * size) / r
            sag = .10 if part == 'smile' else .06; L.circle(row, .5, low - R / r, R, 0, size, .10 + .04 * n, how='orbit', turn=turn, glow=.45)
    elif part in ('wave', 'cone'):
        high = min(.17, max(.09, L.crown - TOP - .01)); top = max(TOP, L.crown - high - .005) if high > .11 else TOP
        if part == 'wave':
            deep = L.crown - TOP < .13; L.gold(big, .5, top, 1 - 2 * WALL, high + (.05 if deep else 0), -.06, 'wave', tone, behind=True)
            em = min(.070, max(.03, (side[1] - LEFT - .02) / (max((s.width(w[0], 'thin', -.07) for w in rest), default=1) + .8))); y = L.y + .02
            L.column(rest, LEFT + .02, y, em, max(.24, L.x - L.rx - .035 - LEFT - .02), .05)
        else:
            z = -.06; piece, y = L.gold(big, LEFT, top + .02, .36, high * .9, z, 'wave', tone, align=-1, behind=True); wide = s.width(piece['text'], 'tall', .022) * piece['size'] / L.u(z); x = LEFT + wide + .012; mid = (top + .02 + y) / 2; up, down = L.at(1.12, mid - .085, z), L.at(1.12, mid + .055, z); a = L.at(x, mid, z); begin = rest[0][1] - .1 if rest else big[-1][2]
            L.add(dict(kind='cone', start=begin, end=L.until, spot=(0, 0, z), corners=(a[:2], up[:2], down[:2]), dot=.0165 * L.u(z), behind=True)); angle = math.degrees(math.atan2(up[1] - a[1], up[0] - a[0])); at = x + .055
            em = min(.052, (RIGHT - at) / (sum(s.width(w[0], 'thin', -.04) + .25 for w in rest) or 1)); slope = math.tan(math.radians(angle)) / r
            for w in rest: half = s.width(w[0], 'thin', -.04) * em / 2; L.text(w, at + half, mid + (at + half - x) * slope - .006, em, z + .001, font='thin', track=-.04, turn=(0, 0, angle), behind=True, glow=.34); at += 2 * half + .25 * em
    elif part == 'grow':
        top = L.chin + .055; high = min(.125, BOTTOM - top - .035); _, y = L.gold(big, .5, top, 1 - 2 * EDGE, high, .08, 'letters', tone); L.row(before, EDGE, 1 - EDGE, top - .014, .064, .08, spread=True); L.row(after, EDGE, 1 - EDGE, y + .040, .064, .08, middle=True)
    elif part == 'ellipse':
        z = .06; a = [L.at(.50 + .66 * math.cos(q) * .95 - .30 * math.sin(q), L.chin + .075 + (.10 * math.sin(q) + .16 * math.cos(q) * .9) * 1.0, z)[:2] for q in (math.radians(v) for v in range(205, 395, 5))]
        x0, y0, x1, y1 = -.06, L.chin - .055, 1.06, L.chin + .30; pts = curve([L.at(.02, L.y - .02, z)[:2], L.at(-.05, L.chin - .01, z)[:2], L.at(.10, L.chin + .075, z)[:2], L.at(.48, L.chin + .165, z)[:2], L.at(1.08, L.chin + .30, z)[:2]])
        L.add(s.line_of(pts, L.start, L.until, z=z, wide=.026, grow=.55, fill=(.965, .53, .02), profile='ribbon')); word = big[0]; em = L.fit(word[0], 'bold', .50, .19); half = s.width(word[0], 'bold', -.045) * em / 2; angle = 19
        x = .50; L.text(word, x, L.chin + .165 - .012, em, z + .04, 'fly', turn=(0, 0, angle), slant=14, glow=.45); L.row(before, EDGE, .55, L.chin + .02, .056, .06); L.row(after, EDGE, 1 - EDGE, BOTTOM - .012, .056, .06, middle=True)


def curve(points, steps=14):
    """A soft line through the given points."""
    p = [points[0], *points, points[-1]]; result = []
    for i in range(1, len(p) - 2):
        for k in range(steps):
            t = k / steps; result.append(tuple(.5 * (2 * p[i][d] + (p[i + 1][d] - p[i - 1][d]) * t + (2 * p[i - 1][d] - 5 * p[i][d] + 4 * p[i + 1][d] - p[i + 2][d]) * t * t + (3 * p[i][d] - p[i - 1][d] - 3 * p[i + 1][d] + p[i + 2][d]) * t ** 3) for d in (0, 1)))
    return result + [tuple(points[-1])]


def build(edit, touches=lambda a, b: {}, look=None):
    """look: the module of another style with the same names as this one (curtain.py). The whole reel as one scene description for space.frame, and one plain clip per line for sounds and checks."""
    import sys
    if look is None: from . import amber_room; return amber_room.build(edit, touches)          # Amber Studio itself; the code below serves the styles that grew out of it
    from .captions import Word
    from . import cards, mixing
    look = look or sys.modules[__name__]; cards.dress(edit); accent = mixing.EDITS.get(edit.get('style'), {}).get('accent') or '#FFB52E'; rim = tuple(int(accent[n:n + 2], 16) / 255 for n in (1, 3, 5))
    from .meaning import marks, feel as feel_of, reason
    from .scenes import Options, _english_words, score
    ctx = edit['context']; ratio = ctx['height'] / ctx['width']; lines = [[(str(t).strip(), a, b) for t, a, b in line['words']] for line in edit['lines']]; guessed = marks([[w[0] for w in line] for line in lines]); keys, feels = [], []
    for line, wish, guess in zip(lines, edit['lines'], guessed):
        mark = wish.get('feel', guess); feels.append(mark); strong = [n for n, w in enumerate(line) if mark and feel_of([w[0]])[0] == mark]; worth = [score(Word(*w), 0, Options()) + (.9 if w[0].lower() in _english_words() else 0) for w in line]          # in Hinglish the English word carries the idea
        keys.append(wish['key'] if isinstance(wish.get('key'), int) else strong[0] if strong else worth.index(max(worth)) if max(worth) >= .5 else None)
    chosen = look.arrange([[w[0] for w in line] for line in lines], keys, feels, edit['lines']); fps = float(eval_fps(ctx['fps'])); held = None; scene = dict(pieces=[], keys=[], rack=[], bad=[], flash=[], ratio=ratio, room=s.ROOM, focus=.10, mirror=bool(getattr(look, 'REACH', None))); clips = []; finish = lines[-1][-1][2] + .55
    for i, (line, wish) in enumerate(zip(lines, edit['lines'])):
        part, new = chosen[i]; steady = getattr(look, 'STEADY', False); wall = None if new else wall; held = None if new else held; after = next((n for n in range(i + 1, len(lines)) if chosen[n][1]), None); until = lines[after][0][1] - .03 if after is not None else finish; key = keys[i] if keys[i] is not None or part not in look.NEEDS_WORD else max(range(len(line)), key=lambda n: len(line[n][0]))
        if after is not None and lines[after][0][1] - lines[after - 1][-1][2] > 1: until = lines[after - 1][-1][2] + .6
        span = wish.get('span', 1); rest = [w for n, w in enumerate(line) if key is None or not key <= n < key + span]; tone = look.TONES.get(feels[i], look.TONES[''])
        L = Stage(edit.get('track') or [], ratio, line, part, until, {} if getattr(look, 'REACH', None) else touches(line[0][1] - .1, until), edit.get('camera', True), held, look.PARTS, look.CENTRED, None if new else wall, 1.06 if steady and part in look.BEHIND else 1.14, getattr(look, 'EXACT', {}).get(part, 0), getattr(look, 'FILMED', False), getattr(look, 'REACH', {}).get(part, 0), min(getattr(look, 'REACH', {}).values(), default=0), s.ROOM['top'] if part in getattr(look, 'COVERED', ()) else HEADROOM if part in look.BEHIND or look.PARTS[part][0] == 'top' or look.PARTS[part][3] >= .44 or not new else 0); L.look_from(scene['keys'][-1][1]) if i and not new and getattr(look, 'HELD', False) else None; L.stop = min(until, lines[i + 1][0][1]) if i + 1 < len(lines) else until; icon = next((v for v in wish.get('pictures', ()) if part in ('pill', 'label') and .75 < card_shape(v['file']) < 1.34), None); L.slot = icon or ('follows' if part == 'type' and i and not new and chosen[i - 1][0] == 'type' else None); held = L.view[1]; wall = ((L.view[2], L.view[0]) if steady and part in look.BEHIND else None) if new else wall; L.shows = bool(wish.get('pictures')); first = max(n for n in range(i + 1) if chosen[n][1]); look.stage(L, part, key, rest, tone, i, [chosen[n][0] for n in range(first, after or len(lines)) if n != i])
        for _ in range(4):                                                     # words that still touch the chin step down a little
            if not any('face' in what for _, what in faults({'pieces': L.pieces, 'keys': [(0, L.view, False)]}, edit)): break
            for p in L.pieces:
                if p['kind'] == 'word' and not p['behind']: p['spot'] = (p['spot'][0], p['spot'][1] + .018, p['spot'][2])
        for n, picture in enumerate(v for v in wish.get('pictures', ()) if v is not icon):
            low = look.PARTS[part][0] == 'low'; crowded = low and any(look.PARTS[chosen[n][0]][0] == 'side' for n in range(first, after or len(lines))); wide = min(picture.get('size', .56), .46 if crowded else 1); high = wide * card_shape(picture['file']) / ratio; x, y = picture.get('x', min(1 - EDGE - wide / 2, L.x) if crowded else .5), picture.get('y', (L.crown + TOP) / 2 if low else min(BOTTOM + .03 - high / 2, max(.655, L.chin + .03 + high / 2)))          # words already stand beside him: the picture takes the other side
            L.add(dict(kind='card', file=picture['file'], start=line[0][1] + picture.get('delay', .05), end=until, spot=L.at(x, y, -.05 if low else .10), size=wide * L.u(-.05 if low else .10), turn=(0, 0, picture.get('turn', 0)), behind=low, rim=rim if not picture.get('logo') and cards.opaque(picture['file']) else None))
        if getattr(look, 'ALONE', False) and i + 1 < len(lines):                # every line takes the place of the one before
            for p in L.pieces: p['end'] = min(p['end'], lines[i + 1][0][1])
        scene['pieces'] += L.pieces; scene['keys'].append((max(0, line[0][1] - (.03 if new else .10)), L.view, new and i > 0))
        if feels[i] == 'bad': scene['bad'].append((line[0][1], until))
        if look is sys.modules[__name__] and part == 'stack' and not i: scene['rack'].append((line[0][1], until))
        if wish.get('opening') == 'flash' or (look is sys.modules[__name__] and new and i and feels[i] == 'good'): scene['flash'].append(line[0][1] - .03)
        start = round(line[0][1] * fps); clips.append({'line': i, 'part': part, 'feel': feels[i], 'why': reason([w[0] for w in line])[2] if feels[i] else '', 'sound': 'mood' if feels[i] == 'bad' and part in look.DEEP else look.SOUNDS.get(part), 'shape': part, 'place': 'behind' if part in look.BEHIND else 'front', 'opens': new, 'text': ' '.join(w[0] for w in line), 'hero': line[key][0] if key is not None else '', 'loud': part in look.LOUD,
            'scene_id': f'scene_{i + 1:04d}', 'caption_id': f'scene_{i + 1:04d}_r1', 'row': 0, 'shot': part, 'start_frame': start + ctx['timeline_start'], 'end_frame': max(start + 2, round(until * fps)) + ctx['timeline_start'], 'scene': {'behind': part in look.BEHIND, 'length': 1, 'elements': [{'hero_index': 0, 'word_frames': [[round(line[key or 0][1] * fps) - start, round(line[key or 0][2] * fps) - start]]}], 'effect': {k: v for k, v in (('mood', 'mono' if feels[i] == 'bad' else ''), ('opening', 'flash' if wish.get('opening') else '')) if v}}})
    if getattr(look, 'FULL_WISHES', False): scene['wishes'] = edit['lines']
    if hasattr(look, 'finish'): look.finish(scene, clips, finish)
    if edit.get('style') != 'youtube' and not any(p.get('by') == 'stages' for p in scene['pieces']): rescue(scene, edit, lines)
    scene['own'] = edit.get('grade') != 'style'; scene['lit'] = []             # the owner: the video keeps its own colours; the light of the style comes only for a moment, where the line means something bad
    for a, b in scene['bad']:
        if not scene['lit'] or a - scene['lit'][-1][1] > 4: scene['lit'].append((a, min(b, a + 2.4)))
    small_sounds(scene, clips, fps)
    return scene, clips


def card_shape(file):
    from PIL import Image
    from .paper import still
    file = still(file)
    try:
        with Image.open(file) as picture: return picture.height / picture.width
    except OSError: return .6


def small_sounds(scene, clips, fps):
    """Every piece that moves names its own quiet sound (sounds.SMALL): clip['small'] = [(seconds, role)]."""
    whole = [v for p in scene['pieces'] if p.get('by') == 'stages' for v in p['beats']]          # one film for the whole reel: every beat belongs to the line that runs then
    for clip, (begin, _, _), after in zip(clips, scene['keys'], [k[0] for k in scene['keys'][1:]] + [1e9]):
        clip['small'] = [v for v in whole if (begin <= v[0] or clip is clips[0]) and v[0] < after]; seen = set()
        for p in sorted((p for p in scene['pieces'] if begin <= p['start'] + .04 < after), key=lambda p: p['start']):
            role = p.get('sound') or ({'orbit': 'spin', 'dash': 'spin', 'dash-': 'spin', 'sweep': 'spin', 'sweep-': 'spin', 'drop': 'tick', 'spring': None, 'hop': 'tick', 'mist': 'tick', 'glide': 'spin', 'flip': 'spin', 'wave': 'spin', 'slide': 'spin', 'letters': 'spin', 'box': 'tick', 'fly': 'tick', 'write': 'write' if p.get('font') == 'script' else 'tick', 'type': 'keys', 'in': 'spin'}.get(p['how']) if p['kind'] == 'word' else {'line': 'draw', 'plate': 'pop', 'cone': 'pour', 'strip': 'paper', 'card': 'pop', 'cracks': 'crack', 'pill': 'pop', 'arrow': 'draw', 'stars': 'ping', 'slab': 'spin', 'squares': 'glitch', 'tag': 'pop', 'label': 'pop', 'hill': 'pop', 'glass': 'spin', 'set': {'sheet': 'paper', 'frame': 'switch', 'photo': 'spin', 'screen': 'click', 'void': 'glitch', 'ribbon': 'spin'}.get(p.get('set')), 'star': 'wipe', 'pixels': 'spin' if p.get('mode') == 'run' else None}.get(p['kind']))
            if not role:
                clip['small'] += p.get('beats') or []; continue          # a page without a sound of its own still has moving things
            if (role, round(p['start'], 2)) in seen: continue
            seen.add((role, round(p['start'], 2))); clip['small'].append((p['start'] + (p['end'] - p['start'] - .20 if role == 'glitch' else .42 if role == 'rise' else .4 if role == 'draw' else .1 if role == 'spin' else 0), role))
            if p['kind'] == 'set': clip['small'] += [(w[1], 'thud' if w[2] else 'tick') for w in p['words']]
            if p['kind'] in ('shot', 'hung'): clip['small'] += [(w['start'], w.get('sound') or 'tick') for w in p['told']]          # words on a full-screen picture
            clip['small'] += p.get('beats') or []
            if p.get('count'): clip['small'].append((p['start'] + .06, 'pour'))
            if p.get('chart'): clip['small'].append((p['start'] + .85, 'good'))                # the chart has reached the top
            if p.get('stretch'): clip['small'].append((p['stretch'][0] + .25, 'stretch'))
            if p['kind'] == 'pill': clip['small'].append((p['press'] + .07, 'click'))
            if p['kind'] == 'plate' and p['roll']: clip['small'].append((p['start'] + p['roll'] + .15, 'ping'))
    if clips and scene.get('out'): clips[-1]['small'].append((scene['out'][0], 'switch'))                       # the lamps go out


def eval_fps(value):
    from .captions import fps_fraction
    return fps_fraction(value)


def reach(p, scene, size):
    """(seconds, points): where a settled word stands on the screen, or None for one that is gone before."""
    nexts = [k for k, _, _ in scene['keys'] if k > p['start'] + .12]; t = min(p['end'] - .16, p['start'] + .6, nexts[0] - .02 if nexts else 1e9); view = s.view_at(scene['keys'], t); points = []
    if t < p['start']: return None
    for outline, spot, k in s.letters_of(p)[0]:
        m = s._flat(*s._matrix(p, spot, s.move('', 1, 0, 1), view, size), view, size); b = outline.getBounds()
        if m: points += [m.mapXY(x, y) for x in (b.left(), b.centerX(), b.right()) for y in (b.top(), b.centerY(), b.bottom())]
    return (t, view, [(q.x() / size[0], q.y() / size[1]) for q in points]) if points else None


def rescue(scene, edit, lines):
    """The last look before a person sees it: a sentence that ended on the face or outside the frame (a very near, very low or very high face leaves no room where the style wants it) moves as a whole
    to the larger free part, under the chin or over the hair, and becomes smaller if it must. A sentence that is not better afterwards stays as it was."""
    begins = [line[0][1] for line in lines]
    for i, begin in enumerate(begins):                                           # there was no room at all where the style wanted the sentence: its rows are set anew, readable, one under the other
        rows = [p for p in scene['pieces'] if p['kind'] == 'word' and begin - .2 <= p['start'] < (begins[i + 1] - .05 if i + 1 < len(begins) else 1e9)]; tiny = [p for p in rows if p['size'] < .02]
        for p in tiny: p['size'] = .05
        if not tiny or any(p.get('circle') for p in rows) or len({p['end'] for p in rows}) > 1: continue
        rows.sort(key=lambda p: p['spot'][1]); y = rows[0]['spot'][1]
        kept, had = [dict(p) for p in rows], len(faults(scene, edit))
        for n, p in enumerate(rows):
            if p not in tiny: p['size'] = max(p['size'], .085)
            if n: y += .58 * (p['size'] + rows[n - 1]['size'])
            p['spot'] = (p['spot'][0], y, p['spot'][2])
        boxes = during(edit.get('track') or [], begin, rows[0]['end']); first, last = rows[0], rows[-1]; high = last['spot'][1] - first['spot'][1] + .6 * (first['size'] + last['size'])
        if boxes and any(p.get('behind') for p in rows):                             # above the hair, not behind it: as large as the room there allows
            _, cy, _, ry = head(typical(boxes)); crown = (cy - ry) * edit['context']['height'] / edit['context']['width'] - .012; up = first['spot'][1] - .6 * first['size']; k = min(1, (crown - up) / high)
            if k > .5:
                for p in rows: p['spot'] = (p['spot'][0], up + (p['spot'][1] - up) * k, p['spot'][2]); p['size'] *= k
        if len(faults(scene, edit)) > had:                                        # no gain: as it was
            for p, old in zip(rows, kept): p.clear(); p.update(old)
    if edit.get('track'):                                                       # a face that already fills the frame is not pushed closer still
        x0, _, x1, _ = typical([b for b in during(edit['track'], -1, 1e9)]); near = max(1.0, .60 / max(.05, x1 - x0)); scene['keys'] = [(k, (min(v[0], near), *v[1:]), cut) for k, v, cut in scene['keys']]
    wrong = faults(scene, edit)
    if not wrong: return
    ratio = edit['context']['height'] / edit['context']['width']; size = (900, round(900 * ratio)); starts = [line[0][1] for line in lines]
    for i, begin in enumerate(starts):
        stop = starts[i + 1] - .05 if i + 1 < len(starts) else 1e9; bad = [w for w in wrong if begin - .2 <= w[0] < stop]
        if not bad: continue
        lost = {w[1].split('"')[1] for w in bad if 'leaves' in w[1]}; front = any(p['kind'] == 'word' and p.get('behind') and not p.get('circle') and p['text'] in lost for p in scene['pieces'] if begin - .2 <= p['start'] < stop)          # a word behind a head that touches the upper edge: there is no room above him, so the sentence comes to the front
        group = [p for p in scene['pieces'] if begin - .2 <= p['start'] < stop and (front or not p.get('behind') or p.get('circle')) and isinstance(p.get('spot'), tuple) and p['kind'] not in ('card', 'float', 'page')]; seen = [v for v in (reach(p, scene, size) for p in group if p['kind'] == 'word') if v]
        if not seen: continue
        t, view, _ = seen[-1]; points = [q for v in seen for q in v[2]]; x0, x1, y0, y1 = min(q[0] for q in points), max(q[0] for q in points), min(q[1] for q in points), max(q[1] for q in points); boxes = during(edit.get('track') or [], t - .3, t + .3); rooms = [(TOP, .755)]
        if boxes:
            cx, cy, rx, ry = head(typical(boxes)); top, foot = (s.on_screen((cx, (cy + n * ry) * ratio, 0), view, ratio)[1] for n in (-1, 1)); rooms = [(max(TOP, foot + .02), .755), (TOP, min(.70, top - .015))]
        wide, high = max(.01, x1 - x0), max(.01, y1 - y0); fit = lambda r: min(1, (RIGHT - LEFT) / wide, max(0, r[1] - r[0]) / high); mid = ((x0 + x1) / 2, (y0 + y1) / 2); before = [dict(p) for p in group]
        cost = lambda some: sum(3 if 'face' in w[1] else 1 for w in some)          # a word on the face is worse than one near the edge
        ways = sorted(rooms, key=lambda r: -(fit(r) + (.12 if r is rooms[0] else 0)))
        if boxes and any('face' in w[1] for w in bad): ways.append((TOP, max(TOP + .10, min(cy - .55 * ry, TOP + .16))))          # no room at all: over the hair, never over the mouth
        for n, room in enumerate(ways):
            k = fit(room)
            if k < .22: continue
            x = min(RIGHT - k * wide / 2, max(LEFT + k * wide / 2, .5 if abs(mid[0] - .5) < .07 else mid[0])); y = min(room[1] - k * high / 2, max(room[0] + k * high / 2, mid[1]))
            for p in group:
                here = s.on_screen(p['spot'], view, ratio); near = s.on_screen((p['spot'][0] + .01, p['spot'][1], p['spot'][2]), view, ratio)[0] - here[0] or .01; to = (x + (here[0] - mid[0]) * k, y + (here[1] - mid[1]) * k)
                p['spot'] = (p['spot'][0] + (to[0] - here[0]) * .01 / near, p['spot'][1] + (to[1] - here[1]) * ratio * .01 / near, p['spot'][2])
                if isinstance(p.get('size'), (int, float)): p['size'] *= k
                if isinstance(p.get('box'), tuple): p['box'] = tuple(v * k for v in p['box'])
                if front: p['behind'] = False
                if p.get('circle'): p['circle'] = (p['circle'][0] * k, *p['circle'][1:]); p['behind'] = False
            if cost([w for w in faults(scene, edit) if begin - .2 <= w[0] < stop]) < cost(bad) or n == 2: break
            for p, old in zip(group, before): p.clear(); p.update(old)


def faults(scene, edit):
    """[(seconds, what)]: words that stand on the face or outside the free part of the frame once they have settled. Words that travel out with the camera are meant to."""
    if edit.get('style') == 'youtube': from .youtube import faults as own; return own(scene, edit)
    if any(p.get('by') == 'stages' for p in scene['pieces']): from .stages import faults as own; return own(scene, edit)
    ctx = edit['context']; ratio = ctx['height'] / ctx['width']; size = (900, round(900 * ratio)); result, seen = [], set()
    for p in scene['pieces']:
        if p['kind'] != 'word' or (p['start'], p['text']) in seen: continue
        nexts = [k for k, _, _ in scene['keys'] if k > p['start'] + .12]; t = min(p['end'] - .16, p['start'] + .6, nexts[0] - .02 if nexts else 1e9); view = s.view_at(scene['keys'], t); points = []
        if t < p['start']: continue
        for outline, spot, k in s.letters_of(p)[0]:
            m = s._flat(*s._matrix(p, spot, s.move('', 1, 0, 1), view, size), view, size); b = outline.getBounds()
            if m: points += [m.mapXY(x, y) for x in (b.left(), b.centerX(), b.right()) for y in (b.top(), b.centerY(), b.bottom())]
        points = [(q.x() / size[0], q.y() / size[1]) for q in points]; seen.add((p['start'], p['text']))
        if not points: continue
        x0, x1, y0, y1 = min(q[0] for q in points), max(q[0] for q in points), min(q[1] for q in points), max(q[1] for q in points)
        left, right = (.012, .988) if p['behind'] and (p['font'] == 'tall' or p.get('grain')) else (LEFT - .03, 1 - LEFT + .03)
        if p['behind'] and y1 < .42: left, right = min(left, .03), max(right, .96)                  # Instagram's buttons stand lower down
        if x0 < left or x1 > right or y0 < TOP - .035 or y1 > .772: result.append((p['start'], f'"{p["text"]}" leaves the free part of the frame ({x0:.2f}-{x1:.2f}, {y0:.2f}-{y1:.2f})'))
        boxes = during(edit.get('track') or [], t - .15, t + .15) if edit.get('track') else []
        if boxes and not p['behind']:
            cx, cy, rx, ry = head(typical(boxes)); sx, sy = s.on_screen((cx, cy * ratio, 0), view, ratio); on = sum(((x - sx) / (rx * view[0])) ** 2 + ((y - sy) / (ry * view[0])) ** 2 < .92 for x, y in points)
            if on > .08 * len(points): result.append((p['start'], f'"{p["text"]}" stands on the face'))
    return result
