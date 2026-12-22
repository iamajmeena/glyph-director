"""Use Auto's speech clock with the standalone Glyph caption layouts."""
import dataclasses
import json
import re
from functools import lru_cache

from .captions import CaptionError, Word, fps_fraction, frame_at
from .runtime import ROOT

ASSETS = ROOT / 'assets/glyph-library/caption-styles'
NODE = 'GlyphStyle1'
FUSE_NAME = 'GlyphMotionsAuto_CaptionStyles.fuse'
CAPTIONS_FUSE_NAME = 'GlyphMotionsAuto_Captions.fuse'
CURVE_FUSE_NAME = 'GlyphMotionsAuto_Curve.fuse'
LOWER_CENTER = 0.70  # frame-height fraction for the vertical centre of a Lower caption on a portrait reel
ENGINE = 'Fuse.GlyphStyleAuto'
# Looks that draw past their measured line (floating letters, a block that runs ahead): how much of a drawn area they may measure.
WIDE = {'GMA_CaptionStyle_PinkFloat': (.85, .55), 'GMA_CaptionStyle_FloatStroke': (.9, .7), 'GMA_CaptionLook_BlockReveal': (.45, .7)}
ENTRANCES = ('None', 'Fade', 'Pop', 'Zoom', 'Scale', 'Slide Side', 'Slide Up', 'Rise', 'Blur Rise',
             'Hook', 'Glide', 'Punch', 'Slam', 'Wobble', 'Flicker', 'Drop', 'Bounce', 'Spin', 'Soft Focus',
             'Expand', 'Typewriter', 'Glitch', 'Ink')


@lru_cache(maxsize=1)
def catalog():
    return json.loads((ASSETS / 'catalog.json').read_text(encoding='utf-8'))


def choices():
    return {'Scene Looks': '', **{v['label']: k for k, v in sorted(catalog().items())}}


def entrance_choices():
    return {'Preset entrance': -1, **dict(zip(ENTRANCES, range(len(ENTRANCES))))}


def bounded_timing(words, fps, start, length):
    times = []
    for word in words:
        left = min(length - 1, max(0, frame_at(word.start, fps) - start))
        right = min(length, max(left + 1, frame_at(word.end, fps) - start))
        times.append([left, right])
    return times


def title_text(tokens, style, hero_index):
    lines = style.get('lines', 1)
    if len(' '.join(tokens)) < style.get('one_line_under', 0):
        return ' '.join(tokens)
    if style.get('stack') and hero_index is None:   # an even share of the words on every line
        extra = tokens[-1:] if style.get('sticker') and len(tokens) > 2 else []      # the engine lifts the last word off as a label
        body = tokens[:len(tokens) - len(extra)]
        count = min(lines, len(body))
        cuts = [round(i * len(body) / count) for i in range(count + 1)]
        return ' '.join(['\n'.join(' '.join(body[a:b]) for a, b in zip(cuts, cuts[1:])), *extra])
    if lines > 1 and len(tokens) > 1 and hero_index is None:
        midpoint = (len(tokens) + 1) // 2
        return ' '.join(tokens[:midpoint]) + '\n' + ' '.join(tokens[midpoint:])
    return ' '.join(tokens)


def apply_colour(values, prefix, colour):
    if colour != 'preset':
        for channel, start in zip(('Red', 'Green', 'Blue'), (1, 3, 5)):
            values[prefix + channel] = int(colour[start:start + 2], 16) / 255


def readable_on(colour):
    red, green, blue = (int(colour[i:i + 2], 16) for i in (1, 3, 5))
    return '#0A0A0A' if .299 * red + .587 * green + .114 * blue > 140 else '#FFFFFF'


def plan_clips(words, ctx, options, text_of, emphasis, single_scene, hero_text):
    from .scenes import ANCHOR, SAFE, _orient, clean, score, segment

    key = options.caption_style
    style = catalog().get(key)
    if not style:
        raise CaptionError('Unknown Caption Style.')
    width, height = int(ctx['width']), int(ctx['height'])
    x0, x1, y0, y1 = SAFE[_orient(width, height)]
    if options.text_area:
        x0, y0, x1, y1 = options.text_area
    area = [x0, y0, x1, y1]
    x = (x0 + x1) / 2
    y = y0 + (y1 - y0) * ANCHOR.get(options.position, 0.70)
    if options.position == 'lower' and not options.text_area and _orient(width, height) == 'portrait':
        # Owner rule (23 Oct): on a reel "Lower" really means lower (the 50-80% band), not 70% of the safe zone
        # which lands in the middle of the frame. The caption block is centred at 70% of the frame height.
        y = LOWER_CENTER
    # Keep the complete title, its decorations and entrance offsets inside a
    # conservative fit budget. Resolve's font metrics do the final layout.
    fit_width = .82 * (x1 - x0)
    fit_height = .50 * (y1 - y0)
    if options.text_area:
        wide, tall = WIDE.get(key, (1, 1)); fit_width *= wide; fit_height *= tall
    size = style['values']['Size'] * float(options.text_scale)
    node_sizes = [s * float(options.text_scale) for s in style.get('node_sizes', [])]
    captions_engine = style.get('engine') == 'captions'
    curve_engine = style.get('engine') == 'curve'
    if curve_engine:
        # Curve Text moves one character at a time; Devanagari marks would split off and show as dotted circles.
        from .textops import romanize
        _base_text_of = text_of
        text_of = lambda w: romanize(_base_text_of(w))
    node = style.get('node', NODE)
    graph_style = {'id': key, 'root': key, 'timing': 'caption_style',
                   'copy': f'caption-styles/{key}.setting',
                   'slots': [{'node': node, 'input': 'Text'}],
                   'size_knob': {'node': node, 'input': 'Size'}}
    values = {'Position': [x, 1 - y], 'Speed': options.motion_speed * style['values'].get('Speed', 1)}
    if curve_engine and options.text_area:            # this engine cannot measure itself: shrink it with the area
        ax0, ax1, ay0, ay1 = SAFE[_orient(width, height)]
        shrink = min(1, (x1 - x0) / (ax1 - ax0), (y1 - y0) / (.45 * (ay1 - ay0)))
        size *= shrink; node_sizes = [s * shrink for s in node_sizes]
    if curve_engine:
        # Curve Text (GlyphCurveAuto): per-character motion starting at the phrase start; no word clock.
        if options.font_family:
            values.update(Font=options.font_family, Style=options.font_style)
        if options.normal_color != 'preset':
            for channel, start in zip(('Red', 'Green', 'Blue'), (1, 3, 5)):
                values[channel + '1'] = int(options.normal_color[start:start + 2], 16) / 255
    elif captions_engine:
        # Glyph caption looks (GlyphCaptionAuto): own, smaller input set; the engine fits and splits lines itself.
        values['LineSpacing'] = float(options.line_gap_scale)
        if options.text_area:                        # a drawn area is a hard limit; two lines when it is narrow
            values.update(FitWidth=fit_width, FitHeight=1.3 * fit_height)
            if x1 - x0 < .55 and y1 - y0 > .12: values['AutoLines'] = 1
        if options.capitalization != 'original':
            values['Casing'] = 0
        if options.font_family:
            values.update(Font=options.font_family, Style=options.font_style)
        apply_colour(values, '', options.normal_color)
        apply_colour(values, 'Hi', options.hero_color)
    else:
        values.update({'Exit': 0, 'Karaoke': int(options.karaoke), 'FitWidth': fit_width, 'FitHeight': fit_height})
        entrance = options.caption_entrance
        if type(entrance) is not int or not -1 <= entrance < len(ENTRANCES):
            raise CaptionError('Unknown Caption Style entrance.')
        if entrance >= 0:
            values['Entrance'] = entrance
        if options.capitalization != 'original':
            values['Casing'] = 0
            values['HeroCasing'] = 0
            values['L2Casing'] = 0
        if options.font_family:
            if options.font_scope != 'hero':
                values.update(Font=options.font_family, Style=options.font_style,
                              L2Font=options.font_family, L2Style=options.font_style)
            if options.font_scope != 'normal':
                values.update(HeroFont=options.font_family, HeroStyle=options.font_style)
        apply_colour(values, '', options.normal_color)
        apply_colour(values, 'He', options.hero_color)
        for prefix in style.get('accent', ()):      # markers, frames, travelling boxes and spoken-word colours follow the Highlight colour
            apply_colour(values, prefix, options.hero_color)
        if options.hero_color != 'preset' and style.get('on_accent'):
            apply_colour(values, style['on_accent'], readable_on(options.hero_color))
        if options.normal_color != 'preset':
            values['GradOn'] = 0
        if options.hero_color != 'preset':
            values['HeroGradOn'] = 0
    if options.highlights_only and not style['hero']:
        raise CaptionError('Choose a Caption Style with an emphasized word, or turn off Key words only.')

    fps = fps_fraction(ctx['fps'])
    zero = ctx['timeline_start']
    limit = ctx.get('content_end', float('inf')) - zero
    most = style.get('max_words', 8)
    if options.long_lines and most > 1: most = max(most, 7)
    clip_options = dataclasses.replace(options, max_words=max(1, min(most, options.max_words)))
    phrases = [words] if single_scene else segment(words, clip_options)
    z = {id(word): value for word, value in zip(words, emphasis)}
    clips = []
    for index, phrase in enumerate(phrases):
        start = max(0, frame_at(phrase[0].start, fps))
        end = min(limit, frame_at(max(w.end for w in phrase) + .45, fps))
        if index + 1 < len(phrases):
            end = min(end, frame_at(phrases[index + 1][0].start, fps))
        if end <= start:
            continue
        active = [w for w in phrase if frame_at(w.start, fps) < end]
        spoken = []
        source_indices = []
        for source_index, word in enumerate(active):
            shown = text_of(word).strip()
            if options.punctuation == 'remove':
                shown = re.sub(r'[,.;:!?।]+(?=\s|$)', '', shown)
            for token in (shown or clean(word.text)).split():
                spoken.append(Word(token, word.start, word.end))
                source_indices.append(source_index)
        if not spoken:
            continue
        tokens = [w.text for w in spoken]
        hero_index = None
        if style['hero']:
            scores = [score(w, z[id(active[i])], options) for i, w in zip(source_indices, spoken)]
            hero_index = max(range(len(spoken)), key=scores.__getitem__)
            if hero_text:
                hero_index = next((i for i, token in enumerate(tokens) if clean(token).lower() == clean(hero_text).lower()), None)
                if hero_index is None:
                    raise CaptionError('Select one highlight word present in this caption.')
            if options.highlights_only and scores[hero_index] < 0:
                continue
        length = end - start
        timing = bounded_timing(spoken, fps, start, length)
        shown = ' '.join(tokens)
        hero = tokens[hero_index] if hero_index is not None else ''
        caption_id = f'scene_{index + 1:04d}'
        element = {'style': graph_style, 'text': shown, 'size': size, 'start': 0, 'offset': [0, 0],
                   'no_stretch': True, 'hero': bool(hero), 'row': 0,
                   'box_px': [(x - fit_width / 2) * width, (y - fit_height / 2) * height,
                              fit_width * width, fit_height * height],
                   'caption_inputs': values, 'word_frames': timing, 'hero_index': hero_index, 'node_sizes': node_sizes}
        clips.append({'caption_id': caption_id + '_r1', 'scene_id': caption_id, 'row': 0,
                      'start_frame': zero + start, 'end_frame': zero + end, 'text': shown,
                      'words': [], 'preset_id': 'scene', 'mode': 'phrase', 'layout': 'line', 'hero': hero,
                      'scene': {'length': length, 'elements': [element], 'inspector_controls': True, 'text_area': area}})
    if not clips:
        raise CaptionError('No caption clips fit the selected speech and timeline range.')
    return clips


def graph_inputs(element, length):
    style = catalog()[element['style']['id']]
    clock = ';'.join(f'{start},{end}' for start, end in element['word_frames'])
    if style.get('engine') == 'curve':
        if style.get('nodes'):
            first = element['text'].split()
            return {**element['caption_inputs'], 'Text': first[0] if first else ''}
        return {**element['caption_inputs'], 'Text': ' '.join(element['text'].split())}
    if style.get('engine') == 'captions':
        return {**element['caption_inputs'], 'SpeechClock': clock, 'Text': ' '.join(element['text'].split())}
    return {**element['caption_inputs'], 'CaptionFrames': length, 'SpeechClock': clock,
            'HeroIndex': 0 if element['hero_index'] is None else element['hero_index'] + 1,
            'Text': title_text(element['text'].split(), style, element['hero_index'])}


def extra_node_inputs(element):
    """Inputs for the 2nd..Nth text node of a stacked Curve Text look: word i goes to node i."""
    style = catalog()[element['style']['id']]
    nodes = style.get('nodes') or []
    if len(nodes) < 2:
        return {}
    tokens = element['text'].split()
    if len(tokens) > len(nodes):  # keep the last words together in the final slot
        tokens = tokens[:len(nodes) - 1] + [' '.join(tokens[len(nodes) - 1:])]
    shared = {k: v for k, v in element['caption_inputs'].items() if k in ('Position', 'Speed', 'Font', 'Style')
              or k[:-1] in ('Red', 'Green', 'Blue')}
    sizes = element.get('node_sizes') or []
    result = {}
    for i, node in enumerate(nodes[1:], start=1):
        entry = {**shared, 'Text': tokens[i] if i < len(tokens) else ''}
        if i < len(sizes):
            entry['Size'] = sizes[i]
        result[node] = entry
    return result


def export_plan(plan, destination):
    """Export a saved caption-style plan without connecting to Resolve."""
    from pathlib import Path
    from .captions import Caption, export_srt

    rate = fps_fraction(plan['fps'])
    origin = plan['timeline_start']
    captions = []
    for clip in plan['clips']:
        elements = clip['scene']['elements']
        if len(elements) != 1 or elements[0]['style']['timing'] != 'caption_style':
            raise CaptionError('Export requires an Auto Caption Style plan.')
        element = elements[0]
        start = clip['start_frame'] - origin
        end = clip['end_frame'] - origin
        tokens = element['text'].split()
        frames = element['word_frames']
        if len(tokens) != len(frames):
            raise CaptionError('Saved caption text and timing disagree.')
        words = tuple(Word(token, float((start + a) / rate), float((start + b) / rate))
                      for token, (a, b) in zip(tokens, frames))
        captions.append(Caption(clip['caption_id'], float(start / rate), float(end / rate),
                                element['text'], words))
    srt = export_srt([dataclasses.replace(c, words=()) for c in captions])
    target = Path(destination)
    target.mkdir(parents=True, exist_ok=False)
    (target / 'captions.srt').write_text(srt, encoding='utf-8')
    (target / 'transcript.txt').write_text('\n'.join(c.text for c in captions) + '\n', encoding='utf-8')
    timings = {'format': 'glyph-auto-word-timings', 'version': 1,
               'captions': [dataclasses.asdict(c) for c in captions]}
    (target / 'word-timings.json').write_text(json.dumps(timings, ensure_ascii=False, indent=2), encoding='utf-8')
    return target


def edit_caption(clip, ctx, tokens, size_pct, delay):
    from difflib import SequenceMatcher

    old = clip['scene']['elements'][0]
    length = clip['scene']['length']
    shown = ' '.join(tokens)
    source_clock = old['word_frames']
    timing = []
    matcher = SequenceMatcher(None, old['text'].split(), tokens, autojunk=False)
    for op, a, b, c, d in matcher.get_opcodes():
        if op == 'equal':
            timing.extend(source_clock[a:b])
        elif c < d:
            if a < b:
                left, right = source_clock[a][0], source_clock[b - 1][1]
            else:
                left = source_clock[a - 1][1] if a else 0
                right = source_clock[a][0] if a < len(source_clock) else length
            span = max(0, right - left)
            for i in range(d - c):
                start = min(length - 1, left + span * i // (d - c))
                end = min(length, max(start + 1, left + span * (i + 1) // (d - c)))
                timing.append([start, end])
    timing = [[max(0, min(length - 1, a + delay)), max(1, min(length, b + delay))] for a, b in timing]
    timing = [[a, max(a + 1, b)] for a, b in timing]
    hero_index = old['hero_index']
    if hero_index is not None:
        hero_index = next((i for i, token in enumerate(tokens) if token.casefold() == clip['hero'].casefold()),
                          min(hero_index, len(tokens) - 1))
    hero = tokens[hero_index] if hero_index is not None else ''
    element = {**old, 'text': shown, 'size': old['size'] * size_pct / 100,
               'word_frames': timing, 'hero_index': hero_index}
    return {**clip, 'text': shown, 'hero': hero, 'scene': {**clip['scene'], 'elements': [element]}}
