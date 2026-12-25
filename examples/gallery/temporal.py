"""Peak recovery with circular box filters on repeated simulated pulses."""

import numpy as np

from .common import (
    BLACK,
    BLUE,
    RED,
    GREY,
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

FRAME = np.arange(80)
N = 96
NOISE = (0.04, 0.12, 0.24)
WINDOWS = (1, 5, 11, 21)
SWEEP = np.arange(1, 24, 2)
REF = np.exp(-0.5 * ((FRAME - 30) / 4) ** 2) + 0.36 * np.exp(-0.5 * ((FRAME - 50) / 7) ** 2)
ERROR = np.random.default_rng(391).standard_normal((N, len(FRAME)))


def simulate(sd, width):
    """Use identical noise draws across filters and scaled draws across noise levels."""
    if width % 2 != 1 or width < 1:
        raise ValueError("A centred window needs an odd positive frame count")
    x = REF + sd * ERROR
    h = width // 2
    return sum(np.roll(x, i, axis=1) for i in range(-h, h + 1)) / width


def metrics(y):
    rmse = np.sqrt(((y - REF) ** 2).mean(axis=1))
    bias = y.max(axis=1) - REF.max()
    lag = np.abs(y.argmax(axis=1) - REF.argmax())
    return rmse, bias, lag


def summary(sd, w):
    rmse, bias, lag = metrics(simulate(sd, w))
    return [
        sd,
        w,
        rmse.mean(),
        rmse.std(ddof=1),
        bias.mean(),
        np.abs(bias).mean(),
        *np.quantile(lag, [0.25, 0.5, 0.75]),
        int((lag > 2).sum()),
    ]


def sweep(sd):
    return np.array([[np.abs(values).mean() for values in metrics(simulate(sd, w))] for w in SWEEP])


def draw():
    f = sheet(110)
    f.head(3.9, "a", "Peak recovery by filter width", right="Simulated pulses  ·  noise SD 0.12")
    label_key(f, 1.5, 8.7, "Reference", BLACK, "", "--")
    label_key(f, 29, 8.7, "Trial 1", BLUE, "")
    label_key(f, 50, 8.7, "Peak", RED, "o")
    note(f, 114, 8.7, "Signed error (a.u.)    −0.65", align="right")
    f.ramp(115.4, 6.55, 33.3, 2.3, f.th.cmap("div")).axis("off")
    note(f, 158.7, 8.7, "+0.65", align="right")
    for j, w in enumerate(WINDOWS):
        left = 11.1 + 37.65 * j
        y = simulate(0.12, w)
        a = f.ax(left, 15.15, 33.1, 22.4)
        note(f, left + 16.55, 13.45, ("Raw" if w == 1 else f"{w} frames"), bold=True, color=BLACK)
        grid(a)
        a.plot(FRAME, y[0], c=BLUE, lw=1)
        a.plot(FRAME, REF, c=BLACK, ls="--", lw=0.9)
        a.plot(y[0].argmax(), y[0].max(), marker="o", ms=4, mec="white", mew=0.6, c=RED)
        a.set(xlim=(-0.5, 79.5), ylim=(-0.4, 1.35), xticks=[], yticks=[0, 0.5, 1])
        if not j:
            a.set_ylabel("Signal (a.u.)")
        else:
            a.tick_params(labelleft=False)
        a = f.ax(left, 38.6, 33.1, 17.1)
        a.imshow(
            y - REF,
            interpolation="nearest",
            origin="upper",
            aspect="auto",
            cmap=f.th.cmap("div"),
            vmin=-0.65,
            vmax=0.65,
            extent=(-0.5, 79.5, N + 0.5, 0.5),
        )
        a.set(xticks=[0, 20, 40, 60, 79], xlabel="Frame", yticks=[1, 48, 96])
        if not j:
            a.set_ylabel("Trial")
        else:
            a.set_yticks([])
    divider(f, 64.1)
    f.head(68.5, "b", "Error across window widths", right="96 paired trials per noise level")
    note(f, 1.4, 73.0, "Noise SD (a.u.)", align="left", bold=True, color=BLACK)
    colours = [BLUE, "#" + THEME.tokens["color"]["schematic"]["indigo"], RED]
    for i, c in enumerate(colours):
        label_key(
            f, 27.3 + 17 * i, 73.0, f"{NOISE[i]:.2f}", c, ["o", "s", "^"][i], ["-", "--", ":"][i]
        )
    note(f, 158.7, 73.0, "Points show means across trials", align="right")
    curves = [sweep(sd) for sd in NOISE]
    for j, (title, lim, ticks) in enumerate(
        [
            ("Waveform RMSE (a.u.)", 0.26, [0, 0.1, 0.2]),
            ("Peak MAE (a.u.)", 0.57, [0, 0.2, 0.4]),
            ("Timing MAE (frames)", 6, [0, 2, 4, 6]),
        ]
    ):
        a = f.ax(8.7 + j * 51.6, 79.6, 43.8, 21.4)
        grid(a)
        note(f, 30.6 + j * 51.6, 77.9, title, bold=True, color=BLACK)
        for i, curve in enumerate(curves):
            values = curve[:, j]
            a.plot(
                SWEEP,
                values,
                marker=["o", "s", "^"][i],
                color=colours[i],
                ms=3,
                ls=["-", "--", ":"][i],
                lw=1,
                mew=0.7,
                mfc="white" if i == 1 else colours[i],
            )
        a.set(
            ylim=(0, lim),
            yticks=ticks,
            xlim=(0.5, 23.5),
            xticks=[1, 5, 11, 17, 23],
            xlabel="Window (frames)",
        )
    return f


def generate(out):
    rows = [summary(sd, w) for sd in NOISE for w in WINDOWS]
    write_csv(
        out,
        "temporal",
        [
            "noise_sd",
            "window_frames",
            "mean_rmse",
            "sd_rmse",
            "mean_peak_error",
            "peak_mae",
            "q25_abs_lag",
            "median_abs_lag",
            "q75_abs_lag",
            "outside_2frames",
        ],
        rows,
    )
    write_csv(
        out,
        "pulses",
        ["frame", "reference", *[f"noise_draw_{i+1}" for i in range(N)]],
        zip(FRAME, REF, *ERROR),
    )
    write_csv(
        out,
        "sweep",
        ["noise_sd", "window_frames", "mean_rmse", "peak_mae", "timing_mae"],
        ([sd, w, *metrics_row] for sd in NOISE for w, metrics_row in zip(SWEEP, sweep(sd))),
    )
    formatted = []
    for sd, w, m, s, b, p, lo, med, hi, k in rows:
        formatted.append(
            [
                f"{sd:.2f}" if w == 1 else "",
                w,
                rf"{m:.3f} $\pm$ {s:.3f}",
                "$" + f"{b:+.3f}$",
                f"{p:.3f}",
                rf"{med:g} $[{lo:g}, {hi:g}]$",
                rf"{k}/{N}",
                rf"{k/N:.1%}".replace("%", r"\%"),
            ]
        )
    table(out, "temporal", formatted, [4, 8])
    export(out, "temporal", draw())
