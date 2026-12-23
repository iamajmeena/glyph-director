"""YouTube Edit: calm, connected, off the face, and it works without a single wish."""
import unittest
from glyph_auto import youtube
from glyph_auto.sounds import SMALL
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

    def test_every_picture_can_be_drawn_from_start_to_end(self):
        import numpy as np, skia
        from glyph_auto import youtube_paint as paint
        shot = skia.Image.fromarray(np.full((90, 160, 4), 255, np.uint8), colorType=skia.kRGBA_8888_ColorType)
        for part in youtube.PARTS:
            if part == 'talk': continue
            e = wide(**{LINES[0]: {'part': part, 'scene': True, 'title': 'Title', 'number': '3', 'of': 4, 'tag': 'No', 'never': 'Never', 'result': 'Yes', 'items': [{'text': 'One', 'chips': ['a', 'b']}, {'text': 'Two', 'note': 'more', 'tone': 'bad'}, {'text': 'Three'}]}}); scene, _ = youtube.build(e)
            for piece in scene['pieces']:
                self.assertEqual([k for _, k in piece.get('beats', ()) if k != 'thud' and k not in SMALL], [], part)
                for q in (0, .1, .3, .6, .95):
                    t = piece['start'] + q * (piece['end'] - piece['start']); canvas = skia.Surface(160, 90).getCanvas(); (paint.draw_page(canvas, piece, t, shot, (160, 90)) if piece['mode'] in youtube.PAGES else paint.draw_top(canvas, piece, t, None, (160, 90), .1))

    def test_every_room_can_be_drawn_and_no_shot_flashes_between_two_pages(self):
        import numpy as np, skia
        from glyph_auto import youtube_deep as deep, youtube_paint as paint
        shot = skia.Image.fromarray(np.full((90, 160, 4), 255, np.uint8), colorType=skia.kRGBA_8888_ColorType); e = wide(**{LINES[0]: {'part': 'rooms', 'scene': True, 'rooms': 5, 'tools': [{'text': 'Fonts', 'icon': 'type'}, {'text': 'Sound', 'icon': 'bars'}, {'text': 'Files'}], 'items': [{'text': k} for k in deep.KINDS]}, LINES[1]: {'part': 'climb', 'scene': True, 'items': [{'text': 'A'}, {'text': 'B'}]}}); pages = [p for p in youtube.build(e)[0]['pieces'] if p.get('mode') in ('rooms', 'climb')]
        self.assertEqual([p['mode'] for p in pages], ['rooms', 'climb']); self.assertTrue(pages[0]['stays'] and pages[1]['joins']); room = pages[0]; self.assertEqual([v['kind'] for v in room['rooms']], list(deep.KINDS))
        for k, v in enumerate(room['rooms']): v['start'], v['until'] = room['start'] + 1 + 4 * k, room['start'] + 5 + 4 * k
        for n in range(44): paint.draw_page(skia.Surface(160, 90).getCanvas(), {**room, 'end': room['start'] + 22}, room['start'] + .5 * n, shot, (160, 90))

    def test_the_last_part_of_a_video_can_be_drawn_with_its_own_seconds(self):
        import numpy as np, skia
        from glyph_auto import youtube_close as close, youtube_paint as paint
        shot = skia.Image.fromarray(np.full((90, 160, 4), 255, np.uint8), colorType=skia.kRGBA_8888_ColorType)
        for part in close.PAGES + ('wall',):
            wish = {'part': part, 'scene': True, 'title': 'Title', 'text': 'Text', 'notes': ['One', 'Two', 'Three'], 'items': [{'text': 'One'}, {'text': 'Two'}, {'text': 'Three'}], **({'brand': [['GLYPH', (1, 1, 1)], ['MOTIONS', (.7, 1, .2)]], 'tag': 'Free'} if part == 'wall' else {})}
            page = next(p for p in youtube.build(wide(**{LINES[0]: wish}))[0]['pieces'] if p.get('mode') == part); self.assertEqual([k for _, k in page['beats'] if k not in SMALL], [], part)
            for n in range(30): paint.draw_page(skia.Surface(160, 90).getCanvas(), page, page['start'] + (page['end'] - page['start']) * n / 30, shot, (160, 90))

    def test_what_is_said_chooses_the_picture(self):
        said = lambda *lines: [p for p, _ in youtube.arrange([l.split() for l in lines], [None] * len(lines), [''] * len(lines), [{'words': [[w, 5 * i + .3 * n, 5 * i + .3 * n + .25] for n, w in enumerate(l.split())]} for i, l in enumerate(lines)])]
        self.assertEqual(said('to chaliye baat karte hain', 'channel ko subscribe zaroor kijiye')[1], 'button'); self.assertEqual(said('to chaliye baat karte hain', 'saari list description mein hai')[1], 'foot'); self.assertEqual(said('to chaliye baat karte hain', 'isme 40 percent time bachta hai')[1], 'clock')
        self.assertIsNone(youtube.count_in('mere paas 3 option hain'.split())); self.assertEqual(youtube.count_in('isme 4 ghante lagte the'.split()), ('4', 'ghante'))


if __name__ == '__main__': unittest.main()
