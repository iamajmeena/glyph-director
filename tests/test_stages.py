"""The four stage styles: White Studio, Black Spotlight, Blue Card, Amber Glow. One film for the whole reel."""
import unittest
import numpy as np
from glyph_auto import amberglow, blue, mixing, reel, space, spot, stages, studio
from test_amber import LINES, edit

LOOKS = {'studio': studio, 'spot': spot, 'blue': blue, 'amberglow': amberglow}; FACES = ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30), (.35, .42, .65, .61))


def every(part): return {text: {'part': part, 'scene': True} for text in LINES}
def film_of(look, e): scene, clips = look.build(e); return scene, scene['pieces'][0], clips


class Stages(unittest.TestCase):
    def test_every_word_is_there_when_it_is_said(self):
        for name, look in LOOKS.items():
            for face in (*FACES[:2], ()):
                for part in (None, *look.PARTS):
                    e = edit(face, **(every(part) if part else {})); film = film_of(look, e)[1]
                    for line in e['lines']:
                        for word, start, _ in line['words']: self.assertTrue(any(t.lower() == word.lower() and a <= start + .001 and b > start for t, a, b in film['said']), (name, face, part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for name, look in LOOKS.items():
            for face in FACES:
                for part in (None, *look.PARTS): e = edit(face, **(every(part) if part else {})); scene, _, _ = film_of(look, e); self.assertEqual(stages.faults(scene, e), [], (name, face, part))

    def test_his_room_is_never_moved(self):
        """While his own room is seen he stands exactly where he was filmed, never smaller."""
        for name, look in LOOKS.items():
            _, film, _ = film_of(look, edit(FACES[0]))
            for t in np.arange(0, film['until'], .02):
                where = stages.place(film, t); self.assertGreaterEqual(where[2], 1)
                if not any(a <= t < b for a, b in film['white']): self.assertTrue(all(abs(v - g) < .001 for v, g in zip(where, (0, 0, 1, 0))), (name, t, where))

    def test_the_background_hardly_ever_changes(self):
        """His own room for nearly the whole reel: another background at most twice in a short reel, and never for long."""
        for name, look in LOOKS.items():
            _, film, clips = film_of(look, edit(FACES[0])); self.assertIn('room', [c['part'] for c in clips]); self.assertLessEqual(len(film['white']), 2, name); shown = np.arange(film['begin'], film['until'], .05); self.assertLess(np.mean([any(a <= t < b for a, b in film['white']) for t in shown]), .35, name)

    def test_everything_that_moves_is_heard(self):
        for name, look in LOOKS.items():
            _, film, clips = film_of(look, edit(FACES[0])); self.assertTrue(film['beats'], name); self.assertTrue(sum(len(c['small']) for c in clips) >= len(clips), name)

    def test_every_picture_draws(self):
        import skia
        size = (180, 320); picture = np.full((320, 180, 3), 90, np.uint8); mask = np.zeros((320, 180), np.uint8); mask[60:, 60:130] = 255; plate = skia.Image.fromarray(np.full((400, 270, 4), 90, np.uint8), colorType=skia.kRGBA_8888_ColorType)
        for name, look in LOOKS.items():
            for part in ('room', *look.PARTS):
                e = edit(FACES[0], **every(part)); scene, _, _ = film_of(look, e)
                for t in ([l['words'][0][1] + .5 for l in e['lines']] if part == 'room' else (.2, .9, 1.3)): self.assertGreater(abs(space.frame(scene, t, .04, size, plate, picture, mask).astype(int) - 90).max(), 60, (name, part))

    def test_known_to_the_reel_maker(self):
        from unittest import mock
        with mock.patch('glyph_auto.room_video.study', return_value=lambda a, b: {}):
            for name in LOOKS: self.assertIn(name, mixing.EDITS); scene, clips = reel.scene_of({**edit(FACES[0]), 'style': name, 'video': ''}); self.assertEqual(scene['pieces'][0]['style'], name)


if __name__ == '__main__': unittest.main()
