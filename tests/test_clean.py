"""Clean White in the 3D room."""
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from glyph_auto import clean, props
from test_amber import LINES, edit

FACES = ((.40, .20, .67, .42), (.36, .30, .62, .45), (.42, .17, .60, .30))


def every(part): return {text: {'part': part, 'scene': True} for text in LINES}


def words_of(scene): return [q for p in scene['pieces'] for q in (p['told'] if p['kind'] == 'hung' else [p] if p['kind'] == 'word' else [])]


class Clean(unittest.TestCase):
    def test_every_word_is_shown_when_it_is_said(self):
        plain = lambda text: [clean.plain(w) for w in text.split()]
        for face in (*FACES[:2], ()):
            for part in (None, *clean.PARTS):
                e = edit(face, **(every(part) if part else {})); seen = [(w, q['start'], q['end']) for q in words_of(clean.build(e)[0]) for w in plain(q['text'])]
                self.assertEqual(sorted(w for w, *_ in seen), sorted(plain(' '.join(LINES))), (face, part))
                for line in e['lines']:
                    for word, start, _ in line['words']: self.assertTrue(any(clean.plain(word) == w and a <= start + .001 and b > start for w, a, b in seen), (face, part, word))

    def test_off_the_face_and_inside_the_free_part(self):
        for face in FACES:
            for part in (None, *clean.PARTS):
                e = edit(face, **(every(part) if part else {})); self.assertEqual(clean.faults(clean.build(e)[0], e), [], (face, part))

    def test_words_of_a_page_stay_inside_it(self):
        for part in clean.PAGES:
            for w in words_of(clean.build(edit(**every(part)))[0]):
                half = clean.s.width(w['text'], w['font'], w['track']) * w['size'] / 2; self.assertGreaterEqual(w['spot'][0] - half, .04, (part, w['text'])); self.assertLessEqual(w['spot'][0] + half, .93, (part, w['text']))

    def test_pages_never_follow_each_other_and_do_not_repeat(self):
        lines = [['one', 'strong', 'word']] * 40; parts = [p for p, _ in clean.arrange(lines, [1] * 40, [''] * 40, [{}] * 40)]
        for a, b in zip(parts, parts[1:]): self.assertFalse(a in clean.PAGES and b in clean.PAGES, parts)
        loud = [n for n, p in enumerate(parts) if p != 'tiny']; self.assertGreater(len(loud), 6)
        for n in loud: self.assertNotIn(parts[n], parts[max(0, n - 5):n], parts)

    def test_red_only_for_bad_news(self):
        for feel in ('', 'bad'):
            scene, _ = clean.build(edit(**{text: {'part': 'lead', 'scene': True, 'feel': feel} for text in LINES})); self.assertEqual(any(w.get('ember') for w in words_of(scene)), feel == 'bad')


    def test_pictures_become_pages(self):
        with tempfile.TemporaryDirectory() as folder:
            def shot(name, size): file = Path(folder) / name; Image.new('RGB', size, (90, 120, 200)).save(file); return {'file': file.as_posix()}
            wide, tall = shot('a.png', (900, 500)), shot('b.png', (500, 900)); lines = [['one', 'strong', 'word']] * 8; plan = lambda **w: [p for p, _ in clean.arrange(lines, [1] * 8, [''] * 8, [w.get(f'n{n}', {}) for n in range(8)])]
            self.assertEqual(plan(n3={'pictures': [wide]})[3], 'photo'); self.assertEqual(plan(n3={'pictures': [tall]})[3], 'full'); self.assertEqual(plan(n2={'pictures': [wide]}, n5={'pictures': [wide]})[5], 'laptop'); self.assertEqual(plan(n2={'pictures': [wide] * 3}, n5={'pictures': [wide] * 3})[5], 'pile')
            self.assertEqual(plan(n3={'pictures': [wide]}, n4={'pictures': [wide]}, n5={'pictures': [wide]})[3:6], ['panels'] * 3); self.assertEqual(plan(n3={'pictures': [{'logo': 'x.svg'}]})[3], 'cubes'); self.assertEqual(plan(n6={'part': 'tiny'})[7], 'search')
            e = edit(**{text: {'part': 'panels', 'pictures': [dict(wide)]} for text in LINES[:4]}); pages = sorted((p for p in clean.build(e)[0]['pieces'] if p['kind'] == 'hung' and p['mode'] == 'panels'), key=lambda p: p['start'])
            self.assertEqual([len(p.get('old', [])) for p in pages[:3]], [0, 1, 2]); self.assertTrue(all(p['files'] for p in pages))

    def test_the_thing_that_is_meant(self):
        self.assertIn('wastebasket', props.thing(['cache', 'delete'], ['delete'])); self.assertIn('money', props.thing(['bahut', 'paisa'])); self.assertIsNone(props.thing(['aapko', 'batata']))
        for file in props.WORDS: self.assertTrue((props.FOLDER / f'{file}_3d.png').is_file(), file)
        self.assertEqual(len(set(props.things(['reel', 'video'], 4))), 4)


if __name__ == '__main__': unittest.main()
