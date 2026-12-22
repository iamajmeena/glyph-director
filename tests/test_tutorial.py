"""Tutorial Edit in the 3D room."""
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from glyph_auto import tutorial, space
from test_amber import LINES, edit

FACES = ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30))


def every(part): return {text: {'part': part, 'scene': True} for text in LINES}


def words_of(scene): return [w for p in scene['pieces'] for w in ([p] if p['kind'] == 'word' else p.get('told') or [])]


from glyph_auto.night import plain as bare
plain = lambda text: [bare(w) for w in text.split()]


def spoken(scene):
    """[(word, from, to)]: letters before him and on pages."""
    held = [(q['text'], q['start'], q['end']) for q in words_of(scene)]; return [(w, a, b) for text, a, b in held for w in plain(text)]


class Tutorial(unittest.TestCase):
    def test_every_word_is_shown_when_it_is_said(self):
        for face in (*FACES[:2], ()):
            for part in (None, *tutorial.PARTS):
                e = edit(face, **(every(part) if part else {})); seen = spoken(tutorial.build(e)[0])
                self.assertEqual({w for w, *_ in seen}, set(plain(' '.join(LINES))), (face, part))          # the word behind him stands there twice
                for line in e['lines']:
                    for word, start, _ in line['words']: self.assertTrue(any(bare(word) == w and a <= start + .001 and b > start for w, a, b in seen), (face, part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in FACES:
            for part in (None, *tutorial.PARTS):
                e = edit(face, **(every(part) if part else {})); self.assertEqual(tutorial.faults(tutorial.build(e)[0], e), [], (face, part))

    def test_words_of_a_page_stay_inside(self):
        for part in tutorial.PAGES:
            for page in [p for p in tutorial.build(edit(**every(part)))[0]['pieces'] if p['kind'] == 'hung']:
                for w in page['told']: half = space.width(w['text'], w['font'], w['track']) * w['size'] / 2; x, y, _ = w['spot']; self.assertGreaterEqual(x - half, .03, (part, w['text'])); self.assertLessEqual(x + half, .915, (part, w['text'])); self.assertTrue(.13 < y / (16 / 9) < .772, (part, w['text']))

    def test_zooms_are_seldom_and_calm(self):
        draws = tutorial.build(edit())[0]['draws']; self.assertTrue(draws and all(b - a >= space.CALM for a, b in zip(draws, draws[1:])))

    def test_the_lines_of_a_lesson_share_one_page(self):
        scene, clips = tutorial.build(edit(**{LINES[1]: {'part': 'lesson'}, LINES[2]: {'part': 'point'}})); page = next(p for p in scene['pieces'] if p['kind'] == 'hung'); starts = [k[0] for k in scene['keys']]
        self.assertEqual(clips[2]['part'], 'point'); self.assertGreater(page['end'], starts[2] + .2); self.assertEqual(len(page['stars']), 1); self.assertEqual(page['number'], 1)

    def test_purple_light_is_not_on_all_the_time(self):
        from glyph_auto.tutorial_paint import purple
        scene = tutorial.build(edit())[0]; values = [purple(scene, k / 10) for k in range(int(10 * scene['keys'][-1][0]))]; self.assertEqual(max(values), 1); self.assertEqual(min(values), 0)

    def test_numbers_and_steps_are_understood(self):
        self.assertEqual(tutorial.steps('sirf teen steps hain'.split()), 3); self.assertEqual(tutorial.steps('teen log aaye'.split()), 0); self.assertEqual(tutorial.ordinal('Doosra kaam'.split()), 2)


if __name__ == '__main__': unittest.main()
