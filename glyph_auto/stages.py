"""What the four stage styles share: White Studio, Black Spotlight, Blue Card, Amber Glow. The whole reel is ONE film: he is cut out once and keeps his colours and his size,
the room round him fades to the stage of the style and comes back, and the things of the style change on the word. Lengths are shares of the frame's width; y runs from 0 to the height of the frame."""
from . import amber, space as s
from .night import number, plain

TOP, BOTTOM, LEFT, RIGHT = 255 / 1080, 1295 / 1080, .045, .955               # words stay in here. Always round the middle of the frame and straight: Instagram's buttons never push anything aside (owner, 23 Dec 2026)
MOVE = .55                                                                     # he slides to his new place


# ---- words -----------------------------------------------------------------------------------------------------------------------

def own(w, style, em): return (w[3], em * w[4]) if len(w) > 3 else (style, em)                        # a word may bring its own hand: (text, from, to, style, how much larger)
def long_of(row, em, style): return sum(s.width(w[0], **own(w, style, em)[0]) * own(w, style, em)[1] for w in row) + .25 * (len(row) - 1) * em if row else 0


def rows_of(words, em, room, style):
    """The words in as few rows as fit, the rows about equally long."""
    if not words: return []
    total = long_of(words, em, style); many = max(1, -(-total // room))
    while True:
        rows, now, goal = [], [], total / many
        for w in words:
            if now and (long_of([*now, w], em, style) > room or len(rows) < many - 1 and long_of([*now, w], em, style) > goal * 1.12): rows.append(now); now = []
            now.append(w)
        rows.append(now)
        if len(rows) <= many or many >= len(words): return rows
        many += 1


def lockup(words, chief, room, high, small, large, row, strong, lead=1.16, least=.040):
    """One sentence as a block round (0, 0): small rows, the strong word large, small rows. [(text, x of its middle, y of its line, em, style, is the strong one)] and the block's width and height."""
    at = words.index(chief); before, after = words[:at], words[at + 1:]
    while True:
        big = min(large, room / s.width(chief[0], **strong)); rows = [(r, small, row) for r in rows_of(before, small, room, row)] + [([chief], big, strong)] + [(r, small, row) for r in rows_of(after, small, room, row)]
        tall = sum(em * (lead if style is row else .98) for _, em, style in rows)
        if tall <= high or small <= least: break
        small *= .95; large = max(small * 1.25, large * .93)
    y = -tall / 2; done = []; wide = 0
    for group, em, style in rows:
        step = em * (lead if style is row else .98); y += step; line = y - .27 * step; length = long_of(group, em, style); x = -length / 2; wide = max(wide, length)
        for w in group: mine, size = own(w, style, em); one = s.width(w[0], **mine) * size; done.append((w[0], x + one / 2, line, size, mine, w is chief)); x += one + .25 * em
    return done, wide, tall


def chief_of(line):
    """The word that is shown large: a figure first, then the one the script marks."""
    return next((w for w in line['words'] if number(w[0]) is not None or plain(w[0]).isdigit()), None) or (line['big'] if line['big'] and len(plain(line['big'][0])) > 2 else max(line['words'], key=lambda w: len(plain(w[0]))))


# ---- plan ------------------------------------------------------------------------------------------------------------------------

def stage(L, part, key, rest, tone, i, mates=()):
    """Every line leaves one marker; finish() makes the film of them."""
    big = [w for w in L.words if w not in rest]; L.add(dict(kind='stage_line', part=part, start=L.start, end=L.until, spot=(0, 0, .5), words=list(L.words), big=big[0] if big else None, head=L.head, tone=tone, behind=False, how='', line=i))


ROOM = ('room', 'shot')                                                    # parts that play in his own filmed room


def arrange(lines, keys, feels, wishes, first, bad, other):
    """[(part, starts a scene)]. His own room stays for nearly the whole reel. The stage of the style (another background) comes for the first line and for the strongest one after it: twice in half a minute, once more for every further twenty seconds, eight seconds apart.
    first, bad, other: the part for the opening, for bad news, for any other strong line. A given picture is shown in the room."""
    from .meaning import feel
    begin = [w['words'][0][1] if w.get('words') else 1.8 * i for i, w in enumerate(wishes)]; many = 1 + max(1, round((begin[-1] - 15) / 20)); result = [first] + ['room'] * (len(lines) - 1); chosen = [0]
    for i, wish in enumerate(wishes):
        if wish.get('pictures') and not all(v.get('logo') for v in wish['pictures']): result[i] = 'shot'
    wrong = [feels[i] == 'bad' or feel(words)[0] == 'bad' for i, words in enumerate(lines)]; aim = .62 * begin[-1]
    for i in sorted(range(1, len(lines) - 1), key=lambda i: (not wrong[i], not any(c.isdigit() for c in ''.join(lines[i])), abs(begin[i] - aim))):
        if len(chosen) < many and result[i] == 'room' and all(abs(begin[i] - begin[c]) >= 8 for c in chosen): chosen.append(i); result[i] = bad if wrong[i] else other
    return [(wish.get('part') or part, True) for part, wish in zip(result, wishes)]


def chest(line):
    """The free part in front of his chest: from under the chin to the lower end of the free part of the frame."""
    cx, cy, rx, ry = line['head']; return max(cy + 1.02 * ry + .03, .74), BOTTOM - .01


def region(group):
    """(top, end of the words, end of a picture) for one card over some lines: in front of his chest; over his head when he sits so low in the frame that nothing is free under the chin."""
    low = max(chest(v)[0] for v in group); over = min(v['head'][1] - 1.12 * v['head'][3] for v in group) - .04
    return (low, BOTTOM - .01, PICTURE) if BOTTOM - low > .30 or over - TOP < .22 else (TOP + .01, over, over)


PICTURE = 1.330                                                            # words end at BOTTOM; a picture under them may reach this far down


def held(line, shape, free, wide, row, strong, above=.055, words=None):
    """The sentence with a given picture under it, for a card in front of his chest: (words round the middle of the card, width, height, box of the picture)."""
    done, across, tall = lockup(words or line['words'], line['chief'], wide - .08, max(.12, free - above - .36), .054, .100, row, strong, 1.10, .046); high = min((wide - .044) * shape, free - above - tall - .055); h = above + tall + .028 + high + .022; up = -h / 2 + above; broad = min(wide - .044, high / shape); top = up + tall + .028
    return [(t, x, v + up + tall / 2, em, st, big) for t, x, v, em, st, big in done], wide, h, (-broad / 2, top, broad / 2, top + high)


def runs(lines, field):
    """Neighbouring lines with the same value of `field`: [(value, [lines])]."""
    done = []
    for line in lines:
        if done and done[-1][0] == line[field]: done[-1][1].append(line)
        else: done.append((line[field], [line]))
    return done


def second(line):
    """The next best word of a line: it may stand in another hand. None when there is no good one."""
    from .youtube import WEAK
    good = [w for w in line['words'] if w is not line['chief'] and len(plain(w[0])) >= 4 and plain(w[0]) not in WEAK and w[0].isascii()]; return max(good, key=lambda w: len(plain(w[0]))) if good else None


def dressed(line, style, k):
    """The words of a line with the second best one in its own hand."""
    other = second(line); return [(*w[:3], style, k) if w is other else w for w in line['words']]


def finish(scene, clips, end, style, compose):
    from .paper import VIDEO, frames
    pieces = scene['pieces']; lines = sorted((p for p in pieces if p['kind'] == 'stage_line'), key=lambda p: p['start'])
    for line, after in zip(lines, [*lines[1:], None]):
        line['until'] = after['start'] if after else end; cards = [p for p in pieces if p['kind'] == 'card' and line['start'] - .1 <= p['start'] < line['until'] - .02]; line['files'] = [f for p in cards for f in (frames(p['file']) if str(p['file']).lower().endswith(VIDEO) else [p['file']])]
    film = dict(kind='hung', by='stages', style=style, start=-1, end=end + 9, spot=(0, 0, .5), behind=False, how='', told=[], files=[], beats=[], items=[], him=[], white=[], fast=[], boxes=[], said=[], ratio=scene['ratio'], sound=None, begin=lines[0]['start'], until=end)
    compose(film, lines); film['him'].sort(key=lambda v: v[0]); film['beats'].sort(); film['fast'] += [(at - .02, at + long) for at, long, _ in film['him'] if at > 0]
    scene['pieces'] = [film]; scene.update(grade='clear', push=0, bad=[], flash=[], haze=[], green=[], rack=[]); scene['keys'][:] = [(at, (1, .5, scene['ratio'] / 2), False) for at, _, _ in scene['keys']]


def say(film, line, words, x, y, behind=False, start=None, end=None):
    """Notes where words stand, for the checks: every word of the script is somewhere, inside the free part and off his face."""
    a, b = line['start'] if start is None else start, line['until'] if end is None else end
    for text, dx, dy, em, style, _ in words:
        wide = s.width(text, **style) * em; film['boxes'].append((a, b, x + dx - wide / 2, y + dy - .74 * em, x + dx + wide / 2, y + dy + .02 * em, text)); film['said'].append((text, a, b))


def place(film, t):
    """Where he stands: (to the right, down, how large, out of focus)."""
    now = (0, 0, 1, 0)
    for at, long, goal in film['him']:
        if t < at: break
        q = s.smooth((t - at) / long) if long else 1; now = tuple(a + (b - a) * q for a, b in zip(now, goal))
        if goal[1] > 0 and not goal[3]: now = (*now[:2], now[2] + .010 * min(3, max(0, t - max(0, at))), now[3])          # on the stage the camera never stands quite still
    return now


COVERS = ('page', 'arrow', 'globe', 'doubt')                               # pages of their own: he is not seen. The same thing in his room carries room=True


def covered(film, t): return any(v['kind'] in COVERS and not v.get('room') and v['start'] <= t < v['end'] for v in film['items'])


def faults(scene, edit):
    film = next(p for p in scene['pieces'] if p.get('by') == 'stages'); done = []
    for a, b, x0, y0, x1, y1, text in film['boxes']:
        t = max(a + .02, min(b - .42, a + .8)); dx, dy, z, _ = place(film, t); boxes = amber.during(edit.get('track') or [], t - .15, t + .15) if edit.get('track') else []
        if x0 < LEFT - .012 or x1 > RIGHT + .012 or y0 < TOP - .02 or y1 > BOTTOM + .02: done.append((a, f'"{text}" leaves the free part of the frame ({x0:.2f}-{x1:.2f}, {y0:.2f}-{y1:.2f})'))
        if boxes and not covered(film, t):          # a page of its own hides him
            cx, cy, rx, ry = amber.head(amber.typical(boxes)); cy, ry = cy * film['ratio'], ry * film['ratio']; cx, cy = .5 + (cx - .5) * z + dx, film['ratio'] * (1 - z) / 2 + cy * z + dy
            if any(((x - cx) / (rx * z)) ** 2 + ((y - cy) / (ry * z)) ** 2 < .92 for x in (x0, (x0 + x1) / 2, x1) for y in (y0, (y0 + y1) / 2, y1)): done.append((a, f'"{text}" stands on the face'))
    return done
