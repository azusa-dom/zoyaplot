"""Synthetic checks for the figure-data sidecar; no research data or external services."""
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib.colors import ListedColormap, LogNorm, TwoSlopeNorm
from matplotlib.figure import Figure

from zoyaplot.audit import audit, capture_bars, capture_heatmap, main

EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "audit"


def fixture(name):
    return json.loads((EXAMPLES / f"{name}.json").read_text(encoding="utf-8"))


class AuditTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        folder = Path(temp.name) / "figure"
        folder.mkdir()
        self.path = folder / "manifest.json"
        self.source = folder / "records.csv"
        self.source.write_bytes((EXAMPLES / "records.csv").read_bytes())

    def run_audit(self, data):
        self.path.write_text(json.dumps(data), encoding="utf-8")
        return audit(self.path)

    def test_cli_exit_codes_and_json(self):
        for name, status, code in [("pass", "PASS", 0), ("fail", "FAIL", 1),
                                   ("review", "NOT_CHECKED", 2)]:
            with self.subTest(name=name), redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main([str(EXAMPLES / f"{name}.json"), "--json"]), code)
                report = json.loads(output.getvalue())
                self.assertEqual(report["status"], status)
                self.assertIn("author review", report["scope"])

    def test_wrong_categories_despite_equal_totals(self):
        report = self.run_audit(fixture("fail"))
        self.assertEqual(report["checks"][0]["details"], [
            "combined: source=0, plotted=1", "segmental: source=1, plotted=0"])
        self.assertEqual(len(report["checks"][1]["details"]), 3)

    def test_missing_and_invalid_counts(self):
        for value in [None, True, 1.0, -1, "1"]:
            data = fixture("pass")
            plotted = data["counts"][0]["plotted"]
            if value is None:
                del plotted["segmental"]
            else:
                plotted["segmental"] = value
            with self.subTest(value=value):
                self.assertEqual(self.run_audit(data)["status"], "FAIL")

    def test_bad_source_fails_without_echoing_record_ids(self):
        for rows in ["", "id-01,global\nid-01,global\nid-02,global\nid-03,segmental",
                     ",global", "id-01,", "id-01,global,segmental", 'id-01,"global']:
            self.source.write_text("record_id,category\n" + rows, encoding="utf-8")
            with self.subTest(rows=rows):
                report = self.run_audit(fixture("pass"))
                self.assertEqual(report["status"], "FAIL")
                self.assertNotIn("id-01", str(report))

    def test_source_must_be_inside_manifest_directory(self):
        outside = self.path.parent.parent / "other.csv"
        outside.write_bytes(self.source.read_bytes())
        for source in ["missing.csv", "../other.csv", str(self.source.resolve())]:
            data = fixture("pass")
            data["counts"][0]["source"] = source
            with self.subTest(source=source):
                self.assertEqual(self.run_audit(data)["status"], "FAIL")

    def test_colour_scale_mismatches(self):
        for field, value in [("unit", "mm"), ("vmin", -10), ("vmax", 15), ("center", 1),
                             ("norm", "linear"), ("cmap", "zoya_diverging_r")]:
            data = fixture("pass")
            second = data["heatmaps"][0]["panels"][1]
            second[field] = value
            if field == "norm":
                del second["center"]
            with self.subTest(field=field):
                checks = self.run_audit(data)["checks"]
                self.assertEqual(checks[1]["status"], "FAIL")
                self.assertIn(field, checks[1]["details"][0])

    def test_invalid_scales_do_not_pass_by_matching(self):
        for changes in [{"vmin": 10}, {"vmax": float("inf")}, {"center": float("nan")},
                        {"unit": ""}, {"center": 10}, {"vmin": False}, {"norm": "log"}]:
            data = fixture("pass")
            for panel in data["heatmaps"][0]["panels"]:
                panel.update(changes)
            with self.subTest(changes=changes):
                self.assertEqual(self.run_audit(data)["status"], "FAIL")

    def test_compare_distinct_panels(self):
        data = fixture("pass")
        panels = data["heatmaps"][0]["panels"]
        panels[0]["panel"] = panels[1]["panel"]
        self.assertEqual(self.run_audit(data)["status"], "FAIL")
        panels.pop()
        self.assertEqual(self.run_audit(data)["status"], "FAIL")

    def test_malformed_or_empty_manifest(self):
        for text in ["", "{}", "[]", '{"count":[]}', '{"counts":[{}]}',
                     '{"counts":[],"counts":[{}]}', '{"author_review":[{"panel":"a"}]}']:
            with self.subTest(text=text):
                self.path.write_text(text, encoding="utf-8")
                self.assertEqual(audit(self.path)["status"], "FAIL")

    def test_review_prompts_never_imply_approval(self):
        data = fixture("pass")
        data.update(fixture("review"))
        report = self.run_audit(data)
        self.assertEqual(report["status"], "NOT_CHECKED")
        self.assertIn("inference", str(report["checks"]))
        self.assertIn("de-identification", str(report["checks"]))
        data.update(fixture("fail"))
        self.assertEqual(self.run_audit(data)["status"], "FAIL")

    def test_read_actual_matplotlib_artists(self):
        ax, left, right = Figure().subplots(1, 3)
        labels = ["global", "combined", "segmental"]
        bars = ax.bar(labels, [3, 0, 1])
        data = fixture("pass")
        data["counts"][0]["plotted"] = capture_bars(labels, bars)
        images = [a.imshow([[-0.5, 1]], vmin=-1, vmax=1) for a in [left, right]]
        panels = [capture_heatmap(k, im, "mm") for k, im in zip("bc", images)]
        data["heatmaps"][0]["panels"] = panels
        self.assertEqual(self.run_audit(data)["status"], "PASS")
        images[1].set_clim(-1, 2)
        panels[1] = capture_heatmap("c", images[1], "mm")
        self.assertEqual(self.run_audit(data)["status"], "FAIL")
        images[1].set_norm(TwoSlopeNorm(vmin=-1, vcenter=0, vmax=1))
        self.assertEqual(capture_heatmap("c", images[1], "mm")["center"], 0)
        images[1].set_norm(LogNorm(vmin=1, vmax=2))
        with self.assertRaises(ValueError):
            capture_heatmap("c", images[1], "mm")

    def test_same_named_custom_maps_cannot_hide_different_colours(self):
        left, right = Figure().subplots(1, 2)
        a = left.imshow([[1]], cmap=ListedColormap(["white", "blue"], name="same"), vmin=0, vmax=2)
        b = right.imshow([[1]], cmap=ListedColormap(["white", "red"], name="same"), vmin=0, vmax=2)
        panels = [capture_heatmap("b", a, "mm"), capture_heatmap("c", b, "mm")]
        data = {"heatmaps": [{"group": "distance", "panels": panels}]}
        report = self.run_audit(data)
        self.assertEqual(report["status"], "FAIL")
        self.assertIn("cmap_digest", report["checks"][0]["details"][0])
        del panels[1]["cmap_digest"]
        self.assertEqual(self.run_audit(data)["status"], "NOT_CHECKED")

    def test_reject_ambiguous_or_fractional_bars(self):
        ax = Figure().subplots()
        for labels, bars in [(["a", "a"], ax.bar([1, 2], [1, 2])),
                             (["a"], ax.bar([1], [0.8])),
                             (["a"], ax.bar([1], [1], bottom=1)),
                             (["a"], ax.barh([1], [1]))]:
            with self.assertRaises(ValueError):
                capture_bars(labels, bars)


if __name__ == "__main__":
    unittest.main()
