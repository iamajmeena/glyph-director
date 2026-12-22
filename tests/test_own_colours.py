"""The video keeps the colours it was filmed in; the light of a style comes only for a moment."""
import unittest
import numpy as np
from glyph_auto import mixing, reel, space
from test_amber import edit


class OwnColours(unittest.TestCase):
    def test_every_style_leaves_the_video_alone_most_of_the_time(self):
        for style in mixing.EDITS:
            look = getattr(reel, {'red': 'curtain'}.get(style, style), None)
            if not mixing.EDITS[style].get('room') or look is None or not hasattr(look, 'build'): continue
            scene = look.build({**edit(), 'style': style})[0]; self.assertTrue(scene['own'], style); self.assertTrue(all(b - a <= 2.41 for a, b in scene['lit']), style)
            self.assertTrue(all(b[0] - a[1] > 4 for a, b in zip(scene['lit'], scene['lit'][1:])), style)

    def test_the_full_light_only_when_asked(self):
        from glyph_auto import night
        self.assertFalse(night.build({**edit(), 'grade': 'style'})[0]['own'])

    def test_a_frame_shows_the_filmed_colours(self):
        from glyph_auto import ink, night, simple
        picture = np.zeros((160, 90, 3), np.uint8); picture[:] = (40, 120, 200); plate = space.picture_of(np.dstack([picture, np.full((160, 90), 255, np.uint8)]))
        for look in (ink, night, simple):
            scene = look.build(edit())[0]; scene['pieces'] = []; scene['lit'] = []; done = space.frame(scene, 1.0, 1 / 24, (90, 160), plate, picture, np.full((160, 90), 255, np.uint8)); r, g, b = done[80, 45]; self.assertTrue(abs(int(r) - 40) < 8 and abs(int(g) - 120) < 12 and abs(int(b) - 200) < 16, (look.__name__, done[80, 45]))


if __name__ == '__main__': unittest.main()
