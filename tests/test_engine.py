import json, tempfile, unittest, zipfile
from pathlib import Path
from fractions import Fraction
from glyph_auto.captions import *
from glyph_auto.fusion import composition, lua_string, build_drfx

SRT='1\n00:00:00,500 --> 00:00:02,000\nHello world\n\n2\n00:00:02,500 --> 00:00:04,000\nहर शब्द अपनी जगह\n'

class CaptionTests(unittest.TestCase):
    def test_bom_crlf_multiline(self):
        caps=parse_srt('\ufeff'+SRT.replace('Hello world','Hello\nworld').replace('\n','\r\n'))
        self.assertEqual(caps[0].text,'Hello\nworld'); self.assertEqual(caps[1].text,'हर शब्द अपनी जगह')
    def test_roundtrip_srt(self):
        caps=parse_srt(SRT); self.assertEqual(parse_srt(export_srt(caps)),caps)
    def test_empty(self): self.assertEqual(parse_srt(''),[])
    def test_invalid_timestamp(self):
        with self.assertRaises(CaptionError): parse_srt(SRT.replace('00:00:00,500','00:60:00,500'))
    def test_missing_body(self):
        with self.assertRaises(CaptionError): parse_srt('1\n00:00:00,000 --> 00:00:01,000')
    def test_overlap(self):
        with self.assertRaises(CaptionError): parse_srt(SRT.replace('00:00:02,500','00:00:01,500'))
    def test_negative(self):
        with self.assertRaises(CaptionError): validate([Caption('c',-1,2,'x')])
    def test_nan(self):
        with self.assertRaises(CaptionError): validate([Caption('c',0,float('nan'),'x')])
    def test_empty_text(self):
        with self.assertRaises(CaptionError): validate([Caption('c',0,1,' ')])
    def test_duplicate_id(self):
        with self.assertRaises(CaptionError): validate([Caption('c',0,1,'a'),Caption('c',2,3,'b')])
    def test_group_respects_pause_and_punctuation(self):
        caps=group_words([Word('Hello',0,.4),Word('world.',.4,.8),Word('Next',1.5,2)])
        self.assertEqual([c.text for c in caps],['Hello world.','Next'])
    def test_group_does_not_invent_missing_words(self):
        words=[Word('एक',0,.2),Word('छोटी',.2,.6),Word('कहानी',.6,1)]
        caps=group_words(words,max_words=2)
        self.assertEqual([w for c in caps for w in c.words],words)
    def test_group_rejects_overlap(self):
        with self.assertRaises(CaptionError): group_words([Word('a',0,1),Word('b',.5,1.2)])
    def test_word_caption_text_disagrees(self):
        with self.assertRaises(CaptionError): validate([Caption('c',0,1,'Edited',(Word('original',0,1),))])
    def test_json_unicode_roundtrip(self):
        caps=parse_srt(SRT); self.assertEqual(from_json(json.loads(json.dumps(to_json(caps)))),caps)
    def test_fractional_rates(self):
        self.assertEqual(fps_fraction('23.976'),Fraction(24000,1001)); self.assertEqual(frame_at(1001,'29.97'),30000)
    def test_round_half_up(self): self.assertEqual(frame_at(.5,25),13)
    def test_bad_fps(self):
        for rate in ('0','nan','1/0','300'):
            with self.subTest(rate=rate),self.assertRaises(CaptionError): fps_fraction(rate)
    def test_nonzero_start(self):
        p=plan(parse_srt(SRT),timeline_start=86400)
        self.assertEqual(p['clips'][0]['start_frame'],86412); self.assertEqual(p['clips'][0]['end_frame'],86448)
    def test_word_mode_requires_measured_timing(self):
        with self.assertRaises(CaptionError): plan(parse_srt(SRT),mode='word')
    def test_negative_offset_rejected(self):
        with self.assertRaises(CaptionError): plan(parse_srt(SRT),offset=-1)
    def test_subframe_caption_rejected(self):
        with self.assertRaises(CaptionError): plan([Caption('c',0,.001,'x')])
    def test_subframe_word_rejected(self):
        c=Caption('c',0,1,'a b',(Word('a',0,.001),Word('b',.1,1)))
        with self.assertRaises(CaptionError): plan([c],mode='word')
    def test_mix_seed_determinism_repeat_avoidance(self):
        caps=[Caption(str(i),i*2,i*2+1,'Readable phrase') for i in range(20)]
        a=plan(caps,seed=42); self.assertEqual(a,plan(caps,seed=42))
        s=[c['preset_id'] for c in a['clips']]; self.assertTrue(all(x!=y for x,y in zip(s,s[1:])))
        self.assertNotEqual(a['generation_id'],plan(caps,seed=43)['generation_id'])
    def test_all_excluded(self):
        with self.assertRaises(CaptionError): plan(parse_srt(SRT),exclusions=STYLES)
    def test_unknown_exclusion(self):
        with self.assertRaises(CaptionError): plan(parse_srt(SRT),exclusions=['unknown'])
    def test_invalid_json_schema(self):
        with self.assertRaises(CaptionError): from_json({'schema_version':9})

class FusionTests(unittest.TestCase):
    def test_escaping_utf8_and_untrusted_lua(self):
        s='हिंदी"\\\n os.execute("no")'
        encoded=lua_string(s)
        self.assertNotIn('os.execute',encoded); self.assertTrue(encoded.startswith('"\\'))
        decoded=bytes(int(x) for x in encoded[1:-1].split('\\')[1:]).decode()
        self.assertEqual(decoded,s)
    def test_all_styles_generate(self):
        for style in DIAGNOSTIC_STYLES:
            clip=plan(parse_srt(SRT),style=style)['clips'][0]
            self.assertIn('GMA_Motion = Transform',composition(clip))
    def test_hindi_word_mode_explicitly_guarded(self):
        c=group_words([Word('हर',0,.5),Word('शब्द',.5,1)])
        with self.assertRaises(CaptionError): composition(plan(c,mode='highlight')['clips'][0])
    def test_long_caption_rejects_overflow(self):
        clip=plan([Caption('c',0,8,'long '*100)],style='gma_clean')['clips'][0]
        with self.assertRaises(CaptionError): composition(clip)
    def test_drfx_namespace(self):
        with tempfile.TemporaryDirectory() as d:
            path=build_drfx(Path(d)/'GMA.drfx')
            with zipfile.ZipFile(path) as z:
                self.assertEqual(len(z.namelist()),5)
                self.assertTrue(all(n.startswith('Edit/Titles/Glyph Motions Auto/Glyph_') for n in z.namelist()))

if __name__=='__main__': unittest.main()
