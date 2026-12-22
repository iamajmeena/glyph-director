"""Pure caption parsing/planning. All frame ranges are half-open [start, end)."""
from dataclasses import dataclass, asdict
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
import hashlib, json, math, random, re

class CaptionError(ValueError):
    pass

@dataclass(frozen=True)
class Word:
    text: str
    start: float
    end: float

@dataclass(frozen=True)
class Caption:
    id: str
    start: float
    end: float
    text: str
    words: tuple[Word, ...] = ()

def validate(captions):
    previous = -1.0
    ids = set()
    for cap in captions:
        if not cap.text.strip() or cap.id in ids:
            raise CaptionError('Empty caption or duplicate caption ID')
        if not all(math.isfinite(v) for v in (cap.start, cap.end)) or cap.start < 0 or cap.end <= cap.start:
            raise CaptionError('Caption times must be finite, nonnegative and increasing')
        if cap.start < previous - 1e-6:
            raise CaptionError('Overlapping captions need a separate track or manual correction')
        previous = cap.end
        ids.add(cap.id)
        word_end = cap.start
        for word in cap.words:
            if not word.text.strip() or not all(math.isfinite(v) for v in (word.start, word.end)):
                raise CaptionError('Invalid word')
            if word.start < word_end-1e-6 or word.end <= word.start or word.end > cap.end+1e-6:
                raise CaptionError('Words must be ordered, inside their caption, with positive duration')
            word_end = word.end
        if cap.words and ' '.join(w.text.strip() for w in cap.words) != ' '.join(cap.text.split()):
            raise CaptionError('Caption text and timed words disagree; realign edited text first')
    return captions

def _seconds(s):
    h, m, sec = s.replace(',', '.').split(':')
    if int(m) >= 60 or Decimal(sec) >= 60:
        raise CaptionError('Invalid SRT timestamp')
    return float(Decimal(h)*3600 + Decimal(m)*60 + Decimal(sec))

def parse_srt(text):
    text = text.lstrip('\ufeff').replace('\r\n', '\n').strip()
    if not text:
        return []
    captions = []
    for i, block in enumerate(re.split(r'\n\s*\n', text), 1):
        lines = block.splitlines()
        if lines and lines[0].strip().isdigit():
            lines = lines[1:]
        match = re.fullmatch(r'\s*(\d{2,}:\d{2}:\d{2}[,.]\d{3})\s*-->\s*(\d{2,}:\d{2}:\d{2}[,.]\d{3})\s*', lines[0] if lines else '')
        if not match or len(lines) < 2:
            raise CaptionError(f'Malformed SRT cue {i}')
        # Plain text only: keep the spoken text, strip standard SRT formatting tags.
        body = re.sub(r'</?(?:b|i|u|font)(?:\s+[^>]*)?>', '', '\n'.join(lines[1:]), flags=re.I).strip()
        captions.append(Caption(f'cap_{i:05d}', _seconds(match[1]), _seconds(match[2]), body))
    return validate(captions)

def group_words(words, max_words=5, max_chars=38, max_seconds=3.5, pause=0.45):
    if max_words < 1 or max_chars < 1 or max_seconds <= 0 or pause < 0:
        raise CaptionError('Invalid grouping limits')
    groups, current = [], []
    def emit():
        if current:
            groups.append(Caption(f'cap_{len(groups)+1:05d}', current[0].start, current[-1].end,
                                  ' '.join(w.text for w in current), tuple(current)))
            current.clear()
    prev = -1.0
    for word in words:
        word = Word(word.text.strip(), word.start, word.end)
        if not word.text or not all(math.isfinite(t) for t in (word.start,word.end)) or word.start < max(0,prev)-1e-6 or word.end <= word.start:
            raise CaptionError('Invalid or overlapping transcription word timing')
        prev = word.end
        if current and (len(current) >= max_words or word.start-current[-1].end > pause
                        or word.end-current[0].start > max_seconds
                        or len(' '.join(w.text for w in current))+1+len(word.text) > max_chars):
            emit()
        current.append(word)
        if re.search(r'[.!?।]$', word.text):
            emit()
    emit()
    return validate(groups)

def fps_fraction(value):
    text = str(value).strip().replace(' DF','').replace(' NDF','')
    result = {'23.976':Fraction(24000,1001), '29.97':Fraction(30000,1001),
              '59.94':Fraction(60000,1001)}.get(text)
    try:
        result = result or Fraction(text)
    except (ValueError, ZeroDivisionError) as exc:
        raise CaptionError('Invalid frame rate') from exc
    if result <= 0 or result > 240:
        raise CaptionError('Frame rate out of supported range')
    return result

def frame_at(seconds, fps):
    if not math.isfinite(seconds):
        raise CaptionError('Time must be finite')
    rate = fps_fraction(fps)
    n = Decimal(str(seconds))*Decimal(rate.numerator)/Decimal(rate.denominator)
    return int(n.quantize(Decimal(1), rounding=ROUND_HALF_UP))

DIAGNOSTIC_STYLES = ('gma_clean','gma_pop','gma_lift','gma_slide','gma_reveal')
GLYPH_STYLES = ('glyph_shine','glyph_circle','glyph_bold','glyph_line','glyph_flow')
STYLES = DIAGNOSTIC_STYLES+GLYPH_STYLES
PROFILES = {'minimal':('glyph_flow','glyph_line'), 'balanced':('glyph_flow','glyph_bold','glyph_line'), 'energetic':GLYPH_STYLES}

def plan(captions, fps='24', timeline_start=0, mode='phrase', style='auto', profile='balanced',
         seed=7, offset=0.0, exclusions=(), favorites=(), project_id='', timeline_id=''):
    validate(captions)
    if mode not in ('phrase','word','highlight') or profile not in PROFILES:
        raise CaptionError('Unknown mode or mix profile')
    if style != 'auto' and style not in STYLES:
        raise CaptionError('Unknown preset')
    if not math.isfinite(offset) or not isinstance(timeline_start,int) or timeline_start < 0:
        raise CaptionError('Invalid offset or timeline start')
    rate = fps_fraction(fps)
    if any(s not in STYLES for s in (*exclusions,*favorites)):
        raise CaptionError('Unknown preset in favorites or exclusions')
    rng, clips, last = random.Random(seed), [], None
    for cap in captions:
        start = timeline_start + frame_at(cap.start+offset,rate)
        end = timeline_start + frame_at(cap.end+offset,rate)
        if start < timeline_start or end <= start:
            raise CaptionError('Caption is outside timeline or shorter than one frame')
        if clips and start < clips[-1]['end_frame']:
            raise CaptionError('Frame-rounded caption overlap')
        if mode != 'phrase' and not cap.words:
            raise CaptionError('SRT has phrase timing only. Use phrase mode or align against audio first.')
        available = [s for s in PROFILES[profile] if s not in exclusions]
        # Very short/long captions use a quiet readable fallback.
        if end-start < 10 or len(cap.text) > 65:
            available = [s for s in ('glyph_flow','glyph_line') if s not in exclusions]
        from .glyph_presets import SPECS
        available = [s for s in available if s not in SPECS or len(cap.text.split())<=SPECS[s]['max_words']]
        if mode=='word':available=[s for s in available if s=='glyph_flow']
        if style == 'auto':
            if not available: raise CaptionError('No compatible presets remain')
            choices = [s for s in available if s != last] or available
            selected = rng.choices(choices, weights=[3 if s in favorites else 1 for s in choices])[0]
        else:
            if style in exclusions: raise CaptionError('Selected style is excluded')
            selected = style
        word_frames=[]
        for word in cap.words:
            ws, we = frame_at(word.start+offset,rate)+timeline_start, frame_at(word.end+offset,rate)+timeline_start
            if we <= ws and mode != 'phrase':
                raise CaptionError('A word is shorter than one video frame; use phrase mode')
            word_frames.append({'text':word.text,'start_frame':ws,'end_frame':we})
        clips.append({'caption_id':cap.id,'start_frame':start,'end_frame':end,'text':cap.text,
                      'words':word_frames,'preset_id':selected,'mode':mode})
        last = selected
    payload = {'schema_version':1,'fps':str(rate),'timeline_start':timeline_start,
               'project_id':project_id,'timeline_id':timeline_id,'clips':clips,
               'mode':mode,'profile':profile,'seed':seed}
    payload['generation_id'] = hashlib.sha256(json.dumps(payload,sort_keys=True,ensure_ascii=False).encode()).hexdigest()[:20]
    return payload

def to_json(captions):
    return {'schema_version':1,'captions':[asdict(c) for c in captions]}

def from_json(data):
    if data.get('schema_version') != 1: raise CaptionError('Unsupported caption schema')
    caps = [Caption(c['id'], float(c['start']), float(c['end']), c['text'],
                    tuple(Word(w['text'],float(w['start']),float(w['end'])) for w in c.get('words',())))
            for c in data['captions']]
    return validate(caps)

def export_srt(captions):
    def stamp(sec):
        ms=int((Decimal(str(sec))*1000).quantize(Decimal(1),rounding=ROUND_HALF_UP))
        h, ms=divmod(ms,3600000); m, ms=divmod(ms,60000); s, ms=divmod(ms,1000)
        return f'{h:02}:{m:02}:{s:02},{ms:03}'
    return '\n\n'.join(f'{i}\n{stamp(c.start)} --> {stamp(c.end)}\n{c.text}' for i,c in enumerate(validate(captions),1))+'\n'
