"""Flowchart and overview marks for a millimetre canvas: numbered nodes, routed arrows, phase bands,
gates and a dot matrix. Each takes the Fig it draws on; positions are in millimetres, y down.

    F = Fig(190, 60)
    xs = cols(1, 189, 4, gap=5)
    n = [node(F, x, 8, w, 24, t, lines, num=i + 1) for i, ((x, w), (t, lines)) in enumerate(zip(xs, steps))]
    for a, b in zip(n, n[1:]): link(F, a.r, b.l)
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from .theme import blend

WHITE = "#FFFFFF"


class Box:
    """A placed rectangle with edge-midpoint anchors: l, r, t, b, and the centre c."""

    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h
        self.cx, self.cy = x + w / 2, y + h / 2
        self.l, self.r, self.t, self.b, self.c = (x, self.cy), (x + w, self.cy), (self.cx, y), (self.cx, y + h), (self.cx, self.cy)


def cols(x0, x1, n, gap=0):
    """n equal columns between x0 and x1 with `gap` mm between them: [(x, w), ...]."""
    w = (x1 - x0 - gap * (n - 1)) / n
    return [(x0 + i * (w + gap), w) for i in range(n)]


def node(F, x, y, w, h, title, lines=(), c=None, num=None, fill=None, pitch=2.55, pad=1.3, size=None):
    """Rounded card: optional number chip, bold title over a thin rule, then body lines.
    A line may be a string or (string, text-kwargs) for a coloured or italic line."""
    th = F.th; c = c or th.NAVY; T = th.tokens
    F.c.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={T['layout_mm']['corner_radius']}",
                                 fc=fill or WHITE, ec=c, lw=T["line_pt"]["frame"]))
    tx = x + pad
    if num is not None:
        F.c.add_patch(plt.Rectangle((x + pad, y + pad), 3.4, 3.4, fc=c, ec="none"))
        F.t(x + pad + 1.7, y + pad + 1.75, str(num), th.size["body"], color=WHITE, weight="bold", ha="center", va="center")
        tx += 4.3
    F.t(tx, y + pad + 1.75, title, th.size["title"], weight="bold", va="center")
    F.o.plot([x + pad, x + w - pad], [y + pad + 4.3] * 2, color=c, lw=T["line_pt"]["min"])
    for i, s in enumerate(lines):
        s, k = (s, {}) if isinstance(s, str) else s
        F.t(x + pad, y + pad + 7.2 + i * pitch, s, size or th.FS, **k)
    return Box(x, y, w, h)


def link(F, p, q, c=None, label=None, via=(), ls="-", head="-|>", lw=None, dy=-.9, **k):
    """Arrow from p to q, optionally through the points in `via`; `label` sits at the middle of the last leg."""
    th = F.th; c = c or th.K; lw = lw or th.tokens["arrow"]["width_pt"]
    pts = [p, *via, q]
    if len(pts) > 2:
        F.o.plot(*zip(*pts[:-1]), color=c, lw=lw, ls=ls, solid_capstyle="butt")
    a = F.o.annotate("", pts[-1], pts[-2], arrowprops=dict(arrowstyle=head, color=c, lw=lw, ls=ls, mutation_scale=5, shrinkA=0, shrinkB=0))
    if label:
        k.setdefault("ha", "center"); k.setdefault("color", c)
        F.t((pts[-1][0] + pts[-2][0]) / 2, (pts[-1][1] + pts[-2][1]) / 2 + dy, label, th.size["note"], **k)
    return a


def band(F, x, y, w, h, text, c=None, fg=WHITE, **k):
    """Filled strip with centred bold text: a phase header, a lane title, a status bar."""
    F.c.add_patch(plt.Rectangle((x, y), w, h, fc=c or F.th.K, ec="none"))
    k.setdefault("weight", "bold")
    F.t(x + w / 2, y + h / 2 + .05, text, color=fg, ha="center", va="center", **k)
    return Box(x, y, w, h)


def cell(F, x, y, w, h, text, c=None, f=.3, **k):
    """Tinted cell with centred text, for matrix rows; `f` is the tint strength of colour c."""
    F.c.add_patch(plt.Rectangle((x, y), w, h, fc=blend(WHITE, c or F.th.NAVY, f), ec="none"))
    k.setdefault("ha", "center"); k.setdefault("va", "center")
    F.t(x + w / 2, y + h / 2 + .05, text, **k)
    return Box(x, y, w, h)


def gate(F, x, y, n=None, c=None, ms=6.2):
    """Diamond marking a decision or sign-off; numbered when n is given."""
    c = c or F.th.RED
    F.o.plot([x], [y], "D", ms=ms if n is not None else ms * .6, color=c, mec="none")
    if n is not None:
        F.t(x, y + .05, str(n), F.th.size["note"] + .5, color=WHITE, weight="bold", ha="center", va="center")


def dot_matrix(F, x0, x1, y, row_h, rows, heads, marks, label_w=None, colors=None, ms=3.4):
    """Rows of labels against columns of marks. heads: [(x, text), ...]; marks[i]: {column index: "full" | "open"}.
    Returns the y of the bottom rule."""
    th = F.th; colors = colors or [th.NAVY] * len(heads)
    for (cx, s), c in zip(heads, colors):
        F.t(cx, y - 1.0, s, ha="center", weight="bold", color=c)
    F.o.plot([x0, x1], [y, y], color=th.K, lw=th.tokens["line_pt"]["axis"])
    for i, s in enumerate(rows):
        yy = y + (i + .5) * row_h
        F.t(x0, yy, s, va="center")
        F.o.plot([x0, x1], [yy + row_h / 2] * 2, color=th.RULE, lw=th.tokens["line_pt"]["min"])
        for j, kind in marks[i].items():
            F.o.plot([heads[j][0]], [yy], "o", ms=ms, color=colors[j] if kind == "full" else WHITE, mec=colors[j], mew=.7)
    return y + len(rows) * row_h


def text_table(F, x0, x1, y, row_h, col_x, head, rows, size=None):
    """Plain text table: bold header over a rule, one light rule per row. Returns the y of the bottom rule."""
    th = F.th
    for x, s in zip(col_x, head):
        F.t(x, y - 1.0, s, size, weight="bold")
    F.o.plot([x0, x1], [y, y], color=th.K, lw=th.tokens["line_pt"]["axis"])
    for i, r in enumerate(rows):
        yy = y + (i + .5) * row_h
        for x, s in zip(col_x, r):
            s, k = (s, {}) if isinstance(s, str) else s
            F.t(x, yy, s, size, va="center", **k)
        F.o.plot([x0, x1], [yy + row_h / 2] * 2, color=th.RULE, lw=th.tokens["line_pt"]["min"])
    return y + len(rows) * row_h
