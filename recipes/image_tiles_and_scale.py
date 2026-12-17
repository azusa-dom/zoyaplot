"""ILLUSTRATIVE ONLY: a constructed phantom and an analytic field, not measurements.

Layout family: (a) image tiles on one field of view, an enlarged native-pixel tile and a line
profile; (b) one field overlaid on the image at five scales, with the summary plots underneath.
To reuse: replace the block marked DATA, keep the layout numbers, re-run, read the text check.
"""
import os
import sys
from pathlib import Path
import matplotlib as mpl; mpl.use("Agg")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
# This archived layout was drawn at the legacy figure sizes.
os.environ.setdefault("ZOYAPLOT_PROFILE","none")
from zoyaplot import *

# ---------------------------------------------------------------- DATA (constructed)
rng = np.random.default_rng(0)
g = (np.arange(600) + .5) / 6 - 50; GX, GY = np.meshgrid(g, g); R, ANG = np.hypot(GX, GY), np.arctan2(GY, GX)   # 100 mm field of view, 6 px/mm
R0, R1, RM = 20., 30., 25.                                         # inner, outer and mid radius of the ring (mm)
soft = lambda r: 1 / (1 + np.exp((R - r) / .6))
im = 40 + 55 * soft(R1) + 105 * soft(R0) + rng.normal(0, 6, R.shape)   # background 40, ring 95, centre 200 (a.u.)
pat = im * (.55 + .45 * np.cos(2 * np.pi * GX / 7) * np.cos(2 * np.pi * GY / 7))
nat = im.reshape(75, 8, 75, 8).mean((1, 3))                        # 1.33 mm pixels
samp = lambda x, y: im[((np.asarray(y) + 50) * 6).astype(int).clip(0, 599), ((np.asarray(x) + 50) * 6).astype(int).clip(0, 599)]
d = np.linspace(0, 30, 181); arc = np.pi + (d - 15) / RM
across, along = samp(-40 + d, 0 * d), samp(RM * np.cos(arc), RM * np.sin(arc))
centre, ring, sd = across[d > 22].mean(), along.mean(), along.std()
s0, widths = 20 / 2.3548, (0, 10, 20, 40, 80)                      # feature FWHM 20 mm; smoothing FWHM (mm)
sig = [np.hypot(s0, w / 2.3548) for w in widths]; keep = [s0 / s for s in sig]   # Gaussian smoothed by a Gaussian
sarc = RM * np.angle(np.exp(1j * (ANG + np.radians(35))))          # signed distance along the ring from the feature centre

# ---------------------------------------------------------------- a
F = Fig(190, 129); M = TH.margin; S, P = 36.8, 37.6; X = [M + P * i for i in range(5)]; E = [-50, 50, 50, -50]; tt = np.linspace(0, 2 * np.pi, 200)
F.head(3.6, "a", "Tiles share one field of view; a line profile measures the border", right="constructed phantom, illustrative"); y1 = 5.4
a = F.img(X[0], y1, S, S, im, E, (-46, 46), (46, -46), cmap="gray", vmin=0, vmax=235); label(a, "Phantom")
for r in (R0, R1): contour(a, np.c_[r * np.cos(tt), r * np.sin(tt)])
box(a, -40, -10, -15, 15, TEAL, 1.1); scale_bar(a, 42, 42, 20)
b = F.img(X[1], y1, S, S, nat, E, (-40, -10), (15, -15), interp="none", cmap="gray", vmin=0, vmax=235); frame(b, TEAL, 1.1); label(b, "Native pixels"); scale_bar(b, -12, 13.6, 5)
for xs, ys, c in (([-40, -10], [0, 0], RED), (RM * np.cos(arc), RM * np.sin(arc), NAVY)): b.plot(xs, ys, color="white", lw=2.3); b.plot(xs, ys, color=c, lw=1.3)
c = F.img(X[2], y1, S, S, pat, E, (-46, 46), (46, -46), cmap="gray", vmin=0, vmax=235); label(c, "Grid-modulated")
a = F.ax(X[3] + 9, y1, F.w - M - X[3] - 9, S - 6.6); a.axvspan(10, 20, color=PALE, lw=0); a.axhspan(ring - sd, ring + sd, color=NAVY, alpha=.16, lw=0)
a.plot(d, across, color=RED); a.plot(d, along, color=NAVY); span(a, (24, centre), (24, ring), lw=.7, scale=5); a.text(24.9, (centre + ring) / 2, f"step\n{centre - ring:.0f}", va="center", linespacing=1.05)
tag(a, 29.4, 252, "across the border", RED, ha="right", va="top"); tag(a, .6, ring + sd + 16, f"along the ring, SD {sd:.1f}", NAVY, va="bottom"); a.text(10.6, 6, f"step / SD = {(centre - ring) / sd:.1f}", weight="bold", va="bottom"); a.text(15, 252, "ring", ha="center", va="top", color=TH.NOTE)
a.set(xlim=(0, 30), ylim=(0, 260), xticks=[0, 10, 20, 30], yticks=[0, 100, 200], xlabel="distance along line (mm)", ylabel="signal (a.u.)"); a.get_xticklabels()[-1].set_ha("right")

# ---------------------------------------------------------------- b
yb = y1 + S + 5.2; yt = yb + 1.8; DV = TH.cmap("div"); wall = (R > R0) & (R < R1)
F.rule(yb - 3.9); F.head(yb, "b", "Smoothing lowers the peak of a 20-mm feature"); F.head_scale(yb, DV, "0", "1", "constructed field (a.u.)", pad=3)
for i, (w, s, k) in enumerate(zip(widths, sig, keep)):
    a = F.img(X[i], yt, S, S, overlay(im, wall, DV(k * np.exp(-.5 * (sarc / s) ** 2))), E, (-40, 40), (40, -40)); label(a, f"FWHM {w} mm" if w else "No smoothing")
    F.t(X[i], yt + S + 3.1, f"{k:.2f}", TH.size["title"], weight="bold", color=K if w else RED); F.t(X[i] + S, yt + S + 3.1, f"{100 * k:.0f}% retained", ha="right")
yq = yt + S + 5.6; hq = F.h - yq - 8.2; x = np.linspace(-78, 78, 600); col = [RED, GREY, GREY, GREY, NAVY]
a = F.ax(10, yq, 78, hq)
for s, k, c in zip(sig, keep, col): a.plot(x, k * np.exp(-.5 * (x / s) ** 2), color=c, lw=1.3 if c == col[0] else 1.0)
span(a, (-10, .5), (10, .5), lw=.6, scale=4); tag(a, -24, .58, "FWHM 20 mm", to=(-10, .5), gap=-1.5, ha="right", weight="normal"); tag(a, 9, .93, "no smoothing", RED, ha="left"); tag(a, 44, .26, "80 mm", NAVY, ha="left")
a.set(xlim=(-78, 78), ylim=(0, 1.08), xticks=[-50, 0, 50], yticks=[0, .5, 1], xlabel="position along the ring (mm)", ylabel="field (a.u.)")
a = F.ax(102, yq, F.w - M - 102, hq); wq = np.geomspace(2, 300, 300)
for f, c, lw in ((40, GREY, 1.1), (20, RED, 1.4)): a.plot(wq, 100 * f / np.hypot(f, wq), color=c, lw=lw)
for w, k in zip(widths[1:], keep[1:]):
    dot(a, w, 100 * k, RED); stroke(a.text(w * 1.13, 100 * k + 4, f"{100 * k:.0f}%", color=RED, weight="bold", va="center"), 1.5, "white")
a.text(2.2, 46, "feature FWHM", weight="bold", va="center"); key(a, 2.2, 32, (("40 mm", GREY, 1.1, "-"), ("20 mm", RED, 1.4, "-")), 13)
a.set(xscale="log", xlim=(2, 300), ylim=(0, 112), xticks=[3, 10, 30, 100, 300], yticks=[0, 50, 100], xlabel="smoothing FWHM (mm)", ylabel="peak retained (%)"); a.set_xticklabels(["3", "10", "30", "100", "300"]); a.xaxis.set_minor_formatter(mpl.ticker.NullFormatter()); a.get_xticklabels()[-1].set_ha("right")
F.save("image_tiles_and_scale", out=Path(__file__).parent / "out")
