"""Tutorial Edit: how its one reel is built, line by line. A purple studio; elegant handwriting and plain letters stand on his chest like stairs. Between them dark pages with a numbered gem, a glowing card and a list that fills up while he speaks.
In the card a small poster is made step by step: paper, dots, window shadow, object, grey with texture, golden word behind it, things at the edges."""
from . import amber, props, space as s
from .reading import put as sentence
from .amber import faults                                                      # one face check for every style
from .brush import Flat
from .night import named, plain
from .paper import VIDEO, frames

# gallery: the opening, stairs of words and glowing posters behind his head. stairs: a strong line. word: a calm line, one word at a time. count: "three steps", as many gems. gem: "first ...", the numbered gem beside the words. pair: two things in one line, a poster for each. card: a glass card with a picture or logo
# lesson: a page with number, title and card; point: the next line on its list. look: a given picture in a glowing frame, his words at thin pointer lines
PARTS = {**{p: ('low', .84, .50, .365) for p in ('gallery', 'stairs', 'word', 'count', 'gem', 'pair', 'card')}, **{p: ('page', .84, .50, .365) for p in ('lesson', 'point', 'look')}}
PAGES = ('lesson', 'point', 'look')
REACH = {p: .096 for p in PARTS if p not in PAGES}                             # measured: his head takes 24 % of the height right after a cut and 18-19 % half a second later, then it creeps nearer
QUIET = ('word', 'point')
PURPLE = ('gallery', 'count', 'gem', 'pair', 'card')                           # the purple light belongs to these moments; between them he sits in his own room (the owner: purple all the time makes no sense)
LOUD_PARTS = tuple(p for p in PARTS if p not in QUIET)
NEEDS_WORD = ('gallery', 'stairs', 'count', 'gem', 'lesson', 'look')
CENTRED = tuple(p for p in PARTS if p not in PAGES)
STEADY = ALONE = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, (), (), LOUD_PARTS
SOUNDS = {'gallery': 'loud', 'stairs': 'loud', 'count': 'loud', 'gem': 'loud', 'pair': 'picture', 'card': 'picture', 'lesson': 'cover', 'look': 'picture'}
SCRIPT, BOLD, PLAIN, THIN, LIST = dict(font='monte', track=0), dict(font='bold', track=-.045), dict(font='tight', track=-.045), dict(font='light2', track=-.05), dict(font='soft', track=-.02)
ORDER = {w: n + 1 for n, group in enumerate(('first pehla pehle pehli', 'second doosra dusra doosri dusri', 'third teesra tisra teesri tisri', 'fourth chautha chauthi', 'fifth paanchva panchva')) for w in group.split()}
NUMBER = {**{str(n): n for n in range(2, 7)}, 'two': 2, 'do': 2, 'three': 3, 'teen': 3, 'four': 4, 'char': 4, 'chaar': 4, 'five': 5, 'paanch': 5, 'panch': 5, 'six': 6, 'chhe': 6}
STEPS = set('step steps cheez cheezein chize cheezen point points tarike tareeke tip tips baatein baaten reason reasons mistakes galtiyan rule rules'.split())


def ordinal(words): return next((ORDER[plain(w)] for w in words if plain(w) in ORDER), 0)
def steps(words): return next((NUMBER[plain(w)] for w in words if plain(w) in NUMBER), 0) if any(plain(w) in STEPS for w in words) else 0
def two(words):
    """Two different things in one line, with few enough words beside each."""
    found = named(words, 9)
    if len(found) < 2: return []
    cut = max(1, next((n for n, w in enumerate(words) if plain(w) == found[1][1]), 1)); return found if max(cut, len(words) - cut) <= 2 else []


def first_large(words): return [(w[0][:1].upper() + w[0][1:], *w[1:]) if not n else w for n, w in enumerate(words)]


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins. A lesson takes the next one to three lines as its list."""
    count = len(lines); shown = [bool(w.get('pictures')) for w in wishes]; begin = [w['words'][0][1] if w.get('words') else 1.2 * i for i, w in enumerate(wishes)]; plenty = len(named([' '.join(w) for w in lines], 9)) >= 4; result, recent, since = [], [], 0; points = 0
    for i, words in enumerate(lines):
        last = recent[-1] if recent else ''; has = keys[i] is not None and len(plain(words[keys[i]])) >= 3; follow = 0
        while follow < 3 and i + follow + 1 < count - 1 and not shown[i + follow + 1] and not ordinal(lines[i + follow + 1]) and begin[min(count - 1, i + follow + 2)] - begin[i] < 5.2: follow += 1
        if shown[i]: part = 'card' if any(v.get('logo') for v in wishes[i]['pictures']) else 'look'
        elif points: part = 'point'; points -= 1
        elif not i: part = 'gallery' if plenty else 'stairs'
        elif ordinal(words) and has: part = 'gem'
        elif steps(words): part = 'count'
        elif last == 'gem' and follow: part = 'lesson'; points = follow
        elif since >= 3 and follow >= 2 and has and any(props.thing(lines[n]) for n in range(i, i + follow + 1)): part = 'lesson'; points = follow
        elif two(words) and 'pair' not in recent[-10:]: part = 'pair'
        elif has and (last not in ('stairs', 'gallery', 'gem', 'count') or feels[i] or i == count - 1): part = 'stairs'
        else: part = 'word'
        part = wishes[i].get('part') or part
        if part == 'point' and last not in ('lesson', 'point'): part = 'word'
        if part not in ('point', 'lesson'): points = 0
        since = 0 if part in PAGES else since + 1; result.append((part, part != 'point')); recent.append(part)
    return result


def wide_of(row, gap=.20): return sum(s.width(w[0], style['font'], style['track']) * em for w, style, em in row) + gap * (sum(em for *_, em in row) / max(1, len(row))) * (len(row) - 1)


def shared(words, many):
    """Words in `many` rows of about the same length, the last one the longest."""
    rows, left = [], list(words)
    for n in range(many, 0, -1):
        goal = sum(len(w[0]) + 1 for w in left) / n; row = [left.pop(0)]
        while left and len(left) >= n and sum(len(w[0]) + 1 for w in row) + (len(left[0][0]) + 1) * .55 <= goal: row.append(left.pop(0))
        rows.append(row)
    if left: rows[-1] += left
    return rows


def dressed(words, chief):
    """Which letters each word gets: handwriting first, the strong word bold, small words thin."""
    long, done = len(words), []
    for n, w in enumerate(words):
        if w is chief and long > 2: style, em = BOLD, 1.12
        elif not n or n == long - 1 and long >= 4 and len(w[0]) > 3 or long == 2 and w is chief: style, em = SCRIPT, 1.52
        elif long == 2: style, em = BOLD, 1.05
        else: style, em = (THIN, .92) if len(w[0]) <= 3 else (PLAIN, 1.0)
        done.append(((w[0][:1].upper() + w[0][1:], *w[1:]) if not n else w, style, em))
    return done


def stairs(L, words, chief, y, x=None, room=.74, most=.098, high=.20):
    """Rows of words that overlap a little, each one step further to the right."""
    done = dressed(words, chief); rows = shared([(w[0][0], w) for w in done], 1 if len(words) < 3 and sum(len(w[0]) for w in words) < 14 or len(words) == 1 else 2 if len(words) < 6 else 3); rows = [[v[1] for v in row] for row in rows]; step = .075
    size = [most * (1.0 if n < len(rows) - 1 or len(rows) == 1 else 1.10) for n in range(len(rows))]; k = min([1] + [(room - step * n) / (wide_of(row) * em) for n, (row, em) in enumerate(zip(rows, size))] + [high * L.ratio / (1.0 * sum(size))]); size = [v * k for v in size]; far = max(step * n + wide_of(row) * em for n, (row, em) in enumerate(zip(rows, size))); left = .48 - far / 2 if x is None else x
    for n, (row, base) in enumerate(zip(rows, size)):
        y += (.92 if not n else .86) * base / L.ratio; at = left + step * n; gap = .20 * base * sum(em for *_, em in row) / len(row)
        for w, style, em in row:
            wide = s.width(w[0], style['font'], style['track']) * em * base; p = L.text(w, at + wide / 2, y, em * base, .05, 'write' if style is SCRIPT else 'fade', **style); p.update(shade=.55, sound='write' if style is SCRIPT else 'thud' if style is BOLD else 'tick'); at += wide + gap
    return y


def stage(L, part, key, rest, tone, i, mates=()):
    words = L.words; r = L.ratio; big = [w for w in words if w not in rest]; chief = big[0] if big else max(words, key=lambda w: len(w[0])); low = max(L.chin + .022, .520); u = L.u(.04)
    if part in PAGES: L.add(dict(kind='hung', by='tutorial', mode=part, head=L.head, start=max(0, L.start - .03), end=L.until, spot=(0, 0, .5), files=[], told=[], behind=False, how='', words=words, big=chief, sound='spin')); return
    if part == 'word':
        sentence(L, words, low + .075, .092, .76, .05, 'fade', x=.48, area=(L.chin + .022, .662), **BOLD)
        return
    if part == 'pair' and two([w[0] for w in words]):
        found = two([w[0] for w in words]); cut = next((n for n, w in enumerate(words) if plain(w[0]) == found[1][1]), 1); cut = max(1, cut); halves = [words[:cut], words[cut:]]
        for n, (group, x) in enumerate(zip(halves, (.265, .695))):
            row = [((w[0][:1].upper() + w[0][1:], *w[1:]) if not k else w, SCRIPT if not k else BOLD, 1.45 if not k else .95) for k, w in enumerate(group)]; em = min(.072, .37 / wide_of(row)); at = x - wide_of(row) * em / 2; gap = .20 * em * sum(v for *_, v in row) / len(row)
            for w, style, k in row: wide = s.width(w[0], style['font'], style['track']) * em * k; p = L.text(w, at + wide / 2, low + .038, em * k, .06, 'write' if style is SCRIPT else 'fade', **style); p.update(shade=.6, sound='tick'); at += wide + gap
            L.add(dict(kind='tutor_poster', start=group[0][1] - .05, end=L.until, spot=L.at(x, low + .058 + .115, .04), wide=.230 * u, file=found[n][0], word=found[n][1], behind=False, how='', sound='pop'))
        return
    if part == 'card':
        file = props.thing([w[0] for w in words], [chief[0]]); lines = shared(words, 1 if sum(len(w[0]) + 1 for w in words) < 15 else 2); em = min(.060, *(.44 / (sum(s.width(w[0], **LIST) for w in v) + .28 * (len(v) - 1)) for v in lines)); y = low + .095
        L.add(dict(kind='tutor_glass', start=L.start - .04, end=L.until, spot=L.at(.48, y, .04), box=(.74 * u, .250 * u), file=file, behind=False, how='', sound='pop')); at = y - .018 - .55 * em * (len(lines) - 1) / r
        for v in lines:
            x = .345
            for w in v: wide = s.width(w[0], **LIST) * em; p = L.text(w, x + wide / 2, at + .30 * em / r, em, .041, 'write', **LIST); p.update(flat=True, sound='tick'); x += wide + .28 * em
            at += 1.12 * em / r
        return
    if part == 'gem':
        L.add(dict(kind='tutor_gem', start=L.start - .05, end=L.until, spot=L.at(.165, low + .075, .06), size=.090 * L.u(.06), number=ordinal([w[0] for w in words]) or 1, behind=False, how='', sound='spin')); stairs(L, words, chief, low, .275, .585, .088); return
    y = stairs(L, words, chief, low, high=.13 if part == 'count' else .19)
    if part == 'count':
        many = steps([w[0] for w in words]) or 3; at = next((w[1] for w in words if plain(w[0]) in NUMBER), L.start); wide = min(.215, .72 / many)
        for n in range(many): L.add(dict(kind='tutor_gem', start=at + .16 * n, end=L.until, spot=L.at(.48 + (n - (many - 1) / 2) * wide, .722 + .004 * n, .05), size=.40 * wide * L.u(.05), number=n + 1, behind=False, how='', sound='pop'))
    if part == 'gallery': L.add(dict(kind='tutor_row', start=max(0, L.start), end=L.until, spot=L.at(.5, max(.235, L.crown - .010), -.10), wide=.235 * L.u(-.10), things=[], behind=True, how='', sound='spin'))


def write(L, words, x, y, em, room, style=LIST, middle=False):
    """Words in rows of `room`, letter after letter; returns them and the next free height."""
    rows, now = [], []; words = first_large(words)
    for w in words:
        if now and (sum(s.width(v[0], **style) for v in [*now, w]) + .28 * len(now)) * em > room: rows.append(now); now = []
        now.append(w)
    done = []
    for row in [*rows, now]:
        long = (sum(s.width(v[0], **style) for v in row) + .28 * (len(row) - 1)) * em; k = min(1, room / long); at = x - long * k / 2 if middle else x; y += .5 * 1.18 * em / L.ratio
        for w in row: wide = s.width(w[0], **style) * em * k; p = L.text(w, at + wide / 2, y + .36 * em / L.ratio, em * k, 0, 'write', **style); p.update(flat=True, sound='tick'); done.append(p); at += wide + .28 * em * k
        y += .5 * 1.18 * em / L.ratio
    return done, y


def told(scene, page, more, things, number):
    """The words of a page. more: the word lists of the lines that belong to its list."""
    L = Flat(scene, page, page.pop('words')); r = L.ratio; page.pop('big'); words = L.words; done = []; a, b = page['start'], page['end']
    if page['mode'] == 'lesson':
        text = [w[0] for v in (words, *more) for w in v]; file = props.thing([w[0] for w in words]) or props.thing(text) or (things[number % len(things)][0] if things else props.things([], 1)[0]); chief = max(words, key=lambda w: (props.thing([w[0]]) == file, len(w[0])))
        em = .064; rows = write(L, words, .315, .2, em, .55, dict(font='type', track=-.03))[1]; high = (rows - .2) / 2; done += write(L, words, .315, .222 - high, em, .55, dict(font='type', track=-.03))[0]
        page.update(number=number, file=file, word=plain(chief[0]).upper(), sign=plain(max((w[0] for v in more for w in v), key=len, default='')), box=(.115, .300 * r, .475, .300 * r + .640) if more else (.255, .300 * r, .705, .300 * r + .800), stars=[]); y = .318
        for group in more: page['stars'].append((group[0][1] - .06, .530, y * r + .5 * 1.18 * .047)); new, y = write(L, group, .575, y, .047, .300); done += new; y += .024
        page['cuts_at'] = [a + .30 + (b - a - .85) * k / 5 for k in range(6)]; page['beats'] = [(v, 'tick') for v in page['cuts_at'][1:]] + [(page['cuts_at'][3] + .02, 'pop')] + [(v[0], 'ping') for v in page['stars']]
    else:
        from .amber import card_shape
        shape = card_shape(page['files'][0]) if page['files'] else 1.6; wide = .76 if shape < 1 else min(.52, .86 / shape); high = wide * shape; y0 = .43 * r - high / 2; page.update(box=(.48 - wide / 2, y0, .48 + wide / 2, y0 + high)); cut = (len(words) + 1) // 2 if len(words) > 2 else len(words); page['pointers'] = []; page['beats'] = []
        for n, group in enumerate(v for v in (words[:cut], words[cut:]) if v):
            down = not n; x = .62 if down else .30; edge = page['box'][3] if down else page['box'][1]; tip = edge + (.085 if down else -.085); long = write(L, group, .48, 0, .060, .62)[1]; new, _ = write(L, group, .48, tip / r + .008 if down else tip / r - .008 - long, .060, .62, middle=True); done += new; page['pointers'].append((group[0][1] - .12, x, edge + (-.05 if down else .05), tip)); page['beats'].append((group[0][1] - .12, 'draw'))
    page['told'] = done


def finish(scene, clips, end):
    """Lines of one lesson become one page; after a page the camera starts near him and draws back a little; all scenes change through a short blur."""
    pieces, keys = scene['pieces'], scene['keys']; scene.update(grade='tutorial', push=.012, draw=.20, draw_long=1.3, bad=[], flash=[], haze=[], green=[]); things = named([c['text'] for c in clips], 9); starts = [k[0] for k in keys]; number = 0
    for n, (at, view, hard) in enumerate(keys):
        paged = n and clips[n - 1]['part'] in PAGES
        if clips[n]['part'] in PAGES or paged: keys[n] = (at, view, True)
        elif n: keys[n] = (at, view, False)
        if n and clips[n]['part'] != 'point' and (paged or clips[n]['part'] in PAGES): scene['haze'].append(at)
    scene['draws'] = s.seldom([k for k, _, hard in keys if hard] + [starts[0]])
    lit = []
    for a, b, clip in zip(starts, [*starts[1:], end + 1], clips):
        if clip['part'] not in PURPLE and not (clip is clips[-1]): continue
        if lit and a - lit[-1][1] < 1.0: lit[-1][1] = max(b, lit[-1][1])
        else: lit.append([a, max(b, a + 1.5)])
    scene['purple'] = [tuple(v) for v in lit]
    pages = sorted((p for p in pieces if p['kind'] == 'hung'), key=lambda p: p['start']); open_ = None; lists = {}
    for page in pages:
        if page['mode'] == 'point' and open_: lists[id(open_)].append(page['words']); open_['end'] = page['end']
        else: open_ = page if page['mode'] == 'lesson' else None; lists[id(page)] = []
    pieces[:] = [p for p in pieces if p['kind'] != 'hung' or p['mode'] != 'point']; said = 0
    for page in [p for p in pieces if p['kind'] == 'hung']:
        group = [p for p in pieces if p['kind'] == 'card' and page['start'] - .1 <= p['start'] < page['end']]; pieces[:] = [p for p in pieces if not any(p is g for g in group)]; page['files'] = [frames(p['file'])[0] if str(p['file']).lower().endswith(VIDEO) else p['file'] for p in group][:1]
        if page['mode'] == 'lesson': gem = max((p for p in pieces if p['kind'] == 'tutor_gem' and p['start'] < page['start']), key=lambda p: p['start'], default=None); number = gem['number'] if gem and page['start'] - gem['end'] < .3 and gem['size'] > .08 else number + 1
        told(scene, page, lists[id(page)], things, number)
    for glass in [p for p in pieces if p['kind'] == 'tutor_glass']:            # a given picture or logo lies in the glass card itself
        group = [p for p in pieces if p['kind'] == 'card' and glass['start'] - .1 <= p['start'] < glass['end']]; pieces[:] = [p for p in pieces if not any(p is g for g in group)]; glass['file'] = group[0]['file'] if group else glass['file']
    for row in [p for p in pieces if p['kind'] == 'tutor_row']: row['things'] = [(f, w) for f, w in things]; row['end'] = min([row['start'] + 3.4, end] + [p['start'] for p in pieces if p['kind'] == 'hung'])          # the posters stay while he goes on speaking
    rows = [p['end'] for p in pieces if p['kind'] == 'tutor_row']
    if rows and scene['purple']: scene['purple'][0] = (scene['purple'][0][0], max(scene['purple'][0][1], rows[0]))          # as long as the posters hang there, their light is on


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
