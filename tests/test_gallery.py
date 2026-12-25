"""Numerical and rendering checks for the public teaching examples."""

import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

from examples.gallery import agreement, spatial, temporal
from examples.gallery.__main__ import build

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs/assets/gallery"


def records(file):
    with file.open(encoding="utf-8", newline="") as stream:
        return list(csv.reader(stream))


class Gallery(unittest.TestCase):
    def test_spatial_table_against_midpoint_integration(self):
        for row in records(ASSETS / "spatial.csv")[1:]:
            width, arc, peak, bias, *percentages = map(float, row)
            t = ((np.arange(20000) + 0.5) / 20000 - 0.5) * arc
            for angle, value in zip((0, 10, 20), percentages):
                numeric = np.exp(-4 * np.log(2) * ((t + angle) / width) ** 2).mean()
                self.assertAlmostEqual(numeric * 100, value, places=5)
                self.assertAlmostEqual(spatial.retention(arc, width, angle), numeric, places=7)
            self.assertAlmostEqual(peak, 2 + 6 * percentages[0] / 100)
            self.assertAlmostEqual(bias, peak - 8)

    def test_targets_are_matched_and_pooled_once(self):
        source = np.loadtxt(ASSETS / "targets.csv", delimiter=",", skiprows=1)
        x, estimates = agreement.simulate()
        np.testing.assert_allclose(source.T, np.vstack([x, estimates]))
        self.assertEqual(len(np.unique(x)), 240)
        for row in records(ASSETS / "agreement.csv")[1:]:
            band, name, n, mean, sd, mae, rmse, lower, upper, k = row
            values = source[:, agreement.NAMES.index(name) + 1]
            mask = np.ones(x.shape, dtype=bool)
            if band != "Pooled":
                lo, hi = map(int, band.split("–"))
                mask = (x >= lo) & (x < hi)
            delta = (values - x)[mask]
            self.assertEqual(len(delta), int(n))
            self.assertEqual(np.count_nonzero(abs(delta) > 2), int(k))
            np.testing.assert_allclose(
                [
                    delta.mean(),
                    delta.std(ddof=1),
                    abs(delta).mean(),
                    np.linalg.norm(delta) / np.sqrt(len(delta)),
                    *np.percentile(delta, [5, 95]),
                ],
                np.array([mean, sd, mae, rmse, lower, upper], float),
            )

    def test_time_series_against_direct_circular_convolution(self):
        signals = np.loadtxt(ASSETS / "pulses.csv", delimiter=",", skiprows=1).T
        _, ref, *draws = signals
        for sd, w, rms, peak, lag in np.loadtxt(ASSETS / "sweep.csv", delimiter=",", skiprows=1):
            w = int(w)
            raw = ref + sd * np.array(draws)
            predicted = np.array(
                [
                    np.convolve(np.pad(row, w // 2, mode="wrap"), np.full(w, 1 / w), mode="valid")
                    for row in raw
                ]
            )
            np.testing.assert_allclose(temporal.simulate(sd, w), predicted, atol=1e-13)
            self.assertAlmostEqual(
                rms, np.linalg.norm(predicted - ref, axis=1).mean() / np.sqrt(len(ref))
            )
            self.assertAlmostEqual(peak, np.abs(predicted.max(axis=1) - ref.max()).mean())
            self.assertAlmostEqual(lag, np.abs(predicted.argmax(axis=1) - ref.argmax()).mean())

    def test_displayed_residuals_share_a_scale_without_saturation(self):
        with mpl.rc_context():
            f = temporal.draw()
            self.addCleanup(plt.close, f.f)
            maps = [im for ax in f.f.axes for im in ax.images if im.get_array().shape == (96, 80)]
            self.assertEqual(len(maps), 4)
            self.assertEqual(len({im.get_clim() for im in maps}), 1)
            for w, im in zip(temporal.WINDOWS, maps):
                data = im.get_array()
                np.testing.assert_allclose(data, temporal.simulate(0.12, w) - temporal.REF)
                lo, hi = im.get_clim()
                self.assertLessEqual(lo, data.min())
                self.assertGreaterEqual(hi, data.max())

    def test_rebuild_matches_public_tables_and_protects_existing_exports(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp) / "gallery"
            build(folder)
            with self.assertRaises(FileExistsError):
                build(folder)
            for name, count in (("spatial", 12), ("agreement", 15), ("temporal", 12)):
                self.assertEqual(len(records(folder / f"{name}.csv")), count + 1)
                self.assertIn("<text", (folder / f"{name}.svg").read_text(encoding="utf8"))
                self.assertTrue((folder / f"{name}.pdf").read_bytes().startswith(b"%PDF"))
                self.assertTrue((folder / f"{name}.png").read_bytes().startswith(b"\x89PNG"))
            self.assertTrue((folder / "plates.tex").is_file())
            source = (folder / "gallery-tables.tex").read_text(encoding="utf8")
            self.assertNotIn(r"\input{", source)
            self.assertEqual(source, (ASSETS / "gallery-tables.tex").read_text(encoding="utf8"))

    def test_documented_simulation_values(self):
        x, y = agreement.simulate()
        rows = temporal.sweep(0.24)
        text = (ROOT / "docs/GALLERY.md").read_text(encoding="utf8")
        labels = [f"{100*spatial.retention(s):.1f}%" for s in (15, 120)]
        labels.extend([f"{np.corrcoef(x,y[1])[0,1]:.3f}", f"{(y[1]-x).mean():+.2f}"])
        labels.extend(f"{abs((y[1]-x)[sl].mean()):.2f}" for sl in (slice(60), slice(-60, None)))
        labels.extend(f"{v:.3f}" for v in rows[[2, 5], :2].flat)
        for value in labels:
            self.assertIn(value, text)

    def test_readme_guides_link_the_workflow_and_examples(self):
        for lang in ("README.md", "README.en.md"):
            text = (ROOT / lang).read_text(encoding="utf8")
            for guide in ("zoyaplot-figure", "compact-paper"):
                self.assertIn(f"skills/{guide}/SKILL.md", text)
            self.assertLess(text.index('id="review"'), text.index('id="gallery"'))
            self.assertLess(text.index('id="gallery"'), text.index('id="setup"'))
            for name in ("spatial", "agreement", "temporal", "table-1", "table-2", "table-3"):
                self.assertIn(f"assets/gallery/{name}.png", text)
            self.assertNotRegex(text, r"v10[78]")
