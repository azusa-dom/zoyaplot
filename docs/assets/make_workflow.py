"""Historical workflow diagram for the tools guide, drawn with zoyaplot's own canvas and the shipped tokens.

    python docs/assets/make_workflow.py      ->  docs/assets/workflow.{png,svg,pdf}

a  the Step 0 + 16 workflow as a matrix: who acts, where the author signs, which tool, what is kept
b  the token file, drawn at true size, and the files build.py compiles from it
c  what scripts/check.py decides and what stays with the author (docs/CHECKS.md)
"""
import os
import sys
from pathlib import Path

os.environ["ZOYAPLOT_PROFILE"] = "none"          # keep the original compact matrix at its original type sizes
import matplotlib as mpl; mpl.use("Agg")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from zoyaplot import *

T = TH.tokens; WHITE = "#FFFFFF"; tint = lambda c, f: blend(WHITE, c, f)
AU, AI = RED, NAVY                                # author, assistant
STEPS = [  # name, author acts, assistant acts, author sign-off, kept on disk
    ("Tokens", "freeze", "build", True, "tokens v1\n+ dist/"), ("Message", "state", "verify", False, "claims\nto confirm"),
    ("Sketch", "draw", "flag", False, "sketch\nnotes"), ("Assets", "select", "log", False, "source/display\nlog"),
    ("Brief", "confirm", "draft", True, "brief.md"), ("Skeleton", "", "build", False, ".drawio\n+ 1:1 PDF"),
    ("Gate 1", "approve", "", True, "structure\napproved"), ("Panels", "", "plot", False, "script + SVG\n+ PDF"),
    ("Gate 2", "audit", "tabulate", True, "value\ncross-check"), ("Review", "", "inspect", False, "issue\nlist"),
    ("Revise", "", "edit", False, "vNN +\nchange log"), ("Gate 3", "choose", "", True, "selection\nrecord"),
    ("Assemble", "", "compose", False, "F*_assembled\n_vNN.svg"), ("Polish", "refine", "", False, "F*_final\n_manual.svg"),
    ("Print", "inspect", "", False, "print + CVD\nrecord"), ("Check", "", "run", False, "check\nreport"),
    ("Sign-off", "sign", "draft", True, "caption\n+ package")]
PHASES = [(0, 0, "once"), (1, 4, "1 · message"), (5, 6, "2 · structure"), (7, 8, "3 · data"), (9, 11, "4 · review"), (12, 14, "5 · assembly"), (15, 16, "6 · sign-off")]
TOOLS = [("build.py · specimen.py", {0: AI}), ("draw.io + Zoya library", {5: AI, 6: AU}), ("Matplotlib + zoyaplot", {7: AI, 10: AI}),
         ("Marsilea (optional)", {7: None}), ("Inkscape + template", {12: AI, 13: AU}), ("check.py", {15: AI}), ("print · grey · CVD", {0: AU, 14: AU})]

F = Fig(190, 121); M = TH.margin; L = 27.0; CW = (F.w - M - L) / len(STEPS); cx = lambda i: L + (i + .5) * CW
box = lambda x, y, w, h, c: F.c.add_patch(plt.Rectangle((x, y), w, h, fc=c, ec="none"))
row = lambda y, s, **k: F.t(M, y, s, va="center", **k)

# ---------------------------------------------------------------- a
F.head(3.6, "a", "Step 0 + 16: who acts, where the author signs, which tool, what is kept", right="author decides the science · assistant prepares, draws and checks")
y = 5.6
for a, b, s in PHASES:
    box(L + a * CW + .2, y, (b - a + 1) * CW - .4, 4.0, K); F.t((cx(a) + cx(b)) / 2, y + 2.05, s, color=WHITE, weight="bold", ha="center", va="center")
row(y + 2.05, "Phase", weight="bold"); row(y + 6.2, "Step", weight="bold")
for i, (name, au, ai, lock, kept) in enumerate(STEPS):
    F.t(cx(i), y + 6.2, str(i), TH.size["title"], weight="bold", ha="center", va="center"); F.t(cx(i), y + 9.6, name, ha="center", va="center")
    for yy, verb, c in ((17.6, au, AU), (23.0, ai, AI)):
        if verb:
            box(L + i * CW + .25, yy, CW - .5, 4.8, tint(c, .3)); F.t(cx(i), yy + 2.45, verb, 5.5, ha="center", va="center", color=K)
    if lock:
        F.o.plot([cx(i)], [30.6], "D", ms=6.2 if name.startswith("Gate") else 3.6, color=AU, mec="none")
        if name.startswith("Gate"): F.t(cx(i), 30.65, name[-1], 5.5, color=WHITE, weight="bold", ha="center", va="center")
    F.o.text(cx(i), 74.0, kept, fontsize=TH.FS, rotation=90, ha="center", va="bottom", linespacing=1.1)
F.rule(17.2, .5); row(20.0, "Author", weight="bold", color=AU); row(25.4, "Assistant", weight="bold", color=AI); row(30.6, "Author sign-off", weight="bold")
span(F.o, (cx(9), 30.0), (cx(10), 30.0), lw=.6, scale=4); F.t((cx(9) + cx(10)) / 2, 32.5, "≤ 3 rounds", TH.size["note"], ha="center", va="center")
F.rule(33.8, .5)
for j, (name, use) in enumerate(TOOLS):
    yy = 36.0 + j * 3.2; row(yy, name); F.o.plot([L, F.w - M], [yy] * 2, color=TH.RULE, lw=.25, zorder=0)
    for i, c in use.items(): F.o.plot([cx(i)], [yy], "o", ms=3.6, color=c or WHITE, mec=c or AI, mew=.7)
for i in range(len(STEPS) + 1): F.o.plot([L + i * CW] * 2, [34.2, 74.5], color=TH.RULE, lw=.25, zorder=0)
F.rule(57.4, .5); row(64.6, "Kept on disk", weight="bold"); F.t(M, 66.6, "versions/vNN,\nnever overwritten", TH.size["note"], va="top", linespacing=1.15, color=GREY); F.rule(74.8, 1.0)

# ---------------------------------------------------------------- b
yb = 79.0; F.head(yb, "b", "One token file, drawn here at true size"); XB = 62.0
core = T["color"]["core"]
for i, (k, v) in enumerate(core.items()):
    x = M + i * 8.6; box(x, yb + 2.0, 7.4, 6.4, "#" + v["hex"]); F.t(x, yb + 10.6, v["hex"], TH.size["note"]); F.t(x, yb + 12.8, k, TH.size["note"], color=GREY)
z = T["type"]["size_pt"]
for (k, w), x in zip((("panel", "bold"), ("title", "bold"), ("body", "normal"), ("note", "normal")), (0, 17.5, 32, 43.5)): F.t(M + x, yb + 18.6, f"{z[k]} pt {k}", z[k], weight=w)
for j, (k, s) in enumerate((("data", "data"), ("axis", "axis, frame"), ("min", "thinnest line"))):
    yy = yb + 22.4 + j * 2.9; F.o.plot([M, M + 11], [yy] * 2, color=K, lw=T["line_pt"][k], solid_capstyle="butt"); F.t(M + 12.5, yy, f"{T['line_pt'][k]} pt  {s}", va="center")
lay = T["layout_mm"]
for j, w in enumerate(lay["widths"]):
    yy = yb + 32.4 + j * 2.8; box(M, yy - .8, w / 4, 1.6, tint(NAVY, .3)); F.t(M + w / 4 + 1.2, yy, f"{w} mm", va="center")
F.t(M + 39.5, yb + 21.2, f"bars at 1 : 4\ngutter {lay['gutter']} mm\nmargin {lay['margin']} mm\nradius {lay['corner_radius']} mm\nheight ≤ {lay['max_height']} mm", TH.size["note"], va="top", linespacing=1.25, color=GREY)
F.o.annotate("", (XB - 1.2, yb + 6.2), (XB - 9.6, yb + 6.2), arrowprops=dict(arrowstyle="-|>", color=K, lw=T["arrow"]["width_pt"], mutation_scale=6, shrinkA=0, shrinkB=0)); F.t(XB - 5.4, yb + 4.9, "build.py", ha="center", weight="bold")
OUT = [("zoya.mplstyle", "Matplotlib panels"), ("zoya_drawio_library.xml", "draw.io skeleton"), ("templates/*.svg · zoya_palette.gpl", "Inkscape assembly and polish"),
       ("colormaps.json", "continuous maps, with a range record"), ("allowed_colors.json", "check.py colour whitelist")]
F.o.plot([XB] * 2, [yb + 2.6, yb + 2.6 + 7.5 * 4 + 4.6], color=K, lw=.5)
for j, (f, use) in enumerate(OUT):
    yy = yb + 2.6 + j * 7.5; box(XB, yy, .9, 4.6, NAVY); F.t(XB + 2.2, yy + 1.9, f, weight="bold"); F.t(XB + 2.2, yy + 4.3, use, TH.size["note"], color=GREY)

# ---------------------------------------------------------------- c
XC = 113.0; F.head(yb, "c", "What check.py decides, and what stays with the author", x=XC); lp, tp = T["line_pt"], T["type"]
CHK = [("canvas width and height (mm)", "S"), (f"font size {tp['min_pt']}–{tp['max_pt']} pt after transforms", "S"), (f"stroke ≥ {lp['min']} pt", "S"), ("colours on the token whitelist", "S"),
       ("colour-map samples in declared regions", "S"), ("sans-serif family", "SP"), ("live text present", "S"), ("panel letters: lower case, bold, panel size", "S"), ("fonts embedded", "P"),
       ("raster images: source, range, calibration", "A"), ("overlap, clipping, arrow meaning", "A"), ("values against source data; caption", "A")]
cols = {"S": 166.0, "P": 175.0, "A": 184.0}; y0, rh = yb + 5.2, 2.72
for k, s in (("S", "SVG"), ("P", "PDF"), ("A", "author")): F.t(cols[k], y0 - 1.0, s, ha="center", weight="bold", color=AU if k == "A" else AI)
for j, (s, where) in enumerate(CHK):
    yy = y0 + (j + .5) * rh; F.t(XC, yy, s, va="center"); F.o.plot([XC, F.w - M], [yy + rh / 2] * 2, color=TH.RULE, lw=.25)
    for k in where: F.o.plot([cols[k]], [yy], "o", ms=3.4, color=AI if k != "A" else WHITE, mec=AI if k != "A" else AU, mew=.7)
F.o.plot([XC, F.w - M], [y0] * 2, color=K, lw=.5)
yl = y0 + len(CHK) * rh + 2.1; F.o.plot([XC + 1], [yl], "o", ms=3.4, color=AI, mec=AI); F.t(XC + 2.6, yl, "script returns PASS or FAIL", TH.size["note"], va="center")
F.o.plot([XC + 34], [yl], "o", ms=3.4, color=WHITE, mec=AU, mew=.7); F.t(XC + 35.6, yl, "NOT_CHECKED: author records it in CHECK.md", TH.size["note"], va="center")
F.save("workflow", out=Path(__file__).parent, png_dpi=300)
