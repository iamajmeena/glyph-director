"""The user's order of packs: favourites on every big word and impact, the second pack for small movements, other folders at most 30%."""
import sys
import tempfile
import unittest
import wave
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from glyph_auto import sound_picks as sp, sounds


def library(folder):
    for names in [v[0] for v in (*sounds.ROLES.values(), *sounds.SMALL.values())] + list(sp.MORE.values()) + list(sp.MAIN.values()) + [m[1] for m in sp.MEANS.values()] + [[l[0] for l in b] for b in sounds.BREAKS]:
        for name in names:
            path = Path(folder) / (name + '.wav'); path.parent.mkdir(parents=True, exist_ok=True)
            with wave.open(str(path), 'wb') as out: out.setnchannels(1); out.setsampwidth(2); out.setframerate(44100); out.writeframes(b'\0\1' * 20)


def clips(count=30, role='thud'):
    return [{'scene_id': f's{i}', 'start_frame': i * 25, 'end_frame': i * 25 + 25, 'text': 'x', 'hero': '', 'small': [(i + .1, role), (i + .6, 'tick')], 'scene': {'elements': [{'hero_index': 0, 'word_frames': [[0, 5]]}]}} for i in range(count)]


class SoundPicks(unittest.TestCase):
    def test_only_words_with_a_real_sound(self):
        for word, theme in {'Paise,': 'money', 'camera': 'photo', 'solution.': 'right', 'smooth': None, 'storage': None, 'render': None, 'aap': None}.items(): self.assertEqual(sp.theme_of(word), theme, word)
        every = [w for words, *_ in sp.MEANS.values() for w in words.split()]; self.assertEqual([w for w, n in Counter(every).items() if n > 1], [])

    def test_layers(self):
        for role, names in sp.MAIN.items(): self.assertTrue(all(sp.layer('X:/' + n) == 1 for n in names), role)
        for role, names in sp.MORE.items(): self.assertTrue(all(sp.layer('X:/' + n) == 2 for n in names), role)
        many = [{'file': 'X:/other/a.wav', 'at': n, 'peak': .1, 'why': 'pop: x'} for n in range(20)] + [{'file': 'X:/UIWAVE/a.wav', 'at': n, 'peak': .3, 'why': 'back: x'} for n in range(10)]
        kept = sp.balanced(many); self.assertLessEqual(sum(sp.layer(p['file']) == 3 for p in kept), .30 * len(kept)); self.assertEqual(sum(sp.layer(p['file']) == 1 for p in kept), 10)

    def test_a_reel(self):
        with tempfile.TemporaryDirectory() as folder:
            library(folder); row = clips(30); [c['small'].append((n + .35, ('paper', 'pop', 'spin')[n % 3])) for n, c in enumerate(row)]; row[3]['small'] = []; picked = sounds.choose(row, 25, folder, said=[('paise', 3.4, 3.8), ('camera', 9.1, 9.4)], style='noir'); heard = {}
            for p in picked: heard.setdefault(Path(p['file']).name, []).append(p['at'])
            self.assertGreater(len(picked), 25); self.assertLessEqual(sum(sp.layer(p['file']) == 3 for p in picked), .30 * len(picked)); self.assertLessEqual(max(map(len, heard.values())), sp.MOST)
            for p in picked:
                if p['why'].split(':')[0] in (*sp.MAIN,): self.assertEqual(sp.layer(p['file']), 1, p)
            self.assertEqual([p['why'] for p in picked if p.get('means')], ['money: paise'])      # "camera" falls on a big word: the main sound plays alone


if __name__ == '__main__': unittest.main()
