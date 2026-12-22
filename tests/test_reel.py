import json, tempfile, unittest
from pathlib import Path
from unittest import mock
import numpy as np
from glyph_auto import mixing, own_video, reel, reel_ui
from glyph_auto.captions import CaptionError
from glyph_auto.textops import hinglish

FACE = [.45, .24, .69, .43]
def words(text, at=0): return [[w, round(at + i * .3, 3), round(at + i * .3 + .28, 3)] for i, w in enumerate(text.split())]
def edit(**more):
    return {'video': 'x.mp4', 'style': 'red', 'start': 0, 'context': {'width': 1080, 'height': 1920, 'fps': '24', 'timeline_start': 0, 'content_end': 240}, 'face': FACE,
            'lines': [{'words': words('yeh timeline hai'), 'key': 1, 'place': 'behind'}, {'words': words('render cache delete karo', 1), 'key': 2, 'place': 'low', 'shape': 'ArcUnder', 'shot': 'rise'}], **more}


class EditFile(unittest.TestCase):
    def test_the_lines_of_the_file_are_followed(self):
        clips = reel.clips_of(edit())
        big = [c for c in clips if c['scene'].get('behind')]
        self.assertEqual([c['text'].lower() for c in big], ['timeline'])
        last = clips[-1]; self.assertEqual((last['shape'], last['place'], last['shot']), ('ArcUnder', 'low', 'rise'))
        element = last['scene']['elements'][0]; self.assertEqual(element['text'].split()[element['hero_index']], 'delete')

    def test_every_style_draws_the_same_words(self):
        for key in mixing.EDITS:
            text = ' '.join(c['text'] for c in reel.clips_of(edit(), key, True)).lower().split()
            self.assertEqual(sorted(text), sorted('yeh timeline hai render cache delete karo'.split()), key)

    def test_mistakes_are_named(self):
        for change, said in (({'style': 'x'}, 'style'), ({'lines': [{'words': words('a b'), 'key': 5}]}, 'key'), ({'lines': [{'words': words('a'), 'place': 'moon'}]}, 'place'),
                             ({'lines': [{'words': [['a', 2, 1]]}]}, 'Line 1'), ({'broll': [{'file': 'none.mp4', 'from': 0, 'to': 1}]}, 'B-roll')):
            with self.assertRaises(CaptionError) as problem: reel.check(edit(**change))
            self.assertIn(said, str(problem.exception))
        reel.check(edit())


class Layers(unittest.TestCase):
    def test_the_speaker_stands_before_the_word(self):
        size = (8, 8); base = np.full((8, 8, 3), 100, np.uint8); word = np.full((8, 8, 4), 255, np.uint8); mask = np.zeros((8, 8), np.uint8); mask[:, :4] = 255
        layer = lambda behind: [(0, 0, word, own_video.camera.WIDE, {'scene': {'behind': behind}})]
        seen = own_video.stack(base, layer(True), (mask, .5), 0, own_video.camera.WIDE, size)
        self.assertTrue((seen[:, :4] == 100).all()); self.assertTrue((seen[:, 4:] >= 254).all())
        self.assertTrue((own_video.stack(base, layer(False), (mask, 0), 0, own_video.camera.WIDE, size) >= 254).all())

    def test_a_picture_pops_in_and_stays_in_the_frame(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / 'a.png'; Image.new('RGBA', (40, 20), (255, 0, 0, 255)).save(file); pictures = {}
            own_video.place_picture({'file': str(file), 'x': .95, 'y': .5, 'size': .5, 'turn': 0, 'behind': False, 'start': 2, 'end': 20, 'camera': (1, 0, 0)}, pictures, range(24), (100, 100), 24.0)
        self.assertEqual(sorted(pictures), list(range(2, 20)))
        x, y, picture, *_ = pictures[15][0]; self.assertLessEqual(x + picture.shape[1], 100); self.assertGreater(picture.shape[1], 20)

    def test_few_cores_while_resolve_is_open(self):
        with mock.patch.dict('os.environ', {'GLYPH_CORES': ''}), mock.patch('os.cpu_count', return_value=16):
            with mock.patch.object(own_video, 'resolve_open', return_value=True): self.assertEqual(own_video.helpers(), 3)
            with mock.patch.object(own_video, 'resolve_open', return_value=False): self.assertEqual(own_video.helpers(), 12)


class Files(unittest.TestCase):
    def test_nothing_is_written_over(self):
        with tempfile.TemporaryDirectory() as folder:
            first = Path(folder) / 'a.mp4'; self.assertEqual(reel_ui.free_name(first), first); first.touch()
            second = reel_ui.free_name(first); self.assertEqual(second.name, 'a (2).mp4'); second.touch(); self.assertEqual(reel_ui.free_name(first).name, 'a (3).mp4')

    def test_a_whole_reel_needs_a_licence_and_a_sample_does_not(self):
        from glyph_auto import licensing
        with mock.patch.object(licensing, 'require_entitlement', side_effect=licensing.LicenseError('no')) as gate, mock.patch.object(reel, 'plan', return_value=edit()), mock.patch.object(reel, 'render', side_effect=lambda e, t, *a: t):
            with self.assertRaises(licensing.LicenseError): reel_ui.edit_file('C:/x/a.mp4', ['red'], 'hi', True, print, lambda: False)
            self.assertEqual(len(reel_ui.edit_file('C:/x/a.mp4', ['red', 'gold'], 'hi', False, print, lambda: False)), 2); self.assertEqual(gate.call_count, 1)


class Spelling(unittest.TestCase):
    def test_everyday_hinglish(self):
        for hindi, roman in (('नहीं', 'nahi'), ('स्कूल', 'school'), ('लोगों', 'logon'), ('काम', 'kaam'), ('पहले', 'pehle'), ('बड़ा', 'bada'), ('क्योंकि', 'kyunki')): self.assertEqual(hinglish(hindi), roman)


class FirstTime(unittest.TestCase):
    def test_a_style_is_found_by_its_name(self):
        from glyph_auto.captions import CaptionError
        for said in ('night', 'Night Signal', 'night-signal', 'nigt signal'): self.assertEqual(reel.style_id(said), 'night')
        with self.assertRaisesRegex(CaptionError, 'Night Signal'): reel.style_id('hollywood')


if __name__ == '__main__': unittest.main()
