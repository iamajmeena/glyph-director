"""Blue Orbit in the 3D room, and logo plates and rims in the colours of every style."""
import os, tempfile, unittest
from pathlib import Path
import numpy as np
from PIL import Image
from glyph_auto import cards, mixing, orbit, reel, space
from test_amber import LINES, edit

FACES = ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30))


def every(part): return {text: {'part': part, 'scene': True} for text in LINES}


class Orbit(unittest.TestCase):
    def test_every_word_is_shown_when_it_is_said(self):
        for face in (*FACES[:2], ()):
            for part in (None, *orbit.PARTS):
                e = edit(face, **(every(part) if part else {})); scene, _ = orbit.build(e); words = [p for p in scene['pieces'] if p['kind'] == 'word']
                self.assertEqual(sorted(' '.join(p['text'] for p in words).split()), sorted(' '.join(LINES).lower().split()), (face, part))
                for line in e['lines']:
                    for word, start, _ in line['words']: self.assertTrue(any(word in p['text'].split() and p['start'] <= start + .001 < p['end'] for p in words), (face, part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in FACES:
            for touches in ({}, {'right': True}, {'left': True, 'right': True}):
                for part in (None, *orbit.PARTS):
                    e = edit(face, **(every(part) if part else {})); scene, _ = orbit.build(e, lambda a, b: touches); self.assertEqual(orbit.faults(scene, e), [], (face, touches, part))

    def test_the_large_word_fills_the_wall_and_stays_in_the_middle(self):
        scene, _ = orbit.build(edit(FACES[0], **every('wall'))); size = (900, 1600); large = [p for p in scene['pieces'] if p.get('grain')]; self.assertTrue(large)
        for p in large:
            t = min(p['start'] + .7, p['end'] - .02); view = space._pushed(scene, t, space.view_at(scene['keys'], t)); xs = []
            for outline, spot, k in space.letters_of(p)[0]:
                m = space._flat(*space._matrix(p, spot, space.move('', 1, 0, 1), view, size), view, size); b = outline.getBounds(); xs += [m.mapXY(x, b.centerY()).x() / 900 for x in (b.left(), b.right())]
            self.assertLess(abs(min(xs) - (1 - max(xs))), .06, p['text']); self.assertGreater(max(xs) - min(xs), .80, p['text']); self.assertGreater(min(xs), 0)

    def test_falling_words_never_cross_the_face(self):
        e = edit(FACES[0], **every('stairs')); scene, _ = orbit.build(e)
        for p in [p for p in scene['pieces'] if p['how'] == 'drop']:
            self.assertGreater(p['spot'][1] + space.move('drop', .03, 0, 1)[1] - p['size'] * space.cap(p['font']), .40 * 1.5, p['text'])

    def test_a_filler_is_never_the_largest_word(self):
        scene, clips = orbit.build(edit())
        for c in clips:
            if c['part'] == 'pair': self.assertGreater(len(c['text'].split()[-1]), 3)

    def test_every_piece_draws_and_makes_its_sound(self):
        import skia
        names = list(orbit.PARTS); e = edit(**{text: {'part': names[n % len(names)], 'scene': True} for n, text in enumerate(LINES)}); scene, clips = orbit.build(e); size = (180, 320); picture = np.full((320, 180, 3), 90, np.uint8); mask = np.zeros((320, 180), np.uint8); mask[90:, 60:130] = 255
        plate = skia.Image.fromarray(np.full((400, 270, 4), 90, np.uint8), colorType=skia.kRGBA_8888_ColorType)
        for c, line in zip(clips, e['lines']): self.assertGreater(space.frame(scene, line['words'][-1][2] - .02, .04, size, plate, picture, mask).max(), 120, c['part'])
        self.assertTrue({'spin', 'tick'} <= {r for c in clips for _, r in c['small']})

    def test_the_style_is_drawn_in_the_room(self): self.assertTrue(reel.in_room({'style': 'orbit'}))


class Colours(unittest.TestCase):
    def test_a_logo_wears_the_colours_of_the_style(self):
        with tempfile.TemporaryDirectory() as folder:
            svg = os.path.join(folder, 'a.svg'); Path(svg).write_text('<svg viewBox="0 0 24 24"><path d="M2 2h20v20H2z"/></svg>'); seen = {}
            for style in mixing.EDITS:
                e = {'style': style, 'lines': [{'words': [['timeline', 0, .5]], 'pictures': [{'logo': svg}]}]}; file = cards.dress(e)['lines'][0]['pictures'][0]['file']
                with Image.open(file) as image: seen[style] = image.getpixel((310, 40))[:3]
                accent = [int((mixing.EDITS[style]['accent'] or '#FFB52E')[i:i + 2], 16) for i in (1, 3, 5)]
                if max(accent) - min(accent) > 60: self.assertEqual(np.argmax(accent), np.argmax(seen[style]), style)
                os.remove(file)
            self.assertNotEqual(seen['red'], seen['neon']); self.assertNotEqual(seen['amber'], seen['orbit'])

    def test_a_screenshot_gets_a_rim_and_a_cut_out_does_not(self):
        with tempfile.TemporaryDirectory() as folder:
            a, b = os.path.join(folder, 'a.png'), os.path.join(folder, 'b.png'); Image.new('RGB', (200, 100), 'white').save(a); Image.new('RGBA', (200, 100)).save(b); self.assertTrue(cards.opaque(a)); self.assertFalse(cards.opaque(b))


if __name__ == '__main__': unittest.main()
