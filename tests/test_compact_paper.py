"""Real print-size exports and negative tests for the standalone skill."""

import csv
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from examples import compact_paper as demo
from zoyaplot import Fig, Theme
from zoyaplot._config import load_tokens

cp = demo.cp
ROOT = Path(__file__).resolve().parents[1]


class ManuscriptFigures(unittest.TestCase):
    def test_default_and_portable_profile_match(self):
        with patch.dict(os.environ), mpl.rc_context():
            os.environ.pop("ZOYAPLOT_PROFILE", None)
            theme = Theme(load_tokens()).apply()
            self.assertEqual(theme.tokens["profile"], "v107")
            self.assertEqual((theme.NAVY, theme.RED, theme.K), (cp.BLUE, cp.RED, cp.INK))
            self.assertEqual((theme.size["panel"], theme.FS, theme.min_pt), (10.05, 7.72, 7))
            self.assertEqual(
                json.loads((ROOT / "profiles/v107/tokens.json").read_text()),
                json.loads((cp.PROFILE / "tokens.json").read_text()),
            )
            sheet = Fig(th=theme)
            self.addCleanup(plt.close, sheet.f)
            ax = sheet.content_ax()
            ax.plot([0, 1], [1, 2])
            ax.set(xlim=(-1, 1), ylim=(0, 3))
            limits = ax.get_xlim(), ax.get_ylim()
            self.assertEqual(sheet.preview_report()["off_canvas_text_count"], 0)
            self.assertEqual((ax.get_xlim(), ax.get_ylim()), limits)
            self.assertEqual(ax.get_lines()[0].get_color(), cp.BLUE)

    def test_real_export_and_table_have_one_source(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            demo.write_example(out)
            with (out / "signals.csv").open() as stream:
                records = list(csv.DictReader(stream))
            self.assertEqual(len(records), 256)
            table = (out / "rows.tex").read_text()
            t = np.array([float(r["Phase"]) for r in records])
            baseline = np.sin(2 * np.pi * t)
            for name, peak in [("Delay", 0.3125), ("Attenuation", 0.25)]:
                y = np.array([float(r[name]) for r in records])
                rms = np.sqrt(np.mean((y - baseline) ** 2))
                self.assertAlmostEqual(rms, np.sqrt(2) * np.sin(np.pi / 16))
                self.assertEqual(t[y.argmax()], peak)
                self.assertIn(f"{name} & {rms:.4f} & {y.max():.4f} & {peak:.4f}", table)
            self.assertIn("<text", (out / "signals.svg").read_text())
            self.assertTrue((out / "signals.pdf").read_bytes().startswith(b"%PDF"))
            self.assertTrue((out / "signals.png").read_bytes().startswith(b"\x89PNG"))
            with self.assertRaises(FileExistsError):
                demo.write_example(out)

    def test_standalone_scope_and_layout_warnings(self):
        previous = mpl.rcParams["font.size"]
        with cp.paper_style():
            fig = cp.canvas(160, 52)
            self.addCleanup(plt.close, fig)
            ax = cp.axes_mm(fig, 12, 9, 140, 32)
            ax.plot([0, 1], [0, 1])
            self.assertEqual(cp.preflight(fig), [])
            cp.heading(fig, 0, 0, 18, "a", "This title overflows its panel")
            fig.text(0.99, 0.93, "outside", fontsize=4)
            fig.text(0.4, 0.4, "overlap")
            fig.text(0.4, 0.4, "collision")
            flags = {f[0] for f in cp.preflight(fig)}
            self.assertTrue({"panel", "small", "edge", "overlap"} <= flags, flags)
            with self.assertRaises(ValueError):
                cp.axes_mm(fig, 12, 9, 159, 40)
            with tempfile.TemporaryDirectory() as out:
                path = Path(out) / "original.pdf"
                path.write_bytes(b"original")
                with self.assertRaises(FileExistsError):
                    cp.export(fig, path.with_suffix(""))
                self.assertEqual(path.read_bytes(), b"original")
        self.assertEqual(previous, mpl.rcParams["font.size"])
