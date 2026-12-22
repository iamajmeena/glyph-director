"""Brush Punch in the 3D room."""
import unittest
import numpy as np
from glyph_auto import brush, brush_paint, reel, space
from test_amber import LINES, edit

FACES = ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30))


def every(part): return {text: {'part': part, 'scene': True} for text in LINES}


def shown(scene):
    pieces = [p for p in scene['pieces'] if p['kind'] == 'word'] + [w for p in scene['pieces'] if p['kind'] == 'shot' for w in p['told']]
    return [(w, p['start'], p['end']) for p in pieces for w in p['text'].lower().split()]


class Brush(unittest.TestCase):
    def test_every_word_that_says_something_is_shown_when_it_is_said(self):
        for face in (*FACES[:2], ()):
            for part in (None, *brush.PARTS):
                e = edit(face, **(every(part) if part else {})); seen = shown(brush.build(e)[0])
                for line in e['lines']:
                    for word, start, _ in line['words']:
                        if len(word) > 3 and word.lower() not in brush.QUIET: self.assertTrue(any(word.lower() == w and a <= start + .001 and b > start for w, a, b in seen), (face, part, word))

    def test_quiet_lines_show_all_their_words(self):
        e = edit(FACES[0], **every('quiet')); self.assertEqual(sorted(w for w, *_ in shown(brush.build(e)[0])), sorted(' '.join(LINES).lower().split()))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in FACES:
            for part in (None, *brush.PARTS):
                e = edit(face, **(every(part) if part else {})); self.assertEqual(brush.faults(brush.build(e)[0], e), [], (face, part))

    def test_captions_never_overlap_and_never_repeat_the_large_word(self):
        scene, _ = brush.build(edit()); small = sorted((p['start'], p['end'], p['text']) for p in scene['pieces'] if p['kind'] == 'word' and p['font'] == 'dm'); self.assertTrue(small)
        for a, b in zip(small, small[1:]): self.assertLessEqual(a[1], b[0] + .001, (a, b))
        for p in scene['pieces']:
            if p['kind'] == 'word' and p['font'] in ('cond', 'brush') and p['start'] > .5: self.assertFalse(any(a < p['end'] and b > p['start'] and p['text'].lower() in text.lower().split() for a, b, text in small), p['text'])

    def test_it_opens_loud_and_never_shouts_all_the_time(self):
        parts = [c['part'] for c in brush.build(edit())[1]]; self.assertIn(parts[0], brush.LOUD_PARTS); self.assertGreaterEqual(2 * parts.count('quiet'), len(parts) - 2)

    def test_the_opening_flickers(self):
        scene, _ = brush.build(edit()); kinds = [k for a, _, k in scene['blink'] if a < .2]; self.assertEqual(kinds, ['gone', 'white', 'gone', 'grey', 'gone']); self.assertTrue(any(p.get('instead') for p in scene['pieces']))

    def test_paper_tears_between_scenes_and_stays_apart(self):
        scene, _ = brush.build(edit()); at = sorted(p['at'] for p in scene['pieces'] if p['kind'] == 'tear'); self.assertTrue(all(b - a > .6 for a, b in zip(at, at[1:])))

    def test_the_paper_covers_the_cut_and_leaves(self):
        import skia
        def left(t):
            s = skia.Surface(90, 160); c = s.getCanvas(); c.clear(skia.ColorGREEN); brush_paint.draw_tear(c, dict(at=1, seed=3), t, None, (90, 160), 0); a = s.toarray(colorType=skia.kRGBA_8888_ColorType).astype(int); return ((a[..., 1] > 250) & (a[..., 0] < 5)).mean()
        self.assertEqual(left(.95), 0); self.assertLess(left(1.04), left(1.12)); self.assertEqual(left(1.2), 1)

    def test_the_room_gets_darker_and_loses_its_colour_on_bad_news(self):
        blue = np.zeros((4, 4, 3), np.uint8); blue[:] = (40, 90, 200); room, bad = brush_paint.room(blue)[0, 0], brush_paint.room(blue, 'bad', 1)[0, 0]; self.assertLess(room.max(), 200); self.assertLess(np.ptp(bad), .5 * np.ptp(room))

    def test_the_style_can_be_chosen(self): self.assertIn('brush', reel.mixing.EDITS)


if __name__ == '__main__': unittest.main()
