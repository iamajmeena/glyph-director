"""Red Curtain: how its one reel is built, line by line. A dark red room, huge flat red words behind the speaker
that get taller while he speaks, small white handwriting over their upper edge, clean capitals on the chest. Same planner and room as amber.py."""
import math
from . import amber, space as s
from .reading import held, joined
from .amber import BOTTOM, EDGE, LEFT, TOP, WALL, faults                             # one free area and one face check for every style

PARTS = {'title': ('top', .80, .50, .50), 'stretch': ('top', .78, .50, .50), 'rise': ('top', .78, .50, .50), 'march': ('top', .84, .50, .48), 'arch': ('top', .84, .50, .50), 'ring': ('top', .92, .50, .44),
         'punch': ('low', .92, .50, .38), 'pays': ('low', 1.0, .50, .36), 'under': ('low', .90, .50, .38), 'chest': ('low', .96, .50, .38), 'note': ('side', .86, .70, .42)}
NEEDS_WORD = ('title', 'stretch', 'rise', 'arch', 'punch', 'pays', 'note')
CENTRED = tuple(k for k in PARTS if k != 'note')
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, ('title', 'stretch', 'march'), ('title', 'stretch', 'rise', 'march'), ('title', 'stretch', 'rise', 'march', 'punch', 'pays', 'arch')
SOUNDS = {'title': 'back', 'stretch': 'back', 'rise': 'back', 'march': 'back', 'punch': 'loud', 'pays': 'loud', 'arch': 'roll', 'ring': 'roll'}
STEADY = True                                                            # the camera hardly moves while a huge word stands behind him
WEAK = set('ka ke ki ko se mein me ne to hai hain ho kar bhi hi par pe ye yeh woh wo jo is iska iske us ek aur a an the of to in on at is are it and or for'.split())


def longest_ago(parts, recent): return min(parts, key=lambda p: max((n for n, r in enumerate(recent, 1) if r == p), default=0))


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins."""
    order = ['title', 'punch', '|', 'ring', '|', 'stretch', 'under', '|', 'arch', 'chest', '|', 'march', '|', 'note', 'pays', '|', 'title', 'under', '|', 'ring', 'punch', '|', 'stretch', 'chest', '|']
    result, at, fresh, taken, recent = [], 0, True, set(), []
    shows = [bool(w.get('pictures')) for w in wishes]
    for i, words in enumerate(lines):
        while order[at % len(order)] == '|': fresh = True; at += 1
        part, count = order[at % len(order)], len(words); has = keys[i] is not None and 3 <= len(words[keys[i]]) <= 12
        if feels[i] == 'bad' and has: part = 'title' if 'title' not in recent[-1:] else 'stretch'
        elif feels[i] == 'good' and has: part = 'rise' if 'rise' not in recent[-6:] else 'pays'
        elif feels[i] == 'hit' and has and part not in ('title', 'stretch', 'punch', 'pays', 'arch'): part = 'stretch' if 'stretch' not in recent[-2:] else 'punch'
        strong = 2 <= count <= 4 and all(len(w) > 2 and w.lower() not in WEAK for w in words)
        if part == 'march' and not strong: part = 'title' if has else 'ring'
        if part in NEEDS_WORD and not has: part = longest_ago(('under', 'chest', 'ring'), recent)
        if part in ('punch', 'pays') and count > 4: part = 'under'
        if part == 'arch' and count < 2: part = 'title'
        if part in recent[-1:]: part = longest_ago((('stretch', 'title', 'punch') if has else ('under', 'chest', 'ring')), recent)
        if i and part in ('under', 'chest') and (fresh or 'low' in taken or 'side' in taken):                      # small words alone on the screen say nothing: a new scene opens with something large
            part = longest_ago((('stretch', 'punch', 'arch', 'title') if has and count > 1 else ('ring', 'under')), recent)
        said = [w.get('words') for w in wishes[max(0, i - 1):i + 1]]
        if i and recent[-1] in BEHIND and not shows[i] and not shows[i - 1] and all(said) and not (feels[i] in ('bad', 'good') and has) and part in PARTS and PARTS[part][0] != 'low' and said[1][0][1] - said[0][keys[i - 1] or 0][1] < 1.4:
            part = 'punch' if has and count < 4 else 'under' if count > 1 else 'chest'; fresh = False                # a big word needs time to be read: the next line joins it on the chest
        part = wishes[i].get('part') or part; zone = {PARTS[part][0]}; new = wishes[i].get('scene', fresh) or not i or shows[i] or shows[i - 1] or part in ('title', 'rise') or bool(zone & taken) or 'side' in zone and 'top' in taken or 'top' in zone and 'side' in taken
        taken = zone if new else taken | zone; result.append((part, bool(new))); recent.append(part); fresh = False; at += 1
    return result


def script(L, words, y, z, size=.092, middle=False, behind=True, x0=EDGE, x1=1 - EDGE, on=None):
    """Small white handwriting, every word written when it is said. Three words or fewer spread over the width, as over CANCEL."""
    if not words: return
    wide = [s.width(w[0].lower(), 'script', 0) * size for w in words]; gap = .20 * size; k = min(1, (x1 - x0) / (sum(wide) + gap * (len(words) - 1))); wide = [v * k for v in wide]
    if len(words) > 1 and not middle: gap = (x1 - x0 - sum(wide)) / (len(words) - 1) if len(words) < 4 else gap * k
    x = (x0 + x1 - sum(wide) - gap * (len(words) - 1)) / 2 if middle or len(words) > 3 else x0
    for w, v in zip(words, wide): 
        p = L.text((w[0].lower(), *w[1:]), x + v / 2, y, size * k, z, 'write', font='script', track=0, behind=behind, glow=.12); x += v + gap
        if on and on.get('stretch'): p['ride'] = (on, p['spot'][1] - (on['spot'][1] - on['size'] * on['tall'] * s.cap('tall')))


def caps(L, words, y, size, z=.10, sag=None, font='caps'):
    """White capitals on a shallow bowl over the chest, each word when it is said. The bowl hangs level: its lowest point is in the middle."""
    if not words: return
    words = [(w[0].upper(), *w[1:]) for w in words]
    if len(words) > 2 and len(' '.join(w[0] for w in words)) > 17:                 # a long line hangs in two rows with the same bend, or it would be too small to read
        from .reading import rows
        pair = rows(words, 17, 2); long = max(s.width(' '.join(w[0] for w in v), font, .02) for v in pair); size = min(size, (1 - 2 * EDGE) / long); r = max(.36, long * size / 1.25); low = min(y + .02, BOTTOM - .012)
        for n, row in enumerate(pair): bowl(L, row, low - (len(pair) - 1 - n) * 1.12 * size / L.ratio, size, z, font, r)
        return
    total = s.width(' '.join(w[0] for w in words), font, .02); size = min(size, (1 - 2 * EDGE) / total); bowl(L, words, y, size, z, font, max(.36, total * size / 1.25))


def bowl(L, words, y, size, z, font, r):
    """One row on the bowl, its lowest point at y."""
    wide = [s.width(w[0], font, .02) * size for w in words]; gap = .28 * size; at = -(sum(wide) + gap * (len(words) - 1)) / 2
    for w, v in zip(words, wide): L.text(w, .5, y - r / L.ratio, size, z, 'write', font=font, track=.02, circle=(r * L.u(z), math.degrees((at + v / 2) / r), True), glow=.22); at += v + gap


def stage(L, part, key, rest, tone, i, mates=()):
    words, r = L.words, L.ratio; big = [w for w in words if w not in rest]; before = [w for w in rest if w[1] < big[0][1]] if big else []; after = [w for w in rest if w not in before]; low_mate = any(PARTS[m][0] == 'low' for m in mates)
    low_mate = low_mate or L.shows                                              # a picture takes the place on the chest
    if part in ('title', 'stretch', 'rise'):
        z = -.10; top = max(TOP + .025, min(L.crown - .18, .25)); low = min(.68, max(top + (.40 if part == 'stretch' else .32), L.chin + (.11 if part == 'stretch' else .06)))
        piece, y = L.gold(big, .5, top, 1 - 2 * WALL, low - top, z, 'in', 'curtain', behind=True)
        if part == 'stretch' or tone == 'bad' and L.until - big[0][1] > 1.6: piece['stretch'] = (big[0][1] + .12, min(L.until - .1, big[0][1] + 1.5), .52 if part == 'stretch' else .72)
        script(L, before, top + .002, z + .02, x0=WALL + .035, x1=1 - WALL - .035, on=piece); own = after if not low_mate else []
        if tone == 'bad': L.add(dict(kind='cracks', word=piece, start=max(big[0][2], big[0][1] + .38), end=L.until, spot=(0, 0, z), behind=True))
        if part == 'rise':
            steps = [(-.08, .60), (.10, .56), (.16, .585), (.27, .50), (.40, .515), (.55, .40), (.66, .425), (.80, .28), (.90, .31), (1.10, .16)]
            L.add(s.line_of([L.at(x, v, z + .01)[:2] for x, v in steps], big[0][1] + .10, L.until, z=z + .01, wide=.011, grow=1.1, fill=s.GREEN, glow=.75, behind=True, profile='even')); L.pieces[-1]['chart'] = True
        if low_mate: script(L, after, top + .060, z + .02, x0=WALL + .035, x1=1 - WALL - .035, on=piece)
        else: caps(L, own, min(BOTTOM - .01, L.chin + .14), .074)
    elif part == 'march':                                                       # one word fills the wall, the next one takes its place
        z = -.10; top = max(TOP + .02, min(L.crown - .15, .27)); low = max(top + .32, min(.66, L.chin + .08))
        some = held(words, getattr(L, 'stop', L.until), 10)
        for n, (group, begin, stop) in enumerate(some):
            piece, _ = L.gold(group, .5, top, 1 - 2 * WALL, low - top, z, '', 'curtain' if n in (0, len(some) - 1) else 'white', behind=True); piece.update(start=begin, end=stop)
    elif part == 'arch':
        z = -.03; radius = max(L.rx * 1.5, .27); em = L.fit(big[0][0].upper(), 'geo', 1.9 * radius, .13, .01); y = L.y + .012; gone = radius
        if rest: small = min(.062, 1.9 * radius / max(.1, s.width(' '.join(w[0] for w in rest).upper(), 'caps', .02))); ring(L, rest, radius, small, z, lambda n: 'white', 'caps'); gone += .95 * small
        ring(L, big, gone, em, z + .02, lambda n: 'scarlet', 'geo')
    elif part == 'ring':
        radius = max(L.rx * 1.55, L.ry * r * 1.16); size = min(.092, 2.95 * radius / s.width(' '.join(w[0] for w in words).upper(), 'geo', .02)); ring(L, words, radius, size, -.02, lambda n: 'scarlet' if n == key else 'white', 'geo')
    elif part in ('punch', 'pays'):
        font, slant = ('geo', 0) if part == 'punch' else ('lean', 0); text = big[0][0].upper(); room = BOTTOM - .015 - L.chin - .03; em = L.fit(text, font, 1 - 2 * EDGE - .04, .19, -.01); em = min(em, .56 * room * r / s.cap(font)); y = L.chin + (.075 if before else .035) + em * s.cap(font) / r; z = .08
        L.text((text, *big[0][1:]), .5, y, em, z, 'in' if part == 'punch' else 'fly', font=font, fill='scarlet', track=-.01, glow=0)
        script(L, before, y - em * s.cap(font) / r - .004, z + .02, .105, True, False); caps(L, after, min(BOTTOM - .012, y + .068), .062, z)
    elif part == 'under': caps(L, words, min(BOTTOM - .03, L.chin + .17), .095)
    elif part == 'chest':                                                       # one thin word at a time, like a print on the shirt
        for w in joined(words, getattr(L, 'stop', L.until), 16):
            text = w[0].upper(); em = L.fit(text, 'caps', .74, .098, 0); p = L.text((text, *w[1:]), .5, min(BOTTOM - .04, L.chin + .135), em, .03, 'write', font='caps', track=0, slant=12); p['end'] = w[2]
    elif part == 'note':                                                        # handwriting and thin words beside him
        x0, x1 = LEFT + .01, max(LEFT + .24, L.x - L.rx - .03); wide = x1 - x0; y = max(TOP + .10, L.y - .10); rows = [('thin', w) if w in rest else ('hand', w) for w in words]
        for kind, w in rows:
            if kind == 'hand': em = L.fit(w[0].lower(), 'script', .78 * wide, .24, 0); y += .62 * em / r; L.text((w[0].lower(), *w[1:]), (x0 + x1) / 2 - .02, y, em, .04, 'write', font='script', track=0, glow=.30); y += .30 * em / r
            else: em = L.fit(w[0].lower(), 'light', .8 * wide, .066, -.02); y += .98 * em / r; L.text((w[0].lower(), *w[1:]), (x0 + x1) / 2, y, em, .06, 'write', font='light', track=-.02, slant=10, glow=.25); y += .10 * em / r


def ring(L, words, radius, size, z, tone, font):
    """Words round the head, level from left to right, each when it is said."""
    texts = [w[0].upper() for w in words]; wide = [s.width(v, font, .02) * size for v in texts]; gap = .32 * size; at = -(sum(wide) + gap * (len(words) - 1)) / 2
    for n, (w, text, v) in enumerate(zip(words, texts, wide)): L.text((text, *w[1:]), L.x, L.y, size, z, 'glide', font=font, fill=tone(n), track=.02, circle=(radius * L.u(z), math.degrees((at + v / 2) / radius), False), glow=.15 if tone(n) == 'white' else 0); at += v + gap


def finish(scene, clips, end):
    """The light of this style: a dark red room, a soft moment after every cut, green light under a rising chart, the lamps go out at the end."""
    scene['grade'] = 'curtain'; scene['rack'] = [(at, at + .17) for at, _, cut in scene['keys'] if cut]; scene['green'] = [(p['start'], p['end']) for p in scene['pieces'] if p.get('chart')]; scene['out'] = (end - .50, end - .04)
    for p in scene['pieces']:
        if p.get('chart'): p['sound'] = 'rise'


def build(edit, touches=lambda a, b: {}): return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
