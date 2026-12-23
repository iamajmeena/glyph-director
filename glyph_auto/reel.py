"""Edit a whole talking-head reel without DaVinci Resolve.

    python -m glyph_auto.reel styles
    python -m glyph_auto.reel plan  VIDEO --style red [--language hi] [--from 0] [--seconds 90]     -> VIDEO.edit.json
    python -m glyph_auto.reel render VIDEO.edit.json [--out FILE] [--height 1920]
    python -m glyph_auto.reel all   VIDEO.edit.json [--seconds 8] [--out FOLDER]                     -> one short sample per style

The edit file is the place to be creative: a person or an assistant corrects words, chooses the key word, the shape, the place and
the camera of every line, and adds pictures and b-roll. Everything left out is chosen by the style."""
import argparse, json, re, sys
from pathlib import Path
from . import amber, amberglow, blue, brush, camera, cards, cast, shade, fresh, gild, clean, crimson, curtain, flash, headline, silk, night, ink, tutorial, simple, minimal, youtube, lime, mixing, neon, noir, orbit, podcast, own_video, paper, room_video, sounds, spot, studio, sunny
from .captions import CaptionError, Word, fps_fraction
from .meaning import FEELS, marks
from .scenes import Options

EFFECTS = {'opening': ('', 'flicker', 'silhouette', 'flash'), 'mood': ('', 'mono', 'tint', 'ink'), 'feel': FEELS, 'prop': ('', 'burst', 'ring', 'sun', 'corners', 'underline')}
PLACES, SHOTS = ('above', 'low', 'side', 'head', 'behind'), ('wide', 'push', 'left', 'right', 'rise', 'sink', 'back')


def listen(video, language, folder, progress, start=0, seconds=own_video.LONGEST, cancelled=lambda: False):
    """The spoken words as they should be shown, with their times, and how strongly each one was said."""
    from .automatic import shown_as, timeline_words
    from .scenes import word_emphasis
    audio = own_video.read_sound(video, folder / 'speech.wav', seconds, start)
    settings = {'model': 'large-v3-turbo', 'language': language, 'script': 'roman', 'source': 'speech', 'allow_download': False}
    words, _ = timeline_words(str(audio), settings, progress, cancelled, folder)
    display = shown_as(words, settings) or (lambda w: w.text)
    return whole_numbers([Word(display(w), w.start, w.end) for w in words], word_emphasis(words, str(audio)))


def whole_numbers(words, strong):
    """'$120' ',000' is one word; the speech model sometimes cuts a number in two."""
    out, force = [], []
    for n, w in enumerate(words):
        if out and re.match(r'[.,]\d', w.text) and out[-1].text[-1:].isdigit(): out[-1] = Word(out[-1].text + w.text, out[-1].start, w.end); force[-1] = max(force[-1], strong[n]) if n < len(strong) else force[-1]; continue
        out.append(w); force.append(strong[n] if n < len(strong) else 0)
    return out, force


def plan(video, style, language='hi', start=0, seconds=own_video.LONGEST, progress=print, cancelled=lambda: False):
    import tempfile
    from .face import follow
    from .faceguard import typical
    video = Path(video).resolve(); ctx = own_video.context_of(video, start, seconds)
    with tempfile.TemporaryDirectory(prefix='glyph-reel-') as folder:
        words, strong = listen(video, language, Path(folder), progress, start, seconds, cancelled)
    if not words: raise CaptionError('No speech was found in this video.')
    progress('Following the face...'); track = follow(video, start, ctx['content_end'] / float(fps_fraction(ctx['fps'])), (ctx['width'], ctx['height']))
    face = list(typical([p[1:] for p in track])) if track else []
    edit = {'video': str(video), 'style': style, 'start': start, 'context': ctx, 'face': face, 'track': track, 'seed': 7, 'colour': '', 'camera': True, 'behind': True, 'lines': [], 'broll': []}
    clips = mixing.plan(words, ctx, Options(mix=style, face=tuple(face), track=tuple(map(tuple, track)), seed=7, camera=True, behind=True), lambda w: w.text, strong)
    lines = {}
    for clip in clips: lines.setdefault(clip['scene_id'], []).append(clip)
    fps, at = float(fps_fraction(ctx['fps'])), 0
    for group in lines.values():
        count = sum(len(c['text'].split()) for c in group); part, used = [], 0
        while at < len(words) and used < count: part.append(words[at]); used += len(words[at].text.split()) or 1; at += 1
        first = group[0]; hero = next((c['text'] for c in group if c['shape'] in ('hero', 'side', 'pair') and len(c['text'].split()) == 1 and c['row'] < 2), '') if 'part' in first else first['text'] if first['place'] == 'behind' else first.get('hero') or ''
        key = next((i for i, w in enumerate(part) if w.text.strip('.,!?').lower() == hero.strip('.,!?').lower()), None)
        edit['lines'].append({'words': [[w.text, round(w.start, 3), round(w.end, 3)] for w in part], 'key': key, **({'part': first['part'], 'scene': first['opens']} if 'part' in first else {'shape': first['shape'], 'place': first['place']}), 'shot': first['shot']})
    for line, feel in zip(edit['lines'], marks([[w[0] for w in line['words']] for line in edit['lines']])): line['feel'] = feel      # a first guess from single words; correct it from the meaning
    if in_room(edit) and style not in ('youtube', 'amber'):                                    # short lines become whole sentences first, then the style chooses what each looks like
        from .reading import phrases
        edit['lines'] = phrases([{k: v for k, v in line.items() if k in ('words', 'key', 'feel')} for line in edit['lines']]); edit['phrased'] = True
        for line, clip in zip(edit['lines'], scene_of(edit)[1]): line.update(part=clip['part'], scene=clip['opens'])
    return edit


def check(edit):
    """Plain messages for a hand-written edit file."""
    if edit.get('style') not in mixing.EDITS: raise CaptionError('Unknown style. Choose one of: ' + ', '.join(mixing.EDITS))
    cards.dress(edit); before = 0
    for n, line in enumerate(edit['lines'], 1):
        if not line.get('words'): raise CaptionError(f'Line {n} has no words.')
        for text, start, end in line['words']:
            if not str(text).strip() or not before - .001 <= start < end: raise CaptionError(f'Line {n}: the word "{text}" is empty or its time is not after the word before it.')
            before = start
        for field, known in (('part', {**amber.PARTS, **curtain.PARTS, **neon.PARTS, **orbit.PARTS, **lime.PARTS, **paper.PARTS, **crimson.PARTS, **brush.PARTS, **noir.PARTS, **podcast.PARTS, **sunny.PARTS, **clean.PARTS, **flash.PARTS, **headline.PARTS, **silk.PARTS, **night.PARTS, **ink.PARTS, **tutorial.PARTS, **simple.PARTS, **minimal.PARTS, **youtube.PARTS, **cast.PARTS, **shade.PARTS, **fresh.PARTS, **gild.PARTS, **studio.PARTS, **spot.PARTS, **blue.PARTS, **amberglow.PARTS}), ('shape', mixing.SHAPES), ('place', PLACES), ('shot', SHOTS)):
            if line.get(field) and line[field] not in known and not (field == 'shape' and (line['shape'] in mixing.BACK or line['shape'] in amber.PARTS or line['shape'] in curtain.PARTS)): raise CaptionError(f'Line {n}: unknown {field} "{line[field]}". Choose one of: {", ".join(known)}')
        for field, known in EFFECTS.items():
            if line.get(field, '') not in known: raise CaptionError(f'Line {n}: unknown {field} "{line[field]}". Choose one of: {", ".join(filter(None, known))}')
        if line.get('key') is not None and not 0 <= line['key'] < len(line['words']): raise CaptionError(f'Line {n}: key must be the position of a word, counted from 0.')
        for picture in line.get('pictures', ()):
            if not Path(picture.get('file') or picture.get('logo') or '').is_file(): raise CaptionError(f'Line {n}: picture not found: {picture.get("file") or picture.get("logo")}')
    for item in edit.get('sounds') if isinstance(edit.get('sounds'), list) else ():
        if not Path(item['file']).is_file(): raise CaptionError(f'Sound not found: {item["file"]}')
    if edit.get('music') and not Path(edit['music']['file']).is_file(): raise CaptionError(f'Music not found: {edit["music"]["file"]}')
    for item in edit.get('broll', ()):
        if not Path(item['file']).is_file(): raise CaptionError(f'B-roll not found: {item["file"]}')
        if not 0 <= item['from'] < item['to']: raise CaptionError('B-roll needs "from" and "to" in seconds, with "to" later than "from".')


def clips_of(edit, style=None, free=False):
    """Caption clips of an edit file. free: another style chooses its own shapes for the same words."""
    script, words = [], []
    for line in edit['lines']:
        part = [Word(str(t).strip(), a, b) for t, a, b in line['words']]; words += part
        wish = {} if free else {k: line[k] for k in ('shape', 'place', 'shot') if line.get(k)}
        if not free: wish.update({k: line[k] for k in ('part', 'scene', 'span') if k in line})
        if not free: wish.update({k: line[k] for k in EFFECTS if k in line})
        if 'feel' in line: wish['feel'] = line['feel']                          # the meaning is the same in every style
        if line.get('key') is not None: wish['key'] = line['key']
        if wish.get('shape') in mixing.BACK and wish.get('place') != 'behind' and wish['shape'] not in mixing.SHAPES: wish.pop('shape')
        script.append({'words': part, **wish})
    options = Options(mix=style or edit['style'], face=tuple(edit.get('face') or ()), track=tuple(map(tuple, edit.get('track') or ())), seed=edit.get('seed', 7), hero_color=edit.get('colour') or 'preset',
                      camera=edit.get('camera', True), behind=edit.get('behind', True))
    return mixing.plan(words, edit['context'], options, lambda w: w.text, [0] * len(words), script)


def in_room(edit): return bool(mixing.EDITS[edit['style']].get('room'))


def scene_of(edit, free=False):
    """(3D scene, one clip per line) for a style that is drawn in the room of space.py. free: only words, keys and meaning of the lines count."""
    if free: edit = {**edit, 'lines': [{k: v for k, v in line.items() if k in ('words', 'key', 'feel', 'pictures')} for line in edit['lines']]}
    from .reading import readable
    edit = readable(edit); ctx, last = edit['context'], edit['lines'][-1]['words'][-1][2]          # whole sentences that stay long enough to be read
    return {'red': curtain, 'neon': neon, 'orbit': orbit, 'lime': lime, 'paper': paper, 'crimson': crimson, 'brush': brush, 'noir': noir, 'podcast': podcast, 'sunny': sunny, 'clean': clean, 'flash': flash, 'headline': headline, 'silk': silk, 'night': night, 'ink': ink, 'tutorial': tutorial, 'simple': simple, 'minimal': minimal, 'youtube': youtube, 'cast': cast, 'silhouette': shade, 'fresh': fresh, 'gold': gild, 'studio': studio, 'spot': spot, 'blue': blue, 'amberglow': amberglow}.get(edit['style'], amber).build(edit, room_video.study(edit['video'], edit.get('start', 0), last, ctx['height'] / ctx['width']))


def extras(edit, clips):
    """Pictures of the lines, with the time and the camera pose they belong to."""
    groups = {}
    for clip in clips: groups.setdefault(clip['scene_id'], []).append(clip)
    out = []
    for line, group in zip(edit['lines'], groups.values()):
        for picture in line.get('pictures', ()):
            faces = next((c['scene'][k] for c in group for k in ('faces', 'head_boxes') if c['scene'].get(k)), [])
            out.append({'size': .4, 'turn': 0, 'behind': False, **picture, 'faces': faces, 'words': ' '.join(w[0] for w in line['words']), 'start': min(c['start_frame'] for c in group), 'end': max(c['end_frame'] for c in group) + round(picture.get('hold', 0) * float(fps_fraction(edit['context']['fps']))),
                        'camera': group[0].get('camera') or camera.WIDE})
    return out


def shown_at(edit, clips, fps):
    """[(seconds, role, name)] of the pictures and the b-roll, for their sounds."""
    return ([(p['start'] / fps + p.get('delay', 0), 'picture', Path(p['file']).stem) for p in extras(edit, clips)] + [(b['from'], 'cover', Path(b['file']).stem) for b in edit.get('broll', ())])


def advice(edit):
    """What an editor would say about the plan, in plain words."""
    lines = edit['lines']; total = max(.1, lines[-1]['words'][-1][2] - lines[0]['words'][0][1]); out = []
    dark = sum(l['words'][-1][2] - l['words'][0][1] for l in lines if l.get('feel') == 'bad' or l.get('mood'))
    if dark > .35 * total: out.append(f'the picture is coloured or black and white for {100 * dark / total:.0f}% of the time; keep it for the lines that hurt (under 35%)')
    seen = sum(len(l.get('pictures', ())) + bool(l.get('icon')) + len(l.get('items') or ()) for l in lines) + len(edit.get('broll', ()))
    if total > 8 and not seen: out.append('no picture and no b-roll: show the things that are named')
    return out


def said_twice(edit):
    """[(second, word)]: the same word twice in a row is nearly always a listening mistake (mein mein = mein maine)."""
    words = [w for line in edit['lines'] for w in line['words']]
    return [(b[1], b[0]) for a, b in zip(words, words[1:]) if a[0].lower() == b[0].lower() and b[1] - a[2] < .3]


def backing(edit, spoken, voice, gaps=()):
    """The chosen music, with the times it has to step back and how loud the (levelled) voice is."""
    if not edit.get('music'): return None
    import numpy as np
    parts = [p for p in (voice[:, int(a * 44100):int(b * 44100)] for a, b in spoken) if p.shape[1]]
    loud = float(np.sqrt(np.mean(np.concatenate(parts, 1) ** 2))) if parts else .1
    return {'gaps': gaps, **edit['music'], 'spoken': spoken, 'voice': loud}


def render(edit, target, height=720, style=None, seconds=None, progress=print, cutouts=None, cancelled=lambda: False, finished=None):
    """finished: a movie of this same edit whose pictures stay as they are; only its sound is made again."""
    check(edit)
    if style: edit = {**edit, 'style': style}
    if seconds: edit = {**edit, 'lines': [l for l in edit['lines'] if l['words'][-1][2] <= edit['lines'][0]['words'][0][1] + seconds] or edit['lines'][:1]}
    if 'track' not in edit and edit.get('face'):                              # an edit file from before faces were followed
        from .face import follow
        ctx = edit['context']; edit = {**edit, 'track': follow(edit['video'], edit.get('start', 0), edit['lines'][-1]['words'][-1][2] + 1, (ctx['width'], ctx['height']))}
    room = in_room(edit)
    if room: scene, clips = scene_of(edit, free=bool(style))
    else: clips = clips_of(edit, free=bool(style))
    if room: scene['faces'] = edit.get('track')
    fps = float(fps_fraction(edit['context']['fps']))
    for at, word in said_twice(edit): progress(f'Please look at: {at:.1f} s "{word}" is written twice in a row')
    for text in advice(edit): progress('Please look at: ' + text)
    spoken = [(line['words'][0][1], line['words'][-1][2]) for line in edit['lines']]; voice, level = None, None
    try: voice = sounds.read(edit['video'], edit.get('start', 0), spoken[-1][1] + .3)
    except CaptionError: pass                                                 # a silent video
    if voice is not None and voice.shape[1]: level = sounds.level_for(voice) if edit.get('level', True) else 1.0; voice = voice * level
    elif edit.get('music'): import numpy as np; voice = np.zeros((2, 0), np.float32)
    effects = edit.get('sounds'); effects = sounds.choose(clips, fps, shown=shown_at(edit, clips, fps), said=[w for line in edit['lines'] for w in line['words']], style=edit['style']) if effects in (None, 'auto') else effects
    if finished: return own_video.new_sound(finished, target, clips, edit['video'], edit['context'], edit.get('start', 0), effects, backing(edit, spoken, voice, sounds.breath(clips, fps)), level)
    if room:
        for at, what in amber.faults(scene, edit): progress(f'Please look at: {at:.1f} s {what}')
        return room_video.render(scene, clips, edit['video'], edit['context'], target, edit.get('start', 0), progress, cancelled, tall=height, broll=edit.get('broll', ()), sounds=effects, music=backing(edit, spoken, voice, sounds.breath(clips, fps)), level=level)
    return own_video.render({'clips': clips}, edit['video'], edit['context'], target, edit.get('start', 0), progress, cancelled, tall=height, pictures_on_top=extras(edit, clips), broll=edit.get('broll', ()), cutouts=cutouts, sounds=effects, music=backing(edit, spoken, voice, sounds.breath(clips, fps)), level=level)


def style_id(name):
    """'Night Signal', 'night signal' and 'night' are the same style; a small typing slip is understood too."""
    import difflib
    names = {k: k for k in mixing.EDITS} | {v['name'].lower(): k for k, v in mixing.EDITS.items()}; asked = ' '.join(name.lower().replace('-', ' ').replace('_', ' ').split()); near = difflib.get_close_matches(asked, names, 1, .8)
    if asked in names or near: return names[asked if asked in names else near[0]]
    raise CaptionError(f'There is no style called "{name}". Choose one of: ' + ', '.join(v['name'] for v in mixing.EDITS.values()))


def main(argv=None):
    parser = argparse.ArgumentParser(prog='glyph_auto.reel', description='Edit a talking-head reel in one of the Glyph Motions styles.')
    sub = parser.add_subparsers(dest='do', required=True)
    sub.add_parser('styles')
    p = sub.add_parser('plan'); p.add_argument('video'); p.add_argument('--style', default='amber'); p.add_argument('--language', default='hi'); p.add_argument('--from', dest='start', type=float, default=0)
    p.add_argument('--seconds', type=float, default=own_video.LONGEST); p.add_argument('--out')
    r = sub.add_parser('render'); r.add_argument('edit'); r.add_argument('--out'); r.add_argument('--height', type=int, default=1920); r.add_argument('--seconds', type=float)
    a = sub.add_parser('all'); a.add_argument('edit'); a.add_argument('--out'); a.add_argument('--height', type=int, default=1920); a.add_argument('--seconds', type=float, default=8); a.add_argument('--styles', default='')
    n = sub.add_parser('resound'); n.add_argument('edit'); n.add_argument('movie'); n.add_argument('--out')
    args = parser.parse_args(argv)
    say = lambda x: print(getattr(x, 'text', x), flush=True)
    try:
        if args.do == 'styles':
            for key, e in mixing.EDITS.items(): print(f'{key:10} {e["name"]:15} {e["about"]}')
            return 0
        if args.do == 'plan':
            args.style = style_id(args.style); path = Path(args.video)
            if not path.is_file(): raise CaptionError(f'There is no file "{path.name}" at this place. Check the name and the folder.')
            edit = plan(args.video, args.style, args.language, args.start, args.seconds, say)
            out = Path(args.out or str(Path(args.video).with_suffix('')) + '.edit.json')
            rows = ',\n  '.join(json.dumps(line, ensure_ascii=False) for line in edit.pop('lines'))
            out.write_text(json.dumps(edit, ensure_ascii=False)[:-1] + ',\n "lines": [\n  ' + rows + '\n ]}\n', encoding='utf-8'); print(out); return 0
        path = Path(args.edit); edit = json.loads(path.read_text(encoding='utf-8')); name = path.name.removesuffix('.edit.json')
        if args.do == 'render':
            print(render(edit, args.out or path.with_name(f'{name} {mixing.EDITS.get(edit["style"], {"name": ""})["name"]}.mp4'), args.height, seconds=args.seconds, progress=say)); return 0
        if args.do == 'resound':
            movie = Path(args.movie); out = Path(args.out or movie.with_name(movie.stem + ' new sound.mp4'))
            if out.resolve() == movie.resolve(): raise CaptionError('Give the new movie another name than the old one.')
            print(render(edit, out, progress=say, finished=movie)); return 0
        folder = Path(args.out or path.with_name(name + ' styles')); folder.mkdir(parents=True, exist_ok=True)
        cutouts = {}
        for key in (args.styles.split(',') if args.styles else mixing.EDITS):
            print(render(edit, folder / f'{mixing.EDITS[key]["name"]}.mp4', args.height, key, args.seconds, lambda x: say(x) if str(x).startswith(('Checked', 'Please')) else None, cutouts), flush=True)
        return 0
    except Exception as problem:
        if type(problem).__module__.startswith('av'): print('Problem: This file cannot be read as a video. It may be damaged or not fully downloaded.', file=sys.stderr); return 2
        if not isinstance(problem, (CaptionError, OSError, json.JSONDecodeError)): raise
        print('Problem:', problem, file=sys.stderr); return 2


if __name__ == '__main__':
    import multiprocessing; multiprocessing.freeze_support()
    raise SystemExit(main())
