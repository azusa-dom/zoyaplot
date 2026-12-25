"""Numerical and rendering checks for the public teaching examples."""

import csv
import re
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

from examples.gallery import agreement, spatial, temporal, wave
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

    def test_shell_against_direct_angular_integration(self):
        # The reference integrates the unsmoothed field, independent of the sinc formula.
        for phase in wave.PHASES:
            for width in wave.WINDOWS:
                x = np.linspace(-175, 175, 21)
                h = np.linspace(0, 1, len(x))
                offsets = ((np.arange(4000) + 0.5) / 4000 - 0.5) * width
                raw = wave.field(x[:, None] + offsets, h[:, None], phase)
                expected = raw.mean(axis=1)
                np.testing.assert_allclose(wave.field(x, h, phase, width), expected, atol=2e-7)
        source = np.loadtxt(ASSETS / "profiles.csv", delimiter=",", skiprows=1)
        self.assertEqual(source.shape, (1440, 5))
        t, angle, height, measured, smoothed = source.T
        np.testing.assert_allclose(measured, wave.field(angle, height, t / 100))
        np.testing.assert_allclose(smoothed, wave.field(angle, height, t / 100, 60))

    def test_shell_table_and_interactive_values(self):
        values = np.loadtxt(ASSETS / "wave.csv", delimiter=",", skiprows=1)
        self.assertEqual(values.shape, (12, 11))
        interactive = (ROOT / "docs/guide.js").read_text(encoding="utf8")
        rms_labels = []
        for t, width, *stats in values:
            args = (wave.ANGLE, wave.HEIGHT[:, None], t / 100)
            raw = wave.field(*args)
            smooth = wave.field(*args, width)
            error = abs(smooth - raw)
            rms = np.sqrt((error**2).mean())
            np.testing.assert_allclose(
                stats[:6],
                [rms, error.mean(), np.percentile(error, 95), error.max(), raw.max(), smooth.max()],
            )
            np.testing.assert_allclose(stats[6:], wave.response(wave.MODES, width))
            self.assertLessEqual(abs(raw).max(), 5.5)
            self.assertLessEqual(error.max(), 2)
            if width == 60:
                rms_labels.append(f"'{rms:.3f}'")
        self.assertIn(",".join(rms_labels), interactive)

    def test_tutorial_is_self_contained(self):
        page = (ROOT / "docs/index.html").read_text(encoding="utf8")
        for name in ("README.md", "README.en.md", "docs/index.html"):
            text = (ROOT / name).read_text(encoding="utf8")
            for section in ("compare", "practice", "steps", "signoff"):
                self.assertIn('id="' + section + '"', text)
                self.assertIn("#" + section, text)
            self.assertNotIn("results.tex", text)
            for asset in ("wave.png", "wave-draft.png", "table-4.png"):
                self.assertIn("assets/gallery/" + asset, text)
        for step in range(17):
            self.assertIn(f'id="step-{step}"', page)
        for record, group in records(ROOT / "examples/audit/records.csv")[1:]:
            self.assertIn(f"{record}</label></td><td>{group}</td>", page)
        self.assertIn("[这里输入你的手稿路径]", page)
        self.assertIn("待作者审核", (ROOT / "docs/guide.js").read_text(encoding="utf8"))

    def test_homepage_keeps_time_controls_and_examples_in_view(self):
        html = (ROOT / "docs/index.html").read_text(encoding="utf8")
        ids = re.findall(r' id="([^"]+)"', html)
        self.assertEqual(len(set(ids)), len(ids))
        self.assertLess(html.index('id="shell-time"'), html.index('id="gallery"'))
        self.assertEqual(html.count('class="study"'), 4)
        self.assertEqual(html.count('data-view="chart"'), 4)
        self.assertEqual(html.count('data-view="table"'), 4)
        self.assertEqual(html.count('<details class="phase" open>'), 7)
        for name in ("README.md", "README.en.md"):
            guide = (ROOT / name).read_text(encoding="utf8")
            self.assertNotIn("<details>", guide)
            for phase in range(0, 100, 20):
                self.assertIn(f'#phase-{phase})', guide)
                self.assertIn(f'data-time="{phase}"', html)
            for step in range(17):
                self.assertIn(f"\n| {step} ", guide)

    def test_rebuild_matches_public_tables_and_protects_existing_exports(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp) / "gallery"
            build(folder)
            with self.assertRaises(FileExistsError):
                build(folder)
            for name, count in (("spatial", 12), ("agreement", 15), ("temporal", 12), ("wave", 12)):
                self.assertEqual(len(records(folder / f"{name}.csv")), count + 1)
                self.assertIn("<text", (folder / f"{name}.svg").read_text(encoding="utf8"))
                self.assertTrue((folder / f"{name}.pdf").read_bytes().startswith(b"%PDF"))
                self.assertTrue((folder / f"{name}.png").read_bytes().startswith(b"\x89PNG"))
            self.assertTrue((folder / "plates.tex").is_file())
            self.assertTrue((folder / "wave-draft.png").is_file())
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
