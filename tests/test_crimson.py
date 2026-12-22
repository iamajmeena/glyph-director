"""Crimson Room in the 3D room."""
import unittest
import numpy as np
from glyph_auto import crimson, reel, space
from test_amber import LINES, edit

FACES = ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30))


def every(part): return {text: {'part': part, 'scene': True} for text in LINES}


def shown(scene):
    """[(word, first seen, gone)] over all kinds of pieces that carry words."""
    out = []
    for p in scene['pieces']:
        if p['kind'] == 'word': out += [(w, p['start'], p['end']) for w in p['text'].lower().split()]
        elif p['kind'] == 'page': out += [(w[0].lower(), w[1], p['end']) for w in p['words']]
        elif p['kind'] == 'meter': out += [(w[0].lower(), w[1], p['end']) for w in p['told']]
    return out


class Crimson(unittest.TestCase):
    def test_every_word_is_shown_when_it_is_said(self):
        for face in (*FACES[:2], ()):
            for part in (None, *crimson.PARTS):
                e = edit(face, **(every(part) if part else {})); scene, _ = crimson.build(e); seen = shown(scene)
                self.assertEqual(sorted(w for w, *_ in seen), sorted(' '.join(LINES).lower().split()), (face, part))
                for line in e['lines']:
                    for word, start, _ in line['words']: self.assertTrue(any(word.lower() == w and a <= start + .001 < b for w, a, b in seen), (face, part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in FACES:
            for touches in ({}, {'right': True}, {'left': True, 'right': True}):
                for part in (None, *crimson.PARTS):
                    e = edit(face, **(every(part) if part else {})); scene, _ = crimson.build(e, lambda a, b: touches); self.assertEqual(crimson.faults(scene, e), [], (face, touches, part))

    def test_the_tall_words_stand_straight_and_wide(self):
        scene, _ = crimson.build(edit(**every('tower')))
        for p in scene['pieces']:
            if p.get('font') == 'steel': self.assertEqual(p['turn'], (0, 0, 0)); self.assertTrue(p['behind'])

    def test_the_last_label_is_the_red_one_and_no_scene_is_only_labels(self):
        scene, clips = crimson.build(edit()); parts = [c['part'] for c in clips]
        for n, part in enumerate(parts):
            if part == 'labels': self.assertTrue({'tower', 'meter'} & set(parts[max(0, n - 1):n + 2]))
        for end in {p['end'] for p in scene['pieces'] if p['kind'] == 'slab'}: self.assertEqual(max((p for p in scene['pieces'] if p['kind'] == 'slab' and p['end'] == end), key=lambda p: p['start'])['fill'], crimson.BOX)

    def test_a_number_runs_on_the_glass_card(self):
        e = edit(); e['lines'][4]['words'][-1][0] = '₹48,250'; scene, clips = crimson.build(e); card = next(p for p in scene['pieces'] if p['kind'] == 'meter'); self.assertEqual((card['value'], card['before'], clips[4]['part']), (48250, '₹', 'meter'))

    def test_a_shield_only_for_good_news(self):
        scene, clips = crimson.build(edit()); good = [c for c in clips if c['feel'] == 'good' and c['part'] == 'tower']; self.assertEqual(len([p for p in scene['pieces'] if p['kind'] == 'shield']), len(good))

    def test_light_over_cuts_keeps_its_distance(self):
        scene, _ = crimson.build(edit()); at = sorted(scene['flash'] + scene['leak']); self.assertTrue(all(b - a > 3 for a, b in zip(at, at[1:]))); self.assertLessEqual(len(scene['leak']), 1)

    def test_the_room_is_red_and_he_keeps_his_colours(self):
        from glyph_auto import crimson_paint as c
        grey = np.full((4, 4, 3), 128, np.uint8); red = c.room(grey)[0, 0]; self.assertGreater(red[0], 5 * red[1]); self.assertLess(np.ptp(c.person(grey)[0, 0]), 12); self.assertLess(c.room(grey, 'bad', 1)[0, 0, 0], red[0])

    def test_every_piece_draws_and_makes_its_sound(self):
        import skia
        names = list(crimson.PARTS); e = edit(**{text: {'part': names[n % len(names)], 'scene': True} for n, text in enumerate(LINES)}); scene, clips = crimson.build(e); size = (180, 320); picture = np.full((320, 180, 3), 90, np.uint8); mask = np.zeros((320, 180), np.uint8); mask[80:, 50:130] = 255
        plate = skia.Image.fromarray(np.full((400, 270, 4), 90, np.uint8), colorType=skia.kRGBA_8888_ColorType)
        for t in (.04, .2): self.assertGreater(space.frame(scene, t, .04, size, plate, picture, mask).max(), 80)
        for c, line in zip(clips, e['lines']): self.assertGreater(space.frame(scene, line['words'][-1][2] - .02, .04, size, plate, picture, mask).max(), 120, c['part'])
        self.assertTrue({'spin', 'pop', 'pour'} <= {r for c in clips for _, r in c['small']})

    def test_three_pictures_become_a_fan_and_one_goes_into_the_glass(self):
        import tempfile, os
        from PIL import Image
        with tempfile.TemporaryDirectory() as folder:
            files = [os.path.join(folder, f'{n}.png') for n in range(3)]; [Image.new('RGB', (90, 160), (n * 60, 90, 20)).save(f) for n, f in enumerate(files)]
            e = edit(); e['lines'][1]['pictures'] = [{'file': f} for f in files]; e['lines'][6]['pictures'] = [{'file': files[0]}]; scene, _ = crimson.build(e); kinds = [p['kind'] for p in scene['pieces']]
            self.assertEqual((kinds.count('fan'), kinds.count('card')), (1, 0)); self.assertEqual(len([p for p in scene['pieces'] if p['kind'] == 'page' and p.get('file')]), 1)

    def test_the_style_is_drawn_in_the_room(self): self.assertTrue(reel.in_room({'style': 'crimson'}))


if __name__ == '__main__': unittest.main()
