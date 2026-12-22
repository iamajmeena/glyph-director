"""Every style on videos that are not easy: a very near, low or high face, a face at the side, no face; Hindi, single words, very long words."""
import unittest
from glyph_auto import amber, mixing, reel
from glyph_auto.reading import readable

MODULE = {'red': 'curtain', 'gold': 'gild', 'silhouette': 'shade'}
SAID = {'hinglish': 'to iska main | ek exact solution | aapko batata hoon | timeline offline ho gayi | render cache delete | kar diye', 'hindi': 'तो इसका मैं | एक सटीक तरीका | वीडियो खराब हो गया | फ़ाइल मिल जाएगी',
        'one': 'Stop | Wait | Look | Delete', 'long': 'internationalization | counterproductively misunderstood responsibilities'}
FACES = {'near': (.20, .15, .80, .52), 'low': (.35, .42, .65, .61), 'high': (.35, .06, .65, .23), 'side': (.02, .25, .30, .45), 'none': None}


def edit(style, text, face):
    t, lines = 0, []
    for part in SAID[text].split('|'):
        words = []
        for w in part.split(): words.append([w, round(t, 2), round(t + .28, 2)]); t += .32
        lines.append({'words': words}); t += .15
    f = FACES[face]
    return readable(dict(style=style, start=0, context=dict(width=1080, height=1920, fps='30', timeline_start=0, content_end=int(t * 30) + 20), face=list(f) if f else None, seed=7, colour='', camera=True, behind=True, broll=[], lines=lines, track=[[n / 4, *f] for n in range(int(t * 4) + 4)] if f else []))


class HardVideos(unittest.TestCase):
    def test_no_style_breaks_and_words_stay_off_the_face(self):
        words = on_face = 0
        for style in mixing.EDITS:
            if style == 'youtube': continue
            for face in FACES:
                for text in (SAID if face == 'near' else ('hinglish',)):
                    with self.subTest(style=style, face=face, text=text):
                        e = edit(style, text, face); scene, clips = getattr(reel, MODULE.get(style, style)).build(e); self.assertEqual(len(clips), len(e['lines']))
                        self.assertTrue(all(p['size'] > 0 for p in scene['pieces'] if p['kind'] == 'word')); words += sum(p['kind'] == 'word' for p in scene['pieces']); on_face += sum('face' in what for _, what in amber.faults(scene, e))
        self.assertLess(on_face / words, .01)


if __name__ == '__main__': unittest.main()
