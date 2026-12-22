"""7 Dec 2026 owner complaints: English words came out misspelled, and the same audio was transcribed again every run."""
import math, pathlib, struct, tempfile, unittest, wave

from glyph_auto.textops import hinglish, english_word


class EnglishLoanwords(unittest.TestCase):
    def test_owner_example_updated(self):
        self.assertEqual(hinglish('अपडेटेड'), 'updated')

    def test_common_reel_words(self):
        for dev, roman in {'क्लाइंट': 'client', 'इमोजी': 'emoji', 'फेवरिट': 'favourite', 'फॉलो': 'follow', 'शेयर': 'share',
                           'सेव्ड': 'saved', 'क्रिएटर्स': 'creators', 'डाउनलोडेड': 'downloaded', 'लाइक्स': 'likes',
                           'रेंडरिंग': 'rendering', 'सब्सक्राइब': 'subscribe', 'एडिटिंग': 'editing'}.items():
            self.assertEqual(hinglish(dev), roman, dev)

    def test_hindi_words_are_not_turned_into_english(self):
        for hindi in ('काम', 'सबसे', 'अपने', 'अंदर', 'कितना', 'आपको', 'इसके', 'जाएगा', 'लेकिन'):
            self.assertIsNone(english_word(hindi), hindi)


def _wav(path, header_tag):
    """One second of tone; header_tag changes a few bytes in a LIST chunk like Resolve's per-export metadata."""
    frames = b''.join(struct.pack('<h', int(8000 * math.sin(2 * math.pi * 220 * i / 16000))) for i in range(16000))
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(frames)
    data = bytearray(path.read_bytes())
    chunk = b'LIST' + struct.pack('<I', 12) + b'INFOISFT' + header_tag      # 4 changing bytes
    data[36:36] = chunk
    data[4:8] = struct.pack('<I', len(data) - 8)
    path.write_bytes(bytes(data))


class CacheIgnoresHeaderBytes(unittest.TestCase):
    def test_same_sound_different_header_is_a_cache_hit(self):
        from glyph_auto.transcription import transcribe, bundled_path
        if bundled_path('swift-hinglish') is None:
            self.skipTest('bundled Swift model not present in this checkout')
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            _wav(root / 'a.wav', b'AAAA'); _wav(root / 'b.wav', b'BBBB')
            self.assertNotEqual((root / 'a.wav').read_bytes(), (root / 'b.wav').read_bytes())
            first = transcribe(root / 'a.wav', 'swift-hinglish', cache_dir=root / 'cache')
            second = transcribe(root / 'b.wav', 'swift-hinglish', cache_dir=root / 'cache')
            self.assertFalse(first['transcription']['cache_hit'])
            self.assertTrue(second['transcription']['cache_hit'])


if __name__ == '__main__':
    unittest.main()
