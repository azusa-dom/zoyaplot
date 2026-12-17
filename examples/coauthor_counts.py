"""Worked author–AI example: compare the actual count bars with a synthetic ledger."""

import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path
import shutil

from zoyaplot import Fig
from zoyaplot.audit import audit, capture_bars


DEMO_SOURCE = Path(__file__).parent / "audit" / "records.csv"
CATEGORIES = ["global", "combined", "segmental"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo-error", action="store_true",
                        help="intentionally swap two plotted groups; expect exit 1")
    args = parser.parse_args()
    out = Path(os.environ.get("ZOYAPLOT_OUT", Path(__file__).parent / "out" / "coauthor"))
    out.mkdir(exist_ok=True, parents=True)

    # The ledger stays independent of the plotted artists in the audit.
    source = out / "synthetic_records.csv"
    shutil.copyfile(DEMO_SOURCE, source)
    with source.open(newline="", encoding="utf-8") as stream:
        counts = Counter(row["category"] for row in csv.DictReader(stream))
    plotted = [counts[k] for k in CATEGORIES]
    if args.demo_error:
        plotted[1], plotted[2] = plotted[2], plotted[1]

    fig = Fig()
    th = fig.th
    if th.tokens.get("profile") == "zoya-screen":
        ax = fig.content_ax()
    else:
        ax = fig.ax(15, 14, fig.w - 20, fig.h - 25)
    title = "Training example with a wrong category" if args.demo_error else "Record counts by reporting category"
    fig.head(6, "a", title, right="Synthetic example")
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=th.RULE)
    shade = [th.NAVY, th.GREY, th.NAVY]
    bars = ax.bar(CATEGORIES, plotted, color=shade, width=.50, linewidth=0)
    ax.bar_label(bars, padding=4, fontsize=th.size["label"])
    ax.set(ylabel="Records", ylim=(0, 3.8), yticks=range(4))

    name = "coauthor_counts_bad" if args.demo_error else "coauthor_counts"
    manifest = out / f"{name}.audit.json"
    manifest.write_text(json.dumps({"counts": [{
        "panel": "a", "source": source.name,
        "plotted": capture_bars(CATEGORIES, bars),
    }]}, indent=2) + "\n", encoding="utf-8")
    warnings = fig.save(name, out=out, png_dpi=400, preview=True)
    report = audit(manifest)
    for row in report["checks"]:
        print(f"{row['status']}: " + "; ".join(row["details"]))
    return 1 if warnings else {"PASS": 0, "FAIL": 1, "NOT_CHECKED": 2}[report["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
