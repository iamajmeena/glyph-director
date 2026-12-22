"""Silk Light in the 3D room."""
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from glyph_auto import silk, space
from test_amber import LINES, edit

FACES = ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30))


def every(part): return {text: {'part': part, 'scene': True} for text in LINES}


def words_of(scene): return [w for p in scene['pieces'] for w in ([p] if p['kind'] == 'word' else p.get('told') or [])]


class Silk(unittest.TestCase):
    def test_every_word_is_shown_when_it_is_said(self):
        plain = lambda text: [silk.plain(w) for w in text.split()]
        for face in (*FACES[:2], ()):
            for part in (None, *silk.PARTS):
                e = edit(face, **(every(part) if part else {})); seen = [(w, q['start'], q['end']) for q in words_of(silk.build(e)[0]) for w in plain(q['text'])]
                self.assertEqual(sorted(w for w, *_ in seen), sorted(plain(' '.join(LINES))), (face, part))
                for line in e['lines']:
                    for word, start, _ in line['words']: self.assertTrue(any(silk.plain(word) == w and a <= start + .001 and b > start for w, a, b in seen), (face, part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in FACES:
            for part in (None, *silk.PARTS):
                e = edit(face, **(every(part) if part else {})); self.assertEqual(silk.faults(silk.build(e)[0], e), [], (face, part))

    def test_words_on_a_white_page_stay_inside_and_apart(self):
        for part in silk.PAGES:
            scene, _ = silk.build(edit(**every(part)))
            for page in [p for p in scene['pieces'] if p['kind'] == 'hung']:
                boxes = []
                for w in page['told']:
                    half = space.width(w['text'], w['font'], w['track']) * w['size'] / 2; x, y, _ = w['spot']; y /= scene['ratio']; high = w['size'] / scene['ratio'] * (.66 if w['font'] == 'label' else .46); self.assertGreaterEqual(x - half, .03, (part, w['text'])); self.assertLessEqual(x + half, .915, (part, w['text'])); self.assertGreaterEqual(y - high, .13, (part, w['text'])); self.assertLessEqual(y, .765, (part, w['text'])); boxes.append((x - half, x + half, y - high, y, w['text']))
                for n, a in enumerate(boxes):
                    for b in boxes[n + 1:]: self.assertFalse(min(a[1], b[1]) - max(a[0], b[0]) > .012 and min(a[3], b[3]) - max(a[2], b[2]) > .006, (part, a, b))

    def test_white_pages_follow_each_other_and_stay_rare(self):
        scene, clips = silk.build(edit(**{LINES[2]: {'part': 'middle'}, LINES[3]: {'part': 'bar'}})); pages = [p for p in scene['pieces'] if p['kind'] == 'hung']; bar = next(p for p in pages if p['mode'] == 'bar'); before = next(p for p in pages if p['mode'] == 'middle'); self.assertEqual(bar['from'], before['card']); self.assertIsNone(before['from'])
        parts = [c['part'] for c in silk.build(edit())[1]]; self.assertLess(sum(p in silk.PAGES for p in parts), len(parts) * .6); self.assertEqual(parts[0], 'ribbon')

    def test_a_logo_gets_the_close_shot_and_a_picture_the_page(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / 'a.png'; Image.new('RGB', (900, 500), (90, 120, 200)).save(file); f = file.as_posix()
            scene, clips = silk.build(edit(**{LINES[1]: {'pictures': [{'file': f}]}, LINES[4]: {'pictures': [{'file': f, 'logo': 'x'}]}})); self.assertEqual([clips[1]['part'], clips[4]['part']], ['middle', 'close']); self.assertEqual([p['files'] for p in scene['pieces'] if p['kind'] == 'hung' and p['files']], [[f]]); self.assertIn(f, [p['file'] for p in scene['pieces'] if p['kind'] == 'tinted']); self.assertFalse([p for p in scene['pieces'] if p['kind'] == 'card'])


if __name__ == '__main__': unittest.main()
