"""The approved sample of every style, so that a later change of the engine cannot quietly make a style worse.

    python -m glyph_auto.samples list
    python -m glyph_auto.samples check [STYLE ...]                 draws every sample again and compares it with the approved pictures
    python -m glyph_auto.samples beside VIDEO.edit.json [--out F]  a new reel under the approved sample of its style, before it is rendered
    python -m glyph_auto.samples keep EDIT ... --why "..."             makes this edit file (or documentary story) the sample of its style
    python -m glyph_auto.samples accept STYLE ... --why "..."      the owner likes the changed look: it becomes the approved one

A sample is samples/STYLE/: edit.json (what the editor decided), look-*.jpg (approved pictures), sheet.jpg (all at a glance), facts.json
(every piece with its time and place, every sound). samples/media holds the footage and pictures, so nothing outside can go missing.
check says in words what moved and leaves samples/_changed/STYLE.jpg: approved above, now in the middle, the difference below."""
import argparse, hashlib, json, os, shutil, sys, time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

HOME = Path(os.environ.get('GLYPH_SAMPLES') or Path(__file__).resolve().parents[1] / 'samples')
MARK, MANY, BLOCK = '{SAMPLES}', 12, 12
STEP, ENOUGH = 9, .006          # a block counts as changed from 9 of 255 levels; a picture as changed from 0.6 % of its blocks
STORY = 'documentary'


# ---- files -----------------------------------------------------------------------------------------------------------------------

def _walk(value, change):
    if isinstance(value, dict): return {k: _walk(v, change) for k, v in value.items()}
    if isinstance(value, list): return [_walk(v, change) for v in value]
    return change(value) if isinstance(value, str) else value


def _is_file(text): return len(text) < 400 and ('/' in text or '\\' in text) and Path(text).suffix != '' and Path(text).is_file()


def packed(edit):
    """The edit file with every file it uses copied into samples/media."""
    def take(text):
        if not _is_file(text): return text
        source = Path(text); stamp = hashlib.sha1(source.read_bytes()).hexdigest()[:8]; target = HOME / 'media' / f'{source.stem}-{stamp}{source.suffix.lower()}'; target.parent.mkdir(parents=True, exist_ok=True)
        if not target.is_file(): shutil.copy2(source, target)
        return f'{MARK}/media/{target.name}'
    return _walk(edit, take)


def opened(style): return _walk(json.loads((HOME / style / 'edit.json').read_text(encoding='utf-8')), lambda text: text.replace(MARK, HOME.as_posix()))


def kept(): return sorted(p.parent.name for p in HOME.glob('*/facts.json'))


# ---- drawing ---------------------------------------------------------------------------------------------------------------------

def moments(edit):
    """Twelve seconds worth looking at: most in the middle of a line, some just as a line comes in (there the movement shows)."""
    lines = [(l['words'][0][1], l['words'][-1][2]) for l in edit['lines']]; pick = lambda many: [lines[round(i * (len(lines) - 1) / (many - 1))] for i in range(many)]
    return sorted({round(t, 2) for t in [(a + b) / 2 for a, b in pick(MANY - 4)] + [a + .12 for a, _ in pick(4)]})


def _sight(job):
    """One moment of the footage with the speaker cut out."""
    from .own_video import draw_matte, source_frames, step_back
    file, begin, rate, size = job; step_back(); (_, picture), = source_frames(file, begin, [0], rate, size); return picture, draw_matte([(0, picture)])[0][1]


def _draw(job):
    from . import space
    from .own_video import step_back
    from .room_video import _needs_person
    import numpy as np
    step_back(); scene, t, step, size, plate, picture, mask, cover = job
    return np.asarray(space.frame(scene, t, step, size, space.picture_of(np.dstack([plate, np.full(plate.shape[:2], 255, np.uint8)])), picture, mask if cover is None and _needs_person(scene, t) else None, cover))[..., :3]


def _tell(file, numbers, size):
    from . import documentary
    documentary._begin(file, size); return [documentary.frame(documentary._E[0], n, size)[..., ::-1] for n in numbers]


def draw(edits, times=None):
    """{style: (pictures, facts)} of some edit files. Footage that several styles share is looked at once."""
    from . import moving, own_video, reel, room_video, sounds
    from .captions import fps_fraction
    out, jobs, seen, plates, plans = {}, [], {}, {}, {}; crew = own_video.helpers(); plain = room_video.study; room_video.study = lru_cache(None)(plain)
    try:
        for style, edit in edits.items():
            if 'scenes' in edit: continue
            reel.check(edit); scene, clips = reel.scene_of(edit); scene['faces'] = edit.get('track'); ctx = edit['context']; fps = fps_fraction(ctx['fps']); step = max(1, round(float(fps) / 30)); begin = edit.get('start', 0)
            scale = 960 / max(ctx['width'], ctx['height']); size = tuple(max(2, round(ctx[k] * scale / 2) * 2) for k in ('width', 'height')); at = [round(t * float(fps) / step) * step / float(fps) for t in (times or {}).get(style) or moments(edit)]
            moving.fill(scene, edit['video'], begin, crew); covers = own_video.cover_frames(edit.get('broll', ()), 0, float(fps), step, size, [round(t * float(fps)) for t in at]); long = edit['lines'][-1]['words'][-1][2]
            effects = edit.get('sounds'); effects = sounds.choose(clips, float(fps), shown=reel.shown_at(edit, clips, float(fps)), said=[w for l in edit['lines'] for w in l['words']], style=edit['style']) if effects in (None, 'auto') else effects
            plans[style] = scene, step / float(fps), size, at, begin, long, covers, float(fps), edit, facts(scene, effects, clips, float(fps))
    finally: room_video.study = plain
    needed = sorted({(e['video'], begin + t, 1 / step, size) for scene, step, size, at, begin, long, _, _, e, _ in plans.values() for t in at})
    for scene, step, size, at, begin, long, _, _, e, _ in plans.values():
        if (e['video'], begin, long, size) not in plates: plates[e['video'], begin, long, size] = room_video.plate_of(e['video'], begin, long, size)
    with ProcessPoolExecutor(crew) as pool:
        seen = dict(zip(needed, pool.map(_sight, needed)))
        for style, (scene, step, size, at, begin, long, covers, fps, e, _) in plans.items():
            for t in at: picture, mask = seen[e['video'], begin + t, 1 / step, size]; jobs.append((style, pool.submit(_draw, (scene, t, step, size, plates[e['video'], begin, long, size], picture, mask, covers(round(t * fps))))))
        for style, job in jobs: out.setdefault(style, []).append(job.result())
    done = {style: (out[style], {**plans[style][9], 'seconds': plans[style][3]}) for style in out}
    for style, edit in edits.items():                                          # a told story has its own painter; one process holds the graphics card
        if 'scenes' not in edit: continue
        from . import documentary
        with ProcessPoolExecutor(1) as pool:
            file = Path(edit['_file']); e = pool.submit(_story_facts, file).result(); at = (times or {}).get(style) or [round(e['long'] * (i + .5) / (MANY + 4), 2) for i in range(MANY + 4)]
            done[style] = pool.submit(_tell, file, [round(t * documentary.FPS) for t in at], (960, 540)).result(), {**e, 'seconds': at}
    return done


def _story_facts(file):
    from . import documentary
    e = documentary.story(file); return {'long': round(e['long'], 2), 'pieces': [[p['kind'], round(p['start'], 2), round(p['end'], 2)] for p in e['scenes']], 'sounds': [[v['sound'], round(v['at'], 2), round(v['level'], 2)] for v in documentary.heard_in(e)]}


def facts(scene, effects, clips, fps):
    """What stands where and when, and what is heard. Numbers are rounded, so only a change that can be seen or heard counts."""
    short = lambda v: [short(x) for x in v] if isinstance(v, (list, tuple)) else round(float(v), 2) if isinstance(v, (int, float)) and not isinstance(v, bool) else v if isinstance(v, (str, bool)) or v is None else ''
    pieces = [[p['kind'], str(p.get('text', '')), short(p.get('start', 0)), short(p.get('end', 0)), short(p.get('spot') or ()), short(p.get('size') or 0), str(p.get('font', ''))] for p in scene['pieces']]
    return {'pieces': pieces, 'lines': [[c['text'], short(c['start_frame'] / fps), short(c['end_frame'] / fps), str(c.get('part', c.get('shape', '')))] for c in clips], 'sounds': [[Path(s['file']).stem, short(s['at']), short(s['peak'])] for s in effects]}


# ---- comparing -------------------------------------------------------------------------------------------------------------------

def _blocks(picture):
    import numpy as np
    a = np.asarray(picture, np.float32); h, w = (n // BLOCK * BLOCK for n in a.shape[:2]); return a[:h, :w].reshape(h // BLOCK, BLOCK, w // BLOCK, BLOCK, 3).mean((1, 3))


def share(old, new):
    """The part of the picture that looks different, 0-1."""
    import numpy as np
    if old.shape != new.shape: return 1.0
    return float((np.abs(_blocks(old) - _blocks(new)).max(-1) > STEP).mean())


def told(old, new):
    """The changes in words."""
    out = []; a, b = old['pieces'], new['pieces']; name = lambda p: f'"{p[1]}"' if len(p) > 3 and p[1] else p[0]
    if len(a) != len(b): out.append(f'{len(a)} pieces before, {len(b)} now')
    elif a != b:
        moved = [(p, q) for p, q in zip(a, b) if p != q]; labels = ('kind', 'text', 'start', 'end', 'place', 'size', 'font') if len(a[0]) > 3 else ('kind', 'start', 'end')
        out.append(f'{len(moved)} of {len(a)} pieces changed: ' + '; '.join(f'{name(p)} ' + ', '.join(f'{l} {x} -> {y}' for l, x, y in zip(labels, p, q) if x != y) for p, q in moved[:3]))
    a, b = old.get('lines', []), new.get('lines', []); other = [(p, q) for p, q in zip(a, b) if p != q]
    if len(a) != len(b): out.append(f'{len(a)} lines before, {len(b)} now')
    elif other: out.append(f'{len(other)} of {len(a)} lines changed, first: {other[0][0]} -> {other[0][1]}')
    if new['sounds'] or not old['sounds']:                                     # without the sound folder nothing can be said about sounds; check says so
        gone = [s for s in old['sounds'] if s not in new['sounds']]; more = [s for s in new['sounds'] if s not in old['sounds']]
        if gone or more: out.append(f'sounds: {len(gone)} gone, {len(more)} new, first at {min(s[1] for s in gone + more)} s')
    return out


def _sheet(rows, file, wide=170):
    """Rows of pictures under each other."""
    from PIL import Image
    big = rows[0][0].shape; w = wide if big[0] > big[1] else wide * 2; h = round(w * big[0] / big[1]); sheet = Image.new('RGB', (w * len(rows[0]), h * len(rows)))
    for y, row in enumerate(rows):
        for x, a in enumerate(row): sheet.paste(Image.fromarray(a).resize((w, h), Image.Resampling.LANCZOS), (x * w, y * h))
    file.parent.mkdir(parents=True, exist_ok=True); sheet.save(file, quality=88)


def _looks(style):
    import numpy as np
    from PIL import Image
    return [np.asarray(Image.open(f).convert('RGB')) for f in sorted((HOME / style).glob('look-*.jpg'))]


def _write(style, pictures, about, why):
    from PIL import Image
    home = HOME / style; home.mkdir(parents=True, exist_ok=True); [f.unlink() for f in home.glob('look-*.jpg')]
    for n, a in enumerate(pictures): Image.fromarray(a).save(home / f'look-{n:02}.jpg', quality=93, subsampling=0)
    half = (len(pictures) + 1) // 2; rows = [pictures[:half], pictures[half:]]; _sheet([r for r in rows if r], home / 'sheet.jpg', 230)
    before = json.loads((home / 'facts.json').read_text(encoding='utf-8')).get('history', []) if (home / 'facts.json').is_file() else []
    (home / 'facts.json').write_text(json.dumps({**about, 'history': before + [[time.strftime('%Y-%m-%d'), why]]}, ensure_ascii=False), encoding='utf-8')


def _load(styles):
    edits = {}
    for s in styles:
        if not (HOME / s / 'edit.json').is_file(): raise SystemExit(f'There is no sample called "{s}". Known: ' + ', '.join(kept()))
        edits[s] = opened(s)
        if 'scenes' in edits[s]: edits[s]['_file'] = str(HOME / s / 'edit.json')
    return edits


def check(styles=(), say=print):
    """{style: [what changed]} for every sample that no longer looks or sounds as approved."""
    import numpy as np
    if not (HOME / 'media').is_dir(): raise SystemExit('The footage of the samples is not in this copy; the check runs where the engine is made. beside works here.')
    from .sounds import folder
    if not folder().is_dir(): say(f'ATTENTION: no sound folder, so the SOUNDS ARE NOT CHECKED. Set GLYPH_SOUNDS (now: {folder()}).')
    styles = list(styles) or kept(); changed = {}; edits = _load(styles); old = {s: json.loads((HOME / s / 'facts.json').read_text(encoding='utf-8')) for s in styles}; now = draw(edits, {s: old[s]['seconds'] for s in styles}); shutil.rmtree(HOME / '_changed', ignore_errors=True)
    for s in styles:
        looks, (pictures, about) = _looks(s), now[s]; parts = [share(a, b) for a, b in zip(looks, pictures)]; worse = [i for i, p in enumerate(parts) if p > ENOUGH]; words = told(old[s], about)
        if worse: words.insert(0, f'{len(worse)} of {len(looks)} pictures look different, most at {old[s]["seconds"][int(np.argmax(parts))]:.1f} s ({100 * max(parts):.0f}% of the picture)')
        if words: changed[s] = words
        if worse: worse = sorted(worse, key=lambda i: -parts[i])[:6]; _sheet([[looks[i] for i in worse], [pictures[i] for i in worse], [np.clip(np.abs(looks[i].astype(int) - pictures[i]) * 3, 0, 255).astype(np.uint8) for i in worse]], HOME / '_changed' / f'{s}.jpg', 240)
        say(f'{s:12} ' + ('as approved' if not words else 'CHANGED: ' + ' | '.join(words)))
    return changed


def _with_sounds():
    from .sounds import folder
    if not folder().is_dir(): raise SystemExit(f'A sample needs its sounds. Set GLYPH_SOUNDS first (now: {folder()}).')


def keep(files, why):
    """Several at once share the footage they have in common."""
    _with_sounds(); styles = []
    for file in files:
        file = Path(file).resolve(); edit = json.loads(file.read_text(encoding='utf-8')); style = STORY if 'scenes' in edit else edit['style']; home = HOME / style; home.mkdir(parents=True, exist_ok=True)
        if style == STORY: shutil.copytree(file.parent / edit.get('folder', '.'), HOME / 'media' / STORY, dirs_exist_ok=True); edit['folder'] = f'../media/{STORY}'
        else: edit = packed(edit)
        (home / 'edit.json').write_text(json.dumps(edit, ensure_ascii=False, indent=1), encoding='utf-8'); styles.append(style)
    for style, (pictures, about) in draw(_load(styles)).items(): _write(style, pictures, about, why)
    return styles


def beside(file, target=None):
    """The approved sample above, the new reel below: twelve pictures in a minute instead of a whole render."""
    file = Path(file); edit = json.loads(file.read_text(encoding='utf-8')); style = edit['style']
    if style not in kept(): raise SystemExit(f'There is no sample of "{style}" yet.')
    (pictures, about), = draw({style: edit}).values(); looks = _looks(style); many = min(6, len(looks), len(pictures)); pick = lambda row: [row[round(i * (len(row) - 1) / (many - 1))] for i in range(many)]; low = pick(pictures); high = pick(looks)
    if high[0].shape != low[0].shape: from PIL import Image; import numpy as np; high = [np.asarray(Image.fromarray(a).resize(low[0].shape[1::-1])) for a in high]
    target = Path(target or file.with_name(file.name.removesuffix('.edit.json') + ' beside the sample.jpg')); _sheet([high, low], target, 300); level(style, edit, about); return target


def level(style, edit, about, say=print):
    """Is the new reel as rich as the approved one? Counted for every ten seconds."""
    def rate(e, f):
        lines = e['lines']; long = max(1, lines[-1]['words'][-1][2] - lines[0]['words'][0][1]) / 10
        return {'pictures': (sum(len(l.get('pictures', ())) + len(l.get('items') or ()) for l in lines) + len(e.get('broll', ()))) / long, 'sounds': len(f['sounds']) / long, 'drawn pieces': len(f['pieces']) / long}
    good, new = rate(opened(style), json.loads((HOME / style / 'facts.json').read_text(encoding='utf-8'))), rate(edit, about)
    for what in good: say(f'{what:13} sample {good[what]:.1f}, this one {new[what]:.1f} in ten seconds' + ('   <- fewer than the approved level' if new[what] < .6 * good[what] else ''))


def main(argv=None):
    parser = argparse.ArgumentParser(prog='glyph_auto.samples', description='The approved sample of every style.'); sub = parser.add_subparsers(dest='do', required=True); sub.add_parser('list')
    c = sub.add_parser('check'); c.add_argument('styles', nargs='*'); b = sub.add_parser('beside'); b.add_argument('edit'); b.add_argument('--out')
    k = sub.add_parser('keep'); k.add_argument('edits', nargs='+'); k.add_argument('--why', required=True); a = sub.add_parser('accept'); a.add_argument('styles', nargs='+'); a.add_argument('--why', required=True); args = parser.parse_args(argv)
    if args.do == 'list':
        for s in kept(): date, why = json.loads((HOME / s / 'facts.json').read_text(encoding='utf-8'))['history'][-1]; print(f'{s:12} {date}  {why}')
        return 0
    if args.do == 'check':
        started = time.time(); changed = check(args.styles); many = len(args.styles or kept()); print(f'{many - len(changed)} of {many} styles as approved, {time.time() - started:.0f} s' + (f'. Look at {HOME / "_changed"}' if changed else '')); return int(bool(changed))
    if args.do == 'beside': print(beside(args.edit, args.out)); return 0
    if args.do == 'keep': print(*keep(args.edits, args.why), 'kept'); return 0
    _with_sounds()
    for s, (pictures, about) in draw(_load(args.styles)).items(): _write(s, pictures, about, args.why); print(s, 'has a new approved look')
    return 0


if __name__ == '__main__':
    import multiprocessing; multiprocessing.freeze_support()
    raise SystemExit(main())
