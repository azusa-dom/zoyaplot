"""Flowchart recipe: from cine CMR images to myocardial strain.

    python recipes/flowchart_strain.py      ->  recipes/out/flowchart_strain.{png,svg,pdf}

a  the chain as numbered nodes under three status bands, with what constrains each step and what it leaves open
b  the three strain directions on constructed geometry, illustrative curves, and the sign of each in systole
c  which check is evidence for which claim, and what the reference methods encode

Everything drawn here is constructed: the contours are ellipses and the curves are a formula. No patient data.
"""
import os
import sys
from pathlib import Path

import matplotlib as mpl; mpl.use("Agg")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
# This archived layout was drawn at the legacy figure sizes.
os.environ.setdefault("ZOYAPLOT_PROFILE","none")
from zoyaplot import *

F = Fig(190, 106); M = TH.margin; L = 18.0; note = TH.size["note"]
OBS, INF, CMP = K, RED, NAVY                      # observed, inferred, computed

# ---------------------------------------------------------------- a
F.head(3.6, "a", "From cine images to strain: what is observed, what is inferred, what is computed", right="constructed schematic · no patient data")
STEPS = [
    ("Cine images", OBS, ["I(x, t), fixed grid", "2D slices × phases", "short- and long-axis", "blood–wall contrast", "wall nearly uniform"],
     "slice position, phase,\nspatial resolution", "through-plane motion,\ninterior texture"),
    ("Wall region", OBS, ["endo / epi borders", "manual or learned", "ED = reference frame", "AHA wall segments", "papillary rule fixed"],
     "border contrast,\ncontour protocol", "trabeculae, basal slice,\npartial volume"),
    ("Correspondence", INF, ["which point at ED is", "where at phase t?", "feature tracking,", "registration, flow", "+ smoothness prior"],
     "border features,\nregulariser strength", "motion along the border,\ninterior points"),
    ("Displacement", INF, ["u(X, t) = x(X, t) − X", "field or border points", "in-plane components", "interior from prior", "drift over the cycle"],
     "the tracking model,\nframe-to-frame chaining", "transmural gradient,\naccumulated drift"),
    ("Strain tensor", CMP, ["F = I + ∂u/∂X", "E = ½ (FᵀF − I)", "Edd = d · E d", "1D: (L − L0) / L0", "d = l, c, r at ED"],
     "reference frame,\ndirection definition", "strain measure:\nLagrangian or 1D length"),
    ("Strain indices", CMP, ["global GLS, GCS, GRS", "segmental 16 / 17", "peak, time to peak", "strain rate d/dt", "endo / mid / epi layer"],
     "segment model,\ntemporal sampling", "software and vendor\ndifferences")]
xs = cols(L, F.w - M, len(STEPS), gap=2.4)
for i, s in enumerate(("OBSERVED · in the image", "INFERRED · beyond the image", "COMPUTED · from the inferred field")):
    x0, x1 = xs[2 * i][0], xs[2 * i + 1][0] + xs[2 * i + 1][1]
    band(F, x0, 5.6, x1 - x0, 4.0, s, (OBS, INF, CMP)[i])
boxes = []
for i, ((x, w), (title, c, lines, by, open_)) in enumerate(zip(xs, STEPS)):
    boxes.append(node(F, x, 10.4, w, 21.6, title, lines, c=c, num=i + 1))
    cell(F, x, 33.0, w, 5.8, by, GREY if c == OBS else c, .15, size=note, linespacing=1.1)
    F.t(x + w / 2, 42.4, open_, note, ha="center", va="center", linespacing=1.1)
for a, b in zip(boxes, boxes[1:]): link(F, a.r, b.l)
for y, s, k in ((7.6, "Status", {}), (21.2, "Step", {}), (35.9, "Constrained by", {}), (42.4, "Left open", {"color": RED})):
    F.t(M, y, s, va="center", weight="bold", **k)
F.rule(46.2, 1.0)

# ---------------------------------------------------------------- b
XB1 = 96.0; yb = 50.4
F.head(yb, "b", "Three directions, one reference frame", right="constructed geometry · illustrative curves", rx=XB1)
th_ = np.linspace(0, 2 * np.pi, 240); ring = lambda r: (r * np.cos(th_), r * np.sin(th_))
a = F.ax(2, yb + 3, 26, 26); a.axis("off"); a.set(xlim=(-1.45, 1.45), ylim=(-1.45, 1.45))      # short axis
a.fill(*ring(1.20), color=PALE, lw=0); a.fill(*ring(.70), color="white", lw=0)
for r in (1.32, 1.00): a.plot(*ring(r), color=GREY, lw=.6, ls=DASH)
for r in (1.20, .70): a.plot(*ring(r), color=K, lw=.9)
span(a, (.70, 0), (1.20, 0), scale=4); a.text(.95, .2, "Err", ha="center", weight="bold")
p = lambda d, r=.95: (r * np.cos(np.radians(d)), r * np.sin(np.radians(d)))
a.plot(*zip(*[p(d) for d in np.linspace(118, 202, 40)]), color=K, lw=.9)
for d0, d1 in ((126, 114), (194, 206)): a.annotate("", p(d1), p(d0), arrowprops=dict(arrowstyle="-|>", color=K, lw=.9, mutation_scale=4, shrinkA=0, shrinkB=0))
a.text(*p(160, .42), "Ecc", ha="center", va="center", weight="bold")
F.t(15, yb + 31.4, "short axis", ha="center")
a = F.ax(29, yb + 3, 33, 26); a.axis("off"); a.set(xlim=(-1.25, 2.05), ylim=(-2.25, .35))      # long axis
ph = np.linspace(0, np.pi, 120); shell = lambda w, b, y0: (w * np.cos(ph), y0 + b * (1 - np.sin(ph)))
xo, yo = shell(.92, 1.62, -2.0); xi, yi = shell(.50, 1.28, -1.65)
a.fill(np.r_[xo, xi[::-1]], np.r_[yo, yi[::-1]], color=PALE, lw=0)
for q in (shell(1.0, 2.0, -2.0), shell(.72, 1.72, -1.72)): a.plot(*q, color=GREY, lw=.6, ls=DASH)
for q in ((xo, yo), (xi, yi)): a.plot(*q, color=K, lw=.9)
span(a, (1.32, 0), (1.32, -2.0), c=GREY, scale=4); a.text(1.40, -.55, "L0", color=GREY, va="center")
span(a, (1.72, -.38), (1.72, -2.0), scale=4); a.text(1.80, -1.2, "L", va="center", weight="bold")
a.text(-.06, -1.0, "Ell", ha="right", va="center", weight="bold"); span(a, (.06, -.55), (.06, -1.45), scale=4)
F.t(42, yb + 31.4, "long axis", ha="center")
for x, c, ls, s in ((2.5, GREY, DASH, "end-diastole (ED)"), (33, K, "-", "end-systole (ES)")):
    F.o.plot([x, x + 5], [yb + 34.4] * 2, color=c, lw=.9, ls=ls); F.t(x + 6.2, yb + 34.4, s, va="center")
a = F.ax(69.5, yb + 4.2, 25.5, 24.2)                                                              # curves
t = np.linspace(0, 1, 200); f = (1 - np.cos(2 * np.pi * t ** .72)) / 2; tes = .5 ** (1 / .72)
for j, (amp, ls, s) in enumerate(((1.0, "-", "Err"), (-.62, DASH, "Ecc"), (-.42, DOT, "Ell"))):
    a.plot(t, amp * f, color=K, lw=1.0, ls=ls); yy = -.60 - .2 * j
    a.plot([.60, .74], [yy, yy], color=K, lw=1.0, ls=ls); a.text(.78, yy, s, weight="bold", va="center")
a.axhline(0, color=K, lw=.5); a.axvline(tes, ymax=.9, color=GREY, lw=.5, ls=DASH); a.text(tes, 1.24, "ES", ha="center", va="center", color=GREY)
a.set(xlim=(0, 1), ylim=(-1.12, 1.42), xticks=[0, 1], xticklabels=["ED", "ED"], yticks=[0], yticklabels=["0"])
a.set_xlabel("cardiac phase", labelpad=-4); a.set_ylabel("strain", labelpad=2.5)
yt = text_table(F, M, XB1, yb + 40.4, 3.5, [M, 12, 53, 76], ["Strain", "Material line at end-diastole", "In systole", "Sign"],
                [("Ell", "base-to-apex length", "shortens", ("negative", {"color": NAVY})),
                 ("Ecc", "mid-wall circumference", "shortens", ("negative", {"color": NAVY})),
                 ("Err", "wall thickness", "thickens", ("positive", {"color": RED}))])
F.t(M, yt + 2.9, "Lagrangian strain with end-diastole as reference; Edd = d · E d for a unit direction d.", note, color=GREY)

# ---------------------------------------------------------------- c
XC = 101.0; F.head(yb, "c", "Which check is evidence for which claim", x=XC)
HEADS = [(157.5, "region"), (167.5, "motion"), (177.5, "strain"), (186.0, "repeat")]
yc = dot_matrix(F, XC, F.w - M, yb + 5.6, 3.45,
                ["contour overlap (Dice, Hausdorff)", "image similarity after warping", "smooth, plausible motion field", "landmark or tag-point tracking error",
                 "synthetic phantom with known strain", "agreement with tagging or DENSE strain", "test–retest, observer, vendor agreement"],
                HEADS, [{0: "full"}, {0: "open", 1: "open"}, {1: "open"}, {1: "full"}, {1: "full", 2: "full"}, {2: "full"}, {3: "full"}], colors=[OBS, INF, CMP, TEAL])
for x, kind, s in ((XC + 1, "full", "direct evidence"), (XC + 22, "open", "necessary, not sufficient")):
    F.o.plot([x], [yc + 2.3], "o", ms=3.4, color=K if kind == "full" else "white", mec=K, mew=.7); F.t(x + 1.7, yc + 2.3, s, note, va="center")
F.t(F.w - M, yc + 2.3, "regional strain accuracy rests on rows 5 and 6", note, va="center", ha="right", color=NAVY, weight="bold")
text_table(F, XC, F.w - M, yb + 40.4, 3.5, [XC, 129, 160], ["Method", "Encodes motion as", "Gives"],
           [("Tagging (SPAMM)", "saturation grid in the tissue", "tag-line displacement"), ("DENSE", "displacement in signal phase", "pixel-wise displacement"),
            ("Synthetic phantom", "prescribed motion model", "known strain field"), ("Cine feature tracking", "image borders only", "border motion + prior")])
F.save("flowchart_strain", out=Path(__file__).parent / "out")
