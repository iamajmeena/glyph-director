import re
import unittest
from unittest import mock

from glyph_auto.captions import Word
from glyph_auto import scenes, scene_comp, textops
from glyph_auto.glyph_presets import brace_end
from glyph_auto.library import style, catalog


def fake_cal(k=0.6, settle=12):
    m = {'ok': True, 'k_width': k, 'k_height': 0.55, 'offset': [0.0, -0.05], 'settle_frame': settle,
         'margin': [0.02, 0.02, 0.05, 0.05]}
    return {'ok': True, 'hindi_ok': True, 'portrait': m, 'portrait_hindi': m, 'landscape': m}


IDS = ('Glyph_Flow_WordByWord', 'Glyph_Shine_Caption', 'Glyph_Whoop_BoldIdeas', 'Glyph_Flow_SpringPop')


def fake_available(require_hindi=False):
    out = []
    for sid in IDS:
        st = style(sid)
        st['measured'] = fake_cal()
        out.append(st)
    return out


CTX = {'width': 1080, 'height': 1920, 'fps': '30', 'timeline_start': 108000, 'project_id': 'p', 'timeline_id': 't'}


def words(text, start=0.0, step=0.32):
    out = []
    for i, w in enumerate(text.split()):
        out.append(Word(w, start + i * step, start + i * step + step * 0.9))
    return out


class ScenePlanning(unittest.TestCase):
    def test_fixed_pixel_bounce_travel_is_reserved_after_text_shrinks(self):
        pool=fake_available()
        bounce=style('Glyph_Whoop_BoldIdeas');bounce['measured']=fake_cal()
        bounce['measured']['portrait']['motion_px']=[0,0,86,272]
        pool.append(bounce)
        with mock.patch('glyph_auto.library.available',return_value=pool):
            p=scenes.plan_scenes(words('download karo'),CTX,scenes.Options(hero_styles=('Glyph_Whoop_BoldIdeas',)))
        hero=next(e for e in p['clips'][0]['scene']['elements'] if e['hero'])
        x,y,w,h=hero['box_px']
        self.assertLessEqual(y+h+272,1536+1)   # inside the lower band (bottom 20% stays free)
    def test_failed_live_preset_has_real_glyph_fallback(self):
        pool=fake_available()
        bounce=style('Glyph_Bounce_Text');bounce['measured']=fake_cal();pool.append(bounce)
        with mock.patch('glyph_auto.library.available',return_value=pool):
            p=scenes.plan_scenes(words('download karo'),CTX,scenes.Options(hero_styles=('Glyph_Bounce_Text',)))
        hero=next(e for e in p['clips'][0]['scene']['elements'] if e['hero'])
        self.assertEqual(hero['style']['id'],'Glyph_Flow_SpringPop')
        self.assertEqual(hero['style']['runtime_fallback_for'],'Glyph_Bounce_Text')
    def test_last_scene_padding_cannot_extend_source_footage(self):
        ctx={**CTX,'content_end':CTX['timeline_start']+30}
        plan=scenes.plan_scenes(words('the best software'),ctx,scenes.Options())
        self.assertTrue(plan['clips'])
        self.assertLessEqual(plan['clips'][-1]['end_frame'],ctx['content_end'])

    def test_single_visible_row_centres_despite_asymmetric_entry_padding(self):
        available=fake_available()
        for st in available:
            st['measured']['portrait']['margin']=[.15,.01,.02,.02]
        with mock.patch('glyph_auto.library.available',return_value=available):
            plan=scenes.plan_scenes(words('software'),CTX,scenes.Options(layout='single'))
        x,y,w,h=plan['clips'][0]['scene']['elements'][0]['box_px']
        self.assertAlmostEqual(x+w/2,540,delta=2)   # frame centre, not the middle of the asymmetric safe zone
    def setUp(self):
        patcher = mock.patch('glyph_auto.library.available', side_effect=fake_available)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_hero_gets_its_own_line_in_reading_order(self):
        ws = words('the best video editing software')
        opts = scenes.Options(hero_words=('video', 'editing'))
        plan = scenes.plan_scenes(ws, CTX, opts)
        self.assertEqual({c['scene_id'] for c in plan['clips']}, {'scene_0001'})
        self.assertEqual([c['row'] for c in plan['clips']], [0, 1, 2], 'every text line is its own clip')
        elements = [e for c in plan['clips'] for e in c['scene']['elements']]
        self.assertEqual(' '.join(c['hero'] for c in plan['clips']).strip(), 'video editing')
        heroes = [e for e in elements if e['hero']]
        self.assertEqual([e['text'] for e in heroes], ['video editing'])
        tops = [e['box_px'][1] for e in elements]
        self.assertEqual(tops, sorted(tops), 'lines must stack top to bottom in reading order')

    def test_everything_inside_the_reel_safe_zone(self):
        ws = words('extraordinarily unbelievable transformation happening right now everyone') + \
             words('short one', start=4)
        plan = scenes.plan_scenes(ws, CTX, scenes.Options())
        for clip in plan['clips']:
            for e in clip['scene']['elements']:
                x, y, w, h = e['box_px']
                self.assertGreaterEqual(x, 40 - 1, e['text'])
                self.assertLessEqual(x + w, 940 + 1, e['text'])
                self.assertGreaterEqual(y, 960 - 1, e['text'])          # lower band: 50%..80% of the frame
                self.assertLessEqual(y + h, 1536 + 1, e['text'])

    def test_words_start_when_spoken_and_scenes_do_not_overlap(self):
        ws = words('first scene words here') + words('second part after pause', start=2.0)
        plan = scenes.plan_scenes(ws, CTX, scenes.Options())
        scene_ids = sorted({c['scene_id'] for c in plan['clips']})
        self.assertEqual(len(scene_ids), 2)
        a = [c for c in plan['clips'] if c['scene_id'] == scene_ids[0]]
        b = [c for c in plan['clips'] if c['scene_id'] == scene_ids[1]]
        self.assertLessEqual(max(c['end_frame'] for c in a), min(c['start_frame'] for c in b))
        for clip in a:   # a line clip starts when its first word is spoken
            self.assertEqual(min(e['start'] for e in clip['scene']['elements']), 0)
        self.assertEqual(min(c['start_frame'] for c in a), CTX['timeline_start'])

    def test_lines_have_equal_visible_gaps_and_sit_low(self):
        plan = scenes.plan_scenes(words('the best video editing software'), CTX,
                                  scenes.Options(hero_words=('video', 'editing')))
        rows = {}
        for c in plan['clips']:
            for e in c['scene']['elements']:
                rows.setdefault(c['row'], []).append(e['box_px'])
        # visible extent of each line = union of its words' ink boxes
        boxes = [[0, min(b[1] for b in rows[r]), 0, max(b[1] + b[3] for b in rows[r]) - min(b[1] for b in rows[r])]
                 for r in sorted(rows)]
        gaps = [boxes[i + 1][1] - (boxes[i][1] + boxes[i][3]) for i in range(len(boxes) - 1)]
        self.assertGreater(len(gaps), 1)
        self.assertLess(max(gaps) - min(gaps), 2.5, gaps)       # no line drifts up or down
        self.assertLessEqual(boxes[-1][1] + boxes[-1][3], 1536 + 1)
        self.assertGreater(boxes[0][1], 1920 * 0.5 - 1)          # whole block is in the lower half

    def test_middle_position_keeps_the_old_safe_zone(self):
        plan = scenes.plan_scenes(words('the best video editing software'), CTX, scenes.Options(position='middle'))
        for c in plan['clips']:
            for e in c['scene']['elements']:
                x, y, w, h = e['box_px']
                self.assertGreaterEqual(y, 255 - 1)
                self.assertLessEqual(y + h, 1295 + 1)

    def test_stop_words_never_hero(self):
        span = scenes.pick_hero(words('and the money is'), [0, 0, 0, 0], scenes.Options())
        self.assertEqual(span, [2, 2])

    def test_loud_word_wins(self):
        span = scenes.pick_hero(words('this camera changes everything'), [0, 2.5, 0, 0], scenes.Options())
        self.assertEqual(span[0], 1)


class SceneComposition(unittest.TestCase):
    def test_native_inspector_publishes_the_real_text_driver(self):
        st=style('Glyph_Shine_Caption')
        graph,links=scene_comp.build({'length':30,'inspector_controls':True,'elements':[
            {'style':st,'text':'software','size':.1,'start':0,'offset':(0,0)}]},1080,1920)
        self.assertIn('GMA_Motion = MacroOperator',graph)
        self.assertRegex(graph,r'GMAEditableText = InstanceInput \{ SourceOp = "E01_ShineFollow", Source = "Text"')
        self.assertIn('Source = "GMAEditableText"',graph)
        self.assertEqual(brace_end(graph,0),len(graph.rstrip()))
    def test_every_word_preset_builds_with_unique_renamed_tools(self):
        for e in catalog():
            if e['excluded'] or e['kind'] != 'word':
                continue
            st = style(e['id'])
            body, group = scene_comp.element_tools({'style': st, 'text': 'हर शब्द "quote"', 'size': 0.1, 'start': 0}, 3, 40)
            defs = set(re.findall(r'(?m)^\s*(E03_\w+) = [\w.]+ \{', body))
            refs = set(re.findall(r'SourceOp = "(\w+)"', body))
            self.assertTrue(refs <= defs, (e['id'], refs - defs))
            self.assertIn(group, defs)
            self.assertNotRegex(body, r'E03_\w+\.FrameFormat', e['id'])

    def test_scene_comp_is_one_balanced_table(self):
        els = [{'style': style(s), 'text': t, 'size': 0.1, 'start': i * 5, 'offset': (0, 0)}
               for i, (s, t) in enumerate([('Glyph_Shine_Caption', 'a'), ('Glyph_Shine_Caption', 'b'), ('Glyph_Flow_SpringPop', 'c')])]
        comp, links = scene_comp.build({'length': 30, 'elements': els}, 1080, 1920)
        self.assertEqual(brace_end(comp, 0), len(comp.rstrip()))
        self.assertEqual(len(links), 3)
        self.assertIn('Fuse.GlyphFlowAuto', comp)
        self.assertNotIn('Fuse.GlyphFlow {', comp)


class TextOps(unittest.TestCase):
    def test_hinglish_romanisation(self):
        self.assertEqual(textops.romanize('करते हैं अपना'), 'karte hain apna')
        self.assertEqual(textops.romanize('ये बनाया'), 'ye banaya')
        self.assertEqual(textops.romanize('mixed English शब्द'), 'mixed English shabd')

    def test_script_alignment_keeps_script_spelling_and_speech_timing(self):
        asr = [Word(t, i * 0.4, i * 0.4 + 0.35) for i, t in enumerate('ब्रिमेर प्रोया आंट इफेक्ट्स यूज करते'.split())]
        out, report = textops.align_script('Premiere Pro ke effects use karte', asr)
        self.assertEqual([w.text for w in out], 'Premiere Pro ke effects use karte'.split())
        self.assertAlmostEqual(out[0].start, 0.0)
        self.assertAlmostEqual(out[-1].start, 2.0)
        self.assertTrue(all(a.end <= b.start + 1e-9 for a, b in zip(out, out[1:])))


if __name__ == '__main__':
    unittest.main()
