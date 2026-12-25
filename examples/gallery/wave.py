"""Angular averaging on a synthetic shell. No anatomical or measured inputs."""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgba
from scripts.plot_support import annotate_svg
from zoyaplot._config import DEFAULT_PROFILE
from matplotlib.collections import PolyCollection

from .common import (
    BLACK,
    BLUE,
    GREY,
    RED,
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

PHASES = (0, 0.20, 0.40, 0.60)
WINDOWS = (15, 30, 60)
MODES = (2, 3, 5)
AMPLITUDES = (2.7, 1.4, 1.15)
ANGLE = np.arange(-180, 180)
HEIGHT = np.linspace(0, 1, 101)
COLOURS = (BLUE, GREY, RED)
STYLES = ("-", "--", ":")
POINTS = ("o", "s", "^")


def response(order, width):
    """Exact gain for a centred box, full angular width in degrees."""
    return np.sinc(np.asarray(order) * np.asarray(width) / 360)


def field(angle, h, t, width=0):
    """Radial offset from the rest surface, in mm. Time is a fraction of one cycle."""
    phase = 2 * np.pi * t
    x = np.radians(angle) + 1.7 * (h - 0.5) - phase
    a, b, c = response(MODES, width) * AMPLITUDES
    low = a * (0.8 + 0.2 * np.cos(phase)) * np.cos(2 * x)
    mid = b * (0.7 + 0.3 * np.cos(2 * phase - 0.5)) * np.sin(3 * x + phase)
    centre = 0.5 + 0.26 * np.sin(phase)
    envelope = 0.20 + 0.80 * np.exp(-(((h - centre) / 0.30) ** 2))
    high = c * envelope * np.cos(5 * x + 1.65 * np.sin(6 * h + phase) - 2 * phase)
    return low + mid + high


def shell(ax, t, cmap):
    """Orthographic projection of a quadrilateral mesh viewed from above the rim."""
    theta, h = np.meshgrid(np.linspace(-180, 180, 73), np.linspace(0, 1, 37))
    u = field(theta, h, t)
    radius = 29 * np.sqrt(1 - (0.96 * (1 - h)) ** 2) + u
    theta = np.radians(theta)
    x, y, z = radius * np.sin(theta), -radius * np.cos(theta), 62 * (h - 0.54)
    elevation, tilt = np.radians([21, -14])
    v = y * np.sin(elevation) + z * np.cos(elevation)
    depth = z * np.sin(elevation) - y * np.cos(elevation)
    vertices = np.stack(
        (x * np.cos(tilt) - v * np.sin(tilt), x * np.sin(tilt) + v * np.cos(tilt), depth, u), -1
    )
    quads = np.stack(
        (vertices[:-1, :-1], vertices[:-1, 1:], vertices[1:, 1:], vertices[1:, :-1]), 2
    ).reshape(-1, 4, 4)
    quads = quads[quads[:, :, 2].mean(1).argsort()]
    colours = cmap(0.5 + quads[:, :, 3].mean(1) / 11)
    ax.add_collection(
        PolyCollection(
            quads[:, :, :2],
            closed=True,
            facecolors=colours,
            linewidths=0.40,
            gid=f"phase_{int(100*t)}",
            edgecolors=to_rgba(BLACK, 0.27),
        )
    )
    ax.set(xlim=(-32, 40), ylim=(-37, 44), aspect="equal")
    ax.axis("off")


def draw(draft=False):
    """The teaching draft alternates column widths. Both layouts use the same arrays."""
    shift = 53 if draft else 0
    down = 6 if draft else 0
    bottom = 2 * down
    f = sheet(117 + bottom)
    cmap = f.th.cmap("div")
    for x, top, end in [
        (106.7, 1, 42.7),
        (106.7 - shift, 42.7, 79 + down),
        (106.7, 79 + down, 116 + bottom),
    ]:
        f.o.plot([x, x], [top, end], color=RULE, lw=0.55)
    divider(f, 42.7)
    divider(f, 79 + down)
    f.head(3.9, "a", "Simulated 3D shell")
    note(f, 68, 3.9, "Radial offset (mm)   −5.5", align="right")
    f.ramp(69.4, 1.86, 24, 2, cmap).axis("off")
    note(f, 94.7, 3.9, "+5.5", align="left")
    f.head(3.9, "b", "Phase–angle map", x=108.2, right="h = 0.5")
    f.head(47, "d" if draft else "c", "Smoothing error", x=1 + shift)
    note(f, 68 + shift, 47, "60° mean − field (mm)    −2", align="right")
    f.ramp(69.4 + shift, 44.97, 24, 2, cmap).axis("off")
    note(f, 94.7 + shift, 47, "+2", align="left")
    f.head(
        47,
        "c" if draft else "d",
        "Local time course",
        x=108.2 - 2 * shift,
        right="0°, h = 0.5",
        rx=159 - 2 * shift,
    )
    f.head(83.3 + down, "e", "Mid-height profiles")
    label_key(f, 45, 83.3 + down, "Field", BLACK, "o")
    label_key(f, 63.8, 83.3 + down, "60° mean", RED, "s", "--")
    note(f, 105, 83.3 + down, "h = 0.5", align="right")
    f.head(83.3 + down, "f", "Harmonic response", x=108.2)
    ang = np.arange(-180, 181)
    pct = np.linspace(0, 100, 401)
    for i, t in enumerate(PHASES):
        centre = 16.8 + i * 25.2
        note(f, centre, 8.4, f"Phase {100*t:.0f}%", bold=True, color=BLACK)
        shell(f.ax(centre - 14.5, 9.3, 27.7, 32.3), t, cmap)
        if draft:
            for y, dx in [(53, shift), (94.7, 0)]:
                note(f, centre + dx, y, f"Phase {100*t:.0f}%", bold=True, color=BLACK)
        a = f.ax(centre - 12 + shift, 49.3 + down, 24, 21.8)
        u = field(ANGLE, HEIGHT[:, None], t)
        err = field(ANGLE, HEIGHT[:, None], t, 60) - u
        a.imshow(
            err,
            cmap=cmap,
            origin="lower",
            interpolation="nearest",
            aspect="auto",
            vmin=-2,
            vmax=2,
            extent=(-180.5, 179.5, -0.005, 1.005),
        )
        a.axhline(0.5, color=BLACK, ls=(0, (3, 2.4)), lw=0.55)
        a.set(xticks=[], yticks=[], xlim=(-180.5, 179.5))
        for spine in a.spines.values():
            spine.set_linewidth(0.4)
        note(f, centre + shift, 75.5 + down, f"{np.sqrt(np.mean(err**2)):.2f} mm RMS", color=BLACK)
        a = f.ax(centre - 12, 86.3 + bottom, 24, 19.8)
        grid(a)
        ref = field(ang, 0.5, t)
        smoothed = field(ang, 0.5, t, 60)
        a.axhline(0, color=RULE, lw=0.6)
        a.fill_between(ang, ref, smoothed, color="#F6D8DF")
        for curve, col, marker, style in [(ref, BLACK, "o", "-"), (smoothed, RED, "s", "--")]:
            a.plot(
                ang,
                curve,
                color=col,
                marker=marker,
                lw=0.9,
                markevery=[180],
                mew=0.7,
                ms=3.0,
                mfc="white" if marker == "s" else col,
                ls=style,
            )
        a.set(
            xticks=[-120, 0, 120],
            xlim=(-180, 180),
            yticks=[-5, 0, 5] if not i else [],
            ylim=(-5.5, 5.5),
        )
    for pos, txt in [(51.1, "1"), (61.1, "½"), (71.3, "0")]:
        note(f, 2.25 + shift, pos + down, txt)
    note(f, 1.3, 115.6 + bottom, "Offset (mm)", align="left")
    note(f, 55, 115.6 + bottom, "Angle (°)")
    # Both left-hand rows have the same angular extent as the map.
    a = f.ax(118.5, 6.1, 38.7, 25.9)
    a.imshow(
        field(ANGLE[:, None], 0.5, pct[:-1] / 100),
        origin="lower",
        interpolation="nearest",
        extent=(-0.125, 99.875, -180.5, 179.5),
        vmin=-5.5,
        vmax=5.5,
        cmap=cmap,
        aspect="auto",
    )
    for t in PHASES:
        a.axvline(100 * t, color=BLACK, lw=0.55, ls=(0, (3, 2.4)))
    a.axhline(0, color=BLACK, lw=0.7)
    a.set(xticks=[0, 25, 50, 75, 100], yticks=[-150, 0, 150], xlabel="Phase (%)")
    a.set_yticklabels(["−150°", "0°", "150°"])
    a = f.ax(118.5 - 2 * shift, 54, 38.7, 14.5 + down)
    grid(a)
    label_key(f, 110 - 2 * shift, 51.7, "Field", BLACK, "o")
    label_key(f, 132 - 2 * shift, 51.7, "60° mean", RED, "s", "--")
    for w, c, m, ls in [(0, BLACK, "o", "-"), (60, RED, "s", "--")]:
        a.plot(
            pct,
            field(0, 0.5, pct / 100, w),
            color=c,
            marker=m,
            ms=3.0,
            mew=0.7,
            lw=0.95,
            ls=ls,
            markevery=[0, 80, 160, 240],
            mfc="white" if w else c,
        )
    a.set(
        xlim=(-1, 101),
        ylim=(-5.5, 5.5),
        xticks=[0, 25, 50, 75, 100],
        yticks=[-5, 0, 5],
        xlabel="Phase (%)",
        ylabel="mm",
    )
    a = f.ax(118.5, 91 + down, 38.7, 15.1 + down)
    grid(a)
    orders = np.arange(1, 9)
    for i, width in enumerate(WINDOWS):
        label_key(f, 109 + i * 17, 88.2 + down, f"{width}°", COLOURS[i], POINTS[i], STYLES[i])
        a.plot(
            orders,
            response(orders, width),
            color=COLOURS[i],
            marker=POINTS[i],
            ms=2.9,
            mew=0.75,
            lw=1,
            ls=STYLES[i],
            mfc="white" if i == 1 else COLOURS[i],
        )
    a.set(
        xticks=orders,
        xlim=(0.8, 8.2),
        yticks=[0, 0.5, 1],
        ylim=(-0.32, 1.06),
        xlabel="Angular order",
        ylabel="Gain",
    )
    return f


def measure(t, width):
    args = (ANGLE, HEIGHT[:, None], t)
    u = field(*args)
    mean = field(*args, width)
    error = mean - u
    absolute = np.abs(error)
    return [
        round(t * 100),
        width,
        np.sqrt(np.mean(error**2)),
        absolute.mean(),
        np.quantile(absolute, 0.95),
        absolute.max(),
        u.max(),
        mean.max(),
        *response(MODES, width),
    ]


def generate(out):
    rows = [measure(t, w) for t in PHASES for w in WINDOWS]
    write_csv(
        out,
        "wave",
        [
            "phase_pct",
            "width_deg",
            "rmse_mm",
            "mae_mm",
            "p95_abs_mm",
            "max_abs_mm",
            "field_max_mm",
            "mean_max_mm",
            "gain_2",
            "gain_3",
            "gain_5",
        ],
        rows,
    )
    write_csv(
        out,
        "profiles",
        ["phase_pct", "angle_deg", "height_fraction", "field_mm", "mean_60_mm"],
        (
            [round(t * 100), deg, 0.5, x, y]
            for t in PHASES
            for deg, x, y in zip(ANGLE, field(ANGLE, 0.5, t), field(ANGLE, 0.5, t, 60))
        ),
    )
    table(
        out,
        "wave",
        [[t if w == 15 else "", w, *(f"{x:.3f}" for x in values)] for t, w, *values in rows],
        [3, 6, 9],
    )
    export(out, "wave", draw())
    contract = dict(role="div", vmin=-5.5, vmax=5.5, center=0, norm="two-slope")
    annotate_svg(
        out / "wave.svg", {f"phase_{int(t*100)}": contract for t in PHASES}, profile=DEFAULT_PROFILE
    )
    draft = draw(draft=True)
    try:
        issues = draft.check()
        if issues:
            raise ValueError(issues)
        draft.f.savefig(out / "wave-draft.png", dpi=300)
    finally:
        plt.close(draft.f)
