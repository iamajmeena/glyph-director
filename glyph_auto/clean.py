"""Clean White: how its one reel is built, line by line. Small white words above the head, one at a time; a line that matters stands as a small stack there.
In between the picture changes completely, and there is something to SEE: photos with handles, two-tone panels cut by a slanted line, a pile of screens, a laptop, the logo on a cube, a calendar,
pixel icons round one giant word. A thing that is talked about floats beside the words (props.py). Red only for bad news."""
from . import amber, cards as logos, props, space as s
from .reading import put as sentence
from .amber import BOTTOM, EDGE, LEFT, TOP, WALL, faults                        # one free area and one face check for every style
from .brush import Flat, strong
from .paper import VIDEO, frames

# tiny: one small word after the other above the head. lead: a small stack above the head, the chief word larger (red, in the dark, for bad news). bar: on the chest, a red bar under the chief word.
# search: the strong word is typed into a search bar above his head.
# whole pages without him. column, grid, giant, dates: words. photo: one to three pictures one after the other. full: one tall picture over the whole page. panels: a two-tone picture for every line, cut by slanted lines.
# pile: screens thrown on a pile. laptop: a picture or the words on its screen. cubes: the logo on a cube
SEEN = ('photo', 'full', 'panels', 'pile', 'laptop', 'cubes')                   # pages that show a picture
PAGES = ('column', 'grid', 'giant', 'dates', *SEEN)
HELD = True                                                                    # lines inside one shot share its camera
PARTS = {'tiny': ('low', .84, .50, .470), 'lead': ('low', .84, .50, .470), 'bar': ('low', 1.06, .50, .400), 'search': ('low', .84, .50, .470), **{k: ('page', .84, .50, .470) for k in PAGES}}
LOUD_PARTS = ('lead', 'bar', 'search', *PAGES)
NEEDS_WORD = ('lead', 'bar', 'grid', 'giant', 'dates', 'search')
CENTRED = tuple(PARTS)
STEADY = ALONE = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, ('lead', 'bar', 'giant'), (), LOUD_PARTS
SOUNDS = {**{k: 'cover' for k in PAGES}, 'lead': 'loud', 'bar': 'back', 'giant': 'back', 'search': 'loud'}
SET = dict(font='bold', track=-.045)
MANY = set('many hundreds thousands lots every all list files clips videos leads sab saare saari bahut kitne kitni hazaron lakhon har dher storage cache media photos'.split())

DATES = set('date din kal parso month mahina mahine year saal week hafta schedule calendar monday tuesday wednesday thursday friday saturday sunday somvar deadline'.split())


def plain(w): return w.strip('.,!?').lower()


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins. Calm words above the head, every third or fourth line another picture, never the same one twice within six lines."""
    result, recent, calm = [], [], 9; shows = [any(not v.get('logo') for v in w.get('pictures', ())) for w in wishes]; logo = [any(v.get('logo') for v in w.get('pictures', ())) for w in wishes]
    count = [sum(not v.get('logo') for v in w.get('pictures', ())) for w in wishes]; tall = [any(not v.get('logo') and amber.card_shape(v['file']) > 1.45 for v in w.get('pictures', ())) for w in wishes]
    for i, words in enumerate(lines):
        has = keys[i] is not None and len(plain(words[keys[i]])) >= 3; soon = not feels[i] and any(feels[i + 1:i + 2]) and calm < 4; last = recent[-1] if recent else ''; key = plain(words[keys[i]]) if has else ''; many = any(plain(w) in MANY for w in words)
        if shows[i]: part = 'panels' if any(shows[max(0, i - 1):i] + shows[i + 1:i + 2]) else 'pile' if count[i] > 2 and 'photo' in recent else 'photo' if count[i] > 1 else 'full' if tall[i] else 'laptop' if 'photo' in recent[-10:] else 'photo'
        elif logo[i]: part = 'cubes'
        elif not i: part = 'lead'
        elif i == len(lines) - 1 and has and not feels[i] and last not in PAGES: part = 'search'          # the reel ends on a search bar
        elif feels[i] == 'bad' and has and (calm or last in PAGES): part = next((p for p in ('lead', 'bar', 'giant') if p not in recent[-6:]), 'bar')
        elif has and calm >= (1 if feels[i] else 2) and not soon and last not in PAGES:
            pool = (['dates'] if any(plain(w) in DATES for w in words) else []) + (['grid'] if many and 2 < len(words) < 7 else []) + (['giant'] if len(key) < 9 and len(words) > 1 else []) + (['column'] if len(words) < 6 else []) + ['lead']; age = lambda p: next((n for n, r in enumerate(reversed(recent)) if r == p), 99); part = max(pool, key=age); part = part if age(part) >= 6 else 'tiny'          # the one not seen for the longest time
        else: part = 'tiny'
        part = wishes[i].get('part') or part; new = not i or part in PAGES or part == 'search' or last in PAGES or (part == 'bar') != (last == 'bar') or wishes[i].get('scene', False)
        calm = 0 if part in LOUD_PARTS else calm + 1; result.append((part, bool(new))); recent.append(part)
    return result


def tinies(L, words, y, most=.074, fill='white', how='cut'):
    return sentence(L, words, y, max(most, .086), .74, .04, how, 'bold', -.035, up=fill == 'white', fill=fill, **({'area': (TOP + .004, L.crown - .012), 'other': (L.chin + .012, BOTTOM - .008)} if fill == 'white' and hasattr(L, 'crown') else {}))


def ladder(L, words, big, x, foot, wide, high, z=.04, small=.066, most=.150, light=False, hue='white'):
    """Rows on one left edge, small ones and the strong word large; the last row stands on `foot`. Returns [(piece, x of its left edge, its width)]."""
    rows = []
    for w in words:
        if w in big: rows.append([True, [w]])
        elif rows and not rows[-1][0] and len(' '.join(v[0] for v in rows[-1][1]) + w[0]) < 15: rows[-1][1].append(w)
        else: rows.append([False, [w]])
    long = lambda r: sum(s.width(w[0], **SET) for w in r[1]) + .25 * (len(r[1]) - 1); ems = [min(most if r[0] else small, wide / long(r)) for r in rows]; step = [e * (.82 if r[0] else 1.0) for e, r in zip(ems, rows)]; k = min(1, high * L.ratio / sum(step)); y, done = foot - k * sum(step) / L.ratio, []
    for r, e, up in zip(rows, ems, step):
        e *= k; y += k * up / L.ratio; at = x
        for w in r[1]:
            half = s.width(w[0], **SET) * e / 2; p = L.text(w, at + half, y - .06 * e / L.ratio, e, z, 'hop' if r[0] else 'fade', fill=hue if r[0] else 'white', **SET); p.update(shade=.5, sound='thud' if r[0] else 'tick'); done.append((p, at, 2 * half)); at += 2 * half + .25 * e
    return done


def stage(L, part, key, rest, tone, i, mates=()):
    words = L.words; big = [w for w in words if w not in rest]
    if part in PAGES: L.add(dict(kind='hung', by='clean', mode=part, start=max(0, L.start - .03), end=L.until, spot=(0, 0, .5), files=[], told=[], behind=False, how='', words=words, big=big or words[-1:], sound='spin')); return
    if part == 'search':
        y = max(TOP + .085, L.crown - .034); hero = big[0] if big else words[-1]; z = .04; wide = min(.62, max(.40, s.width(hero[0], 'bold', -.03) * .058 + .24)); u = L.u(z); tinies(L, words, y - .052)
        L.add(dict(kind='search', start=L.start, end=L.until, spot=L.at(.5, y - .010, z), text=hero[0], tell=hero[1], box=(wide * u, .098 * u), em=.058 * u, behind=False, how='', sound='keys')); return
    if part == 'tiny': tinies(L, words, max(TOP + .03, L.crown - .030)); return
    thing = props.thing([w[0] for w in rest], [w[0] for w in big])               # the thing itself floats beside the words, on the free side of his head
    if thing and part in ('lead', 'bar'): said = next((w for w in [*big, *rest] if props.thing([w[0]]) == thing), words[0]); L.add(dict(kind='float', file=thing, start=said[1], end=L.until, spot=L.at(*((.765, max(TOP + .075, L.crown - .055)) if part == 'lead' else (.800, max(TOP + .06, L.crown - .045))), -.04), size=.185 * L.u(-.04), behind=True, how='', sound='pop'))
    if part == 'lead':
        bad = tone == 'bad'; foot = max(TOP + .10, L.crown - .012); made = ladder(L, words, big, LEFT + .055, foot, .74, foot - TOP - .004, hue='lamp' if bad else 'white')
        if bad:
            L.add(dict(kind='dusk', start=L.start - .03, end=L.until, spot=(0, 0, -.2), behind=True, how=''))
            for p, *_ in made:
                if p['fill'] == 'lamp': p.update(glow=0, shade=0, ember=True)
    else:
        top = max(L.chin + .045, .57); made = ladder(L, words, big, LEFT + .055, min(BOTTOM - .02, top + .15), .70, .15, .06, .062, .135)
        for p, x, wide in made:
            if any(p['start'] == w[1] for w in big): u = L.u(.05); y = s.on_screen(p['spot'], L.view, L.ratio)[1]; e = p['size'] / L.u(.06); L.add(dict(kind='redbar', start=p['start'], end=L.until, spot=L.at(x - .045, y + .10 * e / L.ratio, .05), box=((wide + .09) * u, .42 * e * u), behind=False, how='', sound='spin'))


def told(scene, page):
    """The words of a page without him."""
    L = Flat(scene, page, page.pop('words')); words, big, mode = L.words, page.pop('big'), page['mode']; r = L.ratio; done = []; ink = lambda p: (p.update(flat=True, shade=0), p)[1]
    if mode == 'cubes': done = tinies(L, words, .318, .085); [p.update(flat=True, shade=0) for p in done]
    elif mode in ('pile', 'laptop'):
        done = tinies(L, words, .700 if mode == 'pile' else .285, .088, 'soot') if mode == 'pile' or page['files'] else screen_words(L, words, big); [p.update(flat=True, shade=0) for p in done]; page['drops'] = [w[1] for w in words]
    elif mode in ('panels', 'full'):                                            # small words, the strong one across the cut, small words again
        hero = big[0] if len(plain(big[0][0])) > 2 else max(words, key=lambda w: len(plain(w[0]))); before, after = [w for w in words if w[1] < hero[1]], [w for w in words if w[1] > hero[1]]; em = L.fit(hero[0], 'bold', .74, .185, -.055); half = s.width(hero[0], 'bold', -.055) * em / 2; y = .488; p = L.text(hero, .485, y, em, 0, 'hop', font='bold', track=-.055); p.update(shade=.35, sound='thud'); done = [p]
        for some, y, right in ((before, y - em * .78 / r - .006, False), (after, y + .038, True)):
            if not some: continue
            text = [w[0] for w in some]; e = min(.066, .70 / (sum(s.width(v, **SET) for v in text) + .25 * (len(text) - 1))); wide = e * (sum(s.width(v, **SET) for v in text) + .25 * (len(text) - 1)); x = max(.07, min(.90 - wide, .485 + half - wide if right else .485 - half))
            for w in some: k = s.width(w[0], **SET) * e / 2; p = L.text(w, x + k, y, e, 0, 'fade', **SET); p.update(shade=.40, sound='tick'); done.append(p); x += 2 * k + .25 * e
    elif mode == 'dates':
        hero = big[0]; em = L.fit(hero[0], 'hand', .46, .150, 0); p = L.text(hero, .485, .49, em, 0, 'write', font='hand', fill='soot', track=0); done = [ink(p)]; p['sound'] = 'draw'; page['mark'] = hero[1]; small = tinies(L, [w for w in words if w is not hero], .345, .078, 'soot'); done += [ink(w) for w in small]
    elif mode == 'column':                                                        # one word under the other, black on white; the column climbs so that the newest one stays near the middle
        pitch = .062; count = len(words); start = max(.36, .47 - .5 * pitch * (count - 1))
        for n, w in enumerate(words): em = L.fit(w[0], 'bold', .70, .112 if w in big else .092, -.045); done.append(ink(L.text(w, .5, start + pitch * n, em, 0, 'mist', fill='soot', **SET)))
    elif mode == 'giant':
        hero = big[0]; text = plain(hero[0]).upper(); em = min(.80 / s.width(text, 'bold', -.055), .46); page['icons'] = props.things([hero[0], *(w[0] for w in words)], 4); y = .455 + .5 * em * s.cap('bold') / r; p = L.text((text, *hero[1:]), .485, y, em, 0, 'hop', font='bold', track=-.055); p.update(flat=True, sound='thud'); done = [p]; small = [w for w in words if w is not hero]; groups = [g for g in ([w for w in small if w[1] < hero[1]], [w for w in small if w[1] > hero[1]]) if g]
        for n, g in enumerate(groups):
            text = ' '.join(w[0] for w in g); e = L.fit(text, 'bold', .60, .062, -.02); after = g[0][1] > hero[1]; at = y + (.030 if after else -em * s.cap('bold') / r - .012) + (.020 if after else 0); p = L.text((text, *g[0][1:]), .485, at, e, 0, 'cut', font='bold', track=-.02); p.update(flat=True, sound='click', strip=((s.width(text, 'bold', -.02) + .8) * e, 1.32 * e)); done.append(p)
    elif mode == 'grid':
        hero = big[0]; small = [w for w in words if w is not hero]; em = L.fit(hero[0], 'bold', .50, .074, -.03); page.update(hit=hero[1], full=max(words[-1][1], L.start + .5), pill=(s.width(hero[0], 'bold', -.03) + 1.2) * em); p = L.text(hero, .5, .47 + .36 * em / r, em, 0, 'cut', font='bold', track=-.03); p.update(flat=True, sound='click'); done = [p]
        half = (len(small) + 1) // 2
        for row, y in ((small[:half], .268), (small[half:], .690)):             # the other words stand above and below the squares, spread from edge to edge
            if not row: continue
            e = min(.066, .72 / (sum(s.width(w[0], **SET) for w in row) + .4 * (len(row) - 1))); wides = [s.width(w[0], **SET) * e for w in row]; gap = (.76 - sum(wides)) / (len(row) - 1) if len(row) > 1 else 0; x = .12 if len(row) > 1 else .5 - wides[0] / 2
            for w, wide in zip(row, wides): done.append(ink(L.text(w, x + wide / 2, y, e, 0, 'cut', fill='soot', **SET))); done[-1]['sound'] = 'tick'; x += wide + gap
    else:
        edge = max((min(.78, .72 / v) * v for v in map(amber.card_shape, page['files'][:3])), default=.72) / 2 / r; hero = big[0]; before = [w for w in words if w[1] < hero[1]]; after = [w for w in words if w[1] >= hero[1]]
        for some, y, most in ((before, .455 - edge - .042, .060), (after, .455 + edge + .078, .092)):
            if not some: continue
            from .reading import rows as even
            long = lambda v: sum(s.width(w[0], **SET) for w in v) + .25 * (len(v) - 1); lines = even(some, 1, 2) if .74 / long(some) < .054 and len(some) > 3 else [some]; e = min(most, *(.74 / long(v) for v in lines)); y -= 1.12 * e / r * (len(lines) - 1) if some is before else 0
            for w, x, y in [(w, .5 - e * long(v) / 2 + e * (long(v[:n]) + .25 if n else 0), y + 1.12 * e / r * m) for m, v in enumerate(lines) for n, w in enumerate(v)]: half = s.width(w[0], **SET) * e / 2; done.append(ink(L.text(w, x + half, y, e, 0, 'fade', fill='soot', **SET))); done[-1]['sound'] = 'tick'; x += 2 * half + .25 * e
    page['told'] = done


def screen_words(L, words, big):
    """The line as a headline on the laptop: every word on its own row, the strong one largest."""
    em = min(.105, .40 / max(s.width(w[0].upper(), 'black', -.05) for w in words)); y = .455 - (len(words) - 1) * .45 * em / L.ratio; done = []
    for n, w in enumerate(words[:4]): p = L.text((' '.join(v[0] for v in words[3:]) if n == 3 else w[0], *w[1:]), .485, y + n * .90 * em / L.ratio, em, 0, 'fade', font='black', track=-.05, fill='lamp'); p['text'] = p['text'].upper(); done.append(p)
    return done


def finish(scene, clips, end):
    pieces, keys = scene['pieces'], scene['keys']; scene.update(grade='clear', push=.010, bad=[], flash=[])
    for n, (at, view, hard) in enumerate(keys):
        if not hard and n: keys[n] = (at, keys[n - 1][1], False)
    for page in [p for p in pieces if p['kind'] == 'hung']:
        group = [p for p in pieces if p['kind'] == 'card' and page['start'] - .1 <= p['start'] < page['end']]; files = [p['file'] for p in group][:6]; pieces[:] = [p for p in pieces if not any(p is g for g in group)]
        page['film'] = bool(files) and str(files[0]).lower().endswith(VIDEO) and page['mode'] in ('photo', 'full'); page['files'] = frames(files[0]) if page['film'] else [frames(f)[0] if str(f).lower().endswith(VIDEO) else f for f in files]; page['logo'] = logos.MARKS.get(files[0]) if files else None
        if page['mode'] == 'photo' and len(files) > 1: page['files'] = page['files'][:3]; page['each'] = min(.62, .72 * (page['end'] - page['start']) / len(page['files'])); page['cuts'] = [page['start'] + page['each'] * k for k in range(1, len(page['files']))]
        told(scene, page)
    pages = sorted((p for p in pieces if p['kind'] == 'hung'), key=lambda p: p['start'])
    for a, b in zip(pages, pages[1:]):                                          # the panels of the lines before stay on the page, three at most
        if a['mode'] == b['mode'] == 'panels' and b['start'] - a['end'] < .4: b['old'] = (a.get('old', []) + a['files'][:1])[-2:]; a['end'] = b['start']
    scene['swap'] = [p['start'] for n, p in enumerate(pages) if p['mode'] in SEEN and p['start'] > .4 and not (n and p['start'] - pages[n - 1]['end'] < .1)][::2]; scene['halo'] = [(c['start_frame'], 0) for c in ()] + [(k[0], k[0] + .9) for k, c in zip(keys, clips) if c['part'] in ('lead', 'search') and c['feel'] != 'bad' and k[0] > .5]
    cards = [p for p in pieces if p['kind'] == 'card']                          # a logo above the head: the small words of these seconds stand on the chest
    for p in pieces:
        if p['kind'] == 'word' and any(c['start'] - .1 <= p['start'] < c['end'] for c in cards) and s.on_screen(p['spot'], s.view_at(keys, p['start']), scene['ratio'])[1] < .5: view = s.view_at(keys, p['start'] + .02); x, _, z = p['spot']; p['spot'] = (x, s.in_world(.5, .665, z, view, scene['ratio'])[1], z)


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
