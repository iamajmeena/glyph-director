"""YouTube Edit: a wide (16:9) teaching video, built from one long video. Most of the time he simply talks, as filmed and without captions.
When a thought needs a picture, ONE system of connected cards explains it over several sentences: a line runs from card to card and the camera follows it. Then he talks again."""
from . import amber, props, space as s
from .tutorial import NUMBER, ordinal
from .meaning import plain

# talk: nothing on the picture. spread: the words of one line far apart, left and right of his head. points: a glowing time line low on the picture, one dot for every line. steps: dark numbered cards that light up one by one. side: one card beside him
# note: a white page, a small picture and words that rise one by one. chain: his picture becomes a card, a line runs from it to card after card. orbit: things on a circle round one word. chapter: the name of a new part. prompt: a window in which the words are typed
PARTS = {**{p: ('low', .50, .50, .50) for p in ('talk', 'spread', 'points', 'steps', 'side')}, **{p: ('page', .50, .50, .50) for p in ('note', 'chain', 'orbit', 'chapter', 'prompt')}}
PAGES = ('note', 'chain', 'orbit', 'chapter', 'prompt')
LONG = ('points', 'steps', 'chain', 'orbit')                                   # one picture that goes on over several lines
REACH = {p: .10 for p in PARTS}
NEEDS_WORD, CENTRED = (), tuple(p for p in PARTS if p not in PAGES)
STEADY = ALONE = FILMED = FULL_WISHES = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, (), (), tuple(p for p in PARTS if p != 'talk')
SOUNDS = {'spread': 'picture', 'points': 'draw', 'steps': 'picture', 'side': 'picture', 'note': 'cover', 'chain': 'cover', 'orbit': 'cover', 'chapter': 'loud', 'prompt': 'cover'}
MOST = {'points': 5, 'steps': 6, 'chain': 4, 'orbit': 6}
WEAK = set('''aur ya to toh ki ka ke ko se mein me par pe hai hain tha thi the ho hota hoti hote hoga hogi raha rahi rahe jo wo woh yeh ye is us in un iska iske iski uska uske uski apna apne apni aap aapko aapke aapki aapka hum humein main maine mujhe mera mere meri
bhi hi na nahi kya kyunki kyuki agar lekin magar phir fir ab abhi jab tab wahan yahan kar karke karna karne karo kiya kiye ek wala wali wale liye sab bahut bohot thoda sa si and or the a an to of in on for is are was it this that you your we i so but if then with aaj wajah bhai basically actually matlab yaani hum jin jis'''.split())
ASKS = set('kyu kyun kaise kya why how what matlab yaani yani because kyunki asli sach real reason wajah'.split())
OPPOSE = set('difference farak fark compare vs versus alag'.split())
TYPED = set('prompt type likho likhiye command search code chatgpt claude ai'.split())


def short(words, most=3):
    """The few words of a line that carry it: what stands on a card."""
    kept = [w for w in words if plain(w) not in WEAK and len(plain(w)) > 1] or [w for w in words if len(plain(w)) > 2] or list(words); text = ' '.join(w.strip('.,!?।') for w in kept[:most]); return text[:1].upper() + text[1:]


def ends(words): return bool(words) and words[-1].rstrip()[-1:] in '.?!।'


def arrange(lines, keys, feels, wishes):
    """[(part, begins a new picture)]. Between two pictures he talks for at least four seconds; a list (first, second, third) always becomes a chain or steps."""
    n = len(lines); begin = [w['words'][0][1] if w.get('words') else 1.4 * i for i, w in enumerate(wishes)]; end = [w['words'][-1][2] if w.get('words') else 1.4 * i + 1.2 for i, w in enumerate(wishes)]; plan = [None] * n; free = 1.6; turn = {'list': 0, 'calm': 0}; i = 0
    def stretch(first, seconds, most):
        last = first
        while last + 1 < n and last + 1 - first < most and end[last + 1] - begin[first] <= seconds and begin[last + 1] - end[last] < 1.2: last += 1
        return last
    while i < n:
        if wishes[i].get('part'): plan[i] = (wishes[i]['part'], bool(wishes[i].get('scene', not i or plan[i - 1][0] != wishes[i]['part'] or wishes[i]['part'] not in LONG))); free = end[i] + (4 if plan[i][0] != 'talk' else 0); i += 1; continue
        said = {plain(w) for w in lines[i]}; many = next((NUMBER[w] for w in said if w in NUMBER), 0); listed = ordinal(lines[i]) == 1 or many >= 2 and any(ordinal(l) for l in lines[i + 1:i + 6]); part, last = 'talk', i
        if listed and begin[i] >= min(free, 2.5): part = ('chain', 'steps')[turn['list'] % 2]; turn['list'] += 1; last = stretch(i, 13, MOST[part] + 2)
        elif begin[i] >= free:
            if wishes[i].get('pictures'): part = 'side'
            elif said & OPPOSE: part = 'orbit'; last = stretch(i, 8, 5)
            elif said & TYPED and len(lines[i]) > 2: part = 'prompt'; last = stretch(i, 5, 3)
            elif said & ASKS or lines[i][-1].endswith('?'): part = 'note'; last = stretch(i, 5.5, 3)
            elif keys[i] is not None or feels[i]: part = ('spread', 'points', 'side', 'note')[turn['calm'] % 4]; turn['calm'] += 1; last = stretch(i, *{'points': (7, 4), 'note': (5.5, 3)}.get(part, (3, 1)))
        for k in range(i, last + 1):
            if wishes[k].get('part'): last = k - 1; break
            plan[k] = (part, k == i)
        if part != 'talk': free = end[last] + 4
        i = max(i, last) + 1
    return plan


def stage(L, part, key, rest, tone, i, mates=()):
    """Every line leaves one marker; finish() makes whole pictures of them."""
    big = [w for w in L.words if w not in rest]; L.add(dict(kind='youtube', part=part, start=max(0, L.start - .02), end=L.until, spot=(0, 0, .5), words=list(L.words), big=big[0] if big else None, head=(L.x, L.y, L.rx, L.ry), tone=tone, behind=False, how='', line=i))


# ---- one whole picture ------------------------------------------------------------------------------------------------------------

def rows_of(words, em, room, font='tight'):
    rows, now = [], []
    for w in words:
        if now and sum(s.width(v[0], font) for v in [*now, w]) + .26 * len(now) > room / em: rows.append(now); now = []
        now.append(w)
    return [*rows, now] if now else rows


def written(words, x, y, em, room, chief=None, font='tight', middle=True, lead=1.22, most=3):
    """Words in rows, each with its own place and time: [(text, x of its middle, y, em, start, is the strong one)] and the last line."""
    while len(rows_of(words, em, room, font)) > most and em > .012: em *= .94
    done = []
    for row in rows_of(words, em, room, font):
        wide = [s.width(w[0], font) * em for w in row]; at = x - (sum(wide) + .26 * em * (len(row) - 1)) / 2 if middle else x
        for w, v in zip(row, wide): done.append((w[0], at + v / 2, y, em, w[1], w is chief)); at += v + .26 * em
        y += lead * em
    return done, y - lead * em


def item(line, wish, used):
    """What one line puts on a card: a short text and a picture."""
    texts = [w[0] for w in line['words']]; picture = wish.get('icon') or next((p.get('logo') or p.get('file') for p in wish.get('pictures', ())), None); found = None if picture else props.thing(texts); found = None if found in used else found
    return dict(text=wish.get('text') or short(texts), note=wish.get('note', ''), start=line['start'] + .02, picture=str(picture or (found or '')) or None, tone=line['tone'])


def compose(group, wishes, ratio, end):
    """One picture out of the lines that belong together. All places are shares of the frame's width."""
    first, part, r = group[0], group[0]['part'], ratio; wish = wishes[first['line']]; words = [w for g in group for w in g['words']]; chief = next((g['big'] for g in group if g['big']), None); start = first['start']; hx, hy, hrx, hry = first['head']
    p = dict(kind='hung' if part in PAGES else 'youtube_top', by='youtube', mode=part, start=start, end=end, spot=(0, 0, .6), behind=False, how='', files=[], told=[], sound=None, beats=[], boxes=[], head=first['head']); used = []; items = []
    for g in group:
        w = wishes[g['line']]
        if w.get('skip'): continue
        for n, own in enumerate(w.get('items') or [None]):                      # one sentence can bring several cards: "items": [{"text", "icon", "note"}]
            one = item(g, {**w, **own} if own else w, used); used.append(one['picture']); items.append(one)
            if own: k = len(g['words']); one['start'] = own.get('at', g['words'][min(k - 1, n * k // len(w['items']))][1])
    title = wish.get('title')
    if part == 'spread':                                                        # left and right of his head, at the height of his chin
        text = wish.get('text'); cut = len(text.split('|')[0].split()) if text and '|' in text else 0; text = text and text.replace('|', ' '); words = [(v, words[min(n * len(words) // len(text.split()), len(words) - 1)][1], end) for n, v in enumerate(text.split())] if text else ([w for w in words if plain(w[0]) not in WEAK] or words)[:4]; count = len(words); cut = cut or (count + 1) // 2; left = words[:cut]; right = words[cut:]; y = min(.80, hy + .75 * hry) * r; p['text'] = []; em = .040
        for row, x0, x1 in ((left, .055, hx - hrx - .045), (right, hx + hrx + .045, .945)):
            if not row: continue
            room = x1 - x0; size = em
            while sum(s.width(w[0], 'tight') for w in row) * size + .4 * size * (len(row) - 1) > room and size > .012: size *= .95
            wide = [s.width(w[0], 'tight') * size for w in row]; gap = min(.075, (room - sum(wide)) / (len(row) + 1)); at = (x0 + x1) / 2 - (sum(wide) + gap * (len(row) - 1)) / 2
            for w, v in zip(row, wide): p['text'].append((w[0], at + v / 2, y, size, w[1], w is chief)); at += v + gap
        p['beats'] = [(v[4], 'tick') for v in p['text']]; p['boxes'] = [(x - s.width(t, 'tight') * e / 2, y_ - .75 * e, x + s.width(t, 'tight') * e / 2, y_ + .22 * e) for t, x, y_, e, *_ in p['text']]
    elif part == 'points':
        items = items[:MOST['points']]; count = len(items); y = .800 * r; x0, x1 = .13, .87; p['items'] = [{**v, 'x': x0 + (x1 - x0) * (n + .5) / count} for n, v in enumerate(items)]; p['y'] = y; room = .92 * (x1 - x0) / count; p['em'] = min([.024, *(room / s.width(v['text'], 'tight') for v in items)]); p['beats'] = [(v['start'] + .05, 'ping' if n == count - 1 else 'pop') for n, v in enumerate(items)]; p['boxes'] = [(.0, y - .012, 1, y + .012 + 2.2 * p['em'])]
    elif part == 'steps':
        items = items[:MOST['steps']]; count = len(items); gap = .014; wide = min(.185, (.90 - gap * (count - 1)) / count); high = min(.118, .32 * r); left = .5 - (wide * count + gap * (count - 1)) / 2; y = .93 * r - high; p['items'] = [{**v, 'box': (left + n * (wide + gap), y, left + n * (wide + gap) + wide, y + high)} for n, v in enumerate(items)]; p['beats'] = [(start + .05 + .09 * n, 'tick') for n in range(count)] + [(max(v['start'], start + .5), 'pop') for v in items[0:]]; p['boxes'] = [v['box'] for v in p['items']]
    elif part == 'side':
        one = items[0]; right = hx < .56; room = (hx + hrx + .06, .945) if right else (.055, hx - hrx - .06); wide = min(.27, room[1] - room[0]); x = (room[0] + room[1]) / 2; high = min(.62 * r, wide * .95); y = (.46 * r) - high / 2; p['card'] = (x - wide / 2, y, x + wide / 2, y + high); p['item'] = one; p['em'] = min(.026, .84 * wide / s.width(one['text'], 'tight')); p['beats'] = [(start, 'spin'), (start + .32, 'pop')]; p['boxes'] = [p['card']]
    elif part == 'note':
        text = wish.get('text'); words = [(v, words[min(n * len(words) // len(text.split()), len(words) - 1)][1], end) for n, v in enumerate(text.split())] if text else words; chief = chief if chief in words else max(words, key=lambda w: len(plain(w[0]))); icon = next((v['picture'] for v in items if v['picture']), None); p['icon'] = icon
        rows = rows_of(words, .050, .74); p['text'], foot = written(words, .5, (.47 if icon else .50) * r - .5 * 1.22 * .050 * (min(3, len(rows)) - 1) + .06 * bool(icon), .050, .74, chief); p['beats'] = [(start, 'pop')] * bool(icon) + [(v[4], 'tick') for v in p['text']]
    elif part == 'chain':
        items = items[:MOST['chain'] + 1]; label = title or (items[0]['text'] if len(items) > 2 else ''); cards = items[1:] if not title and len(items) > 2 else items; cards = cards[:MOST['chain']]; p['label'] = label; wide, high, gap = .235, .235, .085; me = (.09, .5 * r - .115, .09 + .41, .5 * r + .115); x = me[2] + gap; p['me'] = me; p['items'] = []
        for n, v in enumerate(cards): p['items'].append({**v, 'start': max(v['start'], start + .95 + .3 * n), 'box': (x, .5 * r - high / 2, x + wide, .5 * r + high / 2)}); x += wide + gap
        p['beats'] = [(start + .05, 'spin'), (start + .55, 'pop')] + [b for v in p['items'] for b in ((v['start'] - .22, 'draw'), (v['start'] + .05, 'pop'))]
        p['camera'] = [(start, .5)]
        for v in p['items']:                                                    # the camera follows the line, but never leaves the last two cards
            edge = v['box'][2] + .075; now = p['camera'][-1][1]
            if edge > now + .5: p['camera'].append((v['start'] - .30, edge - .5))
    elif part == 'orbit':
        import math
        middle = title or next((short([g['big'][0]]) for g in group if g['big']), items[0]['text']); things = [v for v in items if v['text'].lower() != middle.lower()][:MOST['orbit']]; count = max(1, len(things)); p['middle'] = middle; p['em'] = min(.044, .20 / s.width(middle, 'tightbold')); a, b = .335, .172; p['ring'] = (.5, .5 * r, a, b); p['items'] = []
        begin = {1: 0, 2: 180, 3: -90, 4: -135, 5: -90, 6: -120}.get(count, -90)
        for n, v in enumerate(things): q = math.radians(begin + 360 * n / count); p['items'].append({**v, 'start': max(v['start'], start + .55 + .18 * n), 'x': .5 + a * math.cos(q), 'y': .5 * r + b * math.sin(q)})
        p['beats'] = [(start, 'pop'), (start + .25, 'spin')] + [(v['start'], 'pop') for v in p['items']] + [(v['start'] + .22, 'draw') for v in p['items']]
    elif part == 'chapter': p['number'] = str(wish.get('number', '')); p['label'] = wish.get('label', 'Part' if p['number'] else ''); p['title'] = title or short([w[0] for w in words], 3); p['count'] = int(wish.get('of', 0)); p['em'] = min(.095, .80 / s.width(p['title'], 'tightbold')); p['beats'] = [(start, 'pop'), (start + .16, 'loud')]
    elif part == 'prompt':
        text = wish.get('text'); words = [(v, words[min(n * len(words) // len(text.split()), len(words) - 1)][1], end) for n, v in enumerate(text.split())] if text else words; p['text'], foot = written(words, .245, .5 * r - .015, .030, .52, font='tight', middle=False, lead=1.35); p['title'] = title or ''; p['box'] = (.20, .5 * r - .105, .80, max(.5 * r + .085, foot + .065)); p['press'] = min(end - .35, words[-1][2] + .15); p['beats'] = [(start, 'spin'), *((v[4], 'keys') for v in p['text'][::2]), (p['press'], 'click')]
    return p


def finish(scene, clips, end):
    pieces, wishes = scene['pieces'], scene.pop('wishes', None) or [{} for _ in clips]; lines = sorted((p for p in pieces if p['kind'] == 'youtube'), key=lambda p: p['start']); ratio = scene['ratio']; groups, new = [], []
    for p, clip in zip(lines, clips):
        if p['part'] == 'talk': clip.update(sound=None, loud=False); continue
        same = groups and groups[-1][-1]['line'] == p['line'] - 1 and groups[-1][0]['part'] == p['part'] and not clip['opens']
        if same: groups[-1].append(p); clip.update(sound=None, loud=False)
        else: groups.append([p])
    after = {p['line']: q['start'] for p, q in zip(lines, lines[1:])}
    for group in groups:
        last = group[-1]; stop = after.get(last['line'], last['end'] + .4); said = last['words'][-1][2]; stop = min(stop + .02, max(said + .9, group[0]['start'] + 1.6)) if stop - said > .9 else stop          # a picture does not stay on when nothing more is said
        new.append(compose(group, wishes, ratio, stop))
    scene['pieces'] = new; scene.update(grade=None, sharp=True, push=.0, bad=[], flash=[], haze=[], green=[], rack=[], rim=scene.get('rim') or (.15, .39, .92)); scene['keys'][:] = [(at, view, False) for at, view, _ in scene['keys']]


def faults(scene, edit):
    """[(seconds, what)]: a card or word on his face, or outside the picture. A wide video keeps 4 % free at the sides."""
    done = []
    for p in scene['pieces']:
        if 'head' not in p: continue
        x, y, rx, ry = p['head']; r = edit['context']['height'] / edit['context']['width']
        for a, b, c, d in p.get('boxes', ()):
            if a < c and a < x + .92 * rx and c > x - .92 * rx and b < (y + .95 * ry) * r and d > (y - ry) * r: done.append((p['start'], f'{p["mode"]} stands on the face'))
            if p['mode'] != 'points' and (a < .035 or c > .965 or b < .04 * r or d > .96 * r): done.append((p['start'], f'{p["mode"]} leaves the free part of the picture'))
    return done


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
