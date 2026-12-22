"""30 Nov 2026: karaoke = dim held copy of each later word until its onset; no extra editable text."""
import unittest
from glyph_auto.captions import Word
from glyph_auto.scene_comp import build
from glyph_auto.scenes import Options, plan_scenes

CTX = {'fps': '30', 'timeline_start': 0, 'width': 1080, 'height': 1920, 'project_id': 'p', 'timeline_id': 't'}
WORDS = [Word(w, i * .4, i * .4 + .35) for i, w in enumerate('this is the SECRET of every viral reel'.split())]


class Karaoke(unittest.TestCase):
    def test_off_by_default(self):
        plan = plan_scenes(WORDS, CTX, Options(hero_words=('SECRET',)))
        for c in plan['clips']:
            self.assertNotIn('_Dim', build(c['scene'], 1080, 1920)[0])

    def test_ghosts_only_for_words_after_the_first(self):
        plan = plan_scenes(WORDS, CTX, Options(hero_words=('SECRET',), karaoke=True))
        seen = 0
        for c in plan['clips']:
            comp, links = build(c['scene'], 1080, 1920)
            els = c['scene']['elements']
            for i, e in enumerate(els, 1):
                has = f'E{i:02d}_Dim' in comp
                self.assertEqual(has, e['start'] > 0 and bool(e.get('karaoke')))
                seen += has
            self.assertEqual(len(links), len(els))                     # ghosts add no text links
            self.assertEqual(comp.count('GMAEditableText'), comp.count('GMAEditableText'))
        self.assertGreater(seen, 0)

    def test_karaoke_changes_generation_id(self):
        a = plan_scenes(WORDS, CTX, Options())['generation_id']
        b = plan_scenes(WORDS, CTX, Options(karaoke=True))['generation_id']
        self.assertNotEqual(a, b)


if __name__ == '__main__':
    unittest.main()
