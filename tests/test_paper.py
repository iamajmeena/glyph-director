import tempfile, unittest
from pathlib import Path
import numpy as np
from PIL import Image
from glyph_auto import amber, mixing, paper, paper_paint, reel, space
from glyph_auto.captions import Word

TRACK = [[i / 4, .36, .20, .65, .41] for i in range(80)]


def edit(*lines, **more):
    out, t = [], 0
    for line in lines:
        text, extra = (line, {}) if isinstance(line, str) else line; words = [[w, round(t + .3 * i, 3), round(t + .3 * i + .28, 3)] for i, w in enumerate(text.split())]; t += .3 * len(words) + .05; out.append({'words': words, 'feel': '', **extra})
    return {'video': 'x.mp4', 'style': 'paper', 'context': {'width': 1080, 'height': 1920, 'fps': '24', 'timeline_start': 0, 'content_end': 480}, 'track': TRACK, 'face': TRACK[0][1:], 'lines': out, 'broll': [], 'camera': True, 'behind': True, **more}


class Paper(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(); self.addCleanup(folder.cleanup); self.folder = Path(folder.name)

    def photo(self, light=40):
        file = self.folder / f'{light}.jpg'; Image.new('RGB', (540, 960), (light,) * 3).save(file); return str(file)

    def sets(self, scene): return [p for p in scene['pieces'] if p['kind'] == 'set']

    def test_registered_with_every_part(self):
        self.assertTrue(mixing.EDITS['paper']['room']); self.assertEqual(set(paper_paint.SETS), {k for k, v in paper.PARTS.items() if v[0] == 'all'}); reel.check(edit('one two three'))

    def test_first_line_shows_the_face_and_scenes_follow(self):
        parts = paper.arrange([['we', 'made', 'this.']] * 12, [0] * 12, [''] * 12, [{} for _ in range(12)])
        self.assertIn(parts[0][0], ('talk', 'near')); self.assertTrue(any(p in paper_paint.SETS for p, _ in parts)); names = [p for p, new in parts if new and p in paper_paint.SETS]
        self.assertTrue(all(a != b for a, b in zip(names, names[1:])))

    def test_a_picture_gets_its_scene_and_keeps_to_its_sentence(self):
        e = edit('we did this work.', 'here is more talk', 'and more of it', ('see the oil field.', {'pictures': [{'file': self.photo(), 'photo': 1}], 'key': 2}), 'then something else.')
        scene, _ = paper.build(e); one, = [p for p in self.sets(scene) if p['set'] == 'photo']; said = ' '.join(w[0] for w in one['words'])
        self.assertTrue(one['files']); self.assertIn('oil', said); self.assertNotIn('else', said); self.assertEqual([w[0] for w in one['words'] if w[2]], ['oil'])

    def test_no_picture_never_leaves_an_empty_photo(self):
        scene, _ = paper.build(edit('hello to all', ('this is it', {'part': 'photo'}), 'and we go')); self.assertNotIn('photo', [p['set'] for p in self.sets(scene)])

    def test_trouble_is_red_and_only_there(self):
        scene, _ = paper.build(edit('we made this', 'and it works', ('you can not do this', {'feel': 'bad', 'key': 2}), 'so we talk')); self.assertEqual([p['bad'] for p in self.sets(scene)], [True])

    def test_shot_stays_inside_the_footage(self):
        scene, _ = paper.build(edit('we made this', 'and it works', 'so we talk')); ratio = 1920 / 1080
        for _, (zoom, x, y), _ in scene['keys']: self.assertGreaterEqual(x, .5 / zoom - 1e-6); self.assertLessEqual(x, 1 - .5 / zoom + 1e-6); self.assertGreaterEqual(y, .5 * ratio / zoom - 1e-6); self.assertLessEqual(y, ratio - .5 * ratio / zoom + 1e-6)

    def test_no_text_on_the_face(self):
        e = edit('we made this', 'and it works', 'so we talk a lot'); scene, _ = paper.build(e); self.assertEqual(paper.faults(scene, e), [])

    def test_words_stay_in_the_box(self):
        for text in ('BASICALLY AGAR AAPNE', 'ENTREPRENEUR', 'YOU WILL FIND SOMETHING LITERALLY NEW IN HERE'):
            words = [(w, 0, n == 0) for n, w in enumerate(text.split())]
            for w, x, y, em in paper_paint.lay(words, (.075, .3, .925, .7)): half = paper_paint.long(w[0]) * em / 2; self.assertGreater(x - half, .06, text); self.assertLess(x + half, .94, text); self.assertGreater(y - em, .22); self.assertLess(y, .72)

    def test_every_set_draws_words(self):
        import skia
        for name in paper_paint.SETS:
            piece = {'kind': 'set', 'set': name, 'start': 0, 'end': 3, 'words': [('ONE', 0, False), ('MAJOR', .1, True), ('THING', .2, False)], 'files': [self.photo()] if name == 'photo' else [], 'bad': False}; seen = []
            for words in (piece['words'], [(w[0], 9, w[2]) for w in piece['words']]):
                a = np.zeros((480, 270, 4), 'uint8'); canvas = skia.Surface(a); paper_paint.draw_set(canvas.getCanvas(), {**piece, 'words': words}, 1.5, None, (270, 480), 0); seen.append(a.astype(int))
            self.assertGreater((abs(seen[0] - seen[1]).max(-1) > 40).mean(), .01, name)

    def test_a_picture_scene_gets_a_deep_hit(self):
        from glyph_auto import sounds
        e = edit('we did this work.', 'here is more talk', ('see the oil field.', {'pictures': [{'file': self.photo(), 'photo': 1}], 'key': 2}), 'then something else.', ('it can not work.', {'feel': 'bad', 'key': 2})); _, clips = paper.build(e); roles = [r for _, r, _ in sounds.events(clips, 24)]
        self.assertIn('back', roles); self.assertIn('mood', roles)

    def test_texture_is_the_same_every_time(self):
        a = np.full((96, 54, 3), 120, 'uint8'); b = paper_paint.texture(a, 1.0); self.assertTrue((b == paper_paint.texture(a, 1.0)).all()); self.assertGreater(b.std(), 1); self.assertLess(abs(b.mean() - 120), 4)

    def test_numbers_are_put_back_together(self):
        words, strong = reel.whole_numbers([Word('$120', 0, .3), Word(',000', .3, .5), Word('in', .5, .7)], [1, 2, 0]); self.assertEqual([w.text for w in words], ['$120,000', 'in']); self.assertEqual((words[0].end, strong), (.5, [2, 0]))


if __name__ == '__main__': unittest.main()
