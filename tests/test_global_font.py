"""28 Nov 2026: one global font for a preset family (owner request), measured and written into each preset copy."""
import re
import unittest
from glyph_auto.captions import CaptionError, Word
from glyph_auto.fonts import find_font
from glyph_auto.scene_comp import build, element_tools, lua_string
from glyph_auto.scenes import Options, plan_scenes, usable

CTX = {'fps': '30', 'timeline_start': 0, 'width': 1080, 'height': 1920, 'project_id': 'p', 'timeline_id': 't'}
WORDS = [Word(w, i * .4, i * .4 + .35) for i, w in enumerate(
    'dekho ye software free hai aur download karo abhi completely unlocked pro version milta hai'.split())]


def installed(family, style):
    try:
        find_font(family, style)
        return True
    except FileNotFoundError:
        return False


@unittest.skipUnless(installed('Montserrat', 'Black'), 'Montserrat Black not installed')
class GlobalFont(unittest.TestCase):
    def test_every_usable_style_takes_the_font(self):
        name = re.escape(lua_string('Montserrat'))
        for st in usable('portrait', False):
            styled = dict(st, font='Montserrat', font_style='Black', _font_override=['Montserrat', 'Black'])
            body, _ = element_tools({'style': styled, 'text': 'Glyph', 'size': .1, 'start': 0, 'offset': [0, 0]}, 1, 30)
            self.assertRegex(body, r'(?:Base)?Font = Input \{ Value = ' + name, st['id'])

    def test_plan_scope_and_default(self):
        all_ = plan_scenes(WORDS, CTX, Options(font_family='Montserrat', font_style='Black'))
        hero = plan_scenes(WORDS, CTX, Options(font_family='Montserrat', font_style='Black', font_scope='hero'))
        none = plan_scenes(WORDS, CTX, Options())
        count = lambda p: sum(bool(e['style'].get('_font_override')) for c in p['clips'] for e in c['scene']['elements'])
        total = sum(len(c['scene']['elements']) for c in all_['clips'])
        self.assertEqual(count(all_), total)
        self.assertLess(count(hero), total)
        self.assertEqual(count(none), 0)
        for clip in none['clips']:
            comp, _ = build(clip['scene'], 1080, 1920)
            self.assertNotIn(lua_string('Montserrat'), comp)

    def test_missing_font_is_a_clear_error(self):
        with self.assertRaises(CaptionError):
            plan_scenes(WORDS, CTX, Options(font_family='No Such Font GMA', font_style='Bold'))
        with self.assertRaises(CaptionError):
            plan_scenes(WORDS, CTX, Options(font_family='Montserrat', font_scope='sometimes'))


if __name__ == '__main__':
    unittest.main()
