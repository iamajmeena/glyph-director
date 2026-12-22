"""Neon Wall in the 3D room: every word shown, off the face, inside the free part, upright, and red and black and white only where a line speaks of trouble."""
import unittest
import numpy as np
from glyph_auto import neon, reel, space
from test_amber import LINES, edit

FACES = ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30))


def every(part): return {text: {'part': part, 'scene': True} for text in LINES}


class Neon(unittest.TestCase):
    def test_every_word_is_shown_when_it_is_said(self):
        for face in (*FACES[:2], ()):
            for part in (None, *neon.PARTS):
                e = edit(face, **(every(part) if part else {})); scene, _ = neon.build(e); words = [p for p in scene['pieces'] if p['kind'] == 'word']
                for line in e['lines']:
                    for word, start, _ in line['words']: self.assertTrue(any(word in p['text'].lower().split() and p['start'] <= start + .001 < p['end'] for p in words), (face, part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in FACES:
            for touches in ({}, {'right': True}, {'left': True, 'right': True}):
                for part in (None, *neon.PARTS):
                    e = edit(face, **(every(part) if part else {})); scene, _ = neon.build(e, lambda a, b: touches); self.assertEqual(neon.faults(scene, e), [], (face, touches, part))

    def test_the_sign_fills_the_wall_and_stays_in_the_middle(self):
        scene, _ = neon.build(edit(FACES[0], **every('sign'))); size = (900, 1600); signs = [p for p in scene['pieces'] if p.get('grain')]; self.assertTrue(signs)
        for p in signs:
            for t in (p['start'] + .7, p['end'] - .1):
                if t >= p['end']: continue
                view = space.view_at(scene['keys'], t); xs = []
                for outline, spot, k in space.letters_of(p)[0]:
                    m = space._flat(*space._matrix(p, spot, space.move('', 1, 0, 1), view, size), view, size); b = outline.getBounds(); xs += [m.mapXY(x, b.centerY()).x() / 900 for x in (b.left(), b.right())]
                self.assertLess(abs(min(xs) - (1 - max(xs))), .05, (p['text'], t)); self.assertGreater(max(xs) - min(xs), .80, p['text']); self.assertGreater(min(xs), 0)

    def test_nothing_is_tilted_or_on_a_curve(self):
        for part in neon.PARTS:
            for p in neon.build(edit(**every(part)))[0]['pieces']: self.assertEqual(p.get('turn', (0, 0, 0)), (0, 0, 0), part); self.assertFalse(p.get('circle'), part)

    def test_red_and_no_colour_only_for_trouble(self):
        scene, clips = neon.build(edit()); keys = scene['keys']; bad = [(k[0], n[0]) for c, k, n in zip(clips, keys, [*keys[1:], (1e9,)]) if c['feel'] == 'bad']; self.assertTrue(bad)
        inside = lambda t: any(a - .5 <= t <= b + .1 for a, b in bad)
        for p in scene['pieces']:
            if p.get('hue') == neon.HOT: self.assertTrue(inside(p['start']), p['kind'])
        for a, _ in scene['bad']: self.assertTrue(inside(a))

    def test_nothing_of_a_scene_shows_before_its_cut(self):
        scene, _ = neon.build(edit()); cuts = [k[0] for k in scene['keys'] if k[2]]
        for p in scene['pieces']:
            if p['kind'] in ('bar', 'pixels'): self.assertFalse(any(p['start'] < c - .001 and p['end'] > c + .3 for c in cuts if c > .3), (p['kind'], p['start']))

    def test_only_one_typed_line_is_new_and_the_old_one_goes_up(self):
        scene, _ = neon.build(edit(**{text: {'part': 'type', 'scene': not n} for n, text in enumerate(LINES)})); bars = sorted((p['start'], p['end']) for p in scene['pieces'] if p['kind'] == 'bar')
        for (_, end), (start, _) in zip(bars, bars[1:]): self.assertLessEqual(end, start + .001)
        first = next(p for p in scene['pieces'] if p['kind'] == 'word'); self.assertTrue(first['pushed'])

    def test_every_piece_draws_and_makes_its_sound(self):
        import skia
        names = list(neon.PARTS); e = edit(**{text: {'part': names[n % len(names)], 'scene': True} for n, text in enumerate(LINES)}); scene, clips = neon.build(e); size = (180, 320); picture = np.full((320, 180, 3), 90, np.uint8); mask = np.zeros((320, 180), np.uint8); mask[90:, 60:130] = 255
        plate = skia.Image.fromarray(np.full((400, 270, 4), 90, np.uint8), colorType=skia.kRGBA_8888_ColorType)
        for c, line in zip(clips, e['lines']): self.assertGreater(space.frame(scene, line['words'][-1][2] - .02, .04, size, plate, picture, mask).max(), 120, c['part'])
        white = lambda t: (space.frame(scene, t, .04, size, plate, picture, mask) > 200).all(-1).mean(); self.assertGreater(white(.04), white(.08) + .08)          # he flashes as a white shape
        roles = {r for c in clips for _, r in c['small']}; self.assertTrue({'keys', 'click', 'pop', 'spin'} <= roles, roles)
        e = edit(**{LINES[0]: {'part': 'close', 'scene': True}, LINES[1]: {'part': 'sign', 'scene': True}}); self.assertIn('glitch', {r for c in neon.build(e)[1] for _, r in c['small']})

    def test_a_logo_gets_the_glass_bar(self):
        import tempfile, os
        from PIL import Image
        with tempfile.TemporaryDirectory() as folder:
            file = os.path.join(folder, 'logo.png'); Image.new('RGBA', (64, 64), 'orange').save(file); text = next(l for l in LINES if 'timeline' in l); e = edit(**{text: {'pictures': [{'file': file}]}}); scene, clips = neon.build(e)
            self.assertEqual([p['icon'] for p in scene['pieces'] if p['kind'] == 'pill' and p['icon']], [file]); self.assertFalse(any(p['kind'] == 'card' for p in scene['pieces'])); self.assertEqual(neon.faults(scene, e), [])

    def test_the_style_is_drawn_in_the_room(self): self.assertTrue(reel.in_room({'style': 'neon'}))


if __name__ == '__main__': unittest.main()
