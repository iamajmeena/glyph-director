"""Minimal Text: how its one reel is built, line by line. A quiet green-grey room out of focus, a still camera and very small white words on his chest, one or two at a time.
Only the word that matters is larger, or stands behind his head. Now and then a white page: a flowing silk ground, a small tree, a picture card, one sentence in brackets."""
from . import amber, props, space as s
from .reading import held
from .amber import faults                                                      # one face check for every style
from .brush import Flat
from .night import plain
from .paper import VIDEO, frames
from .tutorial import two

# tiny: one or two small words at a time. pair: small words, the strong one larger under them. spread: three words far apart. behind: the strong word behind his head, the others small above it. stack: rows of one size that then find their own sizes
# script: the last word in elegant handwriting. select: a dotted frame round the word, a pointer pulls it into its place. silk, tree, card, bracket: a page fills the screen
PARTS = {**{p: ('low', .84, .50, .370) for p in ('tiny', 'pair', 'spread', 'stack', 'script', 'select')}, 'behind': ('top', .84, .50, .400), **{p: ('page', .84, .50, .400) for p in ('silk', 'tree', 'card', 'bracket')}}
PAGES = ('silk', 'tree', 'card', 'bracket')
REACH = {p: .10 for p in PARTS}                                                # measured: the camera stands still, his head takes 15-18 % of the height all the time
QUIET = ('tiny', 'spread')
LOUD_PARTS = tuple(p for p in PARTS if p not in QUIET)
NEEDS_WORD = ('pair', 'behind', 'script', 'select')
CENTRED = tuple(p for p in PARTS if p not in PAGES)
STEADY = ALONE = FILMED = True                                                 # the shot stays exactly as it was filmed
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, (), ('behind',), LOUD_PARTS
SOUNDS = {'pair': 'loud', 'behind': 'back', 'stack': 'dots', 'script': 'draw', 'select': 'picture', 'silk': 'cover', 'tree': 'draw', 'card': 'cover', 'bracket': 'dots'}
WORD, SCRIPT = dict(font='round', track=-.030), dict(font='monte', track=0)
SMALL, LARGE = .066, .104
TOOLS = set('text font edit editing design timeline size align select click cursor letter word title caption crop layer frame template photoshop canva effect preset plugin'.split())
JOIN = set('aur and or ya plus &'.split())


def halves(words):
    """Two sides of an "x and y": (what leads up to it, x, y), for the tree."""
    at = next((n for n, w in enumerate(words) if plain(w) in JOIN), 0)
    if not 0 < at < len(words) - 1 or len(words) > 9: return None
    left, right = words[at - 1], words[at + 1]; return (at - 1, at, at + 1) if min(len(plain(left)), len(plain(right))) >= 3 else None


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins. Most lines stay tiny: every accent needs quiet round it."""
    count = len(lines); begin = [w['words'][0][1] if w.get('words') else 1.2 * i for i, w in enumerate(wishes)]; result, recent, loud, page, behind = [], [], -9, -9, -9; order = ['pair', 'stack', 'select', 'pair', 'script', 'spread']
    for i, words in enumerate(lines):
        has = keys[i] is not None and len(plain(words[keys[i]])) >= 3; at = begin[i]; long = (begin[i + 1] if i + 1 < count else at + 1.6) - at; n = len(words)
        if wishes[i].get('pictures'): part = 'card'
        elif i < 2 and count > 3 and (not i or recent[-1] == 'silk'): part = 'silk'
        elif halves(words) and at - page >= 5 and long > .9: part = 'tree'
        elif has and feels[i] and at - behind >= 5: part = 'behind'
        elif at - loud < 1.6: part = 'tiny'
        elif i == count - 1 and has and n > 1: part = 'script'
        elif n >= 4 and at - page >= 9 and not feels[i] and long > 1.0 and 'bracket' not in recent[-12:] and i > 3: part = 'bracket'
        else:
            fits = {'pair': has and n > 1, 'stack': n >= 3 and long > 1.0, 'select': has and n <= 3 and 'select' not in recent[-6:], 'script': has and n > 1 and 'script' not in recent[-6:], 'spread': n == 3}
            if {plain(w) for w in words} & TOOLS and has and 'select' not in recent[-6:] and n <= 3: part = 'select'
            else: part = next((p for p in order if fits[p] and p != (recent[-1] if recent else '')), 'tiny')
            if part in order: order.remove(part); order.append(part)
        part = wishes[i].get('part') or part
        if part == 'tree' and not halves(words): part = 'bracket'
        if part in PAGES: page = at
        if part == 'behind': behind = at
        if part not in QUIET: loud = at
        result.append((part, True)); recent.append(part)
    return result


def wide_of(row, em=1, style=WORD): return (sum(s.width(w[0], **style) for w in row) + .24 * (len(row) - 1)) * em
def rows_of(words, room):
    """Words in rows not longer than `room` (in em)."""
    rows, now = [], []
    for w in words:
        if now and wide_of([*now, w]) > room: rows.append(now); now = []
        now.append(w)
    rows = [*rows, now] if now else rows
    from .reading import rows as even
    level = even(words, 1, len(rows)) if len(rows) > 1 else rows; return level if all(wide_of(v) <= room for v in level) else rows          # no single small word left over in the last row


def line(L, words, middle, y, em, room=.80, style=WORD, fill='veil', gap=.24, **more):
    """One row round `middle`, every word when it is said: it comes up a little out of nothing, its foot last."""
    if not words: return []
    em = min(em, room / max(.1, sum(s.width(w[0], **style) for w in words) + gap * (len(words) - 1))); at = middle - (sum(s.width(w[0], **style) for w in words) + gap * (len(words) - 1)) * em / 2; done = []
    for w in words: wide = s.width(w[0], **style) * em; p = L.text(w, at + wide / 2, y, em, more.get('z', .03), 'soft', fill=fill, **style); p.update({'shade': .35, 'sound': 'tick', 'rest': 1, **{k: v for k, v in more.items() if k != 'z'}}); done.append(p); at += wide + gap * em
    return done


def groups(words):
    """One or two words that are shown together."""
    done, now = [], []
    for w in words:
        if now and (len(now) == 2 or sum(len(v[0]) for v in now) + len(w[0]) > 11): done.append(now); now = []
        now.append(w)
    return [*done, now] if now else done


def lockup(L, words, chief, y, fill, middle=.48, small=SMALL, large=LARGE, script=False, room=.74, **more):
    """Small words, the strong one larger close under them, the rest small again. Returns the foot."""
    at = next((n for n, w in enumerate(words) if w is chief), 0); before, after = words[:at], words[at + 1:]; r = L.ratio
    for row in rows_of(before, room / small): y += .92 * small / r; line(L, row, middle, y, small, fill=fill, **more)
    style, em = (SCRIPT, 1.35 * large) if script else (WORD, large); em = min(em, room / s.width(chief[0], **style)); y += (.86 if before else .80) * em / r; line(L, [chief], middle, y, em, room, style, fill, sound='thud', rest=.42, **more)
    for row in rows_of(after, room / small): y += 1.06 * small / r; line(L, row, middle, y, small, fill=fill, **more)
    return y


def stage(L, part, key, rest, tone, i, mates=()):
    words = L.words; r = L.ratio; big = [w for w in words if w not in rest]; chief = big[0] if big else max(words, key=lambda w: len(w[0])); low = max(L.chin + .030, .525)
    if part in PAGES: L.add(dict(kind='hung', by='minimal', mode=part, head=L.head, start=max(0, L.start - .03), end=L.until, spot=(0, 0, .5), files=[], told=[], behind=False, how='', words=words, big=chief, sound='spin')); return
    if part == 'behind':
        at = words.index(chief); before, after = words[:at], words[at + 1:]; em = min(.30, .885 / s.width(chief[0], **WORD)); top = max(.150, L.crown - .010 - (.030 if before else 0)); high = s.cap('round') * em / r; y = min(L.chin - .02, max(top + (.032 if before else 0) + high, L.crown + .55 * high + .02))
        p = L.text(chief, .5, y, em, -.08, 'soft', fill='veil', behind=True, **WORD); p.update(rest=.30, flat=True, sound='thud'); half = s.width(chief[0], **WORD) * em / 2; em2 = min(SMALL, (2 * half if half > .25 else .8) / max(.1, wide_of(before))) if before else SMALL
        if before: cut = (len(before) + 1) // 2 if len(before) > 1 else 1; left = line(L, before[:cut], .5, y - high - .014, em2, behind=True, z=-.07); spread_to(L, left, .5 - max(half, .26), -1); right = line(L, before[cut:], .5, y - high - .014, em2, behind=True, z=-.07); spread_to(L, right, .5 + max(half, .26), 1)
        if after: [line(L, row, .48, low + .044 + .040 * n, SMALL) for n, row in enumerate(rows_of(after, .74 / SMALL))]
        return
    if part == 'tiny':
        for group, begin, end in held(words, getattr(L, 'stop', L.until), 22):
            for n, p in enumerate(line(L, group, .48, low + .042, SMALL * 1.15)): p.update(start=begin + .07 * n, end=end)
    elif part == 'spread' and len(words) > 1:
        wide = [s.width(w[0], **WORD) * SMALL for w in words]; gap = min(.13, (.70 - sum(wide)) / (len(words) - 1)); line(L, words, .48, low + .042, SMALL, gap=gap / SMALL)
    elif part == 'stack' and len(words) > 1:                                   # rows of one size first; when all is said, each finds its own
        rows = rows_of(words, .30 / SMALL); rows = rows if len(rows) > 1 else [[w] for w in words]; rows = rows if len(rows) < 5 else rows_of(words, .55 / SMALL); y = low; then = min(L.until - .5, words[-1][1] + .28); size = [min(.62 / wide_of(row), LARGE if chief in row else SMALL * 1.25 if len(row) == 1 and len(row[0][0]) > 4 else SMALL) for row in rows]; k = min(1, .205 * r / (.90 * sum(size))); foot = low
        for row, em in zip(rows, size):
            y += .040; em *= k; foot += .90 * em / r; made = line(L, row, .48, y, SMALL * .96); own = .24 * em; at = .48 - wide_of(row, em) / 2
            for p, w in zip(made, row): wide = s.width(w[0], **WORD) * em; p['settle'] = (max(then, w[1] + .05), L.at(at + wide / 2, foot, .03), em * L.u(.03)) if then > L.start + .4 else None; at += wide + own
    elif part == 'select':
        at = words.index(chief); before, after = words[:at], words[at + 1:]; y = low + (.030 if before else 0)
        if before: line(L, before, .48, low + .030, SMALL)
        em = min(LARGE * .85, .56 / s.width(chief[0], **WORD)); y += .95 * em / r + .012; half = s.width(chief[0], **WORD) * em / 2; p = line(L, [chief], .48, y, em, sound='click')[0]; p['how'] = 'drag'; u = L.u(.03)
        L.add(dict(kind='mini_select', start=chief[1], end=min(L.until, chief[1] + 1.5), spot=L.at(.48, y - .36 * em / r, .031), box=((2 * half + .070) * u, (.95 * em + .030) * u), u=u, behind=False, how='', sound=None))
        for n, row in enumerate(rows_of(after, .74 / SMALL)): line(L, row, .48, y + .050 + .040 * n, SMALL)
    else: lockup(L, words, chief, low, 'veil', script=part == 'script' and s.width(chief[0], **SCRIPT) * 1.35 * LARGE < .7)


def spread_to(L, row, edge, side):
    """The row ends at `edge`."""
    if not row: return
    r = L.ratio; xs = [s.on_screen(p['spot'], L.view, r)[0] for p in row]; z = row[0]['spot'][2]; own = [s.width(p['text'], **WORD) * p['size'] / L.u(z) / 2 for p in row]; d = edge - (xs[0] - own[0] if side < 0 else xs[-1] + own[-1])
    for p in row: x, y = s.on_screen(p['spot'], L.view, r); p['spot'] = L.at(x + d, y, z)


class Page(Flat):
    """A page that remembers the words put on it."""
    def __init__(self, *a): super().__init__(*a); self.pieces = []
    def text(self, *a, **more): self.pieces.append(super().text(*a, **more)); return self.pieces[-1]


def told(scene, page, number):
    """The words of a page."""
    L = Page(scene, page, page.pop('words')); r = L.ratio; words, chief = L.words, page.pop('big'); mode = page['mode']; dark = mode == 'silk' and number % 2; page['dark'] = bool(dark); fill = 'veil' if dark else 'veil_ink'; page['focus'] = []; page['beats'] = []; done = []
    keep = lambda made: done.extend(made)
    if mode == 'silk': page['seed'] = number; keep(gather_(L, lambda: lockup(L, words, chief, .420, fill, small=.064, large=.118, room=.78, z=0, shade=0)))
    elif mode == 'tree':
        a, b, c = halves([w[0] for w in words]); head, (x, y_) = words[:a], (words[a], words[c]); tail = words[c + 1:]; joint = words[b]; y = .250; title = max(head, key=lambda w: len(w[0])) if head else None
        if head: keep(gather_(L, lambda: lockup(L, head, title, y, fill, small=.054, large=.094, room=.70, z=0, shade=0)))
        top = .372; bar = .425; foot = .468; u = min(.235, .30); page['tree'] = dict(x=.48, top=top * r, bar=bar * r, foot=foot * r, half=u, start=max(page['start'] + .15, x[1] - .45), second=y_[1] - .25)
        for w, side in ((x, -1), (y_, 1)): em = min(.076, .40 / s.width(w[0], **WORD)); keep(gather_(L, lambda: line(L, [w], .48 + side * u, foot + .012 + .80 * em / r, em, .40, fill=fill, z=0, shade=0, rest=.55, sound='thud')))
        keep(gather_(L, lambda: line(L, [joint], .48, foot + .012 + .60 * .046 / r, .046, .2, fill=fill, z=0, shade=0)))
        for n, row in enumerate(rows_of(tail, .74 / .054)): keep(gather_(L, lambda: line(L, row, .48, .580 + .036 * n, .054, fill=fill, z=0, shade=0)))
        page['beats'] = [(page['tree']['start'], 'draw'), (page['tree']['start'] + .30, 'tick'), (page['tree']['second'], 'tick')]
    elif mode == 'bracket':
        rows = rows_of(words, .72 / .066); y = .440 - .020 * (len(rows) - 1)
        for row in rows: made = gather_(L, lambda: line(L, row, .48, y, .066, .74, fill=fill, z=0, shade=0)); keep(made); y += 1.12 * .066 / r
        page['bracket'] = (min(p['spot'][0] - s.width(p['text'], **WORD) * p['size'] / 2 for p in done), max(p['spot'][0] + s.width(p['text'], **WORD) * p['size'] / 2 for p in done), done[0]['spot'][1], done[-1]['spot'][1], .066, words[-1][1])
    else:
        found = held(words, page['end'], 22); shape = amber.card_shape(page['files'][0]) if page['files'] else 1.0; wide = min(.80, .78 / shape, .80 if shape < 1.2 else .60); high = min(1.05, wide * shape); top = .300 * r; page['box'] = (.48 - wide / 2, top, .48 + wide / 2, top + high)
        for group, begin, end in found:
            made = gather_(L, lambda: line(L, group, .48, .272, .068, .74, fill=fill, z=0)); keep(made)
            for n, p in enumerate(made): p.update(start=begin + .07 * n, end=end)
    page['told'] = done
    if page['start'] < .2 and done: first = min(done, key=lambda p: p['start']); first['start'] = min(first['start'], -.40)          # the very first picture already has its word


def gather_(L, work):
    """What `work` puts on the page."""
    before = len(L.pieces); work(); return L.pieces[before:]


def finish(scene, clips, end):
    """Hard cuts only between him and the pages; in between he is one still shot."""
    pieces, keys = scene['pieces'], scene['keys']; scene.update(grade='minimal', push=.004, bad=[], flash=[], haze=[], green=[]); number = 0
    for n, (at, view, hard) in enumerate(keys): keys[n] = (at, view, bool(n and ((clips[n]['part'] in PAGES) or (clips[n - 1]['part'] in PAGES))))
    for page in sorted((p for p in pieces if p['kind'] == 'hung'), key=lambda p: p['start']):
        group = [p for p in pieces if p['kind'] == 'card' and page['start'] - .1 <= p['start'] < page['end']]; pieces[:] = [p for p in pieces if not any(p is g for g in group)]; page['files'] = (frames(group[0]['file']) if str(group[0]['file']).lower().endswith(VIDEO) else [group[0]['file']]) if group else []; told(scene, page, number); number += page['mode'] == 'silk'


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
