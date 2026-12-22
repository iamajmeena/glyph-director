"""Sunny Pop in the 3D room."""
import unittest
from glyph_auto import space, sunny
from test_amber import LINES, edit
from test_podcast import FACES, every, shown


class Sunny(unittest.TestCase):
    def test_every_word_is_shown_when_it_is_said(self):
        for face in (*FACES[:2], ()):
            for part in (None, *sunny.PARTS):
                e = edit(face, **(every(part) if part else {})); seen = [v for v in shown(sunny.build(e)[0]) if v[0] not in ('₹₹₹', '$$$')]
                self.assertEqual(sorted(w.strip('.,!?') for w, *_ in seen), sorted(' '.join(LINES).lower().split()), (face, part))
                for line in e['lines']:
                    for word, start, _ in line['words']: self.assertTrue(any(word.lower() == w and a <= start + .001 and b > start for w, a, b in seen), (face, part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in FACES:
            for part in (None, *sunny.PARTS):
                e = edit(face, **(every(part) if part else {})); self.assertEqual(sunny.faults(sunny.build(e)[0], e), [], (face, part))

    def test_the_chief_word_stands_behind_him(self):
        for p in sunny.build(edit(**every('pop')))[0]['pieces']:
            if p['kind'] == 'word' and p['fill'].startswith('glass'): self.assertTrue(p['behind'])

    def test_colour_follows_the_meaning(self):
        lines = [['namaste', 'doston'], ['file', 'delete', 'ho', 'gayi'], ['ab', 'sab', 'smooth', 'hai'], ['iski', 'price', 'dekho']]; parts = sunny.arrange(lines, [1, 1, 2, 1], ['', 'bad', 'good', ''], [{}] * 4)
        self.assertEqual([p for p, _ in parts][0], 'pop'); self.assertEqual(sunny.arrange(lines, [1, 1, 2, 1], ['', '', '', ''], [{}] * 4)[3][0], 'money')
        self.assertEqual(sunny.arrange(lines[:1] + [['theek', 'hai']] * 2 + lines[2:3], [1, None, None, 2], ['', '', '', 'good'], [{}] * 4)[3][0], 'sun')
        bad = edit(**{text: {'part': 'pop', 'scene': True, 'feel': 'bad'} for text in LINES}); self.assertEqual({p['fill'] for p in sunny.build(bad)[0]['pieces'] if p['kind'] == 'word' and p['behind'] and p['fill'] != 'white'}, {'glass_violet'})

    def test_rupees_for_hinglish_dollars_for_english(self):
        signs = lambda e: {p['text'] for p in sunny.build(e)[0]['pieces'] if p['kind'] == 'word' and p['fill'] == 'glass_yellow'}
        e = edit(**every('money')); self.assertEqual(signs(e), {'₹₹₹'})
        for line in e['lines']: line['words'] = [['money', a, b] for _, a, b in line['words']]
        self.assertEqual(signs(e), {'$$$'}); self.assertGreater(space.width('₹', 'geo'), .3)

    def test_flashes_are_rare(self):
        flash = sunny.build(edit(**every('pop')))[0]['flash']
        for a, b in zip(flash, flash[1:]): self.assertGreater(b - a, 3.5)


if __name__ == '__main__': unittest.main()
