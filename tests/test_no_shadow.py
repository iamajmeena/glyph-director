"""The owner: no shadow behind words, not even a light one."""
import unittest
import numpy as np
from glyph_auto import space


class NoShadow(unittest.TestCase):
    def test_a_white_word_on_a_light_shirt_darkens_nothing(self):
        import skia
        for more in ({}, {'shade': .8}, {'lift': True}, {'how': 'soft', 'fill': 'veil'}, {'fill': 'orange'}):
            w = {**space.word('mm', 0, 9, (.5, .5, 0), .2, how='cut'), **more}; image = np.full((200, 200, 4), 205, np.uint8); image[..., 3] = 255
            canvas = skia.Surface(image).getCanvas(); space.draw_word(canvas, w, 2, (1, .5, .5), (200, 200), 0)
            grey = image[..., :3].max(-1); self.assertGreaterEqual(int(grey.min()), 203, more); self.assertGreater(int((image[..., :3] != 205).any(-1).sum()), 200, more)


if __name__ == '__main__': unittest.main()
