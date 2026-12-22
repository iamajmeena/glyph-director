"""Spotlight Noir in the 3D room."""
import unittest
import numpy as np
from glyph_auto import noir, noir_paint, reel, space
from test_amber import LINES, edit

FACES = ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30))


def every(part): return {text: {'part': part, 'scene': True} for text in LINES}


def shown(scene):
    out = []
    for p in scene['pieces']:
        if p['kind'] == 'word': out += [(w, p['start'], p['end']) for w in p['text'].lower().split()]
        elif p['kind'] == 'hung': out += [(w, q['start'], q['end']) for q in p['told'] for w in q['text'].lower().split()]
        elif p['kind'] == 'tape': out += [(w.lower(), a, p['end']) for w, a in p['told']]
    return out


class Noir(unittest.TestCase):
    def test_every_word_is_shown_when_it_is_said(self):
        for face in (*FACES[:2], ()):
            for part in (None, *noir.PARTS):
                e = edit(face, **(every(part) if part else {})); seen = shown(noir.build(e)[0])
                self.assertEqual(sorted(w for w, *_ in seen), sorted(' '.join(LINES).lower().split()), (face, part))
                for line in e['lines']:
                    for word, start, _ in line['words']: self.assertTrue(any(word.lower() == w and a <= start + .001 and b > start for w, a, b in seen), (face, part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in FACES:
            for part in (None, *noir.PARTS):
                e = edit(face, **(every(part) if part else {})); self.assertEqual(noir.faults(noir.build(e)[0], e), [], (face, part))

    def test_words_on_black_stay_inside_the_free_part(self):
        for part in noir.PAGES:
            e = edit(FACES[0], **every(part)); scene, _ = noir.build(e); size = (900, 1600)
            for page in (p for p in scene['pieces'] if p['kind'] == 'hung'):
                for w in page['told']:
                    for outline, spot, _ in space.letters_of(w)[0]:
                        m = space._flat(*space._matrix(w, spot, space.move('', 1, 0, 1), (1, .5, 8 / 9), size), (1, .5, 8 / 9), size); b = m.mapRect(outline.getBounds())
                        self.assertTrue(b.left() > .03 * 900 and b.right() < .93 * 900 and b.top() > .11 * 1600 and b.bottom() < .775 * 1600, (part, w['text'], b))

    def test_tapes_stay_inside_and_left_of_the_face(self):
        for face in FACES:
            e = edit(face, **every('tape')); scene, _ = noir.build(e); view = dict((k, v) for k, v, _ in scene['keys'])
            for p in (p for p in scene['pieces'] if p['kind'] == 'tape'):
                v = space.view_at(scene['keys'], p['start']); left = space.on_screen((p['spot'][0] - p['box'][0], p['spot'][1], p['spot'][2]), v, 16 / 9)[0]; self.assertGreater(left, .0, face)

    def test_no_picture_twice_in_a_row_and_he_comes_back_after_black(self):
        parts = [c['part'] for c in noir.build(edit())[1]]; self.assertEqual(parts[0], 'ring')
        for a, b in zip(parts, parts[1:]): self.assertFalse(a == b and a != 'plain', parts); self.assertFalse(a in noir.PAGES and b in noir.PAGES, parts)

    def test_the_star_waits_for_its_word(self):
        scene, _ = noir.build(edit(**every('star')))
        for p in scene['pieces']:
            if p['kind'] == 'hung': self.assertTrue(any(abs(w['start'] - .05 - p['hit']) < .001 for w in p['told']))

    def test_every_scene_on_black_is_heard_and_never_empty(self):
        import skia
        foot = skia.Image.fromarray(np.zeros((160, 90, 4), np.uint8), colorType=skia.kRGBA_8888_ColorType)
        for part in noir.PAGES:
            scene, clips = noir.build(edit(FACES[0], **every(part))); self.assertTrue(all(len(c['small']) > 1 for c in clips), part)
            if part == 'star':
                page = next(p for p in scene['pieces'] if p['kind'] == 'hung'); surface = skia.Surface(90, 160); noir_paint.draw_hung(surface.getCanvas(), page, page['start'] + .3, foot, (90, 160)); self.assertGreater((surface.toarray()[..., :3].max(2) > 200).mean(), .04)

    def test_the_room_goes_dark_and_grey(self):
        blue = np.zeros((4, 4, 3), np.uint8); blue[:] = (40, 90, 200); room = noir_paint.room(blue)[0, 0]; self.assertLess(room.max(), 60); self.assertGreater(noir_paint.person(blue)[0, 0].max(), 2 * room.max())

    def test_his_head_stands_inside_the_frame_and_the_poster(self):
        import skia
        picture = np.zeros((640, 360, 4), np.uint8); picture[..., 3] = 255; cx, cy, ry = .54, .30, .10; picture[int((cy - ry) * 640):int((cy + ry) * 640), int(.42 * 360):int(.66 * 360), 1] = 255; foot = skia.Image.fromarray(picture, colorType=skia.kRGBA_8888_ColorType)
        for box, near in (((.12, .30, .88, 1.32), .50), ((0, .39, 1, 1.14), .22)):
            surface = skia.Surface(360, 640); c = surface.getCanvas(); c.clear(skia.ColorBLACK); c.scale(360, 360); noir_paint._footage(c, foot, (cx, cy * 16 / 9, .12, ry * 16 / 9), box, near); green = np.argwhere(surface.toarray(colorType=skia.kRGBA_8888_ColorType)[..., 1] > 200) / 360
            self.assertGreater(green[:, 0].min(), box[1] + .02, box); self.assertLess(green[:, 0].max(), box[3] - .10, box)

    def test_every_full_screen_scene_can_be_drawn(self):
        import skia
        foot = skia.Image.fromarray(np.full((160, 90, 4), 200, np.uint8), colorType=skia.kRGBA_8888_ColorType)
        for part in noir.PAGES:
            scene, _ = noir.build(edit(FACES[0], **every(part))); page = next(p for p in scene['pieces'] if p['kind'] == 'hung'); surface = skia.Surface(90, 160); noir_paint.draw_hung(surface.getCanvas(), page, page['end'] - .05, foot, (90, 160)); self.assertGreater(surface.toarray()[..., :3].max(), 60, part)


if __name__ == '__main__': unittest.main()
