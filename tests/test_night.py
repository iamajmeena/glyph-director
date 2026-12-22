"""Night Signal in the 3D room."""
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from glyph_auto import night, space
from test_amber import LINES, edit

FACES = ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30))


def every(part): return {text: {'part': part, 'scene': True} for text in LINES}


def words_of(scene): return [w for p in scene['pieces'] for w in ([p] if p['kind'] == 'word' else p.get('told') or [])]


class Night(unittest.TestCase):
    def test_every_word_is_shown_when_it_is_said(self):
        plain = lambda text: [night.plain(w) for w in text.split()]
        for face in (*FACES[:2], ()):
            for part in (None, *night.PARTS):
                e = edit(face, **(every(part) if part else {})); seen = [(w, q['start'], q['end']) for q in words_of(night.build(e)[0]) for w in plain(q['text'])]
                self.assertEqual({w for w, *_ in seen}, set(plain(' '.join(LINES))), (face, part))          # the word behind him stands there twice
                for line in e['lines']:
                    for word, start, _ in line['words']: self.assertTrue(any(night.plain(word) == w and a <= start + .001 and b > start for w, a, b in seen), (face, part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in FACES:
            for part in (None, *night.PARTS):
                e = edit(face, **(every(part) if part else {})); self.assertEqual(night.faults(night.build(e)[0], e), [], (face, part))

    def test_words_of_a_page_stay_inside(self):
        for part in night.PAGES:
            for page in [p for p in night.build(edit(**every(part)))[0]['pieces'] if p['kind'] == 'hung']:
                for w in page['told']: half = space.width(w['text'], w['font'], w['track']) * w['size'] / 2; x, y, _ = w['spot']; self.assertGreaterEqual(x - half, .03, (part, w['text'])); self.assertLessEqual(x + half, .915, (part, w['text'])); self.assertTrue(.13 < y / (16 / 9) < .772, (part, w['text']))

    def test_the_word_behind_him_stays_for_the_next_line(self):
        scene, clips = night.build(edit(**{LINES[1]: {'part': 'echo'}, LINES[2]: {'part': 'under'}})); self.assertEqual(clips[2]['part'], 'under'); at = scene['keys'][2][0]; stays = [p for p in scene['pieces'] if p['behind'] and p['start'] < at < p['end'] - .3]; self.assertGreaterEqual(len(stays), 2)

    def test_one_phone_one_ring_and_a_number_only_when_it_is_said(self):
        scene, clips = night.build(edit()); parts = [c['part'] for c in clips]; self.assertEqual(parts[0], 'duo'); self.assertLessEqual(parts.count('phone'), 1); self.assertLessEqual(parts.count('ring'), 1); self.assertNotIn('count', parts); self.assertEqual([night.number(w) for w in ('0', '7', '2,500', '50%', 'niche')], [None, None, 2500, 50, None])

    def test_a_logo_calls_him_and_a_picture_gets_a_page(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / 'a.png'; Image.new('RGB', (900, 500), (90, 120, 200)).save(file); f = file.as_posix()
            scene, clips = night.build(edit(**{LINES[1]: {'pictures': [{'file': f}]}, LINES[4]: {'pictures': [{'file': f, 'logo': 'x'}]}})); self.assertEqual([clips[1]['part'], clips[4]['part']], ['clips', 'call']); self.assertEqual([p['files'] for p in scene['pieces'] if p['kind'] == 'hung' and p['files']], [[f], [f]]); self.assertFalse([p for p in scene['pieces'] if p['kind'] == 'card'])


if __name__ == '__main__': unittest.main()
