"""Matched RMSE with two different errors. All signals are constructed.

Run from the repository root using python -m examples.compact_paper.
The PDF chart, source CSV and LaTeX rows are derived from the same arrays.
"""

import csv
from importlib import import_module
import os
from pathlib import Path
from shutil import copyfile

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

from zoyaplot import Fig, Theme
from zoyaplot._config import load_tokens

cp = import_module("skills.compact-paper.scripts.compact_plot")


def signals():
    phase = np.arange(256) / 256  # one period, endpoint excluded
    ref = np.sin(2 * np.pi * phase)
    lag = 1 / 16
    # The L2 norm of a one-period sine difference scales as 2 sin(pi * lag).
    return phase, {
        "Reference": ref,
        "Attenuation": (1 - 2 * np.sin(np.pi * lag)) * ref,
        "Delay": np.sin(2 * np.pi * (phase - lag)),
    }


def summary(phase, curves):
    ref = curves["Reference"]
    for name, y in curves.items():
        peak = np.argmax(y)
        yield name, np.sqrt(np.mean((y - ref) ** 2)), y[peak], phase[peak]


def draw(phase, curves):
    theme = Theme(load_tokens(str(cp.PROFILE))).apply()
    fig = Fig(160, 56, th=theme)
    fig.head(3.9, "a", "Constructed signals", x=0.8)
    fig.head(3.9, "b", "Signed error", x=81.5, right="Approximation − reference")
    a = fig.ax(11.5, 11.2, 63.6, 33.9)
    b = fig.ax(92.2, 11.2, 63.6, 33.9)
    a.set(ylabel="Signal", ylim=(-1.14, 1.14), yticks=[-1, -0.5, 0, 0.5, 1])
    b.set(ylabel="Error", ylim=(-0.46, 0.46), yticks=[-0.4, -0.2, 0, 0.2, 0.4])
    for ax in (a, b):
        ax.set(xlabel="Phase (cycles)", xlim=(0, 1), xticks=[0, 0.25, 0.5, 0.75, 1])
        ax.axhline(0, lw=0.5, color=theme.RULE)
    fig.rule(6.15, x0=81.5, x1=159, color=theme.RULE, lw=0.5)
    fig.t(81.5, 9.3, "Same RMSE, different peak amplitude and timing", size=theme.size["note"])
    styles = {
        "Reference": (theme.K, ":", None),
        "Attenuation": (theme.NAVY, "-", "o"),
        "Delay": (theme.RED, "--", "s"),
    }
    for label, y in curves.items():
        color, ls, marker = styles[label]
        kwargs = dict(
            color=color,
            ls=ls,
            marker=marker,
            markevery=(16 if label == "Delay" else 0, 32),
            ms=2.6,
            mew=0.5,
        )
        a.plot(phase, y, label=label, **kwargs)
        if label != "Reference":
            b.plot(phase, y - curves["Reference"], **kwargs)
    a.legend(
        loc="lower center",
        bbox_to_anchor=(0.46, 1.01),
        ncol=3,
        borderaxespad=0,
        columnspacing=1.2,
        handlelength=2,
        handletextpad=0.45,
        borderpad=0.15,
    )
    return fig


def write_example(out):
    phase, curves = signals()
    rows = list(summary(phase, curves))
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    targets = ["signals.csv", "rows.tex", "comparison.tex", "compact-tables.tex"]
    for name in targets:
        if (out / name).exists() or (out / name).is_symlink():
            raise FileExistsError(
                f"{out / name} already exists. Set ZOYAPLOT_OUT to a new directory."
            )
    with mpl.rc_context():
        fig = draw(phase, curves)
        try:
            issues = fig.check() + cp.preflight(fig.f)
            if issues:
                raise ValueError(f"Inspect labels at print size: {issues}")
            cp.export(fig.f, out / "signals")
        finally:
            plt.close(fig.f)
    with (out / "signals.csv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["Phase", *curves])
        writer.writerows(zip(phase, *curves.values()))
    with (out / "rows.tex").open("x", encoding="utf-8") as stream:
        stream.write("\\newcommand{\\SignalRows}{%\n")
        for index, (name, rmse, peak, time) in enumerate(rows):
            if index:
                stream.write("\\PRow\n")
            stream.write(f"{name} & {rmse:.4f} & {peak:.4f} & {time:.4f} " + r"\\" + "\n")
        stream.write("}\n")
    copyfile(Path(__file__).with_name("compact_paper.tex"), out / "comparison.tex")
    copyfile(cp.PROFILE / "compact-tables.tex", out / "compact-tables.tex")


if __name__ == "__main__":
    write_example(os.environ.get("ZOYAPLOT_OUT", Path(__file__).parent / "out/compact-paper"))
