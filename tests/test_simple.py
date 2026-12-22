"""Simple Edit in the 3D room."""
import unittest
from glyph_auto import simple, space
from test_amber import LINES, edit

FACES = ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30))


def every(part): return {text: {'part': part, 'scene': True} for text in LINES}


class Simple(unittest.TestCase):
    def test_every_word_is_shown_when_it_is_said(self):
        for face in (*FACES[:2], ()):
            for part in (None, *simple.PARTS):
                e = edit(face, **(every(part) if part else {})); seen = [p for p in simple.build(e)[0]['pieces'] if p['kind'] == 'word']
                for line in e['lines']:
                    for word, start, _ in line['words']: self.assertTrue(any(p['text'] == word and p['start'] <= start + .001 and p['end'] > start for p in seen), (face, part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in FACES:
            for part in (None, *simple.PARTS):
                e = edit(face, **(every(part) if part else {})); self.assertEqual(simple.faults(simple.build(e)[0], e), [], (face, part))

    def test_it_stays_one_shot(self):
        self.assertEqual([k[0] for k in simple.build(edit())[0]['keys'] if k[2]], [simple.build(edit())[0]['keys'][0][0]])

    def test_near_moments_and_panels_are_seldom(self):
        lines = [f'aaj timeline{n} edit karo'.replace(str(n), '').split() for n in range(20)]; wishes = [{'words': [(w, 1.5 * i + .3 * n, 1.5 * i + .3 * n + .2) for n, w in enumerate(words)]} for i, words in enumerate(lines)]
        parts = [p for p, _ in simple.arrange(lines, [1] * 20, ['hit'] * 20, wishes)]
        for own, gap in ((('close',), 6), (('panel', 'bars', 'card', 'count'), 6)):
            at = [1.5 * i for i, p in enumerate(parts) if p in own]; self.assertTrue(at and all(b - a >= gap for a, b in zip(at, at[1:])), (own, at))

    def test_letters_shrink_away_after_the_word_was_said(self):
        for p in simple.build(edit())[0]['pieces']:
            if p.get('shrink'): self.assertGreater(p['shrink'], p['start'] + .3); self.assertLess(p['shrink'], p['end'])


if __name__ == '__main__': unittest.main()
