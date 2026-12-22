"""Paper Story: how its one reel is built, line by line. Calm talking shots with small, tight words on the chest;
between them full-screen scenes made of real photos, an old computer, ribbons, a notebook, a black screen or a swinging frame (paper_paint.py)."""
import hashlib, math, tempfile
from pathlib import Path
from . import amber, space as s
from .amber import BOTTOM, EDGE, faults                                       # one free area and one face check for every style
from .paper_paint import BEAT, PALE, SETS

PARTS = {'talk': ('low', 1.0, .50, .36), 'near': ('low', 1.12, .50, .38), **{name: ('all', 1.0, .50, .36) for name in SETS}}
NEEDS_WORD, CENTRED, STEADY, FILMED = (), ('talk', 'near'), False, True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', '': 'cream'}, ('void', 'frame', 'photo'), (), tuple(SETS)
SOUNDS = {'photo': 'back', 'screen': 'prop', 'ribbon': 'roll', 'sheet': 'prop', 'void': 'back', 'frame': 'back'}          # the deep hit lands on the word that the picture shows
BIG, SMALL = -.07, -.075                                                 # letters nearly touch
VIDEO = ('.mp4', '.mov', '.webm', '.m4v')
ABOUT = {'screen': 'computer laptop screen software app website online internet timeline render file files folder media video edit editing export code google tool system plan process prepared data'.split(),
         'sheet': 'learn learning seekho seekh sikho write likho likh note notes step steps goal idea script plan formula tips tip list exact solution tarika rule rules'.split(),
         'void': 'never nahi mat cannot literally sirf only stop ruko sach truth main'.split()}


def longest_ago(parts, recent): return min(parts, key=lambda p: max((n for n, r in enumerate(recent, 1) if r == p), default=0))


def about(words):
    """Which scene fits what is said; '' when no word tells."""
    said = {w.strip('.,!?').lower() for w in words}; return next((name for name, known in ABOUT.items() if said & set(known)), '')


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line. After two or three lines with his face comes a full-screen scene of at least 1.3 s; a line with a picture or
    with trouble gets one when it can. The first line always shows him. A wish of a person or an assistant wins."""
    times = [(w['words'][0][1], w['words'][-1][2]) if w.get('words') else (i, i + 1) for i, w in enumerate(wishes)]; lasts = lambda a, b: (times[b + 1][0] if b + 1 < len(times) else times[b][1] + .4) - times[a][0]
    result, recent, faces, i = [], [], 0, 0; ends = lambda line: bool(line) and str(line[-1])[-1:] in '.?!।'; marked = sum(map(ends, lines)) >= max(2, len(lines) // 8)
    while i < len(lines):
        wish = wishes[i].get('part'); pictures = wishes[i].get('pictures') or []; logo = any(v.get('logo') for v in pictures)
        fresh = not i or ends(lines[i - 1]) or not marked                      # a scene without a picture opens with a sentence, when the script has full stops
        ripe = i and (pictures or feels[i] == 'bad' and faces >= 1 or (fresh and (faces >= 3 or faces == 2 and about(lines[i])) or faces >= 6) and not any(w.get('pictures') for w in wishes[i:i + 3]))          # a picture is near: his face until then
        if wish in SETS or not wish and ripe:
            j = i; back = 0
            if pictures and faces >= 2 and marked and not ends(lines[i - 1]) and result[-1][0] in ('talk', 'near') and not wishes[i - 1].get('part') and len(lines[i - 1]) + len(lines[i]) <= 8: back = 1; result.pop(); i -= 1          # the picture stands from the start of its sentence
            fits = lambda: j + 1 < len(lines) and not wishes[j + 1].get('pictures') and not wishes[j + 1].get('part') and sum(map(len, lines[i:j + 2])) <= 9
            while fits() and (lasts(i, j) < (.8 if ends(lines[j]) else 1.2) or marked and not ends(lines[j]) and lasts(i, j + 1) < 3.2): j += 1
            while j + 1 < len(lines) and wishes[j + 1].get('part') == wish and wish and wishes[j + 1].get('scene') is False: j += 1
            if wish or lasts(i, j) >= .75:
                name = wish or ('frame' if logo else ('screen' if amber.card_shape(still(pictures[0]['file'])) < .8 and not photo_like(pictures[0]) else 'photo') if pictures else 'void' if feels[i] == 'bad' and 'void' not in recent[-1:] else about(sum(lines[i:j + 1], [])) or longest_ago(('ribbon', 'sheet', 'screen', 'void'), recent))
                if not wish and not pictures and name in recent[-1:]: name = longest_ago([n for n in ('ribbon', 'sheet', 'screen', 'void') if n != name], recent)
                result += [(name, n == i) for n in range(i, j + 1)]; recent.append(name); faces = 0; i = j + 1; continue
        part = wish or ('near' if len([r for r, new in result if new and r in ('talk', 'near')]) % 2 else 'talk')
        if faces: part = wish or result[-1][0]
        result.append((part, not faces)); faces += 1; i += 1
    return result


def photo_like(picture): return bool(picture.get('photo'))


def still(file):
    """A picture of a clip, for its shape; pictures stay what they are."""
    return frames(file)[0] if str(file).lower().endswith(VIDEO) else file


def frames(file, most=4.0):
    """A stock clip as single pictures, twelve a second: the full-screen scenes move like paper, not like video."""
    file = Path(file); stamp = hashlib.sha1(f'{file.resolve()}{file.stat().st_mtime}'.encode()).hexdigest()[:12]; folder = Path(tempfile.gettempdir()) / 'glyph-reel-cards' / stamp; ready = sorted(folder.glob('*.jpg'))
    if ready: return [str(p) for p in ready]
    import av
    folder.mkdir(parents=True, exist_ok=True); count = 0
    with av.open(str(file)) as movie:
        for picture in movie.decode(video=0):
            if picture.time is None or picture.time * BEAT < count: continue
            picture.to_image().convert('RGB').save(folder / f'{count:03d}.jpg', quality=90); count += 1
            if count >= most * BEAT: break
    return [str(p) for p in sorted(folder.glob('*.jpg'))]


def stage(L, part, key, rest, tone, i, mates=()):
    words, r = L.words, L.ratio; bare = lambda w: (str(w[0]).rstrip('.,;:।!') or w[0], *w[1:]); words, rest = [bare(w) for w in words], [bare(w) for w in rest]          # small quiet words carry no full stops
    if part in SETS: L.add(dict(kind='set', set=part, start=max(0, L.start - .03), end=L.until, spot=(0, 0, .5), words=[(w[0], w[1], w not in rest) for w in words], files=[], bad=tone == 'bad', behind=False, how='', line=i)); return
    big = [w for w in words if w not in rest]; before = [w for w in rest if big and w[1] < big[0][1]]; after = [w for w in rest if w not in before]; z = .04; font, light = 'tightbold', 'tight'; wide = 1 - 2 * EDGE
    em = min(.165, wide / s.width(' '.join(w[0] for w in big), font, BIG)) if big else 0; small = min(.064, *(wide / (s.width(' '.join(w[0] for w in row), light, SMALL) + .1) for row in (before, after) if row)) if rest else 0; y = min(BOTTOM - .08, L.chin + .078)
    def row(some, foot, size, face, track, tone_, glow):
        if not some: return
        gap = .15; whole = sum(s.width(w[0], face, track) for w in some) + gap * (len(some) - 1); x = .5 - whole * size / 2
        for w in some: half = s.width(w[0], face, track) * size / 2; p = L.text(w, x + half, foot, size, z, 'mist', font=face, track=track, fill=tone_); p['shade'] = glow; p['talk'] = i; x += 2 * half + gap * size
    top, low = y - .8 * small / r, y + ((.80 if before else .3) * em + (.24 * em + .9 * small if after else 0)) / r; span = max([s.width(' '.join(w[0] for w in big), font, BIG) * em if big else 0] + [s.width(' '.join(w[0] for w in v), light, SMALL) * small for v in ((before, after) if big else (words,)) if v]) / 2; a, b = L.at(.5 - span, top, z - .001), L.at(.5 + span, low, z - .001)
    if big: row(before, y, small, light, SMALL, 'cream', .35); y += (.80 * em) / r if before else .3 * em / r; row(big, y, em, font, BIG, 'cream', .45); row(after, y + (.24 * em + .74 * small) / r, small, light, SMALL, 'cream', .35)
    else: row(words, y + .02, small, light, SMALL, 'cream', .4)


def finish(scene, clips, end):
    """Lines of one full-screen scene become one piece, pictures go into it; on his face every line goes when the next one starts."""
    pieces = scene['pieces']; keys = scene['keys']; cuts = [k[0] for k in keys if k[2]]; scene['bad'], scene['flash'] = [], []; scene['fade'] = True; scene['push'] = .010; sets = sorted((p for p in pieces if p['kind'] == 'set'), key=lambda p: p['start']); kept = []
    for p in sets:
        if kept and kept[-1]['set'] == p['set'] and not any(kept[-1]['start'] + .05 < c <= p['start'] + .05 for c in cuts): kept[-1]['words'] += p['words']; kept[-1]['end'] = max(kept[-1]['end'], p['end']); kept[-1]['bad'] |= p['bad']
        else: kept.append(p)
    for p in kept: p['strong'] = [w[1] for w in p['words'] if w[2]]
    for p in kept:                                                            # a scene stands until his face comes back: no hole between them
        p['end'] = next((c for c in cuts if c > p['start'] + .05), end); strong = [w for w in p['words'] if w[2]]
        if len(strong) > 1: best = strong[0] if p['bad'] else max(strong, key=lambda w: len(w[0])); p['words'] = [(w[0], w[1], w is best) for w in p['words']]
    for card in [p for p in pieces if p['kind'] == 'card']:
        home = next((p for p in kept if p['start'] - .1 <= card['start'] < p['end']), None)
        if home and home['set'] == 'photo' and any(w[1] >= card['start'] - .05 for w in home['words']):          # the word that the picture shows is the one in colour
            own = [w for w in home['strong'] if w >= card['start'] - .05]; home['words'] = [(w[0], w[1], w[1] == own[0]) for w in home['words']] if own else home['words']
        if home: home['files'] += frames(card['file']) if str(card['file']).lower().endswith(VIDEO) else [card['file']]; home['logo'] = 'glyph-reel-cards' in str(card['file']).replace('\\', '/')
    notes = []
    for clip in clips:
        word = clip['hero'].strip('.,!?').title()
        if 3 < len(word) < 10 and not word[:1].isdigit() and word[0] not in '$₹€' and word not in notes: notes.append(word)
    for p in kept:
        if p['set'] == 'screen': own = {w[0].strip('.,!?').lower() for w in p['words']}; p['notes'] = [n for n in notes if n.lower() not in own][:6]
        if p['set'] == 'photo' and not p['files']: p['set'] = 'void'            # no picture was found: never an empty scene
    starts = sorted({p['talk']: p['start'] for p in reversed(pieces) if 'talk' in p}.items()); firsts = {i: min(p['start'] for p in pieces if p.get('talk') == i) for i, _ in starts}
    for p in pieces:
        if 'talk' in p: p['end'] = min([p['end']] + [at - .02 for i, at in firsts.items() if i > p['talk']] + [k['start'] for k in kept if k['start'] > p['start']])
    first = min((p['start'] for p in pieces if p.get('font') == 'tight'), default=None)
    for p in pieces:
        if p.get('font') == 'tight' and p['start'] == first: p['fill'] = 'pale'          # only the first strong word of the reel is lime
    scene['pieces'] = [p for p in pieces if p['kind'] not in ('set', 'card')] + kept; scene['white'] = [0] if clips and clips[0]['line'] == 0 else []


def build(edit, touches=lambda a, b: {}):
    for line in edit['lines']:                                                 # a stock clip is measured by its first picture
        for picture in line.get('pictures', ()):
            if str(picture.get('file', '')).lower().endswith(VIDEO): frames(picture['file'])
    return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
