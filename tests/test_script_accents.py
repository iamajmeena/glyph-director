import unittest
from glyph_auto.textops import extract_accents


class ScriptAccents(unittest.TestCase):
    def test_star_words_become_accents(self):
        text, acc = extract_accents('this is the *secret* of *viral* reels')
        self.assertEqual(text, 'this is the secret of viral reels')
        self.assertEqual(acc, ['secret', 'viral'])

    def test_punctuation_after_star_kept_and_stray_stars_ignored(self):
        text, acc = extract_accents('wow *yes*! 2*3 equals six * done')
        self.assertEqual(acc, ['yes'])
        self.assertEqual(text, 'wow yes! 2*3 equals six * done')

    def test_no_script(self):
        self.assertEqual(extract_accents(''), ('', []))


if __name__ == '__main__':
    unittest.main()
