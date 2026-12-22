"""YouTube Edit: calm, connected, off the face, and it works without a single wish."""
import unittest
from glyph_auto import youtube
from test_amber import LINES, edit


def wide(**wish): e = edit((.40, .12, .56, .50), **wish); e['context'].update(width=1920, height=1080); return {**e, 'style': 'youtube'}


class YouTube(unittest.TestCase):
    def test_every_part_is_off_the_face_and_inside(self):
        for part in youtube.PARTS:
            e = wide(**{text: {'part': part, 'scene': n % 3 == 0, 'text': text.split()[-1]} for n, text in enumerate(LINES)}); scene, clips = youtube.build(e); self.assertEqual(len(clips), len(LINES)); self.assertEqual(youtube.faults(scene, e), [], part)

    def test_the_plan_makes_itself_and_stays_calm(self):
        e = wide(); scene, clips = youtube.build(e); self.assertEqual(youtube.faults(scene, e), []); self.assertGreaterEqual(sum(c['part'] == 'talk' for c in clips), len(clips) // 3)

    def test_lines_of_one_chain_share_one_page(self):
        e = wide(**{text: {'part': 'chain', 'scene': not n, 'text': f'Card {n}'} for n, text in enumerate(LINES[:3])}); pages = [p for p in youtube.build(e)[0]['pieces'] if p.get('mode') == 'chain']; self.assertEqual(len(pages), 1)


if __name__ == '__main__': unittest.main()
