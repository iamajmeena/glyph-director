"""Pink Flash in the 3D room."""
import tempfile
import unittest
from pathlib import Path
import numpy as np
from PIL import Image
from glyph_auto import flash, flash_paint
from test_amber import LINES, edit

FACES = ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30))


def every(part): return {text: {'part': part, 'scene': True} for text in LINES}


def words_of(scene): return [q for p in scene['pieces'] for q in (p['told'] if p['kind'] == 'hung' else [p] if p['kind'] == 'word' else [])]


class Flash(unittest.TestCase):
    def test_every_word_is_shown_when_it_is_said(self):
        plain = lambda text: [flash.plain(w) for w in text.split()]
        for face in (*FACES[:2], ()):
            for part in (None, *flash.PARTS):
                e = edit(face, **(every(part) if part else {})); seen = [(w, q['start'], q['end']) for q in words_of(flash.build(e)[0]) for w in plain(q['text'])]
                self.assertEqual(sorted(w for w, *_ in seen), sorted(plain(' '.join(LINES))), (face, part))
                for line in e['lines']:
                    for word, start, _ in line['words']: self.assertTrue(any(flash.plain(word) == w and a <= start + .001 and b > start for w, a, b in seen), (face, part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in FACES:
            for part in (None, *flash.PARTS):
                e = edit(face, **(every(part) if part else {})); self.assertEqual(flash.faults(flash.build(e)[0], e), [], (face, part))

    def test_words_of_a_page_stay_inside_it(self):
        for part in flash.PAGES:
            for w in words_of(flash.build(edit(**every(part)))[0]):
                half = flash.s.width(w['text'], w['font'], w['track']) * w['size'] / 2; self.assertGreaterEqual(w['spot'][0] - half, .04, (part, w['text'])); self.assertLessEqual(w['spot'][0] + half, .93, (part, w['text']))

    def test_his_own_room_is_seen_most_of_the_time(self):
        scene, clips = flash.build(edit(**{LINES[2]: {'part': 'hero', 'scene': True}, **{text: {'part': 'curve'} for text in LINES[3:]}})); end = max(p['end'] for p in words_of(scene)); times = np.arange(0, end, .05); level = [flash_paint.red(scene, t) for t in times]
        self.assertLess(np.mean(level), .5); self.assertEqual(max(level), 1); self.assertEqual(min(level), 0)
        calm = flash_paint.room(np.array([[[40, 120, 200]]], np.uint8), 'own', 1)[0, 0]; deep = flash_paint.room(np.array([[[40, 120, 200]]], np.uint8))[0, 0]
        self.assertGreater(calm[2], calm[0]); self.assertGreater(deep[0], deep[2])          # a blue wall stays blue, and turns red only for a strong word

    def test_colours_never_run_over(self):
        for amount in (0, .5, 1): p = flash_paint.person(np.full((96, 54, 3), 255, np.uint8), amount); self.assertLessEqual(p.max(), 255); self.assertGreaterEqual(p.min(), 0)

    def test_pictures_decide_the_part(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / 'a.png'; Image.new('RGB', (900, 500), (90, 120, 200)).save(file); one = {'file': file.as_posix()}; lines = [['one', 'strong', 'word']] * 4
            for count, part in ((1, 'snap'), (2, 'snap'), (3, 'wall'), (4, 'wall')): self.assertEqual(flash.arrange(lines, [1] * 4, [''] * 4, [{}, {}, {'pictures': [one] * count}, {}])[2][0], part)
            scene = flash.build(edit(**{LINES[1]: {'pictures': [dict(one) for _ in range(4)]}}))[0]; self.assertEqual([len(p['files']) for p in scene['pieces'] if p['kind'] == 'hung' and p['mode'] == 'wall'], [4])


if __name__ == '__main__': unittest.main()
