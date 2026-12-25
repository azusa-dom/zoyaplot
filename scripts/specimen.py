"""One-page A4 specimen of the design system, for the 100% print check (design-system sign-off).

    python scripts/specimen.py     # writes dist/specimen_A4_v107.pdf
"""
import argparse
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from zoyaplot import Theme
from zoyaplot._config import load_tokens, colour_whitelist

args=argparse.ArgumentParser(description=__doc__)
args.add_argument("--profile")
args.add_argument("--out",type=Path)
args=args.parse_args()
T=load_tokens(args.profile)
A=colour_whitelist(T)
Theme(T).apply()
MM = 1 / 25.4
fig = plt.figure(figsize=(210 * MM, 297 * MM))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 210); ax.set_ylim(297, 0); ax.axis("off")
S = T["type"]["size_pt"]
def txt(x, y, s, size=S["body"], **k): ax.text(x, y, s, fontsize=size, va="top", **k)
txt(15, 12, f"zoyaplot {T.get('profile','base')} — specimen (print at 100%, A4)", S["panel"], fontweight="bold")
y = 24
for title, key in (("Core", "core"), ("Extended (from published palettes)", "extended"), ("Neutral", "neutral"), ("Tints 30% / 15%", "tints")):
    if not A[key]:
        continue
    txt(15, y, title, S["title"], fontweight="bold"); y += 5
    for i, h in enumerate(A[key]):
        x = 15 + (i % 12) * 15
        if i and i % 12 == 0: y += 16
        ax.add_patch(Rectangle((x, y), 12, 8, color="#" + h)); txt(x, y + 9, "#" + h, S["note"])
    y += 20
txt(15, y, "Type scale", S["title"], fontweight="bold"); y += 6
for lvl, pt in S.items():
    txt(15, y, f"{lvl} {pt} pt — Regional myocardial strain, cine-CMR, Bland–Altman 0123456789", pt,
        fontweight="bold" if lvl == "panel" else "normal"); y += 6
y += 4; txt(15, y, "Line weights", S["title"], fontweight="bold"); y += 6
for name, w in T["line_pt"].items():
    ax.plot([15, 75], [y, y], lw=w, color="#" + T["color"]["neutral"]["text"]); txt(80, y - 1.5, f"{name} {w} pt"); y += 5
y += 4; txt(15, y, "Card, title bar, arrow, panel label", S["title"], fontweight="bold"); y += 6
r = T["layout_mm"]["corner_radius"]
for i, key in enumerate(("primary", "accent")):
    h = "#" + T["color"]["core"][key]["hex"]; x = 20 + i * 60
    ax.add_patch(FancyBboxPatch((x, y), 40, 25, boxstyle=f"round,pad=0,rounding_size={r}", fc=h + "26", ec=h, lw=T["line_pt"]["frame"]))
    ax.add_patch(FancyBboxPatch((x, y), 40, 5, boxstyle=f"round,pad=0,rounding_size={r}", fc=h, ec="none"))
    txt(x + 2, y + 1, "Title", S["title"], color="white", fontweight="bold"); txt(x + 2, y + 7, f"Body text {S['body']} pt")
    txt(x - 5, y - 1, "ab"[i], S["panel"], fontweight="bold")
ax.annotate("", xy=(80, y + 12.5), xytext=(60, y + 12.5), arrowprops=dict(arrowstyle="-|>", lw=T["arrow"]["width_pt"], color="#" + T["color"]["neutral"]["text"]))
y += 34
txt(15, y, "Widths at 100% scale", S["title"], fontweight="bold"); y += 6
for w in T["layout_mm"]["widths"]:
    ax.add_patch(Rectangle((10, y), w, 3, color="#" + T["color"]["neutral"]["rule"])); txt(12, y, f"{w} mm", S["note"]); y += 6
out = args.out or ROOT / "dist" / ("specimen_A4_v107.pdf" if T.get("profile") == "v107" else "specimen_A4_screen.pdf")
out.parent.mkdir(parents=True,exist_ok=True)
fig.savefig(out,metadata={"CreationDate":None})
print("written",out)
