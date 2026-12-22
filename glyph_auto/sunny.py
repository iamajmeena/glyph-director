"""Sunny Pop: how its one reel is built, line by line. Clear daylight colours; the chief word stands huge behind the head in coloured glass,
the rest of the line heavy and white on the chest; between these lines one white word at a time. A sun for good news, red to violet for bad news, money signs when it is about money."""
from . import amber, podcast, space as s
from .amber import BOTTOM, TOP, WALL, faults                                   # one free area and one face check for every style
from .brush import Flat
from .paper import VIDEO, frames

# pop: chief word behind the head. sun: the same, white on a yellow sun. money: large money signs behind him while the words go on. single, close: one word after the other from two distances. shot: a picture over the whole frame
HELD = True                                                                    # lines inside one shot share its camera
PARTS = {'pop': ('top', .84, .50, .470), 'sun': ('top', .84, .50, .470), 'money': ('top', .84, .50, .470), 'single': ('low', .84, .50, .470), 'close': ('low', 1.06, .50, .43), 'shot': ('page', .84, .50, .470)}
LOUD_PARTS = ('pop', 'sun', 'money')
NEEDS_WORD = ('pop', 'sun')
CENTRED = tuple(PARTS)
STEADY = ALONE = True
TONES, DEEP, BEHIND, LOUD = {'bad': 'bad', 'good': 'good', '': ''}, LOUD_PARTS, LOUD_PARTS, LOUD_PARTS
SOUNDS = {'pop': 'back', 'sun': 'back', 'money': 'prop', 'shot': 'cover'}
MONEY = set('money cost costs price prices pay paid tax taxes salary income rent expensive budget dollar dollars rupee rupees rupaye rupay paisa paise kharcha kharch kamai kamaya kamao mehnga mehngi sasta lakh crore fees emi loan'.split())
COLOURS = ('glass_cyan', 'glass_orange', 'glass_blue', 'glass_yellow')
LOOK = {'pink': ('geo', .165, .80, -.050), 'large': ('geo', .165, .80, -.050), 'small': ('geo', .082, .66, -.040)}


def plain(w): return w.strip('.,!?').lower()


def arrange(lines, keys, feels, wishes):
    """[(part, starts a scene)] for every line; a wish of a person or an assistant wins. Two or three calm lines, then a loud one; the first line is loud."""
    result, recent, calm, held = [], [], 9, 0; shows = [any(not v.get('logo') for v in w.get('pictures', ())) for w in wishes]; logo = [any(v.get('logo') for v in w.get('pictures', ())) for w in wishes]
    for i, words in enumerate(lines):
        has = keys[i] is not None and len(plain(words[keys[i]])) >= 3; soon = not feels[i] and any(feels[i + 1:i + 2]) and calm < 4; last = recent[-1] if recent else ''; money = any(plain(w) in MONEY for w in words)
        if shows[i]: part = 'shot'
        elif not logo[i] and (not i or (has or money) and not soon and calm >= (1 if feels[i] or money else 2)): part = 'money' if money and 'money' not in recent[-6:] and i else 'sun' if feels[i] == 'good' and 'sun' not in recent[-6:] else 'pop'
        else:
            part = last if last in ('single', 'close') else 'close' if [p for p in recent if p in ('single', 'close')][-1:] == ['single'] else 'single'
            if logo[i]: part = 'single'
        part = wishes[i].get('part') or part; kind = lambda p: 'shot' if p == 'shot' else p == 'close'; new = not i or kind(part) != kind(last) or part == 'shot' or part in LOUD_PARTS and held >= 2 or wishes[i].get('scene', False)
        held = 1 if new else held + 1; calm = 0 if part in LOUD_PARTS else calm + 1; result.append((part, bool(new))); recent.append(part)
    return result


def stage(L, part, key, rest, tone, i, mates=()):
    words = L.words; y = min(BOTTOM - .02, max(.600, L.chin + .075))
    if part == 'shot': L.add(dict(kind='shot', start=max(0, L.start - .03), end=L.until, spot=(0, 0, .5), files=[], told=[], behind=False, how='', plain=True, words=words)); return
    if part in ('single', 'close'): podcast.singles(L, words, y, 'soft'); return
    foot = L.crown + .050; wide = 1 - 2 * WALL - .02; z = -.05
    if part == 'money':
        sign = '$$$' if L.english else '₹₹₹'; em = min(1.06 / s.width(sign, 'geo', -.03), .30 * L.ratio); p = L.text((sign, L.start, L.until), .5, min(.47, L.crown + .16), em, -.08, 'drop', font='geo', track=-.03, fill='glass_yellow', behind=True); p.update(grain=True, sound='pop'); podcast.singles(L, words, y, 'soft'); return
    chief = next((w for w in words if w not in rest), max(words, key=lambda w: len(w[0]))); at = words.index(chief); before, after = words[:at], words[at + 1:]; text = plain(chief[0]) or chief[0]; top = TOP + (.030 if before else .004)
    em = min(wide / s.width(text, 'geo', -.050), .460, (foot - top) * L.ratio / .74); half = s.width(text, 'geo', -.050) * em / 2; fill = 'white' if part == 'sun' else 'glass_violet' if tone == 'bad' else COLOURS[(i // 2) % len(COLOURS)]
    if part == 'sun': L.add(dict(kind='sun', start=max(0, L.start - .02), end=L.until, spot=L.at(.5, (foot + TOP) / 2 + .015, -.08), r=.40 * L.u(-.08), behind=True, how='', sound='pop'))
    p = L.text((text, *chief[1:]), .5, foot - .004, em, z, 'dash', font='geo', track=-.050, fill=fill, behind=True); p.update(sound='spin', shade=.35, grain=True)
    if before:
        line = ' '.join(w[0] for w in before); e = L.fit(line, 'geo', .74, .098, -.040); room = s.width(line, 'geo', -.040) * e / 2; x = min(.93 - room, max(.07 + room, .5 - half + room + .03)); p = L.text((line, *before[0][1:]), x, foot - .004 - .70 * em / L.ratio, e, z + .01, 'dash', font='geo', track=-.040, behind=True); p.update(sound='spin', shade=.45)
    if after: podcast.stack(L, after, max(after, key=lambda w: len(plain(w[0]))), max(.555, L.chin + .030), LOOK, 'white', 0)
    if L.until - words[-1][1] > .55:
        for p in L.pieces:
            if p['kind'] == 'word': p['leave'] = 1


def finish(scene, clips, end):
    """Clear colours; one over-exposed moment when a loud scene opens, never two close together."""
    pieces, keys = scene['pieces'], scene['keys']; scene.update(grade='clear', push=.010, bad=[], flash=[]); last = -9
    for n, (at, view, hard) in enumerate(keys):
        if not hard and n: keys[n] = (at, keys[n - 1][1], False)
        elif n and clips[n]['part'] in LOUD_PARTS and at - last > 3.5: scene['flash'].append(at); last = at
    for shot in [p for p in pieces if p['kind'] == 'shot']:
        group = [p for p in pieces if p['kind'] == 'card' and shot['start'] - .1 <= p['start'] < shot['end']]; files = [p['file'] for p in group][:1]; pieces[:] = [p for p in pieces if not any(p is g for g in group)]
        shot['files'] = frames(files[0]) if files and str(files[0]).lower().endswith(VIDEO) else files; shot['wide'] = bool(files) and amber.card_shape(files[0]) < 1.1
        stand = Flat(scene, shot, shot.pop('words')); shot['told'] = podcast.singles(stand, stand.words, .70 if shot['wide'] else .56, 'soft')


def build(edit, touches=lambda a, b: {}):
    from .scenes import _english_words
    words = [str(w[0]).strip('.,!? ').lower() for line in edit['lines'] for w in line['words']]; known = _english_words(); amber.Stage.english = sum(w in known for w in words) > .7 * max(1, len(words))          # ₹ for Hindi and Hinglish, $ for English
    return amber.build(edit, touches, __import__(__name__, fromlist=['x']))
