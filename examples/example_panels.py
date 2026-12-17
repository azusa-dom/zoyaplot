"""Example two-panel data figure at 90 mm. Data are random and ILLUSTRATIVE ONLY, not research results.

    python examples/example_panels.py     # writes examples/out/example.{svg,pdf,png}
"""
from pathlib import Path
import sys
import os
os.environ.setdefault("ZOYAPLOT_PROFILE","none")
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import scienceplots  # noqa: F401  registers 'science', 'nature'

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from zoyaplot import Theme
from zoyaplot._config import load_tokens
OUT = ROOT / "examples/out"
OUT.mkdir(parents=True, exist_ok=True)
MM = 1 / 25.4
plt.style.use(["science", "nature", "no-latex"])
Theme(load_tokens("none")).apply()

rng = np.random.default_rng(0)
ref = rng.normal(-18, 4, 60)
est = ref + rng.normal(0.8, 2.0, 60)
fig, (a, b) = plt.subplots(1, 2, figsize=(90 * MM, 45 * MM), constrained_layout=True)
m, d = (ref + est) / 2, est - ref
bias, sd = d.mean(), d.std(ddof=1)
a.scatter(m, d, s=6, lw=0, color="#0F4D92")
for y, ls in ((bias, "-"), (bias + 1.96 * sd, "--"), (bias - 1.96 * sd, "--")):
    a.axhline(y, color="#B64342", lw=0.75, ls=ls)
a.set_xlabel("Mean strain (%)")
a.set_ylabel("Difference (%)")
b.bar(["Basal", "Mid", "Apical"], [0.82, 0.74, 0.55], color=["#8C8C8C", "#8C8C8C", "#0F4D92"], width=0.6)
b.set_ylabel("Agreement (ICC)")
b.set_ylim(0, 1)
for ax, lab in zip((a, b), "ab"):
    ax.text(-0.3, 1.02, lab, transform=ax.transAxes, fontsize=8, fontweight="bold", va="bottom")
for ext in ("svg", "pdf", "png"):
    fig.savefig(OUT / f"example.{ext}")
print("written", OUT)
