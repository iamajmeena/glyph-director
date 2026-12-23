"""Owner, 23 Dec 2026: words stand round the middle of the frame and straight. Instagram's buttons never push them to one side or tilt them."""
import collections
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parents[1]))
import test_hard_videos as hard
from glyph_auto import amber, amberglow, blue, mixing, reel, space as s, spot, studio

BESIDE = {'amber', 'neon', 'clean', 'crimson', 'lime', 'sunny', 'noir'}          # these set a word beside him, a label or a picture against it, on purpose
OWN = {'youtube', 'studio', 'spot', 'blue', 'amberglow'}


def middles(scene, edit):
    ratio = edit['context']['height'] / edit['context']['width']; size = (900, round(900 * ratio)); found = collections.defaultdict(list)
    for p in scene['pieces']:
        if p['kind'] != 'word': continue
        after = [k for k, _, _ in scene['keys'] if k > p['start'] + .12]; t = min(p['end'] - .16, p['start'] + .6, after[0] - .02 if after else 1e9)
        if t < p['start']: continue
        view = s.view_at(scene['keys'], t); xs = []
        for outline, spot_, _ in s.letters_of(p)[0]:
            m = s._flat(*s._matrix(p, spot_, s.move('', 1, 0, 1), view, size), view, size); b = outline.getBounds()
            if m: xs += [m.mapXY(x, y).x() / 900 for x in (b.left(), b.right()) for y in (b.top(), b.bottom())]
        if xs: found[sum(line['words'][0][1] <= p['start'] + .2 for line in edit['lines'])] += [min(xs), max(xs)]
    return [(min(v) + max(v)) / 2 for _, v in sorted(found.items())]


class Middle(unittest.TestCase):
    def test_words_stand_in_the_middle(self):
        for style in mixing.EDITS:
            if style in BESIDE | OWN: continue
            with self.subTest(style=style):
                edit = hard.edit(style, 'hinglish', 'high'); scene, _ = getattr(reel, hard.MODULE.get(style, style)).build(edit)
                for x in middles(scene, edit): self.assertAlmostEqual(x, .5, delta=.016)

    def test_the_same_edge_left_and_right(self):
        from glyph_auto import stages
        for one in (amber, stages): self.assertAlmostEqual(one.LEFT, 1 - one.RIGHT, places=3)

    def test_stage_styles_have_no_shifted_middle(self):
        for one in (studio, spot, blue, amberglow): self.assertNotIn('.4565', Path(one.__file__).read_text(encoding='utf-8'))


if __name__ == '__main__': unittest.main()
