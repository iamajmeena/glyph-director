"""Amber Studio in the 3D room: every word shown, off the face, inside the free part of the frame, and it moves like the reel."""
import json, tempfile, unittest
from pathlib import Path
import numpy as np
from glyph_auto import amber, cards, space
from glyph_auto.meaning import feel, marks

LINES = ['to iska main', 'ek exact solution', 'aapko batata hoon', 'pichhli reel mein maine', 'timeline ko smooth', 'render cache delete kar diye', 'aur aapko', 'storage ki wajah se', 'aapki original file', 'yeh wahan par dikhega', 'agle hafte milte hain', 'bilkul free template']


def edit(face=(.40, .20, .67, .42), **wish):
    t, lines = .1, []
    for text in LINES:
        words = []
        for w in text.split(): words.append([w, round(t, 2), round(t + .25, 2)]); t += .3
        lines.append({'words': words, **wish.get(text, {})})
    return {'context': {'width': 1080, 'height': 1920, 'fps': '25', 'timeline_start': 0}, 'lines': lines, 'style': 'amber', 'track': [[i / 4, *face] for i in range(int(t * 4) + 4)] if face else []}


class Amber(unittest.TestCase):
    def test_every_word_is_shown_when_it_is_said(self):
        for face in ((.40, .20, .67, .42), (.36, .30, .62, .45), ()):
            for part in (None, *amber.PARTS):
                e = edit(face, **({text: {'part': part, 'scene': True} for text in LINES} if part else {})); scene, clips = amber.build(e); self.assertEqual(len(clips), len(LINES))
                shown = ' '.join(p['text'].lower() for p in scene['pieces'] if p['kind'] in ('word', 'plate')).split()
                self.assertEqual(sorted(shown), sorted(' '.join(LINES).split()), (face, part))
                for line in e['lines']:
                    for word, start, _ in line['words']: self.assertTrue(any(word in p['text'].lower().split() and p['start'] <= start + .001 for p in scene['pieces'] if p['kind'] in ('word', 'plate')), (part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30)):
            for touches in ({}, {'right': True}, {'left': True, 'right': True}):
                e = edit(face); scene, _ = amber.build(e, lambda a, b: touches); self.assertEqual(amber.faults(scene, e), [], (face, touches))

    def test_scenes_hold_several_texts_in_different_places(self):
        _, clips = amber.build(edit()); scenes = []
        for c in clips: scenes.append([]) if c['opens'] else None; scenes[-1].append(amber.PARTS[c['part']][0])
        self.assertTrue(any(len(z) > 1 for z in scenes)); self.assertTrue(all(len(set(z)) == len(z) for z in scenes)); self.assertGreaterEqual(len({c['part'] for c in clips}), 6)

    def test_bad_news_is_red_and_the_room_grey(self):
        scene, clips = amber.build(edit()); word = next(p for p in scene['pieces'] if p['kind'] == 'word' and p['text'] == 'DELETE'); self.assertEqual(word['fill'], 'red'); self.assertTrue(any(a <= word['start'] < b for a, b in scene['bad'])); self.assertLess(sum(b - a for a, b in scene['bad']), 8)
        self.assertEqual(feel(['render', 'cache', 'delete'])[0], 'bad'); self.assertLessEqual(sum(map(bool, marks([l.split() for l in LINES]))), 7)

    def test_the_camera_never_shows_where_an_arm_was_cut_off(self):
        scene, _ = amber.build(edit(), lambda a, b: {'left': True, 'right': True})
        for _, (zoom, x, y), _ in scene['keys']: self.assertGreaterEqual(x - .5 / zoom, -.001); self.assertLessEqual(x + .5 / zoom, 1.001)

    def test_letters_come_from_depth_and_turn(self):
        fly, still = space.move('fly', .05, 0, 1), space.move('fly', 1, 0, 1); self.assertGreater(fly[2], .1); self.assertGreater(fly[8], .01); self.assertLess(abs(still[2]), .001)
        self.assertGreater(abs(space.move('wave', .1, 0, 5)[4]), 15); self.assertIsNone(space.move('letters', .05, 4, 5)); self.assertGreater(space.move('flip', .02, 0, 1)[4], 40)
        near, far = (space.on_screen((1, 0, z), (1, .5, .5), 1)[0] for z in (.3, -.3)); self.assertGreater(near, far)                          # nearer things are larger
        for z in (-.2, .1): x, y = space.on_screen(space.in_world(.3, .7, z, (.8, .4, .9), 16 / 9), (.8, .4, .9), 16 / 9); self.assertAlmostEqual(x, .3); self.assertAlmostEqual(y, .7)

    def test_a_cut_is_never_mixed_with_the_shot_before(self):
        import skia
        scene = dict(pieces=[], keys=[(0, (1, .5, .5), False), (1, (1.5, .5, .5), True)], rack=[], bad=[], flash=[], room=space.ROOM, focus=0); picture = np.zeros((90, 90, 3), np.uint8); picture[:, 45:] = 255; picture[:, 80:] = 0
        plate = skia.Image.fromarray(np.full((90, 90, 4), 255, np.uint8), colorType=skia.kRGBA_8888_ColorType); a = space.frame(dict(scene), .98, .04, (90, 90), plate, picture, None); b = space.frame(dict(scene, keys=scene['keys'][:1]), .98, .04, (90, 90), plate, picture, None); self.assertLess(abs(a.astype(int) - b).mean(), 1)

    def test_every_piece_draws(self):
        import skia
        e = edit(**{text: {'part': part, 'scene': True} for text, part in zip(LINES, ('stack', 'hero', 'smile', 'halo', 'ribbon', 'wave', 'tilt', 'cone', 'pair', 'tiny', 'block', 'ellipse'))}); scene, clips = amber.build(e); size = (180, 320); picture = np.full((320, 180, 3), 90, np.uint8); mask = np.zeros((320, 180), np.uint8); mask[90:, 60:130] = 255
        plate = skia.Image.fromarray(np.full((400, 270, 4), 90, np.uint8), colorType=skia.kRGBA_8888_ColorType)
        for c, line in zip(clips, e['lines']):
            t = line['words'][-1][2] - .02; self.assertGreater(abs(space.frame(scene, t, .04, size, plate, picture, mask).astype(int) - 90).max(), 60, c['part'])

    def test_real_logo_and_screen_cards(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as folder:
            svg = Path(folder) / 'a.svg'; svg.write_text('<svg viewBox="0 0 24 24"><path d="M2 2h20v20H2z"/></svg>'); image = Image.open(cards.card(svg, Path(folder) / 'a.png')); self.assertEqual(image.getpixel((310, 270))[:3], (255, 255, 255)); self.assertEqual(image.getpixel((0, 0))[3], 0); image.close()
            Image.new('RGB', (400, 200), 'blue').save(Path(folder) / 's.png'); part = Image.open(cards.screen(Path(folder) / 's.png', (0, 0, .5, 1), Path(folder) / 'b.png')); self.assertEqual(part.size, (900, 900)); part.close()


if __name__ == '__main__': unittest.main()
