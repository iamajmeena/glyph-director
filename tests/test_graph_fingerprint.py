import unittest
from glyph_auto.graph_fingerprint import fingerprint

class GraphFingerprintTests(unittest.TestCase):
    def test_map_order_and_host_reload_bookkeeping_are_not_authored_edits(self):
        a='Composition { CurrentID = 14, GlobalRange = {0,104}, Tools = { A = TextPlus { Inputs = { Text = Input { Value = "safe" }, Size = Input { Value = .1 } } }, GMA_Clear = Background { Inputs = { GlobalOut = Input { Value = 104 }, TopLeftAlpha = Input { Value = 0 } } } }, Prefs = { Comp = { Unsorted = { GlobalEnd = 104 } } } }'
        b='Composition { GlobalRange = {0,17999}, CurrentID = 27, Prefs = { Comp = { Unsorted = { GlobalEnd = 17999 } } }, Tools = { GMA_Clear = Background { Inputs = { TopLeftAlpha = Input { Value = 0 }, GlobalOut = Input { Value = 17999 } } }, A = TextPlus { Inputs = { Size = Input { Value = .1 }, Text = Input { Value = "safe" } } } } }'
        self.assertEqual(fingerprint(a), fingerprint(b))
        self.assertNotEqual(fingerprint(a), fingerprint(b.replace('"safe"', '"manual edit"')))
        self.assertNotEqual(fingerprint(a), fingerprint(b.replace('Value = .1', 'Value = .2')))
        self.assertNotEqual(fingerprint('X = Input { Value = {.1,.2} }'), fingerprint('X = Input { Value = {.2,.1} }'))
    def test_render_evaluated_preset_font_cache_does_not_block_editing(self):
        a='Font = Input { Expression = "E01_Text1.BaseFont" }'
        b='Font = Input { Value = "Roboto", Expression = "E01_Text1.BaseFont" }'
        self.assertEqual(fingerprint(a),fingerprint(b))
        self.assertNotEqual(fingerprint(a),fingerprint(a.replace('BaseFont','OtherFont')))
        self.assertNotEqual(fingerprint('Text = Input { Value = "one", Expression = "Node.BaseFont" }'),
                            fingerprint('Text = Input { Value = "two", Expression = "Node.BaseFont" }'))
        self.assertNotEqual(fingerprint('Font = Input { Value = "one" }'),fingerprint('Font = Input { Value = "two" }'))
    def test_resolve_generated_cache_path_is_not_a_user_edit(self):
        a='Map = { ["ResolveCaches:"] = "C:/cache/old/clip" }'
        self.assertEqual(fingerprint(a),fingerprint(a.replace('old/clip','new/clip')))
        self.assertNotEqual(fingerprint('File = Input { Value = "C:/old.mov" }'),fingerprint('File = Input { Value = "C:/new.mov" }'))
    def test_cache_label_inside_literal_caption_remains_significant(self):
        a='Text = Input { Value = "[\\\"ResolveCaches:\\\"] = \\\"one\\\"" }'
        self.assertNotEqual(fingerprint(a),fingerprint(a.replace('one','two')))
    def test_evaluated_numeric_cache_is_not_an_edit(self):
        self.assertEqual(fingerprint('X = Input { Expression = "time/32" }'),fingerprint('X = Input {\n Value = 0.9375, Expression = "time/32", }'))
    def test_expression_and_static_changes_are_edits(self):
        self.assertNotEqual(fingerprint('X = Input { Expression = "time/32" }'),fingerprint('X = Input { Expression = "time/64" }'))
        self.assertNotEqual(fingerprint('X = Input { Value = 1 }'),fingerprint('X = Input { Value = 2 }'))
    def test_text_and_group_name_changes_are_edits(self):
        self.assertNotEqual(fingerprint('A = TextPlus { Text = Input { Value = "two words" } }'),fingerprint('A = TextPlus { Text = Input { Value = "twowords" } }'))
        self.assertNotEqual(fingerprint('A = GroupOperator {}'),fingerprint('B = GroupOperator {}'))
    def test_cache_like_text_inside_user_string_stays_significant(self):
        a='Text = Input { Value = "Input { Value = 1, Expression = x }" }'
        self.assertNotEqual(fingerprint(a),fingerprint(a.replace('Value = 1','Value = 2')))
