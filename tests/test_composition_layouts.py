import unittest
from unittest.mock import patch
from glyph_auto.scenes import Options,plan_scenes,lines_for,segment
from glyph_auto.scene_comp import build
from glyph_auto.library import style
from test_scenes import CTX,fake_available,words


class CompositionLayouts(unittest.TestCase):
    def setUp(self):
        p=patch('glyph_auto.library.available',side_effect=fake_available);p.start();self.addCleanup(p.stop)

    def test_balanced_line_counts_preserve_reading_order_and_hero_phrase(self):
        speech=words('Watch your own big ideas come alive today')
        for mode,count in [('two',2),('three',3),('four',4),('steps',7)]:
            rows=lines_for(speech,[3,4],mode)
            self.assertEqual(len(rows),count)
            self.assertEqual(sum(rows,[]),list(range(8)))
            self.assertTrue(any(3 in row and 4 in row for row in rows))
        self.assertEqual(lines_for(words('one'),[0,0],'four'),[[0]])

    def test_layouts_keep_exact_original_preset_fonts_and_graphs(self):
        speech=words('Watch your WORDS come alive')
        for mode in ('line','two','three','four','steps'):
            plan=plan_scenes(speech,CTX,Options(layout=mode,arrangement='staircase',normal_style='Glyph_Flow_WordByWord',
                  hero_styles=('Glyph_Whoop_BoldIdeas',)),single_scene=True,hero_text='WORDS')
            for clip in plan['clips']:
                for e in clip['scene']['elements']:
                    original=style(e['style']['id'])
                    self.assertEqual((e['style']['font'],e['style']['font_style']),(original['font'],original['font_style']))
                    self.assertNotIn('Font',e.get('flow_overrides',{}));self.assertNotIn('decoration',e)
                comp,_=build(clip['scene'],1080,1920)
                self.assertNotIn('GMA_ArtDirection',comp)
            self.assertEqual(' '.join(c['text'] for c in plan['clips']),'Watch your WORDS come alive')

    def test_multi_sentence_grouping_has_no_duplicate_or_lost_word(self):
        speech=words('One idea. Many ways. Your voice. Real motion. Your words. Keep going.')
        options=Options(layout='sentences',max_words=8)
        grouped=segment(speech,options)
        self.assertEqual([w for group in grouped for w in group],speech)
        self.assertTrue(all(len(group)<=8 for group in grouped))
        rows=lines_for(speech[:8],[4,5],'sentences')
        self.assertEqual(sum(rows,[]),list(range(8)))

    def test_alignment_changes_position_without_changing_speech_onsets(self):
        speech=words('Watch your WORDS come alive')
        make=lambda alignment:plan_scenes(speech,CTX,Options(layout='four',arrangement=alignment,
                 hero_styles=('Glyph_Whoop_BoldIdeas',)),single_scene=True,hero_text='WORDS')
        left,right=make('left'),make('right')
        clocks=lambda p:[(c['start_frame'],c['end_frame'],[e['start'] for e in c['scene']['elements']]) for c in p['clips']]
        self.assertEqual(clocks(left),clocks(right))
        self.assertNotEqual(left['generation_id'],right['generation_id'])
        self.assertLess(left['clips'][0]['scene']['elements'][0]['box_px'][0],right['clips'][0]['scene']['elements'][0]['box_px'][0])
