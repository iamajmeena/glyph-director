"""Lime Street in the 3D room."""
import unittest
import numpy as np
from glyph_auto import lime, reel, space
from test_amber import LINES, edit

FACES = ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30))


def every(part): return {text: {'part': part, 'scene': True} for text in LINES}


def said(piece): return piece['text'].lower().split()


class Lime(unittest.TestCase):
    def test_every_word_is_shown_when_it_is_said(self):
        for face in (*FACES[:2], ()):
            for part in (None, *(p for p in lime.PARTS if p != 'count')):
                e = edit(face, **(every(part) if part else {})); scene, _ = lime.build(e); words = [p for p in scene['pieces'] if p['kind'] == 'word']
                self.assertEqual(sorted(w for p in words for w in said(p)), sorted(' '.join(LINES).lower().split()), (face, part))
                for line in e['lines']:
                    for word, start, _ in line['words']: self.assertTrue(any(word.lower() in said(p) and p['start'] <= start + .001 < p['end'] for p in words), (face, part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in FACES:
            for touches in ({}, {'right': True}, {'left': True, 'right': True}):
                for part in (None, *(p for p in lime.PARTS if p != 'count')):
                    e = edit(face, **(every(part) if part else {})); scene, _ = lime.build(e, lambda a, b: touches); self.assertEqual(lime.faults(scene, e), [], (face, touches, part))

    def test_poster_words_stand_straight_and_a_sticker_only_leans_a_little(self):
        scene, _ = lime.build(edit())
        for p in scene['pieces']:
            if p.get('poster'): self.assertEqual(p['turn'], (0, 0, 0))
            if p['kind'] == 'tag': self.assertLessEqual(abs(p['turn'][2]), 12); self.assertEqual(len({at for at, _ in p['told']}), len(p['told']))

    def test_a_number_runs_to_its_value(self):
        self.assertEqual(lime.number_in(['sirf', '30', 'days']), 1); self.assertIsNone(lime.number_in(['koi', 'number', 'nahi']))
        e = edit(); line = e['lines'][0]; line['words'][-1] = ('30', *line['words'][-1][1:]); line['part'] = 'count'; line['key'] = len(line['words']) - 1; scene, _ = lime.build(e); numbers = [p for p in scene['pieces'] if p.get('count')]; self.assertEqual([p['count'][1] for p in numbers], [30])

    def test_blue_only_where_a_line_speaks_of_trouble(self):
        scene, clips = lime.build(edit()); bad = any(c['feel'] == 'bad' and c['part'] in ('poster', 'close') for c in clips); self.assertEqual(any(k == 'cobalt' for *_, k in scene['tint']), bad)

    def test_a_star_never_covers_words_nobody_could_read(self):
        scene, _ = lime.build(edit()); cuts = [0] + [k for k, _, hard in scene['keys'] if hard]
        for p in scene['pieces']:
            if p['kind'] == 'star': cut = p['start'] + .30; self.assertGreaterEqual(cut - max(c for c in cuts if c < cut - .01), 1.39)

    def test_every_piece_draws_and_makes_its_sound(self):
        import skia
        names = [p for p in lime.PARTS if p != 'count']; e = edit(**{text: {'part': names[n % len(names)], 'scene': True} for n, text in enumerate(LINES)}); scene, clips = lime.build(e); size = (180, 320); picture = np.full((320, 180, 3), 90, np.uint8); mask = np.zeros((320, 180), np.uint8); mask[90:, 60:130] = 255
        plate = skia.Image.fromarray(np.full((400, 270, 4), 90, np.uint8), colorType=skia.kRGBA_8888_ColorType)
        for c, line in zip(clips, e['lines']): self.assertGreater(space.frame(scene, line['words'][-1][2] - .02, .04, size, plate, picture, mask).max(), 120, c['part'])
        self.assertTrue({'pop', 'tick', 'draw'} <= {r for c in clips for _, r in c['small']})

    def test_the_style_is_drawn_in_the_room(self): self.assertTrue(reel.in_room({'style': 'lime'}))


if __name__ == '__main__': unittest.main()
