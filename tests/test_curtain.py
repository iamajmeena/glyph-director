"""Red Curtain in the 3D room: every word shown, off the face, inside the free part, upright, and the effects follow the meaning."""
import unittest
import numpy as np
from glyph_auto import amber, curtain, reel, space
from test_amber import LINES, edit

FACES = ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30))


class Curtain(unittest.TestCase):
    def test_every_word_is_shown_when_it_is_said(self):
        for face in (*FACES[:2], ()):
            for part in (None, *curtain.PARTS):
                e = edit(face, **({text: {'part': part, 'scene': True} for text in LINES} if part else {})); scene, clips = curtain.build(e); words = [p for p in scene['pieces'] if p['kind'] == 'word']
                self.assertEqual(sorted(' '.join(p['text'].lower() for p in words).split()), sorted(' '.join(LINES).split()), (face, part))
                for line in e['lines']:
                    for word, start, _ in line['words']: self.assertTrue(any(word in p['text'].lower().split() and p['start'] <= start + .001 < p['end'] for p in words), (part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in FACES:
            for touches in ({}, {'right': True}, {'left': True, 'right': True}):
                e = edit(face); scene, _ = curtain.build(e, lambda a, b: touches); self.assertEqual(curtain.faults(scene, e), [], (face, touches))

    def test_huge_words_fill_the_wall_and_stay_in_the_middle(self):
        from glyph_auto import amber
        scene, _ = curtain.build(edit(FACES[0], **{text: {'part': 'title', 'scene': n % 2 == 0} if n % 2 == 0 else {'part': 'under', 'scene': False} for n, text in enumerate(LINES)})); size = (900, 1600)
        for p in [p for p in scene['pieces'] if p['kind'] == 'word' and p['font'] == 'tall' and p['behind']]:
            for t in (p['start'] + .6, p['end'] - .1):
                view = space.view_at(scene['keys'], t); xs = []
                for outline, spot, k in space.letters_of(p)[0]:
                    m = space._flat(*space._matrix(p, spot, space.move('', 1, 0, 1), view, size), view, size); b = outline.getBounds(); xs += [m.mapXY(x, b.centerY()).x() / 900 for x in (b.left(), b.right())]
                self.assertLess(abs(min(xs) - (1 - max(xs))), .05, (p['text'], t)); self.assertGreater(max(xs) - min(xs), .82, p['text']); self.assertGreater(min(xs), 0)

    def test_nothing_is_tilted(self):
        for part in curtain.PARTS:
            scene, _ = curtain.build(edit(**{text: {'part': part, 'scene': True} for text in LINES}))
            for p in scene['pieces']: self.assertEqual(p.get('turn', (0, 0, 0)), (0, 0, 0), part)

    def test_effects_follow_the_meaning(self):
        scene, clips = curtain.build(edit()); cracked = {p['word']['text'] for p in scene['pieces'] if p['kind'] == 'cracks'}; self.assertEqual(cracked, {'DELETE'})
        for p in scene['pieces']:
            if p.get('chart'): self.assertTrue(any(c['feel'] == 'good' and c['part'] == 'rise' for c in clips))
        self.assertTrue(scene['bad']); self.assertLess(sum(b - a for a, b in scene['bad']), 8)

    def test_a_word_grows_taller_but_keeps_its_middle(self):
        p = {**space.word('REEL', 0, 5, (.5, 1, 0), .2, 'tall', tall=2), 'stretch': (0, 1, .5)}; high = space.cap('tall'); a, b = space.at_height(p, 0), space.at_height(p, 2)
        self.assertAlmostEqual(a['tall'], 1); self.assertAlmostEqual(b['tall'], 2); middle = lambda q: q['spot'][1] - q['size'] * q['tall'] * high / 2; self.assertAlmostEqual(middle(a), middle(b))

    def test_small_words_never_open_a_scene_alone_when_there_is_a_strong_one(self):
        _, clips = curtain.build(edit())
        for i, c in enumerate(clips):
            if i and c['opens'] and c['hero']: self.assertNotEqual(c['part'], 'chest')

    def test_every_piece_draws_and_the_lights_go_out(self):
        import skia
        names = list(curtain.PARTS); e = edit(**{text: {'part': names[n % len(names)], 'scene': True} for n, text in enumerate(LINES)}); scene, clips = curtain.build(e); size = (180, 320); picture = np.full((320, 180, 3), 90, np.uint8); mask = np.zeros((320, 180), np.uint8); mask[90:, 60:130] = 255
        plate = skia.Image.fromarray(np.full((400, 270, 4), 90, np.uint8), colorType=skia.kRGBA_8888_ColorType)
        for c, line in zip(clips, e['lines']): self.assertGreater(space.frame(scene, line['words'][-1][2] + .1 if c is not clips[-1] else line['words'][-1][2], .04, size, plate, picture, mask).max(), 120, c['part'])
        self.assertLess(space.frame(scene, scene['out'][1], .04, size, plate, picture, mask).mean(), 6)

    def test_the_pen_is_only_heard_for_handwriting(self):
        _, clips = curtain.build(edit(**{text: {'part': 'under', 'scene': True} for text in LINES})); roles = {r for c in clips for _, r in c['small']}; self.assertNotIn('write', roles); self.assertIn('tick', roles)

    def test_a_break_is_loud_and_a_rising_chart_rises(self):
        import tempfile
        from pathlib import Path
        from glyph_auto import sounds
        with tempfile.TemporaryDirectory() as folder:
            for names in [v[0] for v in (*sounds.ROLES.values(), *sounds.SMALL.values())] + list(sounds.MORE.values()) + [[l[0] for l in b] for b in sounds.BREAKS]:
                for name in names: path = Path(folder) / (name + '.wav'); path.parent.mkdir(parents=True, exist_ok=True); path.touch()
            scene, clips = curtain.build(edit()); picked = sounds.choose(clips, 25, folder); breaks = [p for p in picked if p['why'].startswith('crack')]
            self.assertGreaterEqual(len(breaks), 2); self.assertGreaterEqual(max(p['peak'] for p in breaks), .42)
            for p in picked:
                if p not in breaks and p['at'] < breaks[0]['at']: self.assertLessEqual(p['at'] + p['longest'], breaks[0]['at'] + .4)
            roles = {r for c in clips for _, r in c['small']}; self.assertIn('switch', roles)
            if any(p.get('chart') for p in scene['pieces']): self.assertTrue({'rise', 'good'} <= roles)

    def test_the_style_is_drawn_in_the_room(self): self.assertTrue(reel.in_room({'style': 'red'}) and reel.in_room({'style': 'amber'}))


if __name__ == '__main__': unittest.main()
