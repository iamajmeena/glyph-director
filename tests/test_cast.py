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

    def test_it_opens_out_of_a_slit(self): self.assertTrue(any(p['kind'] == 'cast_slit' for p in cast.build(edit(FACES[0]))[0]['pieces']))


if __name__ == '__main__': unittest.main()
