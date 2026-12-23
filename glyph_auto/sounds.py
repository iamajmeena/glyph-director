"""Sound effects and music for a finished edit: few sounds, one family, each one's loudest moment exactly on its word."""
import os
from pathlib import Path
from .captions import CaptionError
from .sound_picks import MAIN, MEANS, MORE, QUICK, REST, Turns, balanced, meanings

# what happens -> (files to look for in the sound folder, first one wins; how loud its peak is, voice peak = 1; longest seconds)
ROLES = {'open': (('UIWAVE/Shield Flicker', 'SaaS-sound-design/Warps'), .34, 1.3), 'back': (('SaaS-sound-design/Impact, Bass', 'SaaS-sound-design/Hit'), .5, 1.5),
         'loud': (('SaaS-sound-design/Swoosh, woosh',), .26, 1.0), 'prop': (('SaaS-sound-design/Ripple Textures',), .24, .9),
         'picture': (('SaaS-sound-design/Granular',), .2, .7), 'cover': (('SaaS-sound-design/Swoosh, woosh',), .3, 1.0),
         'mood': (('SaaS-sound-design/Bass Dive',), .4, 1.6), 'end': (('UIWAVE/Ground Pulse', 'SaaS-sound-design/Hit'), .42, 1.9),
         'roll': (('SaaS-sound-design/Swoosh, woosh',), .30, 1.0), 'draw': (('UIWAVE/Sand Shift', 'SaaS-sound-design/Swoosh, woosh'), .24, 1.1), 'dots': (('SaaS-sound-design/Granular',), .26, 1.0)}
# the quiet layer: every small thing that moves; the files take turns, so that no click is heard twice in a row
S1, S2 = 'vidxvisuals-SFX/Special (Saas)/', 'vidxvisuals-SFX/Detail SFX/UI/'
SMALL = {'tick': ((S1 + 'Click 2', S1 + 'Typing', S1 + 'Select', S1 + 'BackSpace'), .13, .25), 'keys': ((S1 + 'Typing', S1 + 'BackSpace'), .15, .25), 'click': ((S1 + 'Click 3', S1 + 'Enter'), .24, .3), 'glitch': ((S1 + 'Up Riser 2 Glitch',), .28, .15), 'wipe': (('SaaS-sound-design/Swoosh, woosh', S1 + 'Whoosh 3'), .34, .8), 'spin': ((S1 + 'Whoosh 3', 'SaaS-sound-design/Swoosh, woosh', S1 + 'ui whoosh'), .20, .6), 'thud': (('SaaS-sound-design/Hit',), .36, .7), 'good': ((S1 + 'Positive',), .15, .8), 'switch': (('vidxvisuals-SFX/Detail SFX/Impact/Loud Switch',), .24, .3), 'draw': ((S1 + 'Up riser',), .13, .2),
         'pop': ((S2 + 'Pop Click', S2 + 'Reverb Pop'), .20, .5), 'ping': ((S1 + 'UI ping',), .15, .6), 'pour': ((S2 + 'Multiple Pop Clicks',), .16, 1.2), 'write': (('vidxvisuals-SFX/Detail SFX/IRL/Marker Pencil Write',), .16, .35), 'crack': (('vidxvisuals-SFX/Detail SFX/IRL/Glass Shatter', S1 + 'Break  (Drop,  Fall)'), .26, 1.0), 'stretch': ((S1 + 'Stretching',), .18, .8), 'rise': ((S1 + 'Up Riser 3', S1 + 'Up riser'), .20, .5),
         'paper': (('vidxvisuals-SFX/General Sfx/Paper Sound Effects/PAPER_SOUND_EFFECTS_007',), .20, .5)}
# a word that breaks is one of the great moments: layers at the same instant, (file, peak, longest, seconds later). The breaks take turns
CRUNCH = S1 + 'Break  (Drop,  Fall)'; SPLIT = 'UIWAVE/Ground Crack'; GLASS = 'vidxvisuals-SFX/Detail SFX/IRL/Glass Shatter'
BREAKS = (((SPLIT, .42, 1.0, 0), (CRUNCH, .62, .5, 0), (GLASS, .30, .9, .05)), ((SPLIT, .50, 1.0, 0), (CRUNCH, .66, .5, 0), (CRUNCH, .28, .5, .17)))
SMALL_APART = {'tick': .24, 'keys': .24}                    # seconds to the next sound; .32 for the others
WEIGHT = {'open': 9, 'end': 6, 'back': 5, 'mood': 4, 'cover': 3.5, 'picture': 3.2, 'prop': 3, 'loud': 1, 'roll': 3.4, 'dots': 3.3, 'draw': 2.5}
APART = 1.7                # seconds between two effects; an effect on every line tires the ear
UNDER, BETWEEN = -17, -11  # music against the voice in dB: while someone speaks, and in the pauses (reels measured: 10 to 20 dB under)


def folder():
    """The sound folder: GLYPH_SOUNDS, or a "sounds" folder in the app's data."""
    from .runtime import DATA
    return Path(os.environ.get('GLYPH_SOUNDS') or DATA / 'sounds')


def find(role, place):
    return next((path for path in (_file(name, place) for name in ROLES[role][0]) if path), None)


def _file(name, place):
    for ending in ('.wav', '.mp3', '.m4a', '.ogg', '.flac'):
        for path in (Path(place) / (name + ending), Path(place) / (Path(name).name + ending)):
            if path.is_file(): return path
    return None


def events(clips, fps):
    """[(seconds, role, words)] that deserve a sound, before thinning out."""
    out, scenes = [], {}
    for clip in clips: scenes.setdefault(clip['scene_id'], []).append(clip)
    groups = list(scenes.values())
    for i, group in enumerate(groups):
        first = group[0]; scene = first['scene']; e = scene.get('effect') or {}; at = first['start_frame'] / fps
        element = scene['elements'][0]; hero = element.get('hero_index')
        on = (first['start_frame'] + (element['word_frames'][hero][0] if hero is not None else 0)) / fps
        if first.get('sound_at') is not None: on = first['sound_at']                # a picture that comes before its strongest word
        if e.get('opening'): out.append((at, 'open', first['text']))
        if first.get('sound'): out.append((on, first['sound'], first['text']))      # a style that knows its own pieces
        elif scene.get('behind'): out.append((on, 'back', first['text']))
        elif e.get('mood') and (not i or (groups[i - 1][0]['scene'].get('effect') or {}).get('mood') != e['mood']): out.append((at, 'mood', first['text']))
        elif e.get('prop'): out.append((on, 'prop', first['text']))
        elif first.get('loud') and hero is not None: out.append((on, 'loud', first['text']))
        if i == len(groups) - 1 and i: out.append((on, 'end', first['text']))
    return out


def choose(clips, fps, place=None, shown=(), said=(), style=''):
    """Sounds for an edit: [{'file', 'at', 'peak', 'longest', 'why'}]. Empty when there is no sound folder. said: [(word, start, end)], for the words that have a sound of their own."""
    place = Path(place or folder()); picked = []
    if not place.is_dir(): return []
    turns = Turns(lambda name: _file(name, place), max([c['end_frame'] for c in clips] or [0]) / fps - min([c['start_frame'] for c in clips] or [0]) / fps)
    for at, role, text in sorted(events(clips, fps) + list(shown), key=lambda e: (-WEIGHT[e[1]], e[0])):
        if any(abs(at - p['at']) < APART for p in picked): continue
        file = turns.take(MAIN.get(role, ROLES[role][0]), at, must=True)
        if file: picked.append({'file': str(file), 'at': round(at, 3), 'peak': ROLES[role][1], 'longest': ROLES[role][2], 'why': f'{role}: {text}'})
    big = [e[0] for e in events(clips, fps)] + [at for c in clips for at, role in c.get('small', ()) if role in ('thud', 'crack')]
    for at, theme, word in meanings(said):                                       # a small word that means something sounds like it; a big one keeps the main sound
        if any(abs(at - b) < .3 for b in big): continue
        _, names, peak, longest = MEANS[theme]; first = sum(map(ord, style)) % len(names); names = names[first:] + names[:first]; file = turns.take(names, at)
        if file: picked.append({'file': str(file), 'at': round(at, 3), 'peak': peak, 'longest': longest, 'why': f'{theme}: {word}', 'small': True, 'means': theme})
    broken, missed = -1, [(at, 'thud' if role == 'back' else 'spin', text) for at, role, text in events(clips, fps) if role in ('roll', 'loud', 'back', 'dots', 'draw')]
    little = [(at, role, clip['text']) for clip in clips for at, role in clip.get('small', ())]; rank = {'crack': -2, 'glitch': -1, 'wipe': -2, 'pour': -1, 'click': -1, 'keys': 2, 'thud': -1, 'rise': -1, 'tick': 2, 'draw': 1, 'write': 1}
    for at, role, text in sorted(little + (missed if little else []), key=lambda e: (rank.get(e[1], 0), e[0])):
        if any(abs(at - p['at']) < (SMALL_APART.get(role, .32) if p.get('small') else .26) for p in picked): continue
        if role == 'crack':                                                     # the deep sounds before it make room, so that the break is heard
            broken += 1; layers = [(_file(name, place), *rest) for name, *rest in BREAKS[broken % len(BREAKS)]]
            for p in picked:
                if p['at'] < at < p['at'] + p['longest']: p['longest'] = max(.36, at - p['at'] + .05)
            picked += [{'file': str(file), 'at': round(at + later, 3), 'peak': peak, 'longest': longest, 'why': f'{role}: {text}', 'small': True} for file, peak, longest, later in layers if file]; continue
        file = turns.take(MAIN['thud'] if role == 'thud' else SMALL[role][0] + MORE.get(role, ()), at, rest=.5 if role in QUICK else REST)
        if file: picked.append({'file': str(file), 'at': round(at, 3), 'peak': SMALL[role][1], 'longest': SMALL[role][2], 'why': f'{role}: {text}', 'small': True})
    return sorted(balanced(picked), key=lambda p: p['at'])


def breath(clips, fps):
    """[(from, to)]: the music falls silent for just over half a second before the strongest late word, so that the word lands. Empty for a short reel."""
    if not clips: return []
    start, end = clips[0]['start_frame'] / fps, max(c['end_frame'] for c in clips) / fps
    late = [at for at, role, _ in events(clips, fps) if role in ('back', 'mood') and start + .45 * (end - start) < at < end - 1.5]
    return [(late[-1] - .6, late[-1] - .02)] if late and end - start > 10 else []


def read(file, start=0, seconds=None):
    """A sound as [2, samples] at 44.1 kHz."""
    import av
    import numpy as np
    change, parts, have = av.AudioResampler('fltp', 'stereo', 44100), [], 0
    with av.open(str(file)) as source:
        if not source.streams.audio: raise CaptionError(f'No sound in {Path(file).name}.')
        for frame in source.decode(source.streams.audio[0]):
            for p in change.resample(frame): parts.append(p.to_ndarray()); have += parts[-1].shape[1]
            if seconds and have > (start + seconds) * 44100: break
        parts += [p.to_ndarray() for p in change.resample(None)]
    heard = np.concatenate(parts, 1)[:, round(start * 44100):]
    return heard[:, :round(seconds * 44100)] if seconds else heard


def loudness(heard):
    """Integrated loudness in LUFS (ITU-R BS.1770: K weighting, 0.4 s blocks, both gates) of [2, samples] at 44.1 kHz; None for silence."""
    import numpy as np
    n = heard.shape[1]
    if n < 17640: return None
    z = np.exp(-2j * np.pi * np.fft.rfftfreq(n)); response = 1
    for gain, q, f, shelf in ((3.999843853973347, .7071752369554196, 1681.974450955533, True), (0, .5003270373238773, 38.13547087602444, False)):
        k = np.tan(np.pi * f / 44100); down = 1 + k / q + k * k
        if shelf:
            high = 10 ** (gain / 20); mid = high ** .4996667741545416
            up = (high + mid * k / q + k * k) + 2 * (k * k - high) * z + (high - mid * k / q + k * k) * z ** 2
        else: up = down * (1 - 2 * z + z ** 2)
        response = response * up / (down + 2 * (k * k - 1) * z + (1 - k / q + k * k) * z ** 2)
    weighted = np.fft.irfft(np.fft.rfft(heard) * response, n)
    total = np.concatenate([[0], np.cumsum((weighted ** 2).sum(0))]); starts = np.arange(0, n - 17640 + 1, 4410)
    power = (total[starts + 17640] - total[starts]) / 17640; level = -.691 + 10 * np.log10(np.maximum(power, 1e-12))
    if not (level > -70).any(): return None
    gate = -.691 + 10 * np.log10(power[level > -70].mean()) - 10
    return float(-.691 + 10 * np.log10(power[(level > -70) & (level > gate)].mean()))


def level_for(heard, aim=-14.0):
    """How much to multiply a voice by so that it is as loud as other reels; at most 22 dB up (a microphone recorded without gain reads about -33), 10 dB down."""
    now = loudness(heard)
    return 1.0 if now is None else 10 ** (max(-10, min(22, aim - now)) / 20)


def limited(heard, top=.75):
    """Peaks held at -2.5 dB (the AAC file then stays under -1 dB) by turning the sound down for a moment around them, never by cutting them flat."""
    import numpy as np
    step = 64; n = heard.shape[1]; blocks = -(-n // step)
    peak = np.zeros(blocks, np.float32); level = np.abs(heard).max(0); peak[:n // step] = level[:n // step * step].reshape(-1, step).max(1)
    if n % step: peak[-1] = level[n // step * step:].max()
    need = np.minimum(1, top / np.maximum(peak, 1e-6))
    if need.min() >= 1: return heard
    wide = np.pad(need, 12, 'edge'); low = np.lib.stride_tricks.sliding_window_view(wide, 25).min(1)              # 17 ms before and after a peak
    soft = np.convolve(np.pad(low, 6, 'edge'), np.ones(13) / 13, 'valid')
    return (heard * np.interp(np.arange(n), np.arange(blocks) * step + step / 2, soft)).astype(np.float32)


def shaped(item):
    """(samples, how many of them come before the loudest moment) of one effect, faded and at its own loudness."""
    import numpy as np
    heard = read(item['file'])
    if 'peak' not in item: return heard * float(item.get('volume', .5)), 0
    level = np.abs(heard).max(0); smooth = np.convolve(level, np.ones(441) / 441, 'same'); top = int(smooth.argmax()) if len(level) else 0
    early = max(0, top - round(.35 * 44100)); heard = heard[:, early:]; top -= early              # a long run-up is cut to a third of a second
    heard = heard[:, :top + round(item['longest'] * 44100)] * (item['peak'] / max(1e-4, level.max()))
    n = heard.shape[1]; fade = np.ones(n, np.float32); a, b = min(n, 220, max(1, top)), max(1, min(n - top - 1, round(.35 * 44100)))      # never fade the loudest moment itself
    fade[:a] *= np.linspace(0, 1, a); fade[n - b:] *= np.linspace(1, 0, b) ** 1.5
    return heard * fade, top


def bed(music, seconds, spoken, voice):
    """The music under the voice. spoken: [(from, to)] in movie seconds; voice: loudness of the speech (RMS)."""
    import numpy as np
    n = round(seconds * 44100); heard = read(music['file'], float(music.get('start', 0)), seconds)
    if not heard.shape[1]: raise CaptionError('The music file is empty.')
    heard = np.tile(heard, (1, n // heard.shape[1] + 1))[:, :n]
    steps = np.full(round(seconds * 50) + 1, 10 ** (BETWEEN / 20), np.float32)
    for a, b in spoken: steps[max(0, int((a - .12) * 50)):int((b + .25) * 50)] = 10 ** (UNDER / 20)
    held = np.ones_like(steps)
    for a, b in music.get('gaps', ()): held[max(0, int(a * 50)):int(b * 50)] = 0
    soft = np.convolve(np.pad(steps, 12, 'edge'), np.ones(25) / 25, 'valid')[:len(steps)] * np.convolve(np.pad(held, 2, 'edge'), np.ones(5) / 5, 'valid')[:len(steps)]      # speech: slow; a stop before a word: quick
    gain = np.interp(np.arange(n) / 44100, np.arange(len(soft)) / 50, soft).astype(np.float32)
    loud = float(np.sqrt(np.mean(heard ** 2))) or 1; out = heard * gain * (voice / loud * float(music.get('volume', 1)))
    a, b = min(n, 2205), min(n, 44100); out[:, :a] *= np.linspace(0, 1, a); out[:, n - b:] *= np.linspace(1, 0, b)
    return out


def cue_sheet(picked, target, offset=0):
    """The list of effects beside the movie, for whoever mixes it."""
    path = Path(str(Path(target).with_suffix('')) + ' SFX cues.md')
    rows = [f'| {item["at"] - float(offset):.2f} | {Path(item["file"]).name} | {item.get("why", "chosen by hand")} |' for item in picked]
    path.write_text('\n'.join(['# Sound effects', '', '| second | sound | on |', '|---|---|---|', *rows, '']), encoding='utf-8')
    return path
