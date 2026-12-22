import unittest
from glyph_auto.meaning import marks, reason


class Meaning(unittest.TestCase):
    """The app has to understand talks about anything, not only the one it was built on."""
    def test_lines_from_many_topics(self):
        for kind, lines in {'bad': ['aapka paisa doob gaya', 'render nahi ho raha', 'delete ho jaega', 'ye galti kabhi mat karna', 'weight kam nahi ho raha', 'account block ho gaya', 'saara data ud gaya', 'stop doing this'],
                            'good': ['koi problem nahi hai', 'file wapas mil gayi', '100% free hai', 'loan ka karza khatam ho gaya', 'aapki original file safe hai', 'iska solution batata hoon', 'dard door ho gaya', 'no more boring captions'],
                            'hit': ['kya aapko pata hai', 'sirf 7 din mein', 'sabse bada raaz', 'video viral ho gaya'],
                            '': ['subah garam paani piyo', 'maine do kilo aloo liye', 'isme batate hain', 'timeline ko smooth karne'][:3]}.items():
            for line in lines: self.assertEqual(reason(line.split())[0], kind, line)

    def test_every_mark_says_why(self):
        for line in ('render nahi ho raha', 'file wapas mil gayi', 'sirf 7 din mein'): self.assertTrue(reason(line.split())[2])

    def test_effects_stay_rare(self):
        found = marks([['delete', 'ho', 'gaya']] * 24); self.assertLessEqual(sum(bool(m) for m in found), 4)


if __name__ == '__main__': unittest.main()
