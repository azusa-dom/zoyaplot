"""Three estimators evaluated on the same simulated targets and random draws."""

import numpy as np

from .common import (
    BLACK,
    BLUE,
    GREY,
    RED,
    RULE,
    THEME,
    divider,
    export,
    grid,
    label_key,
    note,
    sheet,
    table,
    write_csv,
)

N = 240
NAMES = ("Offset", "Compression", "Rising noise")
COLOURS = (BLUE, RED, "#" + THEME.tokens["color"]["schematic"]["indigo"])
BANDS = ("4–8", "8–12", "12–16", "16–20")
TOL = 2


def simulate():
    x = np.linspace(4, 20, N, endpoint=False) + 8 / N
    z = np.random.default_rng(752).normal(size=N)
    y = np.array(
        [x + 1.4 + 0.85 * z, 12 + 0.72 * (x - 12) + 0.85 * z, x + (0.25 + 0.15 * (x - 4)) * z]
    )
    return x, y


def stats(x, y):
    d = y - x
    return [
        len(x),
        d.mean(),
        d.std(ddof=1),
        np.abs(d).mean(),
        np.sqrt(np.mean(d**2)),
        *np.quantile(d, [0.05, 0.95]),
        int((np.abs(d) > TOL).sum()),
    ]


def blocks(x, y):
    for i, label in enumerate((*BANDS, "Pooled")):
        sl = slice(i * 60, (i + 1) * 60) if i < 4 else slice(None)
        for j, name in enumerate(NAMES):
            yield label, name, *stats(x[sl], y[j, sl])


def draw():
    f = sheet(117)
    x, y = simulate()
    f.head(
        3.9,
        "a",
        "Estimates against a known target",
        right="Simulation  ·  240 matched targets  ·  mm",
    )
    for j, (values, c, name) in enumerate(zip(y, COLOURS, NAMES)):
        xx = 10.4 + j * 52
        note(f, xx + 20.5, 8.4, name, bold=True, color=c)
        a = f.ax(xx, 10.3, 42.2, 28.9)
        grid(a)
        a.plot([3, 21], [3, 21], lw=0.8, c=BLACK, ls="--")
        a.scatter(x, values, s=5.2, fc=c, ec="none", alpha=0.60)
        a.set(xlim=(3, 21), ylim=(0, 26), xticks=[4, 8, 12, 16, 20], yticks=[0, 6, 12, 18, 24])
        a.tick_params(labelbottom=False)
        if j == 0:
            a.set_ylabel("Estimate (mm)")
        a.text(
            0.04,
            0.96,
            f"r = {np.corrcoef(x,values)[0,1]:.3f}",
            va="top",
            transform=a.transAxes,
            fontsize=7,
            weight="bold",
        )
        a = f.ax(xx, 41.0, 42.2, 21)
        a.axhspan(-TOL, TOL, fc=f.th.PALE, lw=0)
        a.axhline(0, lw=0.55, c=GREY)
        for sign in [-1, 1]:
            a.axhline(sign * TOL, c=GREY, ls=":", lw=0.65)
        a.scatter(x, values - x, s=5, fc=c, ec="none", alpha=0.68)
        a.set(
            xlim=(3, 21),
            ylim=(-7.5, 7.5),
            xticks=[4, 8, 12, 16, 20],
            yticks=[-6, -3, 0, 3, 6],
            xlabel="Target (mm)",
        )
        if j == 0:
            a.set_ylabel("Error (mm)")
        k = int((np.abs(values - x) > TOL).sum())
        a.text(0.04, 0.95, f"{k}/{N} outside ±2 mm", transform=a.transAxes, fontsize=7, va="top")
    divider(f, 70.8)
    f.head(75, "b", "Absolute error", right="Empirical CDF", rx=62)
    f.head(75, "c", "Signed error by target range", x=65, right="Mean ± 1 SD")
    a = f.ax(11.2, 82, 49.2, 26.5)
    grid(a)
    a.axvline(TOL, c=GREY, lw=0.65, ls=":")
    for j, (v, c, ls) in enumerate(zip(y, COLOURS, ["-", "--", ":"])):
        a.step(
            np.r_[0, np.sort(abs(v - x)), 7],
            np.r_[0, np.arange(1, N + 1) / N, 1] * 100,
            where="post",
            ls=ls,
            c=c,
        )
        label_key(f, [84, 104, 132][j], 80, NAMES[j], c, ["o", "s", "^"][j], ls)
    a.set(
        xlim=(0, 7),
        ylim=(0, 104),
        xlabel="Absolute error (mm)",
        xticks=[0, 2, 4, 6],
        ylabel="Within threshold (%)",
        yticks=[0, 25, 50, 75, 100],
    )
    note(f, 65.2, 80, "Target (mm)", align="left", bold=True, color=BLACK)
    a = f.ax(80.2, 82, 76.5, 26.5)
    a.axvspan(-TOL, TOL, fc=f.th.PALE, lw=0)
    a.axvline(0, c=GREY, lw=0.65, ls="--")
    for i, title in enumerate(BANDS):
        note(f, 78.8, 86.0 + i * 6.625, title, align="right", color=BLACK)
        if i:
            a.axhline(i - 0.5, c=RULE, lw=0.45)
        for j, c in enumerate(COLOURS):
            d = (y[j] - x)[i * 60 : i * 60 + 60]
            a.errorbar(
                d.mean(),
                i + (j - 1) * 0.25,
                xerr=d.std(ddof=1),
                color=c,
                marker=["o", "s", "^"][j],
                lw=0.8,
                ms=3.3,
                mfc="white" if j == 1 else c,
                mew=0.7,
                capsize=1.6,
            )
    a.set(
        xlim=(-3.5, 3.5),
        xticks=np.arange(-3, 4),
        ylim=(3.5, -0.5),
        yticks=[],
        xlabel="Estimate − target (mm)",
    )
    return f


def generate(out):
    x, y = simulate()
    write_csv(
        out, "targets", ["target_mm", "offset_mm", "compression_mm", "rising_noise_mm"], zip(x, *y)
    )
    rows = list(blocks(x, y))
    write_csv(
        out,
        "agreement",
        [
            "target_band_mm",
            "mechanism",
            "n",
            "mean_error",
            "sd_error",
            "mae",
            "rmse",
            "p05_error",
            "p95_error",
            "outside_2mm",
        ],
        rows,
    )
    formatted = []
    for band, name, n, mean, sd, mae, rms, p5, p95, k in rows:
        head = band if name == NAMES[0] else ""
        if head == "Pooled":
            head = r"\textbf{Pooled}"
        formatted.append(
            [
                head,
                name,
                n,
                rf"${mean:+.2f}$",
                f"{sd:.2f}",
                f"{mae:.2f}",
                f"{rms:.2f}",
                rf"$[{p5:+.2f},\,{p95:+.2f}]$",
                rf"{k} ({k/n:.1%})".replace("%", r"\%"),
            ]
        )
    table(out, "agreement", formatted, [3, 6, 9, 12])
    export(out, "agreement", draw())
