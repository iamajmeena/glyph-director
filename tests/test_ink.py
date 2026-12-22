"""Ink Story in the 3D room."""
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from glyph_auto import ink, space
from test_amber import LINES, edit

FACES = ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30))


def every(part): return {text: {'part': part, 'scene': True} for text in LINES}


def words_of(scene): return [w for p in scene['pieces'] for w in ([p] if p['kind'] == 'word' else p.get('told') or [])]


from glyph_auto.night import plain as bare
plain = lambda text: [bare(w) for w in text.split()]


def spoken(scene):
    """[(word, from, to)]: letters, white boxes and the boxes of full pages."""
    held = [(q['text'], q['start'], q['end']) for q in [*words_of(scene), *(p for p in scene['pieces'] if p['kind'] == 'ink_box')]] + [b for p in scene['pieces'] if p['kind'] == 'hung' for b in p['boxes']]; return [(w, a, b) for text, a, b in held for w in plain(text)]


class Ink(unittest.TestCase):
    def test_every_word_is_shown_when_it_is_said(self):
        for face in (*FACES[:2], ()):
            for part in (None, *ink.PARTS):
                e = edit(face, **(every(part) if part else {})); seen = spoken(ink.build(e)[0])
                self.assertEqual({w for w, *_ in seen}, set(plain(' '.join(LINES))), (face, part))          # the word behind him stands there twice
                for line in e['lines']:
                    for word, start, _ in line['words']: self.assertTrue(any(bare(word) == w and a <= start + .001 and b > start for w, a, b in seen), (face, part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in FACES:
            for part in (None, *ink.PARTS):
                e = edit(face, **(every(part) if part else {})); self.assertEqual(ink.faults(ink.build(e)[0], e), [], (face, part))

    def test_words_of_a_page_stay_inside(self):
        for part in ink.PAGES:
            for page in [p for p in ink.build(edit(**every(part)))[0]['pieces'] if p['kind'] == 'hung']:
                for w in page['told']: half = space.width(w['text'], w['font'], w['track']) * w['size'] / 2; x, y, _ = w['spot']; self.assertGreaterEqual(x - half, .03, (part, w['text'])); self.assertLessEqual(x + half, .915, (part, w['text'])); self.assertTrue(.13 < y / (16 / 9) < .772, (part, w['text']))

    def test_zooms_are_seldom_and_calm(self):
        scene, clips = ink.build(edit()); zoom = lambda t: space._pushed(scene, t, space.view_at(scene['keys'], t))[0]; draws = scene['draws']
        self.assertTrue(draws and all(b - a >= space.CALM for a, b in zip(draws, draws[1:]))); self.assertLess(zoom(draws[0] + .01) / zoom(draws[0] + 1.5), 1.6); self.assertEqual(clips[0]['part'], 'smoke'); self.assertEqual(clips[-1]['part'], 'last')

    def test_the_title_stays_for_the_strip(self):
        scene, clips = ink.build(edit(**{LINES[1]: {'part': 'title'}, LINES[2]: {'part': 'strip'}})); self.assertEqual(clips[2]['part'], 'strip'); at = scene['keys'][2][0]; self.assertTrue([p for p in scene['pieces'] if p['behind'] and p['kind'] == 'word' and p['start'] < at < p['end'] - .3])

    def test_the_white_box_never_holds_two_words(self):
        scene, _ = ink.build(edit()); boxes = sorted((p['start'], p['end']) for p in scene['pieces'] if p['kind'] == 'ink_box'); self.assertTrue(boxes); self.assertTrue(all(a[1] <= b[0] + 1e-6 for a, b in zip(boxes, boxes[1:])))


if __name__ == '__main__': unittest.main()
