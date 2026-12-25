"""Portable Matplotlib helpers for the compact-paper profile.

Keep the scripts/ and assets/ directories together. Loading this module reads
the adjacent profile without changing Matplotlib defaults or writing files.
"""

from contextlib import contextmanager
from itertools import combinations
import json
import math
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.text import Text

PROFILE = Path(__file__).resolve().parents[1] / "assets"
_TOKENS = json.loads((PROFILE / "tokens.json").read_text(encoding="utf-8"))
_COLORS = _TOKENS["color"]
_SIZE = _TOKENS["type"]["size_pt"]
_CORE = {key: "#" + role["hex"] for key, role in _COLORS["core"].items()}
_NEUTRAL = {key: "#" + value for key, value in _COLORS["neutral"].items()}
INK, SLATE, DEEP = _NEUTRAL["text"], _NEUTRAL["note"], _CORE["secondary"]
BLUE, RED, WINE = _CORE["primary"], _CORE["accent"], _CORE["soft"]
RULE, GRID, MIST = _NEUTRAL["rule"], _NEUTRAL["grid"], _NEUTRAL["pale"]
EXTRA = tuple("#" + v for v in _COLORS["schematic"].values())
DIVERGING = tuple("#" + v for v in _COLORS["cmaps"]["diverging"])
BODY, SMALL, HEAD = _SIZE["body"], _SIZE["note"], _SIZE["internal"]


@contextmanager
def paper_style(font=None):
    available = {f.name for f in font_manager.fontManager.ttflist}
    font = font or next((n for n in _TOKENS["type"]["family"] if n in available), "sans-serif")
    settings = {
        **_TOKENS["rc"],
        "font.family": font,
        "font.size": BODY,
        "text.color": INK,
        "text.usetex": False,
        "axes.labelsize": SMALL,
        "axes.labelcolor": INK,
        "axes.edgecolor": INK,
        "axes.prop_cycle": mpl.cycler(color=list(_CORE.values())),
        "axes.grid": False,
        "grid.color": GRID,
        "xtick.color": INK,
        "ytick.color": INK,
        "lines.linewidth": _TOKENS["line_pt"]["data"],
        "axes.linewidth": _TOKENS["line_pt"]["axis"],
        "patch.linewidth": _TOKENS["line_pt"]["frame"],
        "figure.autolayout": False,
        "figure.constrained_layout.use": False,
    }
    for target in ("axes", "figure", "savefig"):
        settings[target + ".facecolor"] = _NEUTRAL["background"]
    with mpl.rc_context(settings):
        yield


def canvas(width_mm, height_mm):
    if not all(math.isfinite(v) and v > 0 for v in (width_mm, height_mm)):
        raise ValueError("Positive print dimensions required")
    return plt.figure(figsize=(width_mm / 25.4, height_mm / 25.4), dpi=300)


def axes_mm(fig, x, y, w, h, **kwargs):
    """Top-left print coordinates. Leave room outside for tick labels."""
    W, H = fig.get_size_inches() * 25.4
    if min(x, y) < 0 or min(w, h) <= 0 or x + w > W + 1e-6 or y + h > H + 1e-6:
        raise ValueError("Axes outside the printed sheet")
    return fig.add_axes([x / W, 1 - (y + h) / H, w / W, h / H], **kwargs)


def heading(fig, x, y, w, letter, title, note=""):
    """Panel bounds, not axis bounds. The note must fit on the header line."""
    W, H = fig.get_size_inches() * 25.4
    if min(x, y) < 0 or w <= 0 or x + w > W + 1e-6 or y + 3.39 > H + 1e-6:
        raise ValueError("Heading outside the printed sheet")

    def draw(px, py, label, size, weight, color, align):
        t = fig.text(
            px / W,
            1 - py / H,
            label,
            fontsize=size,
            fontweight=weight,
            color=color,
            ha=align,
            va="baseline",
        )
        t._compact_span_mm = (x, x + w)
        return t

    items = []
    if letter:
        items.append(draw(x + 0.4, y + 3.39, letter, _SIZE["panel"], "bold", INK, "left"))
    if title:
        items.append(
            draw(x + (4 if letter else 0.4), y + 3.21, title, _SIZE["title"], "bold", INK, "left")
        )
    if note:
        items.append(draw(x + w - 0.45, y + 3.17, note, SMALL, "normal", SLATE, "right"))
    return items


def preflight(fig, min_pt=_TOKENS["type"]["min_pt"]):
    """Report possible text problems. Review stacked or intentionally paired marks by eye."""
    fig.canvas.draw()
    rd = fig.canvas.get_renderer()
    mm = 25.4 / fig.dpi
    W, H = fig.get_size_inches() * 25.4
    findings, boxes = [], []
    # Locator objects can retain off-scale tick labels that are never drawn.
    skip = set()
    for axes in fig.get_axes():
        for axis in (axes.xaxis, axes.yaxis):
            lo, hi = sorted(axis.get_view_interval())
            tol = (hi - lo) * 1e-9
            visible = axes.get_visible() and axes.axison and axis.get_visible()
            if not visible:
                skip.update({axis.label, axis.get_offset_text()})
            for tick in (*axis.get_major_ticks(), *axis.get_minor_ticks()):
                if not (visible and tick.get_visible() and lo - tol <= tick.get_loc() <= hi + tol):
                    skip.update((tick.label1, tick.label2))
    for t in fig.findobj(Text):
        if t in skip:
            continue
        label = t.get_text().strip()
        if not label or not t.get_visible():
            continue
        ax = t.axes
        if ax is not None and (
            not ax.get_visible() or (not ax.axison and t not in ax.texts and t not in (ax.title,))
        ):
            continue
        left, bot, right, top = (v * mm for v in t.get_window_extent(rd).extents)
        if right <= left or top <= bot:
            continue
        if t.get_fontsize() < min_pt - 1e-5:
            findings.append(("small", label, t.get_fontsize()))
        if left < 0.3 or right > W - 0.3 or bot < 0.1 or top > H - 0.1:
            findings.append(("edge", label))
        if hasattr(t, "_compact_span_mm"):
            lo, hi = t._compact_span_mm
            if left < lo or right > hi:
                findings.append(("panel", label))
        boxes.append((label, left, bot, right, top))
    for (a, l, b, r, t), (c, u, v, w, z) in combinations(boxes, 2):
        dx = min(r, w) - max(l, u)
        dy = min(t, z) - max(b, v)
        if dx > 0.25 and dy > 0.45:
            findings.append(("overlap", a, c, round(float(dx), 2), round(float(dy), 2)))
    return findings


def export(fig, stem):
    """Only write a new set. Never replace existing approved files."""
    paths = [Path(str(stem) + "." + suffix) for suffix in ("pdf", "svg", "png")]
    for p in paths:
        if p.exists() or p.is_symlink():
            raise FileExistsError(str(p))
    paths[0].parent.mkdir(exist_ok=True, parents=True)
    with mpl.rc_context({"savefig.bbox": None, "pdf.fonttype": 42, "svg.fonttype": "none"}):
        for p in paths:
            with p.open("xb") as buf:
                fig.savefig(
                    buf,
                    format=p.suffix[1:],
                    dpi=300 if p.suffix == ".png" else 600,
                    facecolor="white",
                    transparent=False,
                )
    return paths
