"""Bold Headline in the 3D room."""
import tempfile
import unittest
from pathlib import Path
import numpy as np
from PIL import Image
from glyph_auto import headline, headline_paint, space
from test_amber import LINES, edit

FACES = ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30))


def every(part): return {text: {'part': part, 'scene': True} for text in LINES}


def words_of(scene): return [p for p in scene['pieces'] if p['kind'] == 'word']


class Headline(unittest.TestCase):
    def test_every_word_is_shown_when_it_is_said(self):
        plain = lambda text: [headline.plain(w) for w in text.split()]
        for face in (*FACES[:2], ()):
            for part in (None, *headline.PARTS):
                e = edit(face, **(every(part) if part else {})); seen = [(w, q['start'], q['end']) for q in words_of(headline.build(e)[0]) for w in plain(q['text'])]
                self.assertEqual(sorted(w for w, *_ in seen), sorted(plain(' '.join(LINES))), (face, part))
                for line in e['lines']:
                    for word, start, _ in line['words']: self.assertTrue(any(headline.plain(word) == w and a <= start + .001 and b > start for w, a, b in seen), (face, part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in FACES:
            for part in (None, *headline.PARTS):
                e = edit(face, **(every(part) if part else {})); self.assertEqual(headline.faults(headline.build(e)[0], e), [], (face, part))

    def test_small_rows_behind_are_never_hidden_by_his_head(self):
        for face in FACES:
            e = edit(face, **every('head')); scene = headline.build(e)[0]
            for p in words_of(scene):
                if p['fill'] != 'white': continue
                view = space.view_at(scene['keys'], p['start'] + .5); x, y = space.on_screen(p['spot'], view, scene['ratio']); half = space.width(p['text'], p['font'], p['track']) * p['size'] / 2 / space.unit(p['spot'][2], view); hx, hy = space.on_screen(((face[0] + face[2]) / 2, (face[1] + face[3]) / 2 * scene['ratio'], 0), view, scene['ratio'])
                beside = x - half > hx; above = y < hy; self.assertTrue(beside or above, (face, p['text']))

    def test_two_blocks_stand_together(self):
        e = edit(**{LINES[1]: {'part': 'chest', 'scene': True}, LINES[2]: {'part': 'double'}}); scene, clips = headline.build(e); second = e['lines'][2]['words'][0][1]; self.assertEqual([c['part'] for c in clips[1:3]], ['chest', 'double'])
        both = [p for p in words_of(scene) if p['start'] <= second + .05 < p['end']]; self.assertTrue(any(p['behind'] for p in both)); self.assertTrue(any(not p['behind'] for p in both))

    def test_grey_room_is_rare_and_he_keeps_his_colour(self):
        scene, _ = headline.build(edit(**{text: {'part': 'head', 'scene': True, 'feel': 'bad'} for text in LINES})); self.assertTrue(scene['bad'])
        for (_, b), (c, _) in zip(scene['bad'], scene['bad'][1:]): self.assertGreater(c - b, 8)
        blue = np.array([[[40, 120, 200]]], np.uint8); grey = headline_paint.room(blue, 'bad', 1)[0, 0]; self.assertLess(np.ptp(grey), 1); self.assertGreater(np.ptp(headline_paint.person(blue)[0, 0]), 60)

    def test_the_camera_goes_far_out_and_close(self):
        order = ('chest', 'head', 'single', 'close', 'hang'); e = edit(**{text: {'part': order[n % 5], 'scene': True} for n, text in enumerate(LINES)}); scene, clips = headline.build(e, lambda a, b: {'left': True, 'right': True}); zoom = {}
        for clip, (_, view, _) in zip(clips, scene['keys']): zoom.setdefault(clip['part'], []).append(view[0])
        self.assertGreater(min(zoom['close']), 1.4 * max(zoom['head'])); self.assertGreater(min(zoom['single']), max(zoom['head']) + .05)
        for clip, (at, _, hard) in list(zip(clips, scene['keys']))[1:]: self.assertEqual(hard, at in scene['flash'], clip['part'])          # it flies; only the white cut is hard

    def test_a_thing_hangs_behind_the_word(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / 'a.png'; Image.new('RGB', (900, 500), (90, 120, 200)).save(file); scene, clips = headline.build(edit(**{LINES[1]: {'pictures': [{'file': file.as_posix()}]}})); self.assertEqual(clips[1]['part'], 'hang'); self.assertIn(file.as_posix(), [str(p['file']) for p in scene['pieces'] if p['kind'] == 'hang']); self.assertFalse([p for p in scene['pieces'] if p['kind'] == 'card'])


if __name__ == '__main__': unittest.main()
