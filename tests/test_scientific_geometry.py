"""Integration tests for physical scale and one effective style across tools."""
import json
import xml.etree.ElementTree as ET
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_hex

from zoyaplot import Fig, Theme, scale_bar
from zoyaplot._config import load_tokens

ROOT = Path(__file__).resolve().parents[1]


class SpatialImages(unittest.TestCase):
    def setUp(self):
        self.fig = Fig(90, 58, th=Theme(load_tokens("none")))

    def tearDown(self):
        plt.close(self.fig.f)

    def test_one_mm_has_equal_display_length_on_both_axes(self):
        a = self.fig.img(4, 8, 70, 35, np.zeros((6, 10)),
                         pixel_spacing_mm=(2.0, .8), interp="none")
        self.assertEqual(tuple(a.images[0].get_extent()), (0, 8, 12, 0))
        self.assertEqual(a.get_ylim(), (12, 0))
        scale_bar(a, 6, 9, 2)
        self.fig.f.canvas.draw()
        origin, dx, dy = a.transData.transform([(0, 0), (1, 0), (0, 1)])
        self.assertAlmostEqual(np.linalg.norm(dx - origin), np.linalg.norm(dy - origin))
        self.assertEqual(list(a.lines[0].get_xdata()), [4, 6])

    def test_lower_origin_and_calibrated_crop(self):
        a = self.fig.img(4, 8, 50, 30, np.zeros((6, 10)), pixel_spacing_mm=(2, .8),
                         xlim=(1, 5), ylim=(2, 8), origin="lower")
        self.assertEqual(tuple(a.images[0].get_extent()), (0, 8, 0, 12))
        self.assertEqual((a.get_xlim(), a.get_ylim()), ((1, 5), (2, 8)))

    def test_uncalibrated_aspect_auto_is_explicit(self):
        a = self.fig.img(4, 8, 50, 30, np.zeros((6, 10)), (0, 8, 12, 0), aspect="auto")
        self.assertEqual(a.get_aspect(), "auto")

    def test_invalid_or_ambiguous_calibration_fails(self):
        im = np.zeros((6, 10))
        for opts in ({"pixel_spacing_mm": (0, .8)}, {"pixel_spacing_mm": (2, float("nan"))},
                     {"pixel_spacing_mm": (2, .8), "ext": (0, 8, 12, 0)},
                     {"pixel_spacing_mm": (2, .8), "aspect": "auto"},
                     {"ext": (0, 8, 12, 0), "xlim": (1, 1)}, {}):
            with self.subTest(opts=opts), self.assertRaises(ValueError):
                self.fig.img(4, 8, 50, 30, im, **opts)


class StyleIntegration(unittest.TestCase):
    def run_cli(self, script, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts" / script), *args],
                              text=True, capture_output=True, check=False)

    def test_maps_match_rendering_build_and_reverse_across_profiles(self):
        for profile in ("none", "paper", "zoya-paper", "zoya-screen", "v107"):
            with self.subTest(profile=profile), tempfile.TemporaryDirectory() as out:
                build = self.run_cli("build.py", "--profile", profile, "--out", out)
                self.assertEqual(build.returncode, 0, build.stderr)
                dist = Path(out)
                maps = json.loads((dist / "colormaps.json").read_text())["maps"]
                sequential = maps["sequential"]
                expected = ["#" + sequential["colors"][i].lower() for i in (0, 255)]
                t = Theme(load_tokens(profile))
                self.assertEqual(expected[0], "#ffffff")
                seq = t.cmap("seq")
                self.assertEqual([to_hex(seq(v)) for v in (0.0, 1.0)], expected)
                self.assertEqual([to_hex(t.cmap("seq_r")(v)) for v in (0.0, 1.0)], expected[::-1])
                self.assertEqual(to_hex(seq(float("nan"))), "#" + sequential["bad"].lower())
                library = ET.parse(dist / "zoya_drawio_library.xml").getroot()
                self.assertEqual(library.tag, "mxlibrary")
                items = json.loads(library.text)
                self.assertTrue(items)
                for item in items:
                    self.assertEqual(ET.fromstring(item["xml"]).tag, "mxGraphModel")
                svg = dist / "templates" / ("zoya_160mm.svg" if profile != "none" else "zoya_90mm.svg")
                self.assertTrue(svg.is_file())
                with mpl.rc_context():
                    plt.style.use(dist / "zoya.mplstyle")
                    from_style = (mpl.rcParams["font.size"], mpl.rcParams["axes.labelsize"],
                                  mpl.rcParams["axes.spines.top"], list(mpl.rcParams["axes.prop_cycle"]))
                    t.apply()
                    self.assertEqual(from_style, (mpl.rcParams["font.size"], mpl.rcParams["axes.labelsize"],
                                                  mpl.rcParams["axes.spines.top"], list(mpl.rcParams["axes.prop_cycle"])))

    def test_paper_style_passes_own_check_and_fails_wrong_profile(self):
        with tempfile.TemporaryDirectory() as out, mpl.rc_context():
            fig = Fig(160, 45, th=Theme(load_tokens("paper")).apply())
            try:
                fig.head(6, "a", "Paper")
                fig.t(5, 15, "Accent", 6, color=fig.th.RED)
                fig.f.savefig(Path(out) / "figure.svg")
            finally:
                plt.close(fig.f)
            svg = str(Path(out) / "figure.svg")
            good = self.run_cli("check.py", "--profile", "paper", svg, "--panel-labels", "a")
            self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
            wrong = self.run_cli("check.py", "--profile", "none", svg, "--panel-labels", "a")
            self.assertEqual(wrong.returncode, 1, wrong.stdout + wrong.stderr)
            self.assertRegex(wrong.stdout, r"FAIL\s+width")
            self.assertRegex(wrong.stdout, r"FAIL\s+font sizes")

    def test_unknown_profile_does_not_fall_back(self):
        with patch.dict(os.environ, {"ZOYAPLOT_PROFILE": "not-a-real-style"}):
            with self.assertRaisesRegex(ValueError, "tokens.json"):
                load_tokens()
            self.assertIsNone(load_tokens("none")["_profile"])
