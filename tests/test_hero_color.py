"""28 Nov 2026: one signature highlight colour (creator-caption grammar) tints only hero elements."""
import unittest
from glyph_auto.captions import CaptionError, Word
from glyph_auto.scene_comp import build
from glyph_auto.scenes import Options, plan_scenes

CTX = {'fps': '30', 'timeline_start': 0, 'width': 1080, 'height': 1920, 'project_id': 'p', 'timeline_id': 't'}
WORDS = [Word(w, i * .4, i * .4 + .35) for i, w in enumerate('this is the SECRET of every viral reel'.split())]


class HeroColour(unittest.TestCase):
    def test_only_heroes_are_tinted(self):
        plan = plan_scenes(WORDS, CTX, Options(hero_words=('SECRET',), hero_color='#FF6A1A'))
        heroes = [e for c in plan['clips'] for e in c['scene']['elements'] if e['hero']]
        normals = [e for c in plan['clips'] for e in c['scene']['elements'] if not e['hero']]
        self.assertTrue(heroes)
        self.assertTrue(all(e['tint'] == [1.0, round(0x6A / 255, 4), round(0x1A / 255, 4)] for e in heroes))
        self.assertFalse(any('tint' in e for e in normals))
        for clip in plan['clips']:
            comp, links = build(clip['scene'], 1080, 1920)
            tinted = [i for i, e in enumerate(clip['scene']['elements'], 1) if e.get('tint')]
            for i in tinted:
                self.assertIn(f'E{i:02d}_Tint = ColorGain', comp)
                self.assertIn(f'SourceOp = "E{i:02d}_Tint"', comp)
            self.assertEqual(len(links), len(clip['scene']['elements']))

    def test_preset_default_and_validation(self):
        plan = plan_scenes(WORDS, CTX, Options(hero_words=('SECRET',)))
        self.assertFalse(any('tint' in e for c in plan['clips'] for e in c['scene']['elements']))
        with self.assertRaises(CaptionError):
            plan_scenes(WORDS, CTX, Options(hero_color='orange'))


class KeyWordsOnly(unittest.TestCase):
    def test_only_highlight_lines_remain_with_same_timing(self):
        full = plan_scenes(WORDS, CTX, Options(hero_words=('SECRET',), layout='stack'))
        keys = plan_scenes(WORDS, CTX, Options(hero_words=('SECRET',), layout='stack', highlights_only=True))
        self.assertTrue(keys['clips'])
        self.assertLess(len(keys['clips']), len(full['clips']))
        self.assertTrue(all(any(e['hero'] for e in c['scene']['elements']) for c in keys['clips']))
        by_id = {c['caption_id']: c for c in full['clips']}
        for c in keys['clips']:
            self.assertEqual((c['start_frame'], c['end_frame']), (by_id[c['caption_id']]['start_frame'], by_id[c['caption_id']]['end_frame']))


if __name__ == '__main__':
    unittest.main()
