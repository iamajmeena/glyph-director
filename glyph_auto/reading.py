"""Words must be readable (the owner, 23 Dec 2026): a short whole sentence stands at once and stays, instead of words that chase the voice."""
LEAST, WORDS, LETTERS = 1.9, 9, 46                                             # a sentence should stand this long before the next one, and is never longer than this
FLOW = .07                                                                     # its words come one right after the other


def _text(line): return ' '.join(str(w[0]) for w in line['words'])


def _join(a, b):
    """Two lines as one. What somebody chose for either of them is kept."""
    done = {**{k: v for k, v in b.items() if k != 'key'}, **{k: v for k, v in a.items() if k != 'key'}, 'words': [*a['words'], *b['words']]}; pictures = [*a.get('pictures', ()), *b.get('pictures', ())]
    if pictures: done['pictures'] = pictures
    if a.get('feel') or b.get('feel'): done['feel'] = a.get('feel') or b.get('feel')
    for line, before in ((a, 0), (b, len(a['words']))):
        if isinstance(line.get('key'), int) and 'key' not in done: done['key'] = line['key'] + before
    return done


def _close(a, b):
    """May these two neighbours stand in one sentence?"""
    return b['words'][0][1] - a['words'][-1][2] < .7 and not (a.get('part') and b.get('part')) and not str(a['words'][-1][0]).rstrip().endswith(('.', '?', '!', '।'))


def phrases(lines):
    """Lines that follow each other too fast become one short sentence; of all ways to put them together, the one in which every sentence stands long enough and none is long. A pause, a full stop, or parts chosen by hand for both keep lines apart."""
    n = len(lines); best = [0] + [1e9] * n; back = [0] * (n + 1); begin = [l['words'][0][1] for l in lines] + [lines[-1]['words'][-1][2] + .6] if n else []
    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            if i < j - 1 and not _close(lines[i], lines[i + 1]): break
            group = lines[i:j]; count = sum(len(l['words']) for l in group); letters = sum(len(_text(l)) + 1 for l in group)
            if i < j - 1 and (count > WORDS or letters > LETTERS or sum(bool(l.get('part')) for l in group) > 1): break
            long = begin[j] - begin[i]; cost = best[i] + 4 * max(0, LEAST - long) ** 2 + .30 * max(0, count - 6) + .5 * max(0, long - 2.8) * (j - i > 1) + .02 * (j - i)
            if cost < best[j]: best[j], back[j] = cost, i
    done, j = [], n
    while j:
        now = dict(lines[back[j]])
        for line in lines[back[j] + 1:j]: now = _join(now, line)
        done.append(now); j = back[j]
    return done[::-1]


def readable(edit):
    """The same edit with whole sentences, whose words are all there when the sentence begins. "reading": "spoken" in the edit brings every word only when it is said."""
    if edit.get('reading') == 'spoken' or edit.get('style') in ('youtube', 'amber') or edit.get('settled'): return edit
    lines = []
    for line in edit['lines'] if edit.get('phrased') else phrases(edit['lines']):
        first = line['words'][0][1]; lines.append({**line, 'words': [[w, round(min(a, first + FLOW * n), 3), max(b, round(min(a, first + FLOW * n), 3) + .05)] for n, (w, a, b) in enumerate(line['words'])]})
    return {**edit, 'lines': lines, 'settled': True}


def held(words, until, limit=18, least=.95):
    """Pieces of a sentence that take each other's place on one spot: [(words, from, to)]. Each stands long enough to be read; a sentence that is too quick for that stays whole."""
    if not words: return []
    begin = words[0][1]; quick = len(words) > 1 and words[-1][1] - begin <= 1.5 * FLOW * len(words); total = sum(len(w[0]) + 1 for w in words); many = max(1, min(-(-total // limit), int((until - begin) / least) or 1)); each = total / many; groups = [[]]; seen = 0
    for w in words:
        if groups[-1] and len(groups) < many and seen + .5 * len(w[0]) > each * len(groups): groups.append([])
        groups[-1].append(w); seen += len(w[0]) + 1
    starts = [begin + (until - begin) * n / len(groups) if quick else g[0][1] for n, g in enumerate(groups)]
    return [(g, a, b) for g, a, b in zip(groups, starts, [*starts[1:], until])]


def joined(words, until, limit=18, least=.95): return [(' '.join(w[0] for w in g), a, b) for g, a, b in held(words, until, limit, least)]


def rows(words, limit=18, most=3):
    """The words in as few rows as keep every row short, the rows about equally long."""
    total = len(' '.join(w[0] for w in words)); many = min(most, max(1, -(-total // limit)), len(words)); best = None                # limit 1: as many rows as allowed
    def cuts(first, left):
        if left == 1: yield [words[first:]]; return
        for n in range(first + 1, len(words) - left + 2):
            for more in cuts(n, left - 1): yield [words[first:n], *more]
    for way in cuts(0, many):
        long = max(len(' '.join(w[0] for w in r)) for r in way)
        if best is None or long < best[0]: best = (long, way)
    return best[1]


def put(L, words, y, most, room, z, how, font, track=0, limit=18, x=.5, up=False, pitch=1.06, until=None, area=None, other=None, small=.066, **more):
    """A sentence on one spot, in as many rows (one to three) as make it largest. up: the last row stands on y, otherwise the first one does. area: (top, foot) it has to stay between;
    other: a second such area with more room, for a sentence that would be smaller than `small` in the first. Returns the pieces."""
    from . import space as s
    done = []; high = s.cap(font); lowest, deepest = area or (0, 1)
    if deepest - lowest < .06: lowest, deepest = max(0, min(lowest, .70)), max(deepest, min(.77, lowest + .06), .06)          # a face that fills the frame leaves no room: a small sentence is better than none
    def best(group, top, foot):
        found = (0, [' '.join(w[0] for w in group)]); foot = max(foot, top + .05)
        for many in (1, 2, 3):
            way = [' '.join(w[0] for w in r) for r in rows(group, 1, many)] if many > 1 else [' '.join(w[0] for w in group)]
            em = min(most, *(room / max(.05, s.width(v, font, track)) for v in way), (foot - top) * L.ratio / (high + .24 + (len(way) - 1) * pitch))
            if em > 1.12 * found[0]: found = (em, way)
        return found
    for group, begin, end in held(words, until or getattr(L, 'stop', L.until), 2 * limit):
        top, foot, base, stand = lowest, deepest, y, up; em, way = best(group, top, foot)
        if other and em < small:
            wide, over = best(group, *other)
            if wide > em: em, way, (top, foot), stand = wide, over, other, False; base = top + high * em / L.ratio
        step = pitch * em / L.ratio; first = base - (len(way) - 1) * step if stand else base; first = min(foot - .24 * em / L.ratio - (len(way) - 1) * step, max(top + high * em / L.ratio, first))
        for n, text in enumerate(way): p = L.text((text, begin + .10 * n, end), x, first + n * step, em, z, how, font=font, track=track, **more); p['end'] = end; p['sound'] = 'tick'; done.append(p)
    return done
