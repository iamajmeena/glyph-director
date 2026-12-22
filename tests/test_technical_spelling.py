import unittest
from glyph_auto.textops import hinglish,mixed
from glyph_auto.captions import Word


class TechnicalSpelling(unittest.TestCase):
    def test_owner_technical_repro_and_surrounding_hindi(self):
        self.assertEqual(hinglish('टेक्निकल'),'technical')
        self.assertEqual(hinglish('सा टेक्निकल है'),'sa technical hai')
        self.assertEqual(mixed('ये टेक्निकल है'),'ये technical है')

    def test_punctuation_and_original_english_are_preserved(self):
        self.assertEqual(hinglish('(टेक्निकल), technical!'),'(technical), technical!')
        self.assertEqual(hinglish('technical Premiere Pro'),'technical Premiere Pro')

    def test_roman_mode_converts_hindi_digits_and_sentence_marks(self):
        self.assertEqual(hinglish('१२३।'), '123.')
        self.assertEqual(hinglish('technical॥'), 'technical.')
        self.assertEqual(hinglish('हर वर्ड सही टाइम पर आएगा।'), 'har word sahi time par aayega.')

    def test_creator_terms_are_restored_without_romanising_hindi_to_english(self):
        self.assertEqual(hinglish('कीफ्रेम को टाइमलाइन पर रखो'),'keyframe ko timeline par rakho')
        self.assertEqual(hinglish('ग्राफिक्स कोडेक ट्रांसक्रिप्शन'),'graphics codec transcription')
