"""Reusable marks for image tiles, annotated curves and metric tables. Each takes the axes it draws on."""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.path import Path as MPath

from .theme import theme, blend

DASH, DOT = (0, (3, 2)), (0, (1, 1.2))


def stroke(artist, w=1.6, c="black"):
    """Outline a text or line so it stays legible on an image."""
    artist.set_path_effects([pe.withStroke(linewidth=w, foreground=c)])
    return artist


# ---------------------------------------------------------------- image tiles
def label(a, s, x=.035, y=.965, va="top", ha="left", c="white", size=None, **k):
    """Bold outlined label inside a tile, in axes fractions."""
    return stroke(a.text(x, y, s, transform=a.transAxes, color=c, fontsize=size or theme().FS + .4, weight="bold", va=va, ha=ha, **k))


def scale_bar(a, x1, y, length=10, c="white"):
    """Bar of `length` data units ending at x1; state the length in the caption."""
    a.plot([x1 - length, x1], [y, y], color="black", lw=2.6, solid_capstyle="butt")
    a.plot([x1 - length, x1], [y, y], color=c, lw=1.5, solid_capstyle="butt")


def frame(a, c=None, w=.6):
    for s in a.spines.values():
        s.set(color=c or theme().K, linewidth=w)


def closed(q):
    return np.r_[q, q[:1]]


def contour(a, q, c="white", lw=.7, ls=DASH):
    return a.plot(*closed(np.asarray(q)).T, color=c, lw=lw, ls=ls)


def box(a, x0, x1, y0, y1, c, lw=.9):
    """Rectangle marking the region shown enlarged in another tile; frame() that tile in the same colour."""
    return a.plot([x0, x1, x1, x0, x0], [y0, y0, y1, y1, y0], color=c, lw=lw)


def ring_mask(outer, inner, gx, gy):
    """Boolean mask of grid points between two closed polygons (e.g. a wall between two contours)."""
    pts = np.c_[gx.ravel(), gy.ravel()]
    return (MPath(outer).contains_points(pts) & ~MPath(inner).contains_points(pts)).reshape(gx.shape)


def overlay(gray, mask, rgba, alpha=.74, white=235):
    """Grey image with a colour-mapped field blended in where mask is true. rgba = cmap(norm(field))."""
    g = np.clip(gray / white, 0, 1)[..., None] * np.ones(3)
    q = mask[..., None] * alpha
    return g * (1 - q) + np.asarray(rgba)[..., :3] * q


# ---------------------------------------------------------------- annotated curves
def span(a, p, q, c=None, lw=.9, scale=5.5, **k):
    """Double-headed arrow between two data points (a width, a depth, a delay)."""
    return a.annotate("", p, q, arrowprops=dict(arrowstyle="<|-|>", color=c or theme().K, lw=lw, mutation_scale=scale, shrinkA=0, shrinkB=0), zorder=6, **k)


def dot(a, x, y, c, marker="o", ms=4, mec=None, mew=.5, **k):
    k.setdefault("zorder", 6)
    return a.plot([x], [y], marker, ms=ms, color=c, mec=mec or theme().K, mew=mew, **k)


def tag(a, x, y, s, c=None, to=None, gap=0, **k):
    """Direct label for a curve, replacing a legend; `to` adds a thin leader line from a data point,
    stopping `gap` data units short of the text."""
    k.setdefault("va", "center"); k.setdefault("weight", "bold")
    if to is not None:
        a.plot([to[0], x - gap if to[0] < x else x + gap], [to[1], y], color=c or theme().K, lw=.5)
    return a.text(x, y, s, color=c or theme().K, **k)


def key(a, x, y, entries, dy, dx=.55, gap=.2):
    """Hand-placed line legend. entries: (label, colour, lw, linestyle); dx and gap in data units."""
    for i, (s, c, lw, ls) in enumerate(entries):
        a.plot([x, x + dx], [y - dy * i] * 2, color=c, lw=lw, ls=ls)
        a.text(x + dx + gap, y - dy * i, s, va="center")


def ramp_colors(c0, c1, f):
    return [blend(c0, c1, v) for v in np.atleast_1d(f)]


# ---------------------------------------------------------------- metric table
def metric_table(F, y, row_h, xs, col_w, rows, shade=None, head_fill=None, hit_fill=None, size=None):
    """Table of text cells under aligned columns, shaded by magnitude.

    xs      left edge of each column (mm), col_w its width
    rows    dicts: label, cells (strings), weight (0..1 per cell, optional), hit (index of the
            cell to emphasise, optional), head (True for a summary row), rule ('heavy'|'dark'|'light')
    Shading steps through the token tints by |value| within a row; it is not a shared colour scale.
    """
    th = F.th
    tints = sorted(th.tokens["color"].get("tints", [.3, .15]))
    head_fill, hit_fill = head_fill or blend("#FFFFFF", th.GREY, max(tints)), hit_fill or th.RED
    step = lambda v: blend("#FFFFFF", shade or th.NAVY, tints[min(int(v * len(tints)), len(tints) - 1)])
    size = size or th.FS + .6
    lw = {"heavy": (th.K, 1), "dark": (th.K, .5), "light": (th.RULE, .4)}
    for j, r in enumerate(rows):
        yy = y + j * row_h
        F.rule(yy, *reversed(lw["heavy" if j == 0 else r.get("rule", "light")]))
        F.t(th.margin, yy + row_h / 2, r["label"], th.size["label"], va="center", weight="bold" if r.get("head") else "normal")
        for i, s in enumerate(r["cells"]):
            hit, v = r.get("hit") == i, (r.get("weight") or [0] * len(xs))[i]
            fc = hit_fill if hit else head_fill if r.get("head") else step(v) if v else "white"
            F.c.add_patch(plt.Rectangle((xs[i], yy + .25), col_w, row_h - .5, fc=fc, ec="none"))
            F.t(xs[i] + col_w / 2, yy + row_h / 2 + .05, s.replace("-", "−"), size, ha="center", va="center",
                color="white" if hit else th.K, weight="bold" if hit or r.get("head") else "normal")
    F.rule(y + len(rows) * row_h, 1)
