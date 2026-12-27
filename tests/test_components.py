"""Behaviour of the component layer: profile lookup, millimetre placement, text check, table cells."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import matplotlib
matplotlib.use('Agg')

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ['ZOYAPLOT_PROFILE'] = 'none'
import zoyaplot  # noqa: E402
from zoyaplot import Fig, Theme, metric_table  # noqa: E402
from zoyaplot.theme import load_tokens  # noqa: E402
import importlib  # noqa: E402
theme_mod = importlib.import_module("zoyaplot.theme")


class ProfileTests(unittest.TestCase):
    def test_shipped_tokens_without_profile(self):
        th = Theme(load_tokens())
        self.assertEqual((th.NAVY, th.RED, th.margin), ('#0F4D92', '#B64342', 1))
        self.assertIsNone(th.tokens['_profile'])

    def test_profile_overrides_only_what_it_names(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, 'tokens.json').write_text(json.dumps({
                'color': {'core': {'accent': {'hex': 'AA3377'}}, 'cmaps': {'demo': [[0, '332288'], [1, '88CCEE']]}},
                'type': {'size_pt': {'panel': 9}}}))
            with patch.dict(os.environ, {'ZOYAPLOT_PROFILE': d}):
                th = Theme(load_tokens())
        self.assertEqual((th.RED, th.NAVY), ('#AA3377', '#0F4D92'))
        self.assertEqual((th.size['panel'], th.size['title']), (9, 7))
        self.assertEqual(matplotlib.colors.to_hex(th.cmap('demo')(0.0)), '#332288')
        self.assertEqual(th.tokens['color']['core']['accent']['role'], 'the one item to emphasise')


class CanvasTests(unittest.TestCase):
    def setUp(self):
        self.F = Fig(100, 50, Theme(load_tokens()))

    def tearDown(self):
        zoyaplot.plt.close(self.F.f)

    def test_axes_are_placed_in_millimetres_from_the_top(self):
        b = self.F.ax(10, 5, 40, 20).get_position()
        self.assertAlmostEqual(b.x0 * 100, 10); self.assertAlmostEqual((1 - b.y1) * 50, 5)
        self.assertAlmostEqual(b.width * 100, 40); self.assertAlmostEqual(b.height * 50, 20)

    def test_clean_figure_has_no_text_issues(self):
        self.F.head(4, 'a', 'Title', right='note')
        self.assertEqual(self.F.check(), [])

    def test_check_ignores_ticks_beyond_the_axis_limits(self):
        fig = Fig(th=Theme(load_tokens("v107")).apply())
        ax = fig.content_ax()
        ax.plot([0, 1, 2, 3], [1.2, 1.9, 3.1, 2.8])
        fig.f.canvas.draw()
        self.assertIn(-0.5, ax.get_xticks())
        self.assertEqual(fig.check(), [])
        ax.set_xlabel("x", labelpad=60)
        self.assertEqual([x.split(":")[0] for x in fig.check()], ["outside"])

    def test_check_reports_small_outside_and_overlapping_text(self):
        self.F.t(50, 20, 'tiny', 3)
        self.F.t(99, 30, 'runs off the right edge')
        self.F.t(10, 40, 'same place'); self.F.t(10, 40, 'same place')
        kinds = {m.split(':')[0].split()[0] for m in self.F.check()}
        self.assertEqual(kinds, {'small', 'outside', 'overlap'})

    def test_metric_table_fills_one_cell_per_value_and_marks_the_hit(self):
        rows = [dict(label='RMSE', cells=['0.1', '0.2'], head=True),
                dict(label='depth', cells=['-0.5', '0'], weight=[1, 0], hit=0)]
        metric_table(self.F, 10, 4, [30, 60], 25, rows)
        fills = [matplotlib.colors.to_hex(p.get_facecolor()) for p in self.F.c.patches]
        self.assertEqual(len(fills), 4)
        self.assertEqual((fills[2], fills[3]), (self.F.th.RED.lower(), '#ffffff'))
        self.assertIn('−0.5', [t.get_text() for t in self.F.o.texts])


if __name__ == '__main__':
    unittest.main()


class BundledProfileTests(unittest.TestCase):
    def test_profile_named_in_env_resolves_to_the_shipped_directory(self):
        with patch.dict(os.environ, {'ZOYAPLOT_PROFILE': 'paper'}):
            self.assertEqual(theme_mod.profile_dir(), ROOT / 'profiles' / 'paper')
            t = theme_mod.Theme(theme_mod.load_tokens())
        self.assertEqual(t.K, '#000000')
        self.assertIn('ecc', t.tokens['color']['cmaps'])

    def test_cjk_fallback_is_an_installed_font_or_none(self):
        from matplotlib import font_manager
        have = {f.name for f in font_manager.fontManager.ttflist}
        self.assertIsNone(theme_mod.cjk_font(['No Such Font 12345']))
        picked = theme_mod.cjk_font(theme_mod.load_tokens()['type']['family_cjk'])
        self.assertTrue(picked is None or picked in have)


class FlowTests(unittest.TestCase):
    def setUp(self):
        from zoyaplot import Fig
        self.F = Fig(120, 40)

    def tearDown(self):
        import matplotlib.pyplot as plt
        plt.close('all')

    def test_columns_fill_the_span_with_equal_gaps(self):
        from zoyaplot import cols
        xs = cols(10, 110, 4, gap=4)
        self.assertEqual(len(xs), 4)
        self.assertAlmostEqual(xs[0][0], 10)
        self.assertAlmostEqual(xs[-1][0] + xs[-1][1], 110)
        self.assertAlmostEqual(xs[1][0] - (xs[0][0] + xs[0][1]), 4)

    def test_node_anchors_are_edge_midpoints_and_links_join_them(self):
        from zoyaplot import node, link
        a = node(self.F, 10, 8, 30, 20, 'One', ['first line'], num=1)
        b = node(self.F, 50, 8, 30, 20, 'Two', ['first line'], num=2)
        self.assertEqual((a.r, b.l, a.t, a.b), ((40, 18), (50, 18), (25, 8), (25, 28)))
        arrow = link(self.F, a.r, b.l)
        self.assertEqual(tuple(arrow.xy), (50, 18))
        self.assertEqual(self.F.check(), [])

    def test_dot_matrix_draws_one_mark_per_entry_and_returns_its_bottom(self):
        from zoyaplot import dot_matrix
        before = len(self.F.o.lines)
        y = dot_matrix(self.F, 5, 115, 10, 4, ['row one', 'row two'], [(90, 'x'), (105, 'y')], [{0: 'full'}, {0: 'open', 1: 'full'}])
        self.assertEqual(y, 18)
        marks = [l for l in self.F.o.lines[before:] if l.get_marker() == 'o']
        self.assertEqual(len(marks), 3)
