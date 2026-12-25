"""Worked author–AI example: compare the actual count bars with a synthetic ledger."""

import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path
import shutil

from zoyaplot import Fig, Theme
from zoyaplot._config import load_tokens
from zoyaplot.audit import audit, capture_bars


DEMO_SOURCE = Path(__file__).parent / "audit" / "records.csv"
CATEGORIES = ["global", "combined", "segmental"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--demo-error", action="store_true",
                      help="intentionally swap two plotted groups; expect exit 1")
    mode.add_argument("--draft-layout", action="store_true",
                      help="simulate the loose first draft; draw exactly the same data")
    mode.add_argument("--practice-draft", action="store_true",
                      help="teaching challenge with both loose layout and a count error; expect exit 1")
    args = parser.parse_args()
    wrong_counts = args.demo_error or args.practice_draft
    out = Path(os.environ.get("ZOYAPLOT_OUT", Path(__file__).parent / "out" / "coauthor"))
    out.mkdir(exist_ok=True, parents=True)

    # The ledger stays independent of the plotted artists in the audit.
    source = out / "synthetic_records.csv"
    shutil.copyfile(DEMO_SOURCE, source)
    with source.open(newline="", encoding="utf-8") as stream:
        counts = Counter(row["category"] for row in csv.DictReader(stream))
    plotted = [counts[k] for k in CATEGORIES]
    if wrong_counts:
        plotted[1], plotted[2] = plotted[2], plotted[1]

    if args.draft_layout or args.practice_draft:
        # Deliberately loose draft for teaching. The public default is unchanged.
        tokens = load_tokens()
        tokens.setdefault("rc", {})
        tokens["type"]["size_pt"].update(
            panel=8.2, title=7.0, body=6.5, label=6.5, note=6.5, head_note=6.5,
        )
        tokens["type"]["min_pt"] = 6.0
        tokens["rc"].update({"axes.labelsize": 6.5, "xtick.labelsize": 6.3, "ytick.labelsize": 6.3})
        fig = Fig(160, 82, th=Theme(tokens).apply())
        ax = fig.ax(24, 24, 112, 34)
        top, left, right = 16, 12, 148
    else:
        fig = Fig()
        ax = (fig.content_ax() if fig.th.tokens.get("profile") in ("zoya-screen","v107")
              else fig.ax(15, 14, fig.w - 20, fig.h - 25))
        top, left, right = 4.1 if fig.th.tokens.get("profile") == "v107" else 6, None, None
    th = fig.th
    title = "Training example with a wrong category" if args.demo_error else "Record counts by reporting category"
    fig.head(top, "a", title, x=left,
             right="PRACTICE ONLY: CONTAINS AN ERROR" if args.practice_draft else "Synthetic example", rx=right)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=th.RULE)
    shade = [th.NAVY, th.GREY, th.NAVY]
    bars = ax.bar(CATEGORIES, plotted, color=shade, width=.50, linewidth=0)
    ax.bar_label(bars, padding=4, fontsize=th.size["label"])
    ax.set(ylabel="Records", ylim=(0, 3.8), yticks=range(4))

    suffix = ("_practice_draft" if args.practice_draft else "_bad" if args.demo_error
              else "_draft" if args.draft_layout else "")
    name = f"coauthor_counts{suffix}"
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
