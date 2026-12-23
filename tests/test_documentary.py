"""Documentary: the picture follows the word, every scene draws in 16:9 and 9:16, every moving thing has a sound."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parents[1]))
from glyph_auto import documentary as d, documentary_paint as paint

LINES = [{'voice': 'a.wav', 'words': [['ek', 0, .3], ['tasveer', .4, .9], ['gayab', 1, 1.6]], 'gap': .5}, {'voice': 'a.wav', 'words': [['kisne', 0, .4], ['churai', .5, 1.2]]}]


def told(folder, scenes):
    dice = np.random.default_rng(1)
    for name, size in (('wide.jpg', (320, 200)), ('high.jpg', (200, 300))): Image.fromarray(dice.integers(60, 255, (size[1], size[0], 3), dtype=np.uint8)).resize(size).save(Path(folder) / name)
    cut = np.zeros((200, 160, 4), np.uint8); cut[40:, 40:120] = (200, 190, 180, 255); Image.fromarray(cut).save(Path(folder) / 'cut.png')
    file = Path(folder) / 'story.json'; file.write_text(json.dumps({'tail': 5, 'lines': LINES, 'scenes': scenes}), encoding='utf-8'); return d.story(file)


SCENES = [
    dict(kind='wall', start=0, photo='wide.jpg', thing='high.jpg', spot=[.4, .1, .6, .4], cam=[[0, [.5, .3, 1]], ['@0.2', [.5, .3, .8]]], gone='@0.2', hooks=[[.4, .1]], rings='@0.2+.1', title=dict(text='GAYAB', at='@0.2', till='@1.0')),
    dict(kind='table', start='@1.0', how='leak', sheets=[dict(file='high.jpg', x=0, y=0, wide=1, at='@1.0', marks=[[[.1, .1, .9, .2], '@1.1', .3]])], cam=[['@1.0', [0, 0, 1.8, .6]]], stamp=dict(text='CHORI', at='@1.1')),
    dict(kind='board', start='@1.end', how='ink', cards=[dict(file='high.jpg', x=-.5, y=0, wide=.7, name='A', ring='@1.end+.2'), dict(file='wide.jpg', x=.6, y=0, wide=.7, veil='@1.end+.6')], strings=[[0, 1, '@1.end+.2']], cam=[['@1.end', [0, 0, 2, .2]]]),
    dict(kind='reveal', start='@1.end+.8', how='cut', person='cut.png', name=['PEHLA', 'NAAM'], at=['@1.end+.8', '@1.end+.9']),
    dict(kind='glass', start='@1.end+1.1', picture='high.jpg', at='@1.end+1.1', cam=[['@1.end+1.1', [-.4]]]),
    dict(kind='panels', start='@1.end+1.4', file='wide.jpg', stops=[['@1.end+1.4', [0, 0, 1, 1]], ['@1.end+1.6', [.1, .1, .4, .5]]]),
    dict(kind='trunk', start='@1.end+1.7', picture='high.jpg', shut='@1.end+1.9', years=[['1911', '@1.end+1.7']]),
    dict(kind='photo', start='@1.end+2', file='wide.jpg', cam=[['@1.end+2', [.5, .3, 1]]]),
    dict(kind='close', start='@1.end+2.3', file='high.jpg', lines=[['ANT', '@1.end+2.4', 'red', 200]])]


class Documentary(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.folder = tempfile.TemporaryDirectory(); cls.e = told(cls.folder.name, SCENES)

    @classmethod
    def tearDownClass(cls): paint.image.cache_clear(); cls.folder.cleanup()

    def test_times_follow_the_words(self):
        e = self.e; self.assertAlmostEqual(e['scenes'][0]['gone'], .7 + 1.0); self.assertAlmostEqual(e['scenes'][1]['start'], .7 + 1.6 + .5); self.assertAlmostEqual(e['scenes'][0]['end'], e['scenes'][1]['start']); self.assertAlmostEqual(e['long'], .7 + 1.6 + .5 + 1.2 + 5)

    def test_every_scene_draws_wide_and_tall(self):
        for size in ((320, 180), (180, 320)):
            for p in self.e['scenes']:
                with self.subTest(kind=p['kind'], size=size): a = d.frame(self.e, round((p['start'] + .22) * d.FPS), size); self.assertEqual(a.shape, (size[1], size[0], 3)); self.assertGreater(a.std(), 6)

    def test_every_scene_brings_a_sound(self):
        sounds = d.heard_in(self.e)
        for p in self.e['scenes']: self.assertTrue(any(p['start'] - .1 <= c['at'] <= p['end'] for c in sounds), p['kind'])
        self.assertTrue(all(c['level'] <= .6 for c in sounds))

    def test_a_sheet_that_begins_behind_the_camera_stays(self):
        """The map vanished when its corner lay behind the camera."""
        eye = paint.Eye((3, 40, 3), (3, 46, 0), 640, 360, 2.0); m = eye.sheet((0, 0, 0), (1, 0, 0), (0, -1, 0)); (x, y), = eye.see([(3, 46, 0)])[0]; q = m.mapXY(3, -46); self.assertAlmostEqual(q.x(), x, delta=.5); self.assertAlmostEqual(q.y(), y, delta=.5)
        depth = m[6] * 3 + m[7] * -46 + m[8]; self.assertGreater(depth, 0)


if __name__ == '__main__': unittest.main()
