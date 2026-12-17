"""Synthetic proof of image geometry; no patient data."""
from pathlib import Path
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")

from matplotlib.patches import Circle
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
# This archived layout was drawn at the legacy figure sizes.
os.environ.setdefault("ZOYAPLOT_PROFILE","none")
from zoyaplot import Fig
from zoyaplot.parts import scale_bar

F = Fig(190, 75)
F.head(7, "a", "Panel-fill geometry", x=8)
F.head(7, "b", "Pixel-calibrated geometry", x=103)
rows, cols = 45, 100
dy, dx = 1.4, 0.7
x = (np.arange(cols) + .5) * dx
y = (np.arange(rows) + .5) * dy
R = np.hypot(x[None, :] - 35, y[:, None] - 31.5)
phantom = 0.20 + 0.55 * (R < 26) - 0.29 * (R < 17)
extent = (0, 70, 63, 0)
left = F.img(8, 11, 79, 50, phantom, ext=extent, aspect="auto", cmap="gray", vmin=0, vmax=1, interp="nearest")
right = F.img(103, 11, 79, 50, phantom, pixel_spacing_mm=(dy, dx), cmap="gray", vmin=0, vmax=1, interp="nearest")
for a in (left, right):
    a.add_patch(Circle((35, 31.5), 26, ec=F.th.RED, fc="none", lw=.7))
    scale_bar(a, 65, 54, length=10)
    a.text(65, 57.5, "10 mm", color="white", ha="right", va="top")
F.t(8, 66, "Stretches anatomy to fill the box.", color=F.th.NOTE)
F.t(103, 66, "Preserves equal scale in both directions.", color=F.th.NOTE)
F.t(182, 72, "Synthetic phantom, not clinical data.", ha="right", color=F.th.NOTE)
out = Path(__file__).parent / "out"
out.mkdir(exist_ok=True)
F.f.savefig(out / "geometry_comparison_print.png", dpi=225)
