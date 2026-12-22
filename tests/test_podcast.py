"""Quiet Podcast in the 3D room."""
import unittest
import numpy as np
from glyph_auto import podcast, podcast_paint, space
from test_amber import LINES, edit

FACES = ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30))


def every(part): return {text: {'part': part, 'scene': True} for text in LINES}


def shown(scene):
    out = []
    for p in scene['pieces']:
        for q in p['told'] if p['kind'] == 'shot' else [p] if p['kind'] == 'word' else []: out += [(w, q['start'], q['end']) for w in q['text'].lower().split()]
    return out


class Podcast(unittest.TestCase):
    def test_every_word_is_shown_when_it_is_said(self):
        for face in (*FACES[:2], ()):
            for part in (None, *podcast.PARTS):
                e = edit(face, **(every(part) if part else {})); seen = shown(podcast.build(e)[0])
                self.assertEqual(sorted(w for w, *_ in seen), sorted(' '.join(LINES).lower().split()), (face, part))
                for line in e['lines']:
                    for word, start, _ in line['words']: self.assertTrue(any(word.lower() == w and a <= start + .001 and b > start for w, a, b in seen), (face, part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in FACES:
            for part in (None, *podcast.PARTS):
                e = edit(face, **(every(part) if part else {})); self.assertEqual(podcast.faults(podcast.build(e)[0], e), [], (face, part))

    def test_one_group_at_a_time_in_the_quiet_lines(self):
        words = sorted((p for p in podcast.build(edit(**every('single')))[0]['pieces'] if p['kind'] == 'word'), key=lambda p: p['start'])
        for a, b in zip(words, words[1:]):
            if abs(a['spot'][1] - b['spot'][1]) < .03: self.assertLessEqual(a['end'], b['start'] + .001)          # two rows may stand together, two sentences never on one spot
            self.assertGreaterEqual(a['end'] - a['start'], .25)

    def test_two_words_never_share_a_frame(self):
        words = [space.word('MMMM', 0, 1, (.5, .4, 0), .1, how='cut'), space.word('II', 1, 2, (.5, .4, 0), .1, how='cut')]; scene = dict(pieces=[{**w, 'behind': False} for w in words] + [dict(kind='smear', start=.9, end=2, spot=(.5, 5, 0), box=(.1, .1), behind=False, how='')], keys=[(0, (1, .5, .5), False)], rack=[], bad=[], flash=[], ratio=1, room=space.ROOM, focus=0)
        plate = space.picture_of(np.dstack([np.zeros((20, 20, 3), np.uint8), np.full((20, 20), 255, np.uint8)])); dark = np.zeros((200, 200, 3), np.uint8); draw = lambda t: space.frame(scene, t, 1 / 24, (200, 200), plate, dark, None).astype(int)
        self.assertLess(np.abs(draw(.985) - draw(.93)).mean(), .6); self.assertGreater(np.abs(draw(1.01) - draw(.93)).mean(), 2)

    def test_it_opens_loud_and_then_stays_calm(self):
        parts = [c['part'] for c in podcast.build(edit())[1]]; self.assertEqual(parts[0], 'stack'); loud = [n for n, p in enumerate(parts) if p in podcast.LOUD_PARTS]
        for a, b in zip(loud, loud[1:]): self.assertGreaterEqual(b - a, 3, parts)

    def test_one_pink_word_in_a_stack(self):
        scene, clips = podcast.build(edit(**every('stack')))
        for c, line in zip(clips, edit()['lines']):
            a, b = line['words'][0][1], line['words'][-1][1]; self.assertEqual(sum(p['kind'] == 'word' and p['fill'] == 'glass' and a - .001 <= p['start'] <= b + .001 for p in scene['pieces']), 1, c['text'])

    def test_colours_stay_as_filmed_but_brighter(self):
        for colour in ((120, 60, 30), (40, 90, 160)):
            picture = np.zeros((2, 2, 3), np.uint8); picture[:] = colour; done = podcast_paint.clear(picture)[0, 0]; self.assertGreater(done.sum(), sum(colour)); self.assertEqual(list(np.argsort(done)), list(np.argsort(colour)))
        grey = np.full((2, 2, 3), 90, np.uint8); done = podcast_paint.clear(grey)[0, 0]; self.assertLess(np.ptp(done), 1)

    def test_the_pink_word_is_pink_glass(self):
        import skia
        surface = skia.Surface(400, 400); surface.getCanvas().clear(skia.ColorBLACK); w = space.word('not', 0, 9, (.5, .5, 0), .4, font='black', fill='glass'); space.draw_word(surface.getCanvas(), w, 1, (1, .5, .5), (400, 400), 0); a = surface.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(int); a = a[a.sum(2) > 300]
        self.assertGreater(len(a), 1000); self.assertGreater((a[:, 0] - a[:, 1]).mean(), 90); self.assertGreater((a[:, 2] - a[:, 1]).mean(), 90); self.assertGreater(a[:, 1].std(), 20)


if __name__ == '__main__': unittest.main()
