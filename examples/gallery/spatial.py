"""Angular averaging of a local radial displacement on a synthetic annulus."""

from math import erf, sqrt, log, pi

import numpy as np
from matplotlib.patches import Wedge

from .common import (
    BLUE,
    RED,
    BLACK,
    GREY,
    RULE,
    divider,
    export,
    grid,
    label_key,
    note,
    sheet,
    table,
    write_csv,
)

WIDTHS = (12, 30, 60)
ARCS = (15, 30, 60, 120)
W = 30
AMP = 6
BASE = 2
K = 2 * sqrt(log(2))


def feature(angle, width=W):
    return np.exp(-((K * angle / width) ** 2))


def retention(arc, width=W, centre=0):
    """Exact box mean of a unit Gaussian over a sector away from the wrap."""
    a = K / width
    return sqrt(pi) / (2 * a * arc) * (erf(a * (centre + arc / 2)) - erf(a * (centre - arc / 2)))


def pulse(phase):
    return np.sin(np.pi * phase) ** 2


def tiles(f):
    coords = np.linspace(-34, 34, 360, endpoint=False) + 34 / 360
    x, y = np.meshgrid(coords, coords)
    r, angle = np.hypot(x, y), np.degrees(np.arctan2(x, y))
    theta = np.arange(-180, 180, 12) * np.pi / 180
    ex, ey = np.sin(theta), np.cos(theta)
    # Invert the radial motion at fixed polar angle to draw a material grid.
    for i, p in enumerate((0, 0.25, 0.5)):
        shift = (BASE + AMP * feature(angle)) * pulse(p)
        r0 = r + shift
        scale = r0 / r
        wall = (r0 >= 16) & (r0 <= 29)
        lines = (np.cos(x * scale) * np.cos(y * scale)) ** 2
        intensity = np.where(wall, 0.93 - 0.70 * lines**0.45, 0.07)
        xx = 1 + i * 25.8
        for row in range(2):
            ax = f.ax(xx, 5.45 + row * 25.8, 25.3, 25.3)
            if row == 0:
                ax.imshow(
                    intensity,
                    extent=(-34, 34, -34, 34),
                    origin="lower",
                    vmin=0,
                    vmax=1,
                    cmap="gray",
                    interpolation="nearest",
                )
                d = pulse(p) * (BASE + AMP * feature(np.degrees(theta)))
                if i:
                    ax.quiver(
                        31 * ex,
                        31 * ey,
                        -d * ex,
                        -d * ey,
                        color="white",
                        angles="xy",
                        scale_units="xy",
                        scale=1,
                        width=0.011,
                    )
                else:
                    ax.plot([-30, -20], [-29, -29], c="white", lw=1.4)
                ax.text(
                    0,
                    -1,
                    f"{int(100*p)}%",
                    color="white",
                    ha="center",
                    va="center",
                    fontsize=7,
                    weight="bold",
                )
            else:
                fixed = (r >= 16) & (r <= 29)
                field = f.th.cmap("div")(shift / 8)
                field[~fixed, :3] = 0.07
                ax.imshow(field, extent=(-34, 34, -34, 34), origin="lower", interpolation="nearest")
                ax.text(
                    0,
                    -1,
                    f"{8*pulse(p):.0f}",
                    ha="center",
                    va="center",
                    color="white",
                    fontsize=8,
                    weight="bold",
                )
                for s in (-1, 1):
                    a = s * np.pi / 12
                    ax.plot(
                        np.sin(a) * np.array([12, 32]),
                        np.cos(a) * np.array([12, 32]),
                        lw=0.7,
                        color="white",
                        ls="--",
                    )
            ax.axis("off")


def ring(f, x, y, size, arc):
    # Angle is measured clockwise from the vertical.
    ax = f.ax(x, y, size, size)
    for a, b, c in [(0, 360, BLUE), (90 - arc / 2, 90 + arc / 2, RED)]:
        ax.add_patch(
            Wedge((0, 0), 1, a, b, width=0.36, facecolor=c, edgecolor="white", linewidth=0.45)
        )
    ax.set(xlim=(-1.03, 1.03), ylim=(-1.03, 1.03))
    ax.axis("off")


def draw():
    f = sheet(115)
    f.o.plot([79.6, 79.6], [1, 114], color=RULE, lw=0.55)
    f.head(3.9, "a", "Radial motion", right="Simulated annulus  ·  bar 10 mm", rx=78)
    tiles(f)
    note(f, 1.3, 60.4, "Inward (mm)", align="left", bold=True, color=BLACK)
    note(f, 29, 60.4, "0")
    f.ramp(31.3, 58.45, 17.5, 2, f.th.cmap("div")).axis("off")
    note(f, 51, 60.4, "8")
    note(f, 78, 60.4, "30° sector", align="right")
    f.o.plot([55.5, 63], [59.6] * 2, c=GREY, lw=0.7, ls="--")
    divider(f, 62, 1, 78)
    f.head(66.2, "b", "Peak profile", right="Phase 50%  ·  FWHM 30°", rx=78)
    label_key(f, 10, 70.6, "Point", RED, "o")
    label_key(f, 31.7, 70.6, "60° mean", BLUE, "s", "--")
    label_key(f, 55, 70.6, "120° mean", GREY, "^", ":")
    a = f.ax(10.7, 72.9, 65, 19.5)
    grid(a)
    angles = np.arange(-90, 91)
    for arc, c, m, ls in [(0, RED, "o", "-"), (60, BLUE, "s", "--"), (120, GREY, "^", ":")]:
        v = feature(angles) if not arc else np.array([retention(arc, W, z) for z in angles])
        a.plot(
            angles,
            BASE + AMP * v,
            ls=ls,
            c=c,
            marker=m,
            ms=2.7,
            mew=0.7,
            mfc="white" if m == "s" else c,
            markevery=10,
        )
    a.set(xlim=(-90, 90), ylim=(1.5, 8.4), yticks=[2, 4, 6, 8], xticks=[], ylabel="Motion (mm)")
    for i, arc in enumerate((0, 60, 120)):
        centres = np.arange(-90, 90) + 0.5
        v = feature(centres) if not arc else np.array([retention(arc, W, z) for z in centres])
        strip = f.ax(10.7, 93.3 + i * 4.4, 65, 4)
        strip.imshow(
            (BASE + AMP * v)[None],
            cmap=f.th.cmap("div"),
            aspect="auto",
            interpolation="nearest",
            vmin=0,
            vmax=8,
            extent=(-90, 90, 0, 1),
        )
        strip.set(xticks=[], yticks=[])
        note(f, 9.6, 96.25 + i * 4.4, ["Point", "60°", "120°"][i], align="right")
    strip.set(xticks=np.arange(-90, 91, 30), xlabel="Angular position (°)")
    f.head(3.9, "c", "Time courses by sector", x=81.4, right="Centred windows")
    label_key(f, 101, 8.2, "Point", RED, "o")
    label_key(f, 127, 8.2, "Sector mean", BLUE, "s", "--")
    for i, arc in enumerate((15, 60, 120)):
        top = 10.2 + i * 15.4
        a = f.ax(103, top, 53.4, 13.6)
        grid(a)
        ring(f, 81.7, top + 0.2, 12.5, arc)
        note(f, 87.95, top + 7.3, f"{arc}°", bold=True, color=BLACK)
        p = np.linspace(0, 1, 81)
        for value, c, m, ls in [(1, RED, "o", "-"), (retention(arc), BLUE, "s", "--")]:
            a.plot(
                100 * p,
                (BASE + value * AMP) * pulse(p),
                c=c,
                ls=ls,
                marker=m,
                ms=2.7,
                mfc="white" if m == "s" else c,
                mew=0.7,
                markevery=8,
            )
        a.set(ylim=(-0.35, 8.6), xlim=(-1, 101), yticks=[0, 4, 8], xticks=[0, 25, 50, 75, 100])
        if i < 2:
            a.tick_params(labelbottom=False)
        if i == 1:
            a.set_ylabel("Motion (mm)", labelpad=0.5)
    a.set_xlabel("Cycle phase (%)")
    divider(f, 63.8, 81.3, 159)
    f.head(68, "d", "Local contrast retained", x=81.4, right="Excess above 2 mm")
    a = f.ax(93, 70.6, 63, 21.6)
    arcs = np.geomspace(6, 180, 180)
    widths = np.geomspace(6, 100, 100)
    field = np.array([[100 * retention(s, w) for s in arcs] for w in widths])
    contours = a.contour(
        arcs, widths, field, levels=[10, 25, 50, 75, 90], colors=BLUE, linewidths=0.8
    )
    a.set(xscale="log", yscale="log", ylabel="FWHM (°)", xlabel="Sector width (°)")
    a.set_xticks([6, 15, 30, 60, 120, 180], labels=["6", "15", "30", "60", "120", "180"])
    a.set_yticks([6, 12, 30, 60, 100], labels=["6", "12", "30", "60", "100"])
    a.minorticks_off()
    a.axhline(W, c=RED, ls="--", lw=0.7)
    a.plot(ARCS, [W] * 4, "o", color=RED, ms=4, mec="white", mew=0.6)
    a.clabel(
        contours,
        fmt="%d%%",
        inline_spacing=1,
        fontsize=7,
        manual=[(115, 10.8), (65, 15.26), (109, 52), (18, 15.15), (40, 58)],
    )
    divider(f, 101, 81.3, 159)
    for i, s in enumerate(ARCS):
        x = 81.2 + i * 19.8
        ring(f, x, 102.5, 10.4, s)
        note(f, x + 10.6, 106.1, f"{s}°", align="left")
        f.t(x + 10.6, 111.0, f"{100*retention(s):.0f}%", weight="bold", color=RED)
    return f


def generate(out):
    rows = []
    for w in WIDTHS:
        for s in ARCS:
            fractions = [retention(s, w, offset) for offset in (0, 10, 20)]
            peak = BASE + AMP * fractions[0]
            rows.append([w, s, peak, peak - (BASE + AMP), *np.multiply(100, fractions)])
    write_csv(
        out,
        "spatial",
        [
            "fwhm_deg",
            "sector_deg",
            "peak_mm",
            "bias_mm",
            "retained_0_pct",
            "retained_10_pct",
            "retained_20_pct",
        ],
        rows,
    )
    table(
        out,
        "spatial",
        [
            [
                w if s == ARCS[0] else "",
                s,
                f"{p:.2f}",
                rf"${b:.2f}$",
                *[f"{r:.1f}" for r in pct],
            ]
            for w, s, p, b, *pct in rows
        ],
        [4, 8],
    )
    export(out, "spatial", draw())
