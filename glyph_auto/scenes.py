"""Speech -> motion-text scenes: segmentation, hero word, layout, measured fit, per-word timing.

No language model: heroes come from rules (stop words, the speaker's own emphasis measured in the
audio, length, numbers, the user's always-hero list). Sizes come from the real font widths and the
calibration render of each owner preset, so text is placed inside the reel safe zone without guessing.
"""
import dataclasses, hashlib, json, math, random, re
from .captions import CaptionError, Word, frame_at, fps_fraction
from .fonts import measure, DEVANAGARI, font_has_devanagari
from . import library

STOP = set('''a an the and or but if of to in on at by for with from as is am are was were be been being it its this that these
those i you he she we they me him her us them my your our their do does did so not no yes just very really can will would could
should have has had there here what which who how when where why than then also too all any some more most much many into out
up down over under about again once only own same such each other off now well like get got go going let lets oh okay ok um uh
और है हैं था थी थे का की के को से में पर ने भी तो ही यह ये वह वो एक हम मैं तुम आप जो कि या न नहीं हाँ बहुत अब जब तक कर करना
करते करती किया लिए साथ फिर कुछ इस उस इन उन मेरा मेरी तेरा अपना अपनी वाला वाली हो रहा रही रहे गया गई गए दिया
hai hain ka ki ke ko se mein me par ne bhi to hi yeh ye woh wo ek hum main tum aap jo ki ya na nahi haan bahut ab jab tak kar karna
karte kiya liye saath phir kuch is us in un mera meri apna apni wala wali ho raha rahi rahe gaya diya
मुझे मैंने मेरे आपके आपको आपका आपकी उनको उनके उनका उनकी उसके उसकी इसके इसकी जिसके जिसकी जिसमें हमें हमने तुम्हें तुम्हारे
यह वह इसे उसे इसमें उसमें चाहते चाहिए चाहो चाहे मिलते मिलता मिलती करो करें करने करता करते होता होती होगा होगी जाओ जाता जाती
आता आती आप देखो सुनो बोलो लो दो रहो वाले ही कब क्या क्यों कैसे कहाँ जितना उतना सब सारे सारी ऐसे वैसे
mujhe maine mere aapke aapko unko unke iske jiske hume yah vah chahte chahiye milte karo karen karne hota hoga jao dekho
हूँ हूं हुआ हुई हुए थे थी था गा गी गे वाला'''.split())
# Words that carry a sentence but not its idea: never the highlighted word while anything better is there.
STOP |= set('''basically actually honestly matlab wahan yahan idhar udhar isliye kyunki lekin magar agar mujhse aapki aapka humein ismein isme usme iska iski iske uska uski uske
isko usko kisi koi kaun kya kyun kaise kab hum log haan accha achha theek thoda thodi itna itni utna aisa aise waisa waise wahi yahi hamesha dobara pehle baad bhi abhi tabhi
hoon hun tha thi the hote hoti raho rakho lo dena lena apne unhone isne usne jaisa jaise jitna sabse mat aage neeche upar baar aaj sirf bas badla lage needs
know see say said saying says goes going come look let's i'm it's that's you're don't about okay thing things something anything everything because
बेसिकली एक्चुअली मतलब वहाँ यहाँ वहां यहां इधर उधर इसलिए क्योंकि लेकिन मगर अगर मुझसे हमें इसका उसका इसको उसको किसी कोई कौन लोग अच्छा ठीक थोड़ा थोड़ी इतना इतनी उतना ऐसा वैसा
वैसे वही यही हमेशा दोबारा पहले बाद अभी तभी होते अपने उन्होंने इसने उसने जैसा जैसे'''.split())
HELPER_VERB = re.compile(r'(?:[aeiou]?t[aei]|enge|unga|oonga|egi|ega|aya|aye|ayi|iye|kar|ne|na|ता|ते|ती|ेंगे|ूंगा|ूँगा|ेगा|ेगी|ाया|ाए|िए|कर|ने|ना)$')
POWER = set('free best new secret never always only unlimited viral money pro hack easy fast fastest biggest first last mistake stop wrong right फ्री बेस्ट नया सबसे पैसा गलती'.split())
POSTPOSITIONS = set('के की का को से में पर ने लिए है हैं हूँ हूं था थी थे रहा रही रहे गया गई गए वाला वाले वाली ke ki ka ko se mein me par ne liye hai hain hun'.split())
NO_END = set('और कि तो एक इस उस यह वो the a an and to of in for with my your this that ek is us aur ki to'.split())

SAFE = {  # Global reel rule (CLAUDE.md): x 40-940, y 255-1295 on 1080x1920. Landscape: title-safe margins.
    # Right edge 940 (Instagram buttons); left edge mirrored so the block is centred on the frame centre (x=540),
    # not on the middle of an asymmetric zone (which pushed all text 50 px left of centre).
    'portrait': (140 / 1080, 940 / 1080, 255 / 1920, 1295 / 1920),
    'landscape': (0.06, 0.94, 0.10, 0.90),
}
ANCHOR = {'lower': 0.70, 'middle': 0.50, 'upper': 0.30}  # vertical centre of the block inside the safe zone
# Owner, 23 Oct: "lower" must really be lower. Only the bottom 20% of a reel is unusable, so the text block sits
# in the band 50%-80% of the frame height, bottom-aligned (the old 0.70-of-safe-zone anchor landed at mid-frame).
LOWER_BAND = (0.50, 0.80)
LINE_GAP = 0.30   # visible gap between two lines, as a share of the normal em; constant, never pad-dependent
WORD_GAP = 0.28   # gap between two words of one line, same unit

NORMAL_EM = {'portrait': 0.082, 'landscape': 0.05}  # normal-line em height as a fraction of frame width
HERO_RATIO = {'stack': 2.3, 'punch': 2.2, 'single': 3.2, 'line': 1.15}
HERO_WIDTH = {'stack': 0.9, 'punch': 0.9, 'single': 0.95, 'line': 1.0}  # hero grows to this share of the safe width
NORMAL_STYLES = ('Glyph_Flow_WordByWord', 'Glyph_Flow_SoftSettle', 'Glyph_Flow_TypeOut', 'Glyph_Flow_BlurStack', 'Glyph_Flow_WordSlideUp')
NORMAL_IN = 7  # frames: a spoken word lands in about a quarter second


@dataclasses.dataclass
class Options:
    layout: str = 'auto'          # auto | stack | punch | single | line
    position: str = 'lower'       # lower | middle | upper
    normal_style: str = 'auto'
    hero_styles: tuple = ()       # empty = Auto Mix over every calibrated hero style
    hero_words: tuple = ()        # always-hero words
    max_words: int = 6
    seed: int = 7
    arrangement: str = 'aligned'  # aligned | alternating
    motion_speed: float = 1.0
    capitalization: str = 'original'
    punctuation: str = 'remove'
    exit_seconds: float = 0.0
    normal_color: str = 'preset'
    reference_look: str = ''
    text_area: tuple = ()          # normalized x0,y0,x1,y1; empty keeps default safe area
    font_family: str = ''          # '' keeps each preset's own font; else one installed family for all text
    font_style: str = 'Bold'       # style of font_family (Regular, Bold, Black ...)
    font_scope: str = 'all'        # all | normal | hero: which preset family the font change applies to
    hero_color: str = 'preset'     # 'preset' or #RRGGBB: tints each highlight word (and its glow) one colour
    highlights_only: bool = False  # "Key words only": keep only the lines that carry a highlight word
    karaoke: bool = False          # words of a line wait in dim grey and light up at their spoken moment
    text_scale: float = 1.0        # whole caption bigger/smaller (0.5-1.6); the frame-fit still prevents overflow
    hero_scale: float = 1.0        # highlight word bigger/smaller relative to the rest (0.6-1.6)
    line_gap_scale: float = 1.0    # gap between lines (0.4-2.5)
    caption_style: str = ''        # whole-caption Glyph layout; blank keeps normal and hero scene presets
    caption_entrance: int = -1     # -1 keeps the style's own default
    long_lines: bool = False       # up to 7 words on looks made for fewer (one-word looks stay one word)
    part: tuple = ()               # which part of the video: ('start'|'middle'|'end', seconds), ('custom', ((a, b), ...)), ('marks',); empty = all
    fill: str = 'full'             # full | most | some | few: how much of the speech gets text
    fill_count: int = 0            # at most this many texts; 0 = no limit
    text_areas: tuple = ()         # two or more areas that take turns (text_area is then ignored)
    area_order: str = 'turn'       # turn | few (every third text) | pause (when the speaker stops) | random
    mix: str = ''                  # an Edit Style (mixing.EDITS): a new shape, place and camera pose for every line
    behind: bool = False           # an Edit Style may stand big words behind the speaker (movie files; not in Resolve yet)
    camera: bool = False           # an Edit Style may move the camera (movie files; not in Resolve yet)
    track: tuple = ()              # where the face is over time, (second, x0, y0, x1, y1); each line then keeps clear of the face it really has
    face: tuple = ()               # the speaker's face as shares of the frame; an Edit Style builds its places round it
    _hindi_scene: bool = False


def clean(text):
    return re.sub(r'^[^\wऀ-ॿ₹$%#@]+|[^\wऀ-ॿ₹$%]+$', '', text.strip())


def word_emphasis(words, audio_path):
    """Loudness of each word relative to the speaker's average (z-score). 0 when audio is unavailable."""
    if not audio_path:
        return [0.0] * len(words)
    try:
        import wave
        import numpy as np
        with wave.open(str(audio_path), 'rb') as w:
            rate, channels, width = w.getframerate(), w.getnchannels(), w.getsampwidth()
            raw = w.readframes(w.getnframes())
        if width != 2:
            return [0.0] * len(words)
        a = np.frombuffer(raw, dtype='<i2').astype('float32')
        if channels > 1:
            a = a.reshape(-1, channels).mean(axis=1)
        values = []
        for word in words:
            seg = a[int(word.start * rate):max(int(word.start * rate) + 1, int(word.end * rate))]
            values.append(20 * math.log10(float(np.sqrt(np.mean(seg ** 2))) + 1e-6) if len(seg) else -120.0)
        m, s = float(np.mean(values)), float(np.std(values)) or 1.0
        return [(v - m) / s for v in values]
    except Exception:
        return [0.0] * len(words)


def _break_cost(words, j):
    """Cost of starting a new scene before words[j] (negative = good place to cut)."""
    prev, nxt = words[j - 1], words[j]
    c = 0.4 - min((nxt.start - prev.end) / 0.25, 2.5)  # a cut needs a reason
    if re.search(r'[.!?।]$', prev.text):
        c -= 2.5
    elif prev.text.endswith(','):
        c -= 1.2
    p, n = clean(prev.text).lower(), clean(nxt.text).lower()
    if p in ('है', 'हैं', 'हूँ', 'हूं', 'था', 'थी', 'थे', 'करो', 'करें', 'हो', 'hai', 'hain', 'karo'):
        c -= 0.8
    if n in POSTPOSITIONS:
        c += 2.5
    if p in NO_END:
        c += 1.5
    if p and n and not DEVANAGARI.search(p + n) and nxt.start - prev.end < 0.15:
        c += 1.5  # keep an English phrase together: "Google drive"
    return c


def _segment_cost(seg, options):
    n = len(seg)
    c = {1: 2.6, 2: 0.6, 3: 0.0, 4: 0.0, 5: 0.6}.get(n, 1.5 + 0.8 * (n - 6))
    dur, calm = seg[-1].end - seg[0].start, 2.4
    if options.long_lines:                                 # "Long" lines: 5-7 words are the natural size, held a little longer
        c, calm = {1: 3.2, 2: 1.8, 3: 1.0, 4: 0.4}.get(n, 0.0 if n < 8 else 1.5), 3.5
    return c + max(0.0, dur - calm) * 1.5


def segment(words, options):
    """Scenes of about 3-4 words, cut where the speaker pauses or a phrase ends (dynamic programming)."""
    if options.layout=='sentences':
        groups=[];current=[]
        for word in words:
            if current and (len(current)>=options.max_words or word.start-current[-1].end>1.2):
                groups.append(current);current=[]
            current.append(word)
        if current:groups.append(current)
        return groups
    n = len(words)
    best, back = [0.0] + [float('inf')] * n, [0] * (n + 1)
    for j in range(1, n + 1):
        for i in range(max(0, j - options.max_words), j):
            cost = best[i] + _segment_cost(words[i:j], options) + (_break_cost(words, i) if i > 0 else 0)
            quiet = max((b.start - a.end for a, b in zip(words[i:j], words[i + 1:j])), default=0) if options.long_lines else words[j - 1].start - words[i].end
            if j - i > 1 and quiet > (.8 if options.long_lines else 1.2):
                cost += 5  # never hold one scene across a long silence
            if cost < best[j]:
                best[j], back[j] = cost, i
    cuts, j = [], n
    while j > 0:
        cuts.append((back[j], j)); j = back[j]
    return [words[a:b] for a, b in reversed(cuts)]


_ENGLISH = None


def _english_words():
    global _ENGLISH
    if _ENGLISH is None:
        from .textops import ENGLISH, ENGLISH_EXTRA
        _ENGLISH = {*ENGLISH, *ENGLISH_EXTRA}
    return _ENGLISH


def score(word, z, options):
    t = clean(word.text)
    low = t.lower()
    if not t:
        return -99
    if low in {h.lower() for h in options.hero_words}:
        return 50
    if low in STOP or (len(t) < 3 and not re.search(r'\d', t)):
        return -9 + z * 0.1
    s = 1.0 * z + 0.08 * min(len(t), 12)
    if re.search(r'\d|₹|\$|%', t):
        s += 1.5
    if low in POWER:
        s += 1.0
    elif len(low) > 3 and HELPER_VERB.search(low) and (options._hindi_scene or low not in _english_words()):
        s -= .45                     # karte, dikhata, badalne: the thing beats the verb
    if t[:1].isupper() and not t.isupper():
        s += 0.3
    if options._hindi_scene and not DEVANAGARI.search(t):
        s += 0.9  # Hinglish: the English word usually carries the idea (software, free, download)
    return s


def pick_hero(scene, zs, options):
    scores = [score(w, z, options) for w, z in zip(scene, zs)]
    best = max(range(len(scene)), key=lambda i: scores[i])
    span = [best, best]
    # Two strong neighbours read as one idea: "video editing".
    for j in sorted((best - 1, best + 1), key=lambda k: -scores[k] if 0 <= k < len(scene) else 99):
        same_script = bool(DEVANAGARI.search(scene[j].text)) == bool(DEVANAGARI.search(scene[best].text)) if 0 <= j < len(scene) else False
        if 0 <= j < len(scene) and same_script and scores[j] > 0.6 and len(clean(scene[j].text)) >= 3 and len(scene) >= 3:
            a, b = sorted((best, j))
            if len(' '.join(clean(w.text) for w in scene[a:b + 1])) <= 16:
                span = [a, b]
                break
    if scores[best] < -5:
        span.append('weak')  # only filler words: no big hero for this scene
    return span


def choose_layout(scene, span, options, rng):
    n = len(scene)
    if len(span) > 2:
        del span[2:]
        return 'line' if options.layout == 'auto' else options.layout
    if options.layout != 'auto':
        return options.layout if n > 1 or options.layout == 'single' else 'single'
    if n == 1 or (span == [0, n - 1]):
        return 'single'
    if n == 2:
        return 'punch'
    rate = n / max(0.2, scene[-1].end - scene[0].start)
    if rate > 3.6 and n <= 4 and rng.random() < 0.5:
        return 'line'
    return 'stack'


def lines_for(scene, span, layout):
    """Reading-order lines; the hero phrase gets its own line (except 'line', where it stays inline)."""
    idx = list(range(len(scene)))
    if layout == 'line' or layout == 'single':
        return [idx]
    if layout in ('two','three','four','steps','sentences'):
        # Preserve phrase order and keep the selected hero phrase together.
        atoms=[];i=0
        while i<len(idx):
            end=span[1]+1 if i==span[0] else i+1
            atoms.append(idx[i:end]);i=end
        if layout=='steps':return atoms
        if layout=='sentences':
            result=[];line=[]
            for atom in atoms:
                line+=atom
                if re.search(r'[.!?।]$',scene[atom[-1]].text) or len(line)>=4:
                    result.append(line);line=[]
            if line:result.append(line)
            return result
        count=min({'two':2,'three':3,'four':4}[layout],len(atoms))
        # Balanced contiguous partition: minimise uneven reading width, never reorder speech.
        weights=[sum(max(1,len(clean(scene[j].text))) for j in atom)+len(atom)-1 for atom in atoms]
        target=(sum(weights)+len(atoms)-count)/count
        best={(0,0):(0,[])}
        for k in range(1,count+1):
            for end in range(k,len(atoms)+1):
                candidates=[]
                for start in range(k-1,end):
                    if (k-1,start) not in best:continue
                    cost,rows=best[k-1,start];row=sum(atoms[start:end],[])
                    width=sum(weights[start:end])+end-start-1
                    candidates.append((cost+(width-target)**2,rows+[row]))
                best[k,end]=min(candidates,key=lambda c:c[0])
        return best[count,len(atoms)][1]
    before, hero, after = idx[:span[0]], idx[span[0]:span[1] + 1], idx[span[1] + 1:]
    out = []
    for part in (before,):
        while part:
            out.append(part[:3]); part = part[3:]
    out.append(hero)
    part = after
    while part:
        out.append(part[:3]); part = part[3:]
    return out


def element_box(st, text, size, width):
    """Predicted settled ink box (px) of one preset element, from its calibration render."""
    cal = st['measured'][st['_orient']]
    m = measure(text, st['font'], st['font_style'])
    w = cal['k_width'] * width * size * (m['ink_x1'] - m['ink_x0'])
    h = cal['k_height'] * width * size * (m['ascender'] + m['descender'])
    return w, h


CAL_SAMPLE = {False: 'Glyph Motions', True: 'हिंदी शब्द'}  # the strings tools/prepare_calibration.py renders


def element_ink(st, text, size, width):
    """Visible ink height of this exact text (px) and how far its ink centre sits from the calibrated sample's
    ink centre (px, y up). Calibration measured one sample string; other strings (no descenders, all capitals,
    Hindi matras) have a different ink box, which is what made lines drift up and down."""
    cal = st['measured'][st['_orient']]
    sample = CAL_SAMPLE[bool(cal.get('sample_hindi', False))]
    ms, m = measure(sample, st['font'], st['font_style']), measure(text, st['font'], st['font_style'])
    unit = width * size
    sample_h = max(1e-6, ms['ink_y1'] - ms['ink_y0'])
    kv = cal['k_height'] * (ms['ascender'] + ms['descender']) / sample_h   # vertical px per em of ink, per unit
    height = kv * unit * max(1e-6, m['ink_y1'] - m['ink_y0'])
    shift_y = kv * unit * ((m['ink_y0'] + m['ink_y1']) - (ms['ink_y0'] + ms['ink_y1'])) / 2
    shift_x = cal['k_width'] * unit * (((m['ink_x0'] + m['ink_x1']) - m['advance']) -
                                       ((ms['ink_x0'] + ms['ink_x1']) - ms['advance'])) / 2
    up = kv * unit * m['ink_y1']          # ink above the baseline (px)
    down = -kv * unit * m['ink_y0']       # ink below the baseline (px, negative if the text floats above it)
    return height, shift_x, shift_y, up, down


def _row_height(row):
    """Visible height of one line: tallest ascent plus deepest descent of its words (shared baseline)."""
    return max(it['up'] for it in row) + max(it['down'] for it in row)


def _extent(items, heights, gap):
    """(highest, lowest) reach of the block relative to its top edge, counting each line's animation allowance."""
    lo, hi, y = 0.0, 0.0, 0.0
    for row, h in zip(items, heights):
        lo = min(lo, y - max(it['above'] for it in row))
        hi = max(hi, y + h + max(it['below'] for it in row))
        y += h + gap
    return lo, hi


def size_for_em(st, em_px, width):
    # Letter scale comes from the measured width constant (same ~0.6 for every clean preset); effects such as
    # drips or glows only enlarge the measured height, which is kept for line spacing, not for the type size.
    cal = st['measured'][st['_orient']]
    return em_px / (cal['k_width'] * width * 0.95)


def _orient(width, height):
    return 'portrait' if height > width else 'landscape'


def usable(orient, hindi):
    out = []
    for st in library.available(require_hindi=False):
        if hindi and not st['hindi_safe']:
            continue
        measured = st['measured'] or {}
        key = orient + ('_hindi' if hindi else '')
        exact = key in measured
        if key not in measured:
            # Not yet measured for this case: a failed Hindi test excludes a preset, a missing one falls back to
            # the Latin measurement (Hindi widths still come from the real Devanagari font); landscape -> portrait.
            key = next((k for k in (orient, 'portrait') if k in measured), key)
        elif not measured[key].get('ok'):
            continue
        cal = measured.get(key)
        if cal and cal.get('entry_offscreen') and st['id']!='GlyphSaas_SaaSTextPresets_SaaSTextPreset_05':
            # A clipped calibration cannot bound the full entrance reliably.
            continue
        if cal and cal.get('settled_px') and cal.get('envelope_px'):
            settled,env=cal['settled_px'],cal['envelope_px']
            sw,sh=max(1,settled[1]-settled[0]),max(1,settled[3]-settled[2])
            full=[(settled[0]-env[0])/sw,(env[1]-settled[1])/sw,
                  (settled[2]-env[2])/sh,(env[3]-settled[3])/sh]
            cal={**cal,'margin':[max(0,a,b)+.02 for a,b in zip(cal['margin'],full)],
                 'motion_px':[max(0,settled[0]-env[0]),max(0,env[1]-settled[1]),
                              max(0,settled[2]-env[2]),max(0,env[3]-settled[3])]}
        if cal:
            cal = {**cal, 'sample_hindi': bool(hindi and exact)}
            st = dict(st, measured={**measured, orient + ('_hindi' if hindi else ''): cal})
        key = orient + ('_hindi' if hindi else '')
        # Fixed-geometry designs (text wrapped on a circle) do not grow with the word: not for automatic layout.
        minimum=.3 if st['id']=='Glyph_Elegant_WordByWord' else .4
        if cal and cal.get('ok') and st['size_knob'] and cal.get('k_width', 0) >= minimum:
            st = dict(st, _orient=orient + ('_hindi' if hindi else ''))
            out.append(st)
    return out


def plan_scenes(words, ctx, options=None, audio_path=None, display=None, single_scene=False, hero_text=None, split_rows=True):
    """The insertion plan for the chosen part of the video, amount of text and text areas (see placing.py)."""
    from . import placing
    options = options or Options()
    if options.fill not in placing.FILL or options.area_order not in placing.ORDERS or options.fill_count < 0: raise CaptionError('Unknown amount of text or area order.')
    for area in options.text_areas: placing.check_area(area)
    if options.mix:
        from .mixing import EDITS
        if options.mix not in EDITS: raise CaptionError('Unknown edit style.')
        options = dataclasses.replace(options, text_areas=())       # the mix chooses the places itself
    if len(options.text_areas) == 1: options = dataclasses.replace(options, text_area=tuple(options.text_areas[0]), text_areas=())
    everything = options.fill == 'full' and not options.fill_count and len(options.text_areas) < 2
    if single_scene or (everything and not options.part) or not words:
        return _plan_all(words, ctx, options, audio_path, display, single_scene, hero_text, split_rows)
    words = placing.keep_part(words, options.part, ctx)
    def plan_for(area):
        plain = dataclasses.replace(options, text_area=tuple(area), text_areas=()) if area else options
        return _plan_all(words, ctx, plain, audio_path, display, False, None, split_rows)
    if everything:
        return plan_for(None)
    fps, origin, loud = fps_fraction(ctx['fps']), ctx['timeline_start'], word_emphasis(words, audio_path)
    def value_of(clips, index):
        a, b = min(c['start_frame'] for c in clips) - origin, max(c['end_frame'] for c in clips) - origin
        points = sorted((score(w, z, options) for w, z in zip(words, loud) if a - 1 <= frame_at(w.start, fps) < b), reverse=True) or [0]
        return points[0] + .3 * max(0, points[1] if len(points) > 1 else 0) + (1.5 if index == 0 else 0)      # the first line is the hook
    clips = placing.arrange(lambda area: plan_for(area)['clips'], words, ctx, options, value_of)
    return _scene_plan(ctx, options, fps, clips, 3 if split_rows or options.caption_style else 2)


def _plan_all(words, ctx, options=None, audio_path=None, display=None, single_scene=False,hero_text=None,split_rows=True):
    """words: timed Words for the whole timeline. Returns a Resolve insertion plan of scene clips."""
    options = options or Options()
    if options.text_area:
        from .placing import check_area
        check_area(options.text_area)
    for _name,_lo,_hi in (('text_scale',.5,1.6),('hero_scale',.6,1.6),('line_gap_scale',.4,2.5)):
        if not _lo<=float(getattr(options,_name))<=_hi:raise CaptionError('%s must be between %s and %s.'%(_name,_lo,_hi))
    if not .5<=float(options.motion_speed)<=2:raise CaptionError('Animation pace must be between 0.5 and 2.')
    if options.capitalization not in ('original','upper','lower','title'):raise CaptionError('Unknown text case.')
    if options.punctuation not in ('keep','remove'):raise CaptionError('Unknown punctuation mode.')
    if not 0<=float(options.exit_seconds)<=.6:raise CaptionError('Exit fade must be between 0 and 0.6 seconds.')
    if options.normal_color!='preset' and not re.fullmatch(r'#[0-9a-fA-F]{6}',options.normal_color):raise CaptionError('Choose a valid text colour.')
    if options.hero_color!='preset' and not re.fullmatch(r'#[0-9a-fA-F]{6}',options.hero_color):raise CaptionError('Choose a valid highlight colour.')
    if not words:
        raise CaptionError('No speech words to animate')
    rng = random.Random(options.seed)
    W, H = int(ctx['width']), int(ctx['height'])
    orient = _orient(W, H)
    fps = fps_fraction(ctx['fps'])
    zs_all = word_emphasis(words, audio_path)
    original_text = display or (lambda w: w.text)
    def text_of(w):
        value=original_text(w)
        return {'upper':str.upper,'lower':str.lower,'title':str.title}.get(options.capitalization,lambda s:s)(value)
    pools = {}

    if options.font_scope not in ('all', 'normal', 'hero'):raise CaptionError('Unknown font scope.')
    override = None
    if options.font_family:
        from .fonts import find_font
        try:
            find_font(options.font_family, options.font_style or 'Regular')
        except FileNotFoundError as exc:
            raise CaptionError(f'Font not installed: {options.font_family} {options.font_style}') from exc
        override = (options.font_family, options.font_style or 'Regular')

    if options.mix and not single_scene:
        from .mixing import plan as plan_mix
        return _scene_plan(ctx, options, fps, plan_mix(words, ctx, options, text_of, zs_all), 3)
    if options.caption_style:
        from .caption_styles import plan_clips
        clips = plan_clips(words, ctx, options, text_of, zs_all, single_scene, hero_text)
        return _scene_plan(ctx, options, fps, clips, 3)

    def with_font(st, hindi):
        """One font for a whole preset family; layout is measured with that font, never the old one."""
        if not override or not st.get('size_knob'):
            return st
        normal = st['id'] in NORMAL_STYLES or st.get('timing') == 'flow'
        if (options.font_scope == 'normal' and not normal) or (options.font_scope == 'hero' and normal):
            return st
        if hindi and not font_has_devanagari(*override):
            return st  # never swap a Devanagari scene to a font that would render empty boxes
        return dict(st, font=override[0], font_style=override[1], _font_override=list(override))

    def pool(hindi):
        if hindi not in pools:
            pools[hindi] = [with_font(st, hindi) for st in usable(orient, hindi)]
        return pools[hindi]

    def normal_style(hindi):
        candidates = {s['id']: s for s in pool(hindi) if s['timing'] == 'flow' or s['id']==options.normal_style}
        if options.normal_style != 'auto' and options.normal_style in candidates:
            return candidates[options.normal_style]
        for sid in NORMAL_STYLES:
            if sid in candidates:
                return candidates[sid]
        raise CaptionError('No calibrated Glyph Flow style available for normal words')

    def hero_style(hindi, last):
        ids = {s['id']: s for s in pool(hindi)}
        names = [h for h in options.hero_styles if h in ids] or [s for s in ids if s not in NORMAL_STYLES]
        choices = [h for h in names if h != last] or names
        if not choices:
            raise CaptionError('No calibrated hero style available')
        from .hero_preferences import FAVOURITES
        preferred=[h for h in choices if h in FAVOURITES]
        selected=rng.choice(preferred if not options.hero_styles and preferred and rng.random()<.85 else sorted(choices))
        blocked=library.runtime_blocks()
        if selected in blocked:
            fallback=blocked[selected]['fallback']
            if fallback not in ids or fallback in blocked:
                fallback=next((sid for sid in NORMAL_STYLES if sid in ids and sid not in blocked),None)
            if fallback is None:raise CaptionError('No runtime-verified Glyph replacement available')
            # Keep the selection token so quarantining one effect does not reshuffle
            # every subsequent scene or consume an extra random draw.
            return {**ids[fallback],'_selection_id':selected,'runtime_fallback_for':selected}
        return ids[selected]

    x0, x1, y0, y1 = SAFE[orient]
    if options.text_area:x0,y0,x1,y1=options.text_area
    safe_w = (x1 - x0) * W
    anchor_y = (y0 + (y1 - y0) * ANCHOR.get(options.position, 0.7)) * H
    bottom_aligned = (orient == 'portrait' or bool(options.text_area)) and options.position == 'lower'
    if bottom_aligned and not options.text_area:
        y0, y1 = LOWER_BAND
    em_normal = NORMAL_EM[orient] * W * float(options.text_scale)
    scenes = [words] if single_scene else segment(words, options)
    offsets, clips, last_hero = 0, [], None
    flat = {id(w): i for i, w in enumerate(words)}
    starts = [frame_at(sc[0].start, fps) for sc in scenes]
    for si, scene in enumerate(scenes):
        zs = [zs_all[flat[id(w)]] for w in scene]
        options._hindi_scene = any(DEVANAGARI.search(w.text) for w in scene)
        span = pick_hero(scene, zs, options)
        weak=len(span)>2
        if hero_text:
            target=[clean(t).lower() for t in hero_text.split()]
            shown=[clean(text_of(w)).lower() for w in scene]
            found=next((i for i in range(len(shown)) if shown[i:i+len(target)]==target),None)
            if found is None:raise CaptionError('Highlight phrase is not present in this scene.')
            span=[found,found+len(target)-1]
            weak=False
        layout = choose_layout(scene, span, options, rng)
        texts = [(text_of(w).strip() if options.punctuation=='keep' else re.sub(r'[,.;:!?।]+$', '', text_of(w)).strip()) or clean(text_of(w)) or text_of(w) for w in scene]
        hindi = any(DEVANAGARI.search(t) for t in texts)
        normal = normal_style(hindi)
        hero = hero_style(hindi, last_hero)
        last_hero = hero.get('_selection_id',hero['id'])
        scene_start = starts[si]
        last_end = frame_at(scene[-1].end + 0.45, fps)
        scene_end = min(last_end, starts[si + 1]) if si + 1 < len(scenes) else last_end
        if scene_end - scene_start < 6:
            scene_end = scene_start + 6
            # 18 Dec 2026: the 6-frame minimum used to run into the next scene (scene 165 started 1 frame before
            # scene 164 ended -> "Invalid or overlapping placement plan"). Push the next scene start instead.
            if si + 1 < len(scenes) and starts[si + 1] < scene_end:
                starts[si + 1] = scene_end
        if 'content_end' in ctx:
            scene_end=min(scene_end,ctx['content_end']-ctx['timeline_start'])
            if scene_end<=scene_start:continue
        lines = lines_for(scene, span, layout)
        hero_set = set() if weak else set(range(span[0], span[1] + 1))
        kind = 'single' if layout == 'single' else ('line' if layout == 'line' else ('punch' if layout == 'punch' else 'stack'))
        ratio = HERO_RATIO[kind]
        if options.reference_look:ratio={'diagonal':1.3,'script':1.45,'saas':1.4,'wobble':1.7}.get(options.reference_look,ratio)
        ratio *= float(options.hero_scale)
        # Build line items: hero phrase is one element, normal words are one element each.
        items = []
        for li, line in enumerate(lines):
            row = []
            if layout != 'line' and (set(line) <= hero_set or options.reference_look):
                row.append({'words': line, 'hero': bool(set(line) <= hero_set)})
            else:
                for i in line:
                    row.append({'words': [i], 'hero': i in hero_set})
            items.append(row)
        # Measure at nominal sizes, then shrink everything uniformly if the widest line exceeds the safe width.
        # Everything below works on VISIBLE ink (real glyph extents), never on font boxes or invisible animation
        # padding: padding only reserves room at the frame edges, it never changes the distance between lines/words.
        scale = 1.0
        for _ in range(6):
            widths = []
            for row in items:
                total = 0
                for it in row:
                    st = hero if it['hero'] else normal
                    text = ' '.join(texts[i] for i in it['words'])
                    size = size_for_em(st, em_normal * (ratio if it['hero'] else 1.0) * scale, W)
                    w, h = element_box(st, text, size, W)
                    if it['hero'] and layout != 'line':
                        target = safe_w * HERO_WIDTH[kind] * scale
                        size *= max(1.5 / ratio, min(1.0, target / max(w, 1)))
                        w, h = element_box(st, text, size, W)
                    h, shift_x, shift_y, up, down = element_ink(st, text, size, W)
                    cal = st['measured'][st['_orient']]
                    left,right,above,below=[max(0.0,m) for m in cal['margin']]
                    # Preset Transform position animation may be independent of
                    # text size: retain its measured pixel travel when shrinking.
                    travel=cal.get('motion_px',[0,0,0,0])
                    pads=[max(w*left,travel[0]*W/1080+w*.02),max(w*right,travel[1]*W/1080+w*.02),
                          max(h*above,travel[2]*H/1920+h*.02),max(h*below,travel[3]*H/1920+h*.02)]
                    it.update(style=st,text=text,size=size,w=w,h=h,left=pads[0],right=pads[1],
                              above=pads[2],below=pads[3],shift_x=shift_x,shift_y=shift_y,up=up,down=down)
                    total += w
                total += em_normal * scale * WORD_GAP * (len(row) - 1)
                # Symmetric edge allowance: the line is centred on its ink, so reserve the larger side on both.
                widths.append(total + 2 * max(row[0]['left'], row[-1]['right']))
            ink_heights=[_row_height(row) for row in items]
            lo_off,hi_off=_extent(items,ink_heights,em_normal*scale*LINE_GAP*float(options.line_gap_scale))
            fit_h=hi_off-lo_off
            ratio_fit=min(safe_w*.97/max(widths),(y1-y0)*H*.97/max(1,fit_h))
            if ratio_fit >= 1:
                break
            scale *= ratio_fit
        gap = em_normal * scale * LINE_GAP * float(options.line_gap_scale)
        word_gap = em_normal * scale * WORD_GAP
        body_heights=[_row_height(row) for row in items]
        block_h = sum(body_heights) + gap * (len(items) - 1)
        # Every line's own animation allowance (e.g. a bounce that travels 272 px) must stay inside the band.
        lo_off, hi_off = _extent(items, body_heights, gap)
        top_min, top_max = y0 * H - lo_off, y1 * H - hi_off
        top = top_max if bottom_aligned else anchor_y - block_h / 2
        top = min(max(top, top_min), max(top_min, top_max))
        cx_block = (x0 + x1) / 2 * W
        elements, y = [], top
        for li, row in enumerate(items):
            ink_w = sum(it['w'] for it in row) + word_gap * (len(row) - 1)
            shift = 0.0
            if options.arrangement == 'alternating' and len(items) > 1:
                shift = (-1) ** li * min(0.06 * W, (safe_w - ink_w) / 2)
            x = cx_block - ink_w / 2 + shift
            if options.arrangement=='left':x=x0*W+row[0]['left']
            elif options.arrangement=='right':x=x1*W-row[-1]['right']-ink_w
            elif options.arrangement=='staircase' and len(items)>1:
                x=cx_block-ink_w/2+(li/(len(items)-1)-.5)*min(.3*W,max(0,safe_w-ink_w))
            x = min(max(x, x0 * W + row[0]['left']), x1 * W - row[-1]['right'] - ink_w)
            # All words of a line share ONE baseline (centring each word's own ink box made words jump up/down).
            baseline = y + max(it['up'] for it in row)
            for it in row:
                cx = x + it['w'] / 2
                cy = baseline - (it['up'] - it['down']) / 2
                st = it['style']
                cal = st['measured'][st['_orient']]
                unit = W * it['size']
                dx = (cx - W / 2 - (cal['offset'][0] * unit + it['shift_x'])) / W
                dy = ((H / 2 - cy) - (cal['offset'][1] * unit + it['shift_y'])) / H
                onset = frame_at(scene[it['words'][0]].start, fps) - scene_start
                settle = max(1, cal['settle_frame'])
                from .hero_preferences import entrance_frames
                target=entrance_frames(it['text'],fps)/float(options.motion_speed)
                target=min(target,max(2,scene_end-scene_start-max(0,onset)-6))
                span = scene_end - scene_start
                element = {'style': st, 'text': it['text'], 'size': round(it['size'], 6),
                           'start': min(max(0, onset), max(0, span - min(6, span))),   # never past the scene end
                           'offset': (round(dx, 6), round(dy, 6)), 'hero': it['hero'], 'row': li,
                           'box_px': [round(cx - it['w'] / 2), round(cy - it['h'] / 2), round(it['w']), round(it['h'])]}
                if st['timing'] == 'flow' and not it['hero']:
                    element['flow_overrides'] = {'InDuration': max(2,round(target)), 'InDelay': 0}
                elif st['timing']!='flow':
                    settled=max(settle,18 if st['id']=='Glyph 04 - Flicker Accent' else 6)
                    element['speed']=round(min(4,max(.35,settled/target)),3)
                if st['timing']=='flow' and not it['hero'] and options.normal_color!='preset':
                    rgb=[int(options.normal_color[i:i+2],16)/255 for i in (1,3,5)]
                    element.setdefault('flow_overrides',{}).update(dict(zip(('Red','Green','Blue'),rgb)),FillMode=0)
                if st['timing']=='flow':
                    element.setdefault('flow_overrides',{}).update(InDuration=max(2,round(target)),InDelay=0,EnableOut=0)
                if it['hero'] and options.hero_color!='preset':
                    # Creator-caption grammar (28 Nov research): one signature colour for every highlight word.
                    element['tint']=[round(int(options.hero_color[i:i+2],16)/255,4) for i in (1,3,5)]
                if options.karaoke:element['karaoke']=True
                # Latest owner rule: no exit animation, including previously saved fades.
                elements.append(element)
                x += it['w'] + word_gap
            y += body_heights[li] + gap
        scene_clip = {'caption_id': f'scene_{si + 1:04d}', 'start_frame': ctx['timeline_start'] + scene_start,
                      'end_frame': ctx['timeline_start'] + scene_end, 'text': ' '.join(texts), 'words': [],
                      'preset_id': 'scene', 'mode': 'phrase', 'layout': layout,
                      'hero': ' '.join(texts[i] for i in sorted(hero_set)),
                      'scene': {'length': scene_end - scene_start, 'elements': elements,'inspector_controls':True,'text_area':list(options.text_area)}}
        if options.reference_look:
            from .reference_looks import arrange_reference
            arrange_reference(scene_clip,options.reference_look,W,H,options.text_area)
        clips.extend(rows_to_clips(scene_clip) if split_rows else [scene_clip])
    if options.highlights_only:
        # Creator "key moments" style (28 Nov research): only the punch lines appear; timing is unchanged.
        clips = [c for c in clips if any(e.get('hero') for e in c['scene']['elements'])]
        if not clips:
            raise CaptionError('No highlight words found. Turn off "Key words only" or add words under Always highlight.')
    return _scene_plan(ctx, options, fps, clips, 3 if split_rows else 2)


def _scene_plan(ctx, options, fps, clips, schema_version):
    plan = {'schema_version': schema_version, 'fps': str(fps), 'timeline_start': ctx['timeline_start'],
            'project_id': ctx.get('project_id', ''), 'timeline_id': ctx.get('timeline_id', ''), 'clips': clips,
            'mode': 'scene', 'options': dataclasses.asdict(options)}
    for key in ('source_signature', 'media_signature'):
        if ctx.get(key):
            plan[key] = ctx[key]
    # Include word onset clocks and every layout/style setting, not only text and boxes.
    ident = json.dumps(plan, ensure_ascii=False, sort_keys=True)
    plan['generation_id'] = hashlib.sha256(ident.encode()).hexdigest()[:20]
    return plan


def rows_to_clips(scene_clip, min_frames=6):
    """One clip per text line. Each line then lives on its own track and can be dragged, scaled, trimmed or
    retimed on its own in the editor (as ROKLIM does), instead of all lines of a scene being one block."""
    scene, out = scene_clip['scene'], []
    for row in sorted({e['row'] for e in scene['elements']}):
        els = [e for e in scene['elements'] if e['row'] == row]
        first = min(e['start'] for e in els)
        first = max(0, min(first, scene['length'] - min_frames))   # a line is never shorter than min_frames
        length = scene['length'] - first
        # 28 Nov 2026 (real reel, fresh GPU transcript): a word spoken in the last frames of a scene started at or
        # after the shortened line's end ("Element starts outside its scene"). Keep every word visible >= min_frames.
        latest = max(0, length - min(min_frames, length))
        rel = [{**e, 'start': min(max(0, e['start'] - first), latest)} for e in els]
        out.append({**scene_clip, 'caption_id': f"{scene_clip['caption_id']}_r{row + 1}", 'scene_id': scene_clip['caption_id'],
                    'row': row, 'start_frame': scene_clip['start_frame'] + first,
                    'text': ' '.join(e['text'] for e in els),
                    'hero': ' '.join(e['text'] for e in els if e['hero']),
                    'scene': {**scene, 'length': length, 'elements': rel}})
    return out


def words_of(captions):
    out = []
    for cap in captions:
        if cap.words:
            out.extend(cap.words)
        else:
            # Phrase-only timing (SRT / ASR fallback): spread the phrase over its words by length; marked approximate.
            toks = cap.text.split()
            total = sum(len(t) for t in toks) or 1
            t = cap.start
            for tok in toks:
                d = (cap.end - cap.start) * len(tok) / total
                out.append(Word(tok, t, t + d)); t += d
    return out
