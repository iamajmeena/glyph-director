"""Edit Styles: one click gives a talking-head reel a complete edit: a new text shape and place for every line, camera moves and
one set of colours. The shapes are ordinary caption looks, so every text stays an editable clip."""
import dataclasses, random
from . import camera
from .captions import CaptionError, fps_fraction, frame_at

LOOK = 'GMA_CaptionStyle_'
# shape: (fewest words, most words, places it may use, how loud: 2 for key lines, 1 any line, 0 quiet lines)
SHAPES = {
    'SpreadHero': (3, 5, ('above', 'low'), 2), 'GoldBlock': (1, 2, ('above', 'low'), 2), 'GrowStack': (2, 4, ('side', 'low', 'above'), 1),
    'ArcOver': (2, 4, ('head',), 0), 'ArcUnder': (3, 6, ('low',), 0), 'TinySteps': (2, 4, ('side',), 0),
    'StickerStack': (3, 3, ('side', 'above'), 2), 'StickerBlue': (3, 4, ('side', 'above'), 2), 'PosterFill': (2, 4, ('side', 'above'), 2),
    'PodcastItalic': (2, 5, ('low', 'above', 'side'), 1), 'PodcastWarm': (2, 5, ('low', 'above'), 1), 'PodcastHeavy': (1, 4, ('low', 'above', 'side'), 2),
    'SoftHalo': (2, 5, ('low', 'above'), 0), 'LightReveal': (1, 4, ('above', 'low'), 2), 'LightRays': (1, 3, ('above', 'low'), 2), 'BlueRays': (1, 3, ('above', 'low'), 2),
    'RedCurtain': (2, 5, ('above', 'low'), 2), 'CurtainWord': (1, 1, ('above', 'low'), 2), 'NeonWall': (1, 2, ('above', 'low'), 2),
    'BoldPair': (2, 5, ('low', 'side', 'above'), 2), 'BlueStep': (2, 5, ('side', 'low', 'above'), 1), 'BlueOrbit': (3, 6, ('low',), 0),
    'PixelNeon': (1, 4, ('low', 'above'), 1), 'PixelReveal': (1, 4, ('low', 'above'), 1),
}
SOLO = ('CurtainWord', 'NeonWall', 'GoldBlock')       # one colour for the whole text: the accent goes on all of it
SHADE = {'ShOpacity': .62, 'ShX': 0, 'ShY': 3, 'ShBlur': 26}      # white words stay readable on a white shirt
BACK = {'CurtainWord': {'Tall': 2.2}, 'NeonWall': {'Tall': 1.7}}
# camera: how far the moves go (0 = none). accent: the one highlight colour ('' keeps each look's own; `keep` names looks that always do).
# bad, hit, good: what this style does on a line with that meaning (meaning.py): a mood of the picture for bad news, a drawn thing for the others. Nothing else changes the picture.
# behind: how often a key word stands behind the speaker. dim: how dark the picture gets behind it.
EDITS = {
    'amber': {'room': True, 'bad': 'mono', 'hit': 'underline', 'good': 'underline', 'name': 'Amber Studio', 'about': 'big golden words, curved lines, moving camera', 'camera': 1.0, 'accent': '', 'behind': 0, 'dim': 0, 'opening': 'flash',
              'shapes': ('SpreadHero', 'GoldBlock', 'GrowStack', 'ArcOver', 'ArcUnder', 'TinySteps')},
    'red': {'room': True, 'bad': 'tint', 'hit': 'burst', 'good': '', 'name': 'Red Curtain', 'about': 'huge red words behind the speaker, small white words in front', 'camera': 1.0, 'accent': '#FF3B3F', 'keep': ('CurtainWord', 'RedCurtain'),
            'behind': .6, 'dim': .42, 'back': 'CurtainWord', 'opening': 'silhouette', 'prop_colour': '#B3161C', 'shapes': ('RedCurtain', 'ArcOver', 'ArcUnder', 'TinySteps', 'GrowStack')},
    'neon': {'room': True, 'bad': 'mono', 'hit': 'ring', 'good': 'ring', 'name': 'Neon Wall', 'about': 'glowing pixel words behind the speaker', 'camera': .9, 'accent': '#E9FF2E', 'keep': ('NeonWall',),
             'behind': .6, 'dim': .5, 'back': 'NeonWall', 'opening': 'flicker', 'opening_colour': '#C8E600', 'shapes': ('PixelReveal', 'PixelNeon', 'TinySteps', 'ArcUnder')},
    'gold': {'room': True, 'bad': '', 'hit': '', 'good': '', 'name': 'Gold Deal', 'about': 'for offers, money and results: clean white rows, the strong word in polished gold with one light passing over it; seldom a huge gold word behind the head, a turning gold coin, a price that counts on a black card with a gold rim, a black page with gold dust; bad news is dull steel', 'camera': .4, 'accent': '#F6C343', 'behind': 0, 'dim': 0, 'opening': '', 'shapes': ('PodcastItalic', 'SoftHalo', 'GrowStack', 'TinySteps', 'ArcUnder')},
    'headline': {'room': True, 'bad': 'mono', 'hit': '', 'good': 'sun', 'name': 'Bold Headline', 'about': 'bright room, heavy round letters in blocks that lie over each other, gold, red and blue; things hang behind the word', 'camera': .8, 'accent': '#FFC21A', 'colours': ('#FFD21F', '#FF6A1A', '#3AA0FF'),
                 'behind': .25, 'dim': .15, 'back': 'CurtainWord', 'opening': 'flash', 'shapes': ('BoldPair', 'GrowStack', 'PodcastHeavy')},
    'silk': {'room': True, 'bad': '', 'hit': '', 'good': '', 'name': 'Silk Light', 'about': 'fine serif and tall letters, a ribbon of rose light round the words, white pages with his running shot on a card', 'camera': .9, 'accent': '#E8305C', 'behind': 0, 'dim': 0, 'opening': '',
             'shapes': ('PodcastItalic', 'GrowStack', 'PodcastHeavy')},
    'orbit': {'room': True, 'bad': 'mono', 'hit': 'ring', 'good': 'ring', 'name': 'Blue Orbit', 'about': 'white and blue words that climb and circle, fast camera', 'camera': 1.15, 'accent': '#6DB4F5', 'behind': 0, 'dim': 0, 'opening': 'flicker', 'opening_colour': '#3F7BFF',
              'shapes': ('BlueStep', 'BlueOrbit', 'GrowStack', 'ArcOver', 'TinySteps')},
    'lime': {'room': True, 'bad': 'mono', 'hit': 'corners', 'good': 'burst', 'name': 'Lime Street', 'about': 'stickers and poster words, fast camera', 'camera': 1.15, 'accent': '#B7FF32', 'behind': 0, 'dim': 0, 'opening': 'flicker', 'opening_colour': '#8FE000',
             'shapes': ('StickerStack', 'PosterFill', 'GrowStack', 'ArcUnder', 'TinySteps', 'SpreadHero')},
    'paper': {'room': True, 'bad': 'mono', 'hit': 'corners', 'good': 'burst', 'name': 'Paper Story', 'about': 'small tight words, full-screen photo and paper scenes with grain', 'camera': 1.15, 'accent': '#DBED80', 'behind': 0, 'dim': 0, 'opening': 'flicker', 'opening_colour': '#8FE000',
             'shapes': ('StickerStack', 'PosterFill', 'GrowStack', 'ArcUnder', 'TinySteps', 'SpreadHero')},
    'night': {'room': True, 'bad': '', 'hit': '', 'good': '', 'name': 'Night Signal', 'about': 'dark cool room, huge narrow words twice behind him, teal light, pixels, a circle of things, a phone, a video call', 'camera': .8, 'accent': '#2FA8FF', 'behind': 0, 'dim': 0, 'opening': '',
              'shapes': ('LightReveal', 'BlueRays', 'PixelNeon', 'PixelReveal', 'TinySteps', 'ArcUnder')},
    'podcast': {'room': True, 'bad': '', 'hit': '', 'good': '', 'name': 'Quiet Podcast', 'about': 'the shot as filmed, one white word at a time, now and then a sentence with a pink glass word', 'camera': .45, 'accent': '#F117F1', 'behind': 0, 'dim': 0,
                'shapes': ('PodcastItalic', 'PodcastWarm', 'PodcastHeavy', 'SoftHalo', 'ArcOver')},
    'clean': {'room': True, 'bad': 'mono', 'hit': '', 'good': '', 'name': 'Clean White', 'about': 'small white words above the head, between them white pages with black words, squares, one giant word', 'camera': .7, 'accent': '#FFFFFF',
              'behind': .35, 'dim': .3, 'back': 'CurtainWord', 'opening': 'silhouette', 'shapes': ('GrowStack', 'TinySteps', 'ArcOver', 'ArcUnder', 'BlueStep')},
    'crimson': {'room': True, 'bad': 'tint', 'hit': '', 'good': '', 'name': 'Crimson Room', 'about': 'tall white words behind the speaker, the room turns deep red on bad news', 'camera': .8, 'accent': '#FF4A4F', 'behind': .6, 'dim': 0, 'back': 'CurtainWord', 'back_colour': '#F4F1EC',
                'opening': 'silhouette', 'mood_colour': '#A30F16', 'shapes': ('PodcastItalic', 'StickerStack', 'GrowStack', 'BoldPair', 'ArcUnder')},
    'brush': {'room': True, 'bad': 'mono', 'hit': '', 'good': '', 'name': 'Brush Punch', 'about': 'huge yellow words and a red brush word behind the speaker, small serif captions, torn paper between pictures', 'camera': .8, 'accent': '#FDC43C', 'behind': .4, 'dim': 0, 'back': 'CurtainWord',
              'opening': 'silhouette', 'shapes': ('BoldPair', 'PosterFill', 'GrowStack', 'PodcastItalic')},
    'noir': {'room': True, 'bad': 'mono', 'hit': '', 'good': '', 'name': 'Spotlight Noir', 'about': 'a black studio with one lamp: tape strips, red stacks, burning letters, he in a golden frame, torn red poster', 'camera': .9, 'accent': '#E31405', 'behind': .4, 'dim': 0, 'back': 'CurtainWord',
             'opening': 'flash', 'shapes': ('BoldPair', 'PosterFill', 'GrowStack', 'PodcastItalic')},
    'flash': {'room': True, 'bad': 'mono', 'hit': 'corners', 'good': 'ring', 'name': 'Pink Flash', 'about': 'a flash of pink, then a crimson studio with one lamp: lemon-white words behind the head, corner squares, hand-drawn rings, a crimson page', 'camera': .9, 'accent': '#E4F58A', 'behind': .35, 'dim': 0, 'back': 'CurtainWord',
              'opening': 'flicker', 'opening_colour': '#FF3FB4', 'shapes': ('GrowStack', 'BoldPair', 'ArcOver', 'ArcUnder', 'PodcastHeavy')},
    'ink': {'room': True, 'bad': '', 'hit': '', 'good': '', 'name': 'Ink Story', 'about': 'an old black-and-white film with one yellow ink: every shot starts at his face and draws back, words in a white box, worn poster letters, a newspaper, an old monitor, red only for danger', 'camera': 1.0, 'accent': '#EAF20C', 'behind': 0, 'dim': 0, 'opening': '', 'shapes': ('PodcastItalic', 'RedCurtain', 'GrowStack', 'PosterFill', 'ArcUnder')},
    'minimal': {'room': True, 'bad': '', 'hit': '', 'good': '', 'name': 'Minimal Text', 'about': 'very simple and quiet: a soft green-grey room, a still camera, tiny white words on the chest, one strong word larger or behind the head, white pages with a flowing silk ground, a small tree or a picture', 'camera': .4, 'accent': '#A9C4BC', 'behind': 0, 'dim': 0, 'opening': '', 'shapes': ('PodcastItalic', 'SoftHalo', 'GrowStack', 'TinySteps', 'ArcUnder')},
    'studio': {'room': True, 'bad': '', 'hit': '', 'good': '', 'name': 'White Studio', 'about': 'his own room with a lime card in front of his chest; a black fellow with two eyes runs over it and wipes in the next sentence, the card is red for bad news; a white studio only for the opening and the strongest line', 'camera': .3, 'accent': '#C6FF12', 'behind': 0, 'dim': 0, 'opening': '', 'shapes': ('PodcastItalic', 'SoftHalo', 'GrowStack', 'TinySteps', 'ArcUnder')},
    'spot': {'room': True, 'bad': '', 'hit': '', 'good': '', 'name': 'Black Spotlight', 'about': 'his own room with a dark glass card: lime squares load and become the strong word, a white line flies round, plus signs turn; one lamp on a black stage for the opening and a black page with a huge word for the strongest line', 'camera': .3, 'accent': '#E0FF24', 'behind': 0, 'dim': 0, 'opening': '', 'shapes': ('PodcastItalic', 'SoftHalo', 'GrowStack', 'TinySteps', 'ArcUnder')},
    'blue': {'room': True, 'bad': '', 'hit': '', 'good': '', 'name': 'Blue Card', 'about': 'his own room with a blue glass card, a small tile and a thin glowing key; for bad news a dark square whose arrow turns down while the light becomes red; a blue studio only for the opening, one full page for the strongest line', 'camera': .3, 'accent': '#2F8CFF', 'behind': 0, 'dim': 0, 'opening': '', 'shapes': ('PodcastItalic', 'SoftHalo', 'GrowStack', 'TinySteps', 'ArcUnder')},
    'amberglow': {'room': True, 'bad': '', 'hit': '', 'good': '', 'name': 'Amber Glow', 'about': 'his own room, every row in a yellow or white pill, small pictures in diamonds that burn up into sparks, glowing signs beside the head; the lamps go down for the opening, one white page with a red glow for the strongest line', 'camera': .3, 'accent': '#FFC21A', 'behind': 0, 'dim': 0, 'opening': '', 'shapes': ('PodcastItalic', 'SoftHalo', 'GrowStack', 'TinySteps', 'ArcUnder')},
    'fresh': {'room': True, 'bad': '', 'hit': '', 'good': '', 'name': 'Fresh Green', 'about': 'friendly round letters in white and fresh green, thrown in from the side: they arrive hot yellow and cool down to green; a glass tile beside the head shows the thing, a glass card counts a figure, a strong bad word is red, seldom a bright white moment joins two shots', 'camera': .4, 'accent': '#6BDB1F', 'behind': 0, 'dim': 0, 'opening': '', 'shapes': ('PodcastItalic', 'SoftHalo', 'GrowStack', 'TinySteps', 'ArcUnder')},
    'silhouette': {'room': True, 'bad': '', 'hit': '', 'good': '', 'name': 'Silhouette', 'about': 'his shape is the picture: opens on him as white light, once in a while a black shape on paper with a brown ribbon winding round him and a big leaning serif word, words bent round the head, a yellow typed word with a frame that follows the face, a block that settles on a dashed line', 'camera': .4, 'accent': '#FADE29', 'behind': 0, 'dim': 0, 'opening': '', 'shapes': ('PodcastItalic', 'SoftHalo', 'GrowStack', 'TinySteps', 'ArcUnder')},
    'cast': {'room': True, 'bad': '', 'hit': '', 'good': '', 'name': 'Podcast Edit', 'about': 'for podcasts and talks: opens out of a thin slit, words as one tight block on the chest, seldom a huge red word behind the head, a tall word with light running round it, handwriting, tracking marks, a black page with one selected thing, ends on a blurred picture', 'camera': .5, 'accent': '#E81A1F', 'behind': 0, 'dim': 0, 'opening': '', 'shapes': ('PodcastItalic', 'SoftHalo', 'GrowStack', 'TinySteps', 'ArcUnder')},
    'youtube': {'room': True, 'bad': '', 'hit': '', 'good': '', 'name': 'YouTube Edit', 'about': 'for wide 16:9 teaching videos: he talks as filmed without captions; now and then one connected picture explains the thought: his shot becomes a card and a blue line runs to card after card, a time line of light, dark steps that light up, a white page with rising words', 'camera': .3, 'accent': '#2161F2', 'behind': 0, 'dim': 0, 'opening': '', 'shapes': ('PodcastItalic', 'SoftHalo', 'GrowStack', 'TinySteps', 'ArcUnder')},
    'simple': {'room': True, 'bad': '', 'hit': '', 'good': '', 'name': 'Simple Edit', 'about': 'one long calm shot in a dark warm room: plain bold words, the important row orange, a panel that comes down from above, glowing timeline strips, number tiles', 'camera': .6, 'accent': '#F5790F', 'behind': 0, 'dim': 0, 'opening': '', 'shapes': ('PodcastItalic', 'SoftHalo', 'GrowStack', 'TinySteps', 'ArcUnder')},
    'tutorial': {'room': True, 'bad': '', 'hit': '', 'good': '', 'name': 'Tutorial Edit', 'about': 'a purple studio for lessons: elegant handwriting and plain letters like stairs, glowing posters, numbered gems, dark pages whose list and picture fill up while he explains', 'camera': .8, 'accent': '#A64DFF', 'behind': 0, 'dim': 0, 'opening': '', 'shapes': ('PodcastItalic', 'SoftHalo', 'GrowStack', 'TinySteps', 'ArcUnder')},
    'sunny': {'room': True, 'bad': 'mono', 'hit': 'burst', 'good': 'sun', 'name': 'Sunny Pop', 'about': 'coloured glass words behind the head, heavy white lines, a sun for good news, money signs for money', 'camera': .8, 'accent': '#0DA3FF', 'colours': ('#1FA2FF', '#FFD400', '#FF6A1A'), 'behind': .3, 'dim': .05, 'back': 'CurtainWord',
              'opening': 'flash', 'prop_colour': '#FFC400', 'shapes': ('BoldPair', 'GrowStack', 'PosterFill', 'ArcUnder')},
}


def shots(face, strength):
    """Camera poses for this face: {name: (pose, places the shot makes room for)}."""
    every = ('above', 'low', 'side', 'head')
    if not strength or not face: return {'wide': (camera.WIDE, every)}
    def z(amount): return 1 + amount * strength
    tall = face[3] - face[1]
    close = min(1, .24 / max(tall, .01))                 # a face that already fills the picture gets smaller moves
    return {'wide': (camera.WIDE, every),
            'push': (camera.pose_for(face, z(.24 * close), .5, .42), ('low', 'head', 'above')),
            'left': (camera.pose_for(face, z(.42 * close), .74, .40), ('side',)),       # the speaker goes right, text on the left
            'right': (camera.pose_for(face, z(.42 * close), .24, .40), ('side',)),
            'rise': (camera.pose_for(face, z(.22 * close), .5, .30), ('low',)),
            'sink': (camera.pose_for(face, z(.14 * close), .5, .58), ('above',)),
            'back': (camera.pose_for(face, z(.3 * close), .455, .64), ('behind',))}


def places(face, width, height):
    """Free areas {name: (x0, y0, x1, y1)} plus the circle round the head: {'head': (cx, cy, radius in frame widths)}."""
    from .scenes import SAFE, _orient
    portrait = height > width
    x0, x1, y0, y1 = SAFE[_orient(width, height)]
    if portrait: x0, x1, y0, y1 = .0375, .87, max(y0, .133), min(y1, .7)       # clear of the app's own buttons and texts on a reel
    if not face:
        third = (y1 - y0) / 3
        return {'above': (x0, y0, x1, y0 + third), 'low': (x0, y1 - third, x1, y1)}
    a, b, c, d = face
    w, h = c - a, d - b
    out, chin, crown = {}, d + .3 * h, b - .3 * h
    if crown - y0 >= .1: out['above'] = (x0, max(y0, crown - .24), x1, crown)
    if y1 - chin >= .1: out['low'] = (x0, max(chin, y1 - .3), x1, y1)
    left, right = a - .3 * w - x0, x1 - (c + .3 * w)
    if max(left, right) >= .24:
        span = (x0, a - .3 * w) if left >= right else (c + .3 * w, x1)
        out['side'] = (span[0], max(y0, b - .1 * h), span[1], min(y1, d + .7 * h))
    if portrait and crown >= .2:                       # behind the speaker: from above the hair down to the eyes, as wide as the frame allows
        out['behind'] = (.037, max(.105, crown - .15), .87, b + .2 * h)
    radius = max(1.08 * w, .84 * h * height / width)
    cx, cy = (a + c) / 2, (b + d) / 2
    if cy - (radius + .05) * width / height >= y0 - .02 and x0 <= cx - radius * .8 and cx + radius * .8 <= x1: out['head'] = (cx, cy, radius)
    if not {'above', 'low'} & set(out): out['low'] = (x0, y1 - .2, x1, y1)              # a very close face: the lower band is the least bad place
    return out


def choose(count, strong, views, shapes, last, rng, position, total, empty=False):
    """(shape, place, shot) for one line. Fits the words; no shape twice in a row; key lines get loud shapes, others quiet ones."""
    best = None
    for shot, (free, wanted) in views.items():
        for name in shapes:
            least, most, allowed, loud = SHAPES[name]
            place = next((p for p in allowed if p in free and p in wanted), None)
            if place is None: continue
            worth = 2.2 * rng.random() - 4 * max(0, least - count, count - most)
            worth -= 6 * (name == last['shape']) + 1.5 * (name == last['before']) + 1.0 * (place == last['place']) + 1.4 * (shot == last['shot'])
            worth += 1.4 * (loud == 2) if strong else 1.0 * (loud == 0)
            if empty: worth -= 6 * (loud == 2)                                  # only helper words: nothing to shout
            elif position in (0, total - 1): worth += 1.8 * (loud == 2)          # the first and the last line are the loud ones
            if shot == 'wide' and len(views) > 1: worth -= .3
            if best is None or worth > best[0]: best = (worth, name, place, shot)
    return best[1:] if best else (shapes[0], 'low' if 'low' in views['wide'][0] else 'above', 'wide')


def plan(words, ctx, options, text_of, emphasis, script=None):
    """Insertion clips for the whole speech: one shape and one camera pose per line.
    script: lines chosen by a person or an assistant, [{'words': [Word], 'key': index, 'shape', 'place', 'shot'}]; anything left out is chosen here."""
    from .cutout import MODEL
    from .faceguard import around, during, typical
    from .meaning import marks
    from .scenes import score, segment
    edit = EDITS[options.mix]
    width, height = int(ctx['width']), int(ctx['height'])
    fps, zero = fps_fraction(ctx['fps']), ctx['timeline_start']
    limit = ctx.get('content_end', float('inf')) - zero
    rng, face = random.Random(options.seed), tuple(options.face) or None
    behind = edit['behind'] if options.behind and MODEL.exists() else 0
    track = tuple(options.track)
    effects_on = options.behind

    def around_line(a, b):
        """Poses, places and face boxes for the time one line is on screen: the head may have moved since the last line."""
        boxes = during(track, a - .2, b + .1) if track else [face] if face else []
        usual = typical(boxes) if boxes else None
        poses = shots(usual, edit['camera'] if options.camera else 0)
        views = {name: (places(camera.moved(around(boxes), pose) if boxes else None, width, height), wanted) for name, (pose, wanted) in poses.items()}
        if 'back' not in poses: views['back'] = views['wide']; poses['back'] = poses['wide']
        return poses, views, boxes
    plain = dataclasses.replace(options, mix='', text_areas=(), part=(), fill='full', fill_count=0, max_words=4, long_lines=False, highlights_only=False, caption_entrance=-1)
    lines = [line['words'] for line in script] if script else segment(words, plain)
    worth = {id(w): v for w, v in zip(words, emphasis)}
    guessed = [] if script and any('feel' in line for line in script) else marks([[text_of(w) for w in line] for line in lines])
    chosen = None
    last, since, clips = {'shape': '', 'before': '', 'place': '', 'shot': 'wide'}, 9, []

    def clip_of(part, name, area, start_end, tone, row, extra=None):
        from . import caption_styles
        one = dataclasses.replace(plain, caption_style=LOOK + name, text_area=tuple(round(v, 5) for v in area), hero_color=tone,
                                  normal_color=tone if name in SOLO and plain.normal_color == 'preset' else plain.normal_color)
        clip, = caption_styles.plan_clips(part, ctx, one, text_of, [200 if w is chosen else worth.get(id(w), 0) for w in part], True, None)
        end = min(start_end, zero + limit); length = max(1, end - clip['start_frame'])
        element = clip['scene']['elements'][0]
        element['word_frames'] = [[min(a, length - 1), max(min(a, length - 1) + 1, min(b, length))] for a, b in element['word_frames']]
        inputs = element['caption_inputs']; inputs.update(extra or {})
        if 'Tall' not in (extra or {}) and 'ShOpacity' not in caption_styles.catalog()[LOOK + name]['values']: inputs.update(SHADE)
        clip['scene']['length'] = length
        return {**clip, 'end_frame': clip['start_frame'] + length, 'row': row}, element

    for i, line in enumerate(lines):
        wish = script[i] if script else {}
        poses, views, boxes = around_line(line[0].start, min(line[-1].end + .45, lines[i + 1][0].start if i + 1 < len(lines) else 1e9))
        points = [score(w, worth.get(id(w), 0), plain) for w in line]
        key = wish.get('key') if isinstance(wish.get('key'), int) else max(range(len(line)), key=points.__getitem__)
        feel = guessed[i] if guessed else wish.get('feel', '')
        mood = wish.get('mood', edit['bad'] if feel == 'bad' else '') if effects_on else ''
        strong = max(points) >= 1.2 or 'key' in wish or feel == 'hit'
        big, chosen = text_of(line[key]).strip(), line[key] if 'key' in wish else None        # a word chosen by hand always gets the accent
        end = zero + min(limit, frame_at(max(w.end for w in line) + .45, fps))
        if i + 1 < len(lines): end = min(end, zero + max(frame_at(lines[i + 1][0].start, fps), frame_at(line[0].start, fps) + 1))
        fits = 'behind' in views['back'][0] and 4 <= len(big) <= 11 and ' ' not in big
        back = wish['place'] == 'behind' if 'place' in wish else fits and strong and since >= 1 and (rng.random() < behind or bool(behind) and not any(c['scene'].get('behind') for c in clips) and i <= 3)
        if back and not (fits and MODEL.exists()): back = False
        colours = edit.get('colours')
        def tone(name):
            if options.hero_color != 'preset': return options.hero_color
            if mood == 'tint': return '#FFFFFF'                                     # on a red room only white can be read
            if mood and edit['accent'] != '#FFFFFF' and mood != 'ink': return '#FF3B3F'      # the bad word is the only colour left
            if name in edit.get('keep', ()): return 'preset'
            return colours[i % len(colours)] if colours else edit['accent'] or 'preset'
        made = []
        if back:
            shot, name, place = wish.get('shot', 'back'), edit.get('back', 'CurtainWord'), 'behind'
            free = views[shot][0]; area = free.get('behind') or views['back'][0]['behind']
            clip, element = clip_of([line[key]], name, area, end, tone(name) if mood else edit.get('back_colour') or tone(name), 0, {'FitWidth': .97 * (area[2] - area[0]), 'FitHeight': .98 * (area[3] - area[1]), **{k: min(v, .3 * len(big)) for k, v in BACK.get(name, {}).items()}})      # a short word grows wide, a long one tall
            element['size'] *= 3; clip['scene'].update(behind=True, dim=edit['dim']); made.append(clip)
            rest = [w for n, w in enumerate(line) if n != key]
            if rest:
                area = free.get('low') or views['back'][0].get('low') or (.05, .5, .86, .68)
                clip, element = clip_of(rest, 'ArcUnder', area, end, 'preset' if options.hero_color == 'preset' else options.hero_color, 1, {'HeRed': 1, 'HeGreen': 1, 'HeBlue': 1})
                element['size'] *= 1.8; made.append(clip)
        else:
            count = sum(len(text_of(w).split()) or 1 for w in line)
            name, place, shot = choose(count, strong, {k: v for k, v in views.items() if k != 'back'}, edit['shapes'], last, rng, i, len(lines), max(points) < 0 and 'key' not in wish)
            shot = wish.get('shot', shot); place = wish.get('place', place); name = wish.get('shape', name)
            free = views[shot][0]
            if place not in free: place = next(p for p in ('low', 'above', 'side') if p in free)
            area = free[place]; extra = {}
            if place == 'head':
                cx, cy, radius = area
                area = (max(0, cx - radius), max(0, cy - (radius + .05) * width / height), min(1, cx + radius), cy)
                extra = {'Position': [cx, 1 - cy], 'ArcRadius': radius}
            clip, element = clip_of(line, name, area, end, tone(name), 1 if edit['behind'] else 0, {'FitWidth': (.7 if name == 'StickerStack' else .94) * (area[2] - area[0]), 'FitHeight': .86 * (area[3] - area[1]), **extra})
            if not strong and 'key' not in wish and name not in SOLO: element['caption_inputs'].update(HeRed=1, HeGreen=1, HeBlue=1)      # only helper words: no colour
            element['size'] *= {'head': 1.1, 'side': 2.6}.get(place, 1.6)        # one short line at a time fills its place; the fit keeps it inside
            made.append(clip)
        since = 0 if back else since + 1
        last = {'shape': name, 'before': last['shape'], 'place': place, 'shot': shot}
        scene = f'scene_{i + 1:04d}'
        effect = {k: wish[k] for k in ('opening', 'mood', 'prop') if k in wish}
        if effects_on:
            if not i: effect.setdefault('opening', edit.get('opening', ''))
            effect.setdefault('mood', mood)
            thing = edit[feel] if feel in ('hit', 'good') and not effect['mood'] else ''
            if thing in ('corners', 'underline') and (back or place == 'head'): thing = ''
            if thing in ('burst', 'sun', 'ring') and place in ('head', 'above'): thing = ''
            same = place == 'side' and name != 'StickerStack' and not edit.get('prop_colour') and tone(name) != 'preset'      # the word beside the head has the shape's own colour
            if thing in ('burst', 'sun') and (back or same): thing = ''                    # a filled shape must not swallow a word
            effect.setdefault('prop', thing)
        effect = {k: v for k, v in effect.items() if v}
        if effect: effect['colours'] = {'opening': edit.get('opening_colour', '#FF3FB4'), 'mood': edit.get('mood_colour', '#A30F16'), 'prop': edit.get('prop_colour') or (tone(name) if tone(name) != 'preset' else '#FFB020')}
        for n, clip in enumerate(made):
            pose = {'camera': list(poses[shot][0])} if edit['camera'] and options.camera else {}
            clip['scene'].update(pose)
            if boxes and not clip['scene'].get('behind'): clip['scene']['faces'] = [[round(v, 4) for v in camera.moved(b, poses[shot][0])] for b in boxes[::max(1, len(boxes) // 8)]]
            if effect and not n: clip['scene']['effect'] = effect
            if boxes and clip['scene'].get('behind'): clip['scene']['head_boxes'] = [[round(v, 4) for v in camera.moved(b, poses[shot][0])] for b in boxes[::max(1, len(boxes) // 8)]]
            if strong: clip['loud'] = True
            clips.append({**clip, 'caption_id': f'{scene}_r{n + 1}', 'scene_id': scene, 'shape': name if not n else 'ArcUnder', 'place': place if not n else 'low', 'shot': shot, **pose})
    if not clips: raise CaptionError('No caption clips fit the selected speech and timeline range.')
    return clips
