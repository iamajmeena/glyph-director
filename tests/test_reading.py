"""Words stand long enough to be read."""
import unittest
from glyph_auto import mixing, reel
from glyph_auto.reading import LEAST, WORDS, held, phrases, readable
from test_amber import LINES, edit


class Reading(unittest.TestCase):
    def test_short_lines_become_sentences_that_stand(self):
        lines = readable({**edit(), 'style': 'night'})['lines']; self.assertLess(len(lines), len(LINES)); starts = [l['words'][0][1] for l in lines]
        self.assertEqual(' '.join(w[0] for l in lines for w in l['words']), ' '.join(LINES)); self.assertGreater(sorted(b - a for a, b in zip(starts, starts[1:]))[len(starts) // 2], 1.5)
        for l in lines: self.assertLessEqual(len(l['words']), WORDS); self.assertLess(l['words'][-1][1] - l['words'][0][1], .6)

    def test_nothing_chosen_by_hand_is_lost(self):
        e = edit(**{LINES[0]: {'part': 'tiny'}, LINES[1]: {'pictures': [{'file': 'a.png'}]}}); first = phrases(e['lines'])[0]; self.assertEqual((first['part'], len(first['pictures'])), ('tiny', 1)); self.assertEqual(readable({**e, 'reading': 'spoken'})['lines'], e['lines'])

    def test_no_word_in_any_style_only_flashes_by(self):
        for style, look in mixing.EDITS.items():
            if not look.get('room') or style == 'youtube': continue
            scene, _ = getattr(reel, {'red': 'curtain', 'gold': 'gild', 'silhouette': 'shade'}.get(style, style)).build(readable({**edit(), 'style': style}))
            seen = {}
            for p in scene['pieces']:
                for w in ([p] if p['kind'] in ('word', 'ink_box') else [v for v in p.get('told') or [] if isinstance(v, dict) and 'end' in v]):
                    text = str(w.get('text')).lower(); a, b = w['start'], min(w['end'], p['end']); old = seen.get(text); seen[text] = max(old, (old[0], b), (a, b), key=lambda v: v[1] - v[0]) if old and a - old[1] < .15 else max(old or (a, b), (a, b), key=lambda v: v[1] - v[0])          # a word that changes its look goes on
            for text, (a, b) in seen.items(): self.assertGreater(b - a, .70, (style, text))


if __name__ == '__main__': unittest.main()
