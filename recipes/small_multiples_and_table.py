"""ILLUSTRATIVE ONLY: an analytic space-time field and five perturbed copies, not measurements.

Layout family: (a) one field shown as a profile, a space-time map and time courses; (b) one column
per case with an error map and two overlays, and a metric table aligned under the columns.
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
x, t = np.arange(0, 150.5, .5), np.arange(0, 801.)
G = lambda c, w: np.exp(-.5 * ((x - c) / (w / 2.3548)) ** 2)[:, None]
def field(depth=.6, x0=75., w=20., delay=40., extra=0.):
    return np.exp(-.5 * ((t[None] - 340 - delay * G(x0, w)) / 120) ** 2) * (1 - depth * G(x0, w)) * (1 - extra * G(30, 10))
ref = field(); TP, ix, ir = 340, 150, 270                           # reference time (ms), feature centre and remote index
def read(f):                                                        # depth, location, width, count of dips, delay
    p = f[:, TP]; dip = np.median(p[x > 120]) - p; k = int(np.argmax(dip)); h = dip > dip[k] / 2
    lo = k - np.argmin(h[k::-1]); hi = k + np.argmin(h[k:]); runs = np.diff(np.r_[0, (dip > .12).astype(int)]) == 1
    return np.array([dip[k], x[k], x[hi] - x[lo] - .5, runs.sum(), t[np.argmax(f[ix])] - t[np.argmax(f[ir])]])
cases = {"Depth": (field(depth=.4), "0.6 to 0.4"), "Shift": (field(x0=81), "+6 mm"), "Width": (field(w=32), "20 to 32 mm"),
         "Extra": (field(extra=.35), "one added"), "Delay": (field(delay=120), "40 to 120 ms")}
r0 = read(ref); err = {n: np.r_[np.sqrt(np.mean((f - ref) ** 2)), read(f) - r0] for n, (f, _) in cases.items()}
names = ("RMSE", "depth", "location (mm)", "width (mm)", "extra regions", "delay (ms)"); fmts = ("{:.3f}", "{:+.2f}", "{:+.0f}", "{:+.0f}", "{:+.0f}", "{:+.0f}")

# ---------------------------------------------------------------- a
F = Fig(190, 119); M = TH.margin; SQ, DV = TH.cmap("seq"), TH.cmap("div")
F.head(3.6, "a", "One feature, read as depth, location, width and delay", right="constructed field, illustrative"); ya, hp, hm, X0, WA = 5.4, 15.5, 18.5, 11.0, 88.0
p = ref[:, TP]; a = F.ax(X0, ya, WA, hp); a.fill_between(x, p, 1, color=RED, alpha=.14, lw=0); a.axhline(1, color=K, lw=.5, ls=DASH); a.plot(x, p, color=K, lw=1.4); dot(a, 75, p[ix], RED)
h = 1 - r0[0] / 2; span(a, (65, h), (85, h), TEAL); tag(a, 58, h, "width\n20 mm", TEAL, ha="right", linespacing=1.1); span(a, (97, p[ix]), (97, 1), RED); a.plot([75, 97], [p[ix]] * 2, color=K, lw=.5, ls=":"); tag(a, 99.5, h, f"depth\n{r0[0]:.2f}", RED, linespacing=1.1)
a.set(xlim=(0, 150), ylim=(.3, 1.08), yticks=[.5, 1], xticks=[0, 50, 100, 150], xticklabels=[], ylabel=f"field at {TP} ms")
b = F.ax(X0, ya + hp + .8, WA, hm); b.imshow(ref.T, extent=[0, 150, 800, 0], aspect="auto", cmap=SQ, vmin=0, vmax=1, interpolation="bilinear"); b.contour(x, t, ref.T, levels=[.2, .4, .6, .8], colors="white", linewidths=.4)
b.axhline(TP, color="white", lw=.9, ls=DASH); b.axvline(75, color=RED, lw=.7, ls=DASH); dot(b, 75, 380, RED, mec="white", mew=.7); dot(b, 135, 340, NAVY, "s", 3.8, mec="white", mew=.7); stroke(b.text(77, 700, "location 75 mm", color=RED, weight="bold", va="center"), 1.5, "white")
b.set(xlim=(0, 150), ylim=(800, 0), xticks=[0, 50, 100, 150], yticks=[0, 400, 800], xlabel="position (mm)", ylabel="time (ms)")
XT = 113.0; a = F.ax(XT, ya, F.w - M - XT, hp + hm + .8); a.axvspan(0, TP, color=PALE, lw=0)
for q in range(ix, ir + 1, 6): a.plot(t, ref[q], color=GREY, lw=.35)
a.plot(t, ref[ir], color=NAVY, lw=1.5); a.plot(t, ref[ix], color=RED, lw=1.5); dot(a, 340, ref[ir].max(), NAVY, "s"); dot(a, 380, ref[ix].max(), RED)
a.plot([340, 380], [1.07] * 2, color=K, lw=1.6, solid_capstyle="butt"); a.text(395, 1.07, "delay +40 ms", weight="bold", va="center"); tag(a, 610, .62, "remote", NAVY, to=(470, ref[ir][470]), gap=10); tag(a, 610, .16, "feature centre", RED, to=(545, ref[ix][545]), gap=10)
a.set(xlim=(0, 800), ylim=(0, 1.14), xticks=[0, 200, 400, 600, 800], yticks=[0, .5, 1], xlabel="time (ms)", ylabel="field (a.u.)"); a.get_xticklabels()[-1].set_ha("right")

# ---------------------------------------------------------------- b
yb = ya + hp + hm + 12.6; F.rule(yb - 3.9); F.head(yb, "b", "Five perturbations of the same field, scored attribute by attribute"); F.head_scale(yb, DV, "−0.3", "+0.3", "case − reference", pad=7)
L, GP = 30.0, .9; CW = (F.w - M - L - 4 * GP) / 5; cx = [L + i * (CW + GP) for i in range(5)]; ym, h1, h2 = yb + 4.8, 15.0, 10.0
for s, y in (("space–time\nerror map", ym + h1 / 2), (f"profile at {TP} ms", ym + h1 + .6 + h2 / 2), ("time course\nat 75 mm", ym + h1 + 1.2 + 1.5 * h2)): F.t(M, y, s, TH.size["label"], va="center", linespacing=1.1)
for i, (n, (e, note)) in enumerate(cases.items()):
    F.t(cx[i], ym - .9, n, TH.size["title"], weight="bold"); F.t(cx[i] + CW, ym - .9, note, ha="right", color=TH.NOTE)
    a = F.ax(cx[i], ym, CW, h1); a.imshow((e - ref).T, extent=[0, 150, 800, 0], aspect="auto", cmap=DV, vmin=-.3, vmax=.3, interpolation="bilinear"); a.axhline(TP, color=K, lw=.5, ls=DASH); a.axvline(75, color=K, lw=.4, ls=":"); a.set(xticks=[50, 100], yticks=[400], xticklabels=[], yticklabels=[]); frame(a)
    a = F.ax(cx[i], ym + h1 + .6, CW, h2); a.fill_between(x, ref[:, TP], e[:, TP], color=RED, alpha=.2, lw=0); a.plot(x, e[:, TP], color=RED, lw=1.3); a.plot(x, ref[:, TP], color=K, lw=.9, ls=(0, (3, 1.6))); a.set(xlim=(0, 150), ylim=(.2, 1.1), xticks=[50, 100], yticks=[.5, 1], xticklabels=[], yticklabels=[])
    a = F.ax(cx[i], ym + h1 + 1.2 + h2, CW, h2); a.fill_between(t, ref[ix], e[ix], color=RED, alpha=.2, lw=0); a.plot(t, e[ix], color=RED, lw=1.3); a.plot(t, ref[ix], color=K, lw=.9, ls=(0, (3, 1.6))); a.set(xlim=(0, 800), ylim=(0, .8), xticks=[400], yticks=[0, .5], xticklabels=[], yticklabels=[])
yt = ym + h1 + 1.2 + 2 * h2 + 1.3; rows = []
for j, (n, f) in enumerate(zip(names, fmts)):
    v = np.array([err[c][j] for c in cases]); s = [f.format(q) if abs(q) >= .005 else "0" for q in v]
    rows.append(dict(label=n, cells=s, head=j == 0, hit=j - 1 if j else None, rule="dark" if j == 1 else "light", weight=[0 if c == "0" else abs(q) / abs(v).max() for q, c in zip(v, s)]))
metric_table(F, yt, (F.h - .8 - yt) / len(rows), cx, CW, rows)
F.save("small_multiples_and_table", out=Path(__file__).parent / "out")
