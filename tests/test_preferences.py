import unittest
from glyph_auto.preferences import migrate,GUI_DEFAULTS,REVISION
from glyph_auto.textops import hinglish

class PreferencesTests(unittest.TestCase):
    def test_careful_default_migrates_to_recommended_preserving_roman(self):
        data=migrate({'_defaults_revision':1,'Language':'Hindi / Hinglish',
                      'Text letters':'Hinglish (all Roman letters)',
                      'Speech accuracy':'Slow, most careful (large-v3)'})
        self.assertEqual(data['Speech accuracy'],'Recommended (fast + auto re-check)')
        self.assertEqual(data['Text letters'],'Hinglish (all Roman letters)')
        self.assertEqual(data['Language'],'Hindi / Hinglish')
    def test_clean_and_legacy_defaults_match_owner(self):
        for saved in ({},{'Text letters':'Hindi + English words in English','Speech accuracy':'Fastest (small)'}):
            data=migrate(saved)
            for key in ('Language','Text letters','Speech accuracy'):
                self.assertEqual(data[key],GUI_DEFAULTS[key])
    def test_user_choices_after_migration_persist(self):
        data=migrate({'_defaults_revision':REVISION,'Language':'English','Speech accuracy':'Fastest (small)'})
        self.assertEqual(data['Language'],'English')
        self.assertEqual(data['Speech accuracy'],'Fastest (small)')
    def test_hindi_voice_text_is_roman_letters(self):
        result=hinglish('ये सॉफ्टवेयर डाउनलोड करो और वीडियो बनाओ')
        self.assertNotRegex(result,r'[\u0900-\u097f]')
        self.assertIn('software',result)
        self.assertIn('download',result)

    def test_second_auto_window_cannot_start_another_full_job(self):
        import tempfile
        from glyph_auto.runtime import resolve_lock
        with tempfile.TemporaryDirectory() as folder:
            with resolve_lock('automatic.lock',data=folder):
                with self.assertRaisesRegex(RuntimeError,'already running'):
                    with resolve_lock('automatic.lock',data=folder):pass
            with resolve_lock('automatic.lock',data=folder):pass
