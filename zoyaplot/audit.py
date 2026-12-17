"""Audit declared figure data, not pixels or scientific validity. See docs/scientific-audit.md."""
import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path


def _text(value, field):
    if not isinstance(value, str) or not value or value.strip() != value:
        raise ValueError(f"{field}: expected nonempty text without surrounding whitespace")
    return value


def _object(value, required, optional=()):
    if not isinstance(value, dict):
        raise ValueError("expected an object")
    missing = set(required) - value.keys()
    extra = value.keys() - set(required) - set(optional)
    if missing or extra:
        raise ValueError(f"missing fields: {sorted(missing)}; unknown fields: {sorted(extra)}")


def _unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate JSON key: {key!r}")
        obj[key] = value
    return obj


def _list(value, field):
    if not isinstance(value, list) or not value:
        raise ValueError(f"{field}: expected a nonempty list")
    return value


def _number(value, field):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"{field}: expected a finite number")
    return value


def capture_bars(categories, bars):
    """Capture heights of one series of vertical count bars, in category order."""
    if bars.orientation != "vertical":
        raise ValueError("expected vertical count bars")
    labels = list(categories)
    if len(labels) != len(bars.patches) or not labels:
        raise ValueError("supply one category for each bar")
    result = {}
    for label, patch in zip(labels, bars.patches):
        _text(label, "category")
        height = float(patch.get_height())
        if label in result or not height.is_integer() or height < 0 or patch.get_y() != 0:
            raise ValueError("expected unique categories and nonnegative integer bars starting at 0")
        result[label] = int(height)
    return result


def capture_heatmap(panel, image, unit):
    """Read colour settings from an imshow/pcolormesh artist. The unit is supplied by the author."""
    import numpy as np
    from matplotlib.colors import Normalize, TwoSlopeNorm

    if type(image.norm) not in (Normalize, TwoSlopeNorm):
        raise ValueError("only Normalize and TwoSlopeNorm are supported")
    lo, hi = image.get_clim()
    if lo is None or hi is None:
        raise ValueError("set colour limits before capturing the heatmap")
    cmap = image.get_cmap()
    samples = cmap(np.r_[np.linspace(0., 1., 256), -1., 2., np.nan], bytes=True)
    result = dict(panel=panel, unit=unit, vmin=float(lo), vmax=float(hi),
                  cmap=cmap.name, norm="linear",
                  cmap_digest=hashlib.sha256(samples.tobytes()).hexdigest())
    if isinstance(image.norm, TwoSlopeNorm):
        result.update(norm="two-slope", center=float(image.norm.vcenter))
    _scale(result)
    return result


def _counts(entry, directory):
    _object(entry, ("panel", "source", "plotted"))
    source = Path(_text(entry["source"], "source"))
    path = (directory / source).resolve()
    if (source.is_absolute() or directory not in path.parents or
            path.suffix.lower() != ".csv" or not path.is_file()):
        raise ValueError("source must be an existing CSV under the manifest directory")
    plotted = entry["plotted"]
    if not isinstance(plotted, dict) or not plotted:
        raise ValueError("plotted must map categories to counts")
    for category, value in plotted.items():
        _text(category, "category")
        if type(value) is not int or value < 0:
            raise ValueError(f"{category}: expected a nonnegative integer count")

    seen, expected = set(), Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        if next(rows, None) != ["record_id", "category"]:
            raise ValueError("expected CSV header record_id,category")
        for row in rows:
            if len(row) != 2:
                raise ValueError(f"line {rows.line_num}: expected two columns")
            key = _text(row[0], f"line {rows.line_num} record_id")
            if key in seen:
                raise ValueError(f"line {rows.line_num}: duplicate record_id")
            seen.add(key)
            expected[_text(row[1], f"line {rows.line_num} category")] += 1
    if not seen:
        raise ValueError("no records in source CSV")
    issues = []
    for label in sorted(expected.keys() | plotted.keys()):
        if expected[label] != plotted.get(label):
            issues.append(f"{label}: source={expected[label]}, plotted={plotted.get(label, 'missing')}")
    if issues:
        return "FAIL", issues
    return "PASS", [f"{len(seen)} records; per-category counts match"]


def _scale(panel):
    _object(panel, ("panel", "unit", "cmap", "norm", "vmin", "vmax"), ("center", "cmap_digest"))
    if "cmap_digest" in panel:
        digest = _text(panel["cmap_digest"], "cmap_digest")
        if not re.fullmatch("[0-9a-f]{64}", digest):
            raise ValueError("cmap_digest must be a SHA-256 hex digest")
    for field in ("panel", "unit", "cmap"):
        _text(panel[field], field)
    lo, hi = (_number(panel[key], key) for key in ("vmin", "vmax"))
    if not lo < hi:
        raise ValueError("expected vmin < vmax")
    if panel["norm"] == "two-slope":
        if not lo < _number(panel.get("center"), "center") < hi:
            raise ValueError("expected vmin < center < vmax")
    elif panel["norm"] != "linear" or "center" in panel:
        raise ValueError("expected linear without center, or two-slope with center")


def _heatmaps(entry, directory):
    _object(entry, ("group", "panels"))
    panels = _list(entry["panels"], "panels")
    if len(panels) < 2:
        raise ValueError("a comparison needs at least two heatmaps")
    first, seen, issues = panels[0], set(), []
    for panel in panels:
        _scale(panel)
        name = panel["panel"]
        if name in seen:
            raise ValueError(f"duplicate panel: {name}")
        seen.add(name)
        for field in ("unit", "vmin", "vmax", "cmap", "norm", "center"):
            if panel.get(field) != first.get(field):
                issues.append(f"{field}: {first['panel']}={first.get(field)}, {name}={panel.get(field)}")
    digests = {panel["cmap_digest"] for panel in panels if "cmap_digest" in panel}
    if len(digests) > 1:
        issues.append("cmap_digest: sampled RGBA colours differ")
    if issues:
        return "FAIL", issues
    if digests and not all("cmap_digest" in panel for panel in panels):
        return "NOT_CHECKED", ["Only some panels supply sampled colours. Recapture all panels."]
    fields = "declared units, limits, colour map name and norm"
    if digests:
        fields += ", plus sampled RGBA colours"
    return "PASS", [f"{len(seen)} heatmaps; {fields} match"]


_ORIGINS = {
    "schematic": "Label illustrations as schematic, not measured data.",
    "simulated": "Identify simulated inputs and assumptions; distinguish them from observations.",
    "clinical": "Verify provenance, reuse permission and de-identification before sharing.",
    "unknown": "Trace the source and label the data origin before sharing.",
}


def _review(entry, directory):
    _object(entry, ("panel",), ("origin", "roles"))
    prompts = []
    if "origin" in entry:
        origin = _text(entry["origin"], "origin")
        if origin not in _ORIGINS:
            raise ValueError("unknown origin; choose " + ", ".join(_ORIGINS))
        prompts.append(_ORIGINS[origin])
    if "roles" in entry:
        roles = _list(entry["roles"], "roles")
        for role in roles:
            if role not in ("training", "inference", "reference"):
                raise ValueError("roles must be training, inference or reference")
        prompts.append(f"Trace {', '.join(roles)} arrows against the methods. Separate training "
                       "targets and evaluation references from inputs available at inference.")
    if not prompts:
        raise ValueError("supply origin and/or roles for author review")
    return "NOT_CHECKED", prompts


_CHECKS = {"counts": ("panel", _counts), "heatmaps": ("group", _heatmaps),
           "author_review": ("panel", _review)}
_ERRORS = (ValueError, OSError, csv.Error, OverflowError, RuntimeError)


def audit(manifest):
    """Read a JSON manifest, returning a JSON-compatible report without modifying inputs."""
    checks = []
    try:
        path = Path(manifest).resolve()
        data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique_keys)
        _object(data, (), _CHECKS)
        if not data:
            raise ValueError("declare at least one audit section")
        for section, entries in data.items():
            key, check = _CHECKS[section]
            labels = set()
            for i, entry in enumerate(_list(entries, section)):
                name = f"{section}[{i}]"
                try:
                    if not isinstance(entry, dict):
                        raise ValueError("expected an object")
                    label = _text(entry.get(key), key)
                    name = f"{section} {label}"
                    if label in labels:
                        raise ValueError(f"duplicate {key} in {section}")
                    labels.add(label)
                    status, details = check(entry, path.parent)
                except _ERRORS as error:
                    status, details = "FAIL", [str(error)]
                checks.append(dict(name=name, status=status, details=details))
    except _ERRORS as error:
        checks.append(dict(name="manifest", status="FAIL", details=[str(error)]))
    states = {row["status"] for row in checks}
    status = "FAIL" if "FAIL" in states else "NOT_CHECKED" if "NOT_CHECKED" in states else "PASS"
    return dict(status=status, checks=checks,
                scope="Declared data only. Rendered figures and scientific validity require author review.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--json", action="store_true", help="print a machine-readable report")
    args = parser.parse_args(argv)
    report = audit(args.manifest)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for row in report["checks"]:
            separator = " " if row["status"] == "NOT_CHECKED" else "; "
            print(f"{row['status']:12s} {row['name']}: " + separator.join(row["details"]))
        print(report["scope"])
    return {"PASS": 0, "FAIL": 1, "NOT_CHECKED": 2}[report["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
