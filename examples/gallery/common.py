"""Shared drawing primitives and publication of tabular source data."""

import csv
from pathlib import Path
import shutil

import matplotlib.pyplot as plt
from zoyaplot import Fig, Theme
from zoyaplot._config import load_tokens, DEFAULT_PROFILE

HERE = Path(__file__).parent
THEME = Theme(load_tokens(DEFAULT_PROFILE))
BLUE, RED, BLACK, GREY, RULE = THEME.NAVY, THEME.RED, THEME.K, THEME.NOTE, THEME.RULE


def sheet(height):
    return Fig(160, height, th=THEME.apply())


def note(fig, x, y, text, *, align="center", bold=False, color=GREY):
    return fig.t(x, y, text, size=7, ha=align, color=color, weight="bold" if bold else "normal")


def divider(fig, y, x=1, end=159):
    fig.rule(y, x0=x, x1=end, color=RULE, lw=0.5)


def label_key(fig, x, y, name, color, marker, ls="-"):
    fig.o.plot([x, x + 6], [y - 0.85] * 2, color=color, lw=1, ls=ls)
    fig.o.plot(
        x + 3,
        y - 0.85,
        color=color,
        marker=marker,
        ms=3,
        mew=0.7,
        mfc="white" if marker == "s" else color,
    )
    note(fig, x + 7.2, y, name, align="left", bold=True, color=color)


def grid(ax):
    ax.set_axisbelow(True)
    ax.grid(axis="y", lw=0.45)
    ax.spines[["right", "top"]].set_visible(False)


def write_csv(out, name, header, rows):
    with (out / (name + ".csv")).open("x", encoding="utf8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def table(out, name, rows, sections=()):
    lines = [r"\newcommand{\GalleryRows}{%"]
    for i, row in enumerate(rows):
        if i in sections:
            lines.append(r"\PGroup")
        lines.append(" & ".join(map(str, row)) + r" \\")
    lines.append("}")
    (out / (name + "-rows.tex")).write_text("\n".join(lines) + "\n", encoding="utf8")
    shutil.copyfile(HERE / (name + ".tex"), out / (name + ".tex"))


def export(out, name, fig):
    try:
        issues = fig.save(name, out=out, png_dpi=300)
        if issues:
            raise ValueError(f"{name} requires layout review: {issues}")
    finally:
        plt.close(fig.f)
