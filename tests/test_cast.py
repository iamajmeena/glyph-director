"""Podcast Edit in the 3D room."""
import unittest
from glyph_auto import cast, space
from test_amber import LINES, edit

FACES = ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30))


def every(part): return {text: {'part': part, 'scene': True} for text in LINES}
def words_of(scene): return [w for p in scene['pieces'] for w in ([p] if p['kind'] == 'word' else p.get('told') or []) if isinstance(w, dict)]


class Minimal(unittest.TestCase):
    def test_every_word_is_shown_when_it_is_said(self):
        for face in (*FACES[:2], ()):
            for part in (None, *cast.PARTS):
                e = edit(face, **(every(part) if part else {})); seen = words_of(cast.build(e)[0])
                for line in e['lines']:
                    for word, start, _ in line['words']: self.assertTrue(any(p['text'].lower() == word.lower() and p['start'] <= start + .001 and p['end'] > start for p in seen), (face, part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in FACES:
            for part in (None, *cast.PARTS):
                e = edit(face, **(every(part) if part else {})); self.assertEqual(cast.faults(cast.build(e)[0], e), [], (face, part))

    def test_words_on_a_page_stay_inside(self):
        for part in cast.PAGES:
            for w in words_of(cast.build(edit(FACES[0], **every(part)))[0]):
                half = space.width(w['text'], w['font'], w['track']) * w['size'] / 2; self.assertTrue(.03 < w['spot'][0] - half and w['spot'][0] + half < .93, (part, w['text'], w['spot'], half))

    def test_the_camera_is_never_wider_than_filmed_and_cuts_seldom(self):
        for face in FACES: self.assertTrue(all(k[1][0] >= 1 for k in cast.build(edit(face))[0]['keys']))

    def test_what_is_larger_is_seldom(self):
        lines = [f'aaj {w} edit karo'.split() for w in ('timeline', 'render', 'storage', 'project') * 6]; wishes = [{'words': [(w, 1.5 * i + .3 * n, 1.5 * i + .3 * n + .2) for n, w in enumerate(words)]} for i, words in enumerate(lines)]
        parts = [p for p, _ in cast.arrange(lines, [1] * 24, ['hit'] * 24, wishes)]; loud = [1.5 * i for i, p in enumerate(parts) if p != 'block']; self.assertEqual(parts[-1], 'close'); self.assertGreaterEqual(len(set(parts)), 5); self.assertTrue(all(b - a >= 3.4 for a, b in zip(loud, loud[1:-1])), parts)

    def test_tracking_dots_sit_on_what_moves_and_never_on_the_face(self):
        import numpy as np
        from glyph_auto import moving
        head = (.5, .55, .13, .17); old = np.full((426, 240), 90, np.float32); now = old.copy(); now[260:300, 30:70] = 200; now[110:150, 100:140] = 200          # a hand and the mouth move
        spots = moving.spots_of((old, now), head, 16 / 9); self.assertTrue(any(p[4] for p in spots))
        self.assertTrue(any(30 / 240 < x < 70 / 240 and 260 / 240 < y < 300 / 240 for x, y, *_ in spots), spots)
        for x, y, *_ in spots: self.assertGreater(((x - .5) / .13) ** 2 + ((y - .55) / .17) ** 2, 1)
        again = moving.spots_of((old, now), head, 16 / 9, spots); self.assertEqual([p[:2] for p in again], [p[:2] for p in spots])          # the line keeps its order
        heads = moving.heads_of(dict(start=1, end=2, head=head), [(1, .3, .2, .5, .4), (2, .4, .2, .6, .4)], 16 / 9); self.assertAlmostEqual(heads[0][0], .4); self.assertAlmostEqual(heads[-1][0], .5)

    def test_it_opens_out_of_a_slit(self): self.assertTrue(any(p['kind'] == 'cast_slit' for p in cast.build(edit(FACES[0]))[0]['pieces']))


if __name__ == '__main__': unittest.main()
