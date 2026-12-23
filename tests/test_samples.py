"""The approved samples: a change is seen and named, no change is not."""
import json, tempfile, unittest
from pathlib import Path
import numpy as np
from glyph_auto import mixing, samples


def picture(x=100, colour=(240, 240, 240)):
    a = np.full((480, 270, 3), 40, np.uint8); a[200:260, x:x + 80] = colour; return a


class Samples(unittest.TestCase):
    def test_the_same_picture_is_the_same(self):
        rough = np.clip(picture().astype(int) + np.random.default_rng(1).integers(-6, 7, (480, 270, 3)), 0, 255).astype(np.uint8)
        self.assertLess(samples.share(picture(), rough), samples.ENOUGH)       # the grain of a saved picture is no change

    def test_a_moved_word_and_another_colour_are_seen(self):
        self.assertGreater(samples.share(picture(), picture(112)), samples.ENOUGH); self.assertGreater(samples.share(picture(), picture(colour=(240, 200, 60))), samples.ENOUGH)

    def test_what_moved_is_said(self):
        old = {'pieces': [['word', 'render', 1, 2, [.5, .4, 0], .2, 'bold']], 'sounds': [['Hit', 1.0, .4]]}; new = {'pieces': [['word', 'render', 1, 2, [.4, .4, 0], .2, 'bold']], 'sounds': [['Swoosh', 1.0, .4]]}
        text = ' '.join(samples.told(old, new)); self.assertIn('"render" place', text); self.assertIn('1 gone, 1 new', text); self.assertEqual(samples.told(old, old), []); self.assertEqual(samples.told(old, {**old, 'sounds': []}), [])

    def test_an_edit_file_brings_its_files(self):
        home = samples.HOME
        with tempfile.TemporaryDirectory() as folder:
            try:
                samples.HOME = Path(folder) / 'samples'; logo = Path(folder) / 'logo.png'; logo.write_bytes(b'x'); edit = samples.packed({'video': str(logo), 'lines': [{'pictures': [{'file': str(logo)}], 'text': 'and/or'}]}); logo.unlink()
                (samples.HOME / 'x').mkdir(); (samples.HOME / 'x/edit.json').write_text(json.dumps(edit)); back = samples.opened('x'); self.assertTrue(Path(back['video']).is_file()); self.assertEqual(back['lines'][0]['text'], 'and/or'); self.assertNotIn(folder, json.dumps(edit))
            finally: samples.HOME = home

    def test_every_style_has_a_sample(self):
        self.assertEqual(set(mixing.EDITS) | {'documentary'}, set(samples.kept()))
        for style in samples.kept(): self.assertGreaterEqual(len(samples._looks(style)), 10); self.assertTrue((samples.HOME / style / 'sheet.jpg').is_file())


if __name__ == '__main__': unittest.main()
