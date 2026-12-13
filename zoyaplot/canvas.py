"""A figure laid out in millimetres, y measured down from the top edge, with a text check on save."""
import os
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

from .theme import theme


class Fig:
    def __init__(self, w, h, th=None):
        self.th = th or theme()
        self.w, self.h = w, h
        self.f = plt.figure(figsize=(w / 25.4, h / 25.4))
        self.c = self._layer(-1)   # under every panel: fills, table cells
        self.o = self._layer(20)   # over every panel: headers, rules, free text
        self.o.patch.set_alpha(0)

    def _layer(self, z):
        a = self.f.add_axes([0, 0, 1, 1], zorder=z)
        a.set(xlim=(0, self.w), ylim=(self.h, 0))
        a.axis("off")
        return a

    def ax(self, x, y, w, h, **k):
        """Axes whose top-left corner is (x, y) mm and whose size is w x h mm."""
        return self.f.add_axes([x / self.w, 1 - (y + h) / self.h, w / self.w, h / self.h], **k)

    def t(self, x, y, txt, size=None, **k):
        k.setdefault("va", "baseline")
        return self.o.text(x, y, txt, fontsize=size or self.th.FS, **k)

    def head(self, y, letter, title, x=None, right=None, rx=None):
        """Panel header on one baseline: bold letter, bold title, optional right-aligned note."""
        z, m = self.th.size, self.th.margin
        x = m if x is None else x
        self.t(x, y, letter, z["panel"], weight="bold")
        self.t(x + .4 * z["panel"], y, title, z["title"], weight="bold")
        if right:
            self.t(self.w - m if rx is None else rx, y, right, z["head_note"], ha="right", color=self.th.NOTE)

    def rule(self, y, lw=.6, color=None, x0=None, x1=None):
        m = self.th.margin
        self.o.plot([m if x0 is None else x0, self.w - m if x1 is None else x1], [y, y], color=color or self.th.K, lw=lw)

    def ramp(self, x, y, w, h, cmap):
        """Bare colour ramp; label its ends with t()."""
        a = self.ax(x, y, w, h)
        a.imshow(np.linspace(0, 1, 200)[None], cmap=cmap, aspect="auto")
        a.set(xticks=[], yticks=[])
        return a

    def head_scale(self, y, cmap, lo, hi, label="", w=17, h=1.9, pad=7.6):
        """Colour scale in a header line: 'label lo [ramp] hi', right-aligned to the margin."""
        z, rx = self.th.size["head_note"], self.w - self.th.margin
        self.t(rx, y, hi, z, ha="right", color=self.th.NOTE)
        self.ramp(rx - pad - w, y - h, w, h, cmap)
        self.t(rx - pad - w - 1.2, y, f"{label}   {lo}".strip(), z, ha="right", color=self.th.NOTE)

    def img(self, x, y, w, h, im, ext, xlim, ylim, interp="bicubic", **k):
        """Image tile in data (e.g. mm) coordinates; ext is the image extent, xlim/ylim the crop."""
        a = self.ax(x, y, w, h)
        a.imshow(im, extent=ext, interpolation=interp, **k)
        a.set(xlim=xlim, ylim=ylim, xticks=[], yticks=[], aspect="auto")
        return a

    def check(self):
        """Texts below the minimum size, outside the canvas, or overlapping. Returns a list of messages."""
        self.f.canvas.draw()
        r, mm, T = self.f.canvas.get_renderer(), 25.4 / self.f.dpi, []
        for a in self.f.axes:
            lab = [a.xaxis.label, a.yaxis.label] + a.get_xticklabels() + a.get_yticklabels() if a.axison else []
            for q in list(a.texts) + lab:
                if q.get_text().strip() and q.get_visible():
                    b = q.get_window_extent(r)
                    T.append((q.get_text(), b.x0 * mm, b.y0 * mm, b.x1 * mm, b.y1 * mm, q.get_fontsize()))
        bad = [f"small {t[5]}: {t[0]}" for t in T if t[5] < self.th.min_pt - .01]
        bad += [f"outside: {t[0]!r} {[round(v, 1) for v in t[1:5]]}" for t in T if t[1] < 0 or t[2] < 0 or t[3] > self.w or t[4] > self.h]
        for i, p in enumerate(T):
            for q in T[i + 1:]:
                if min(p[3], q[3]) - max(p[1], q[1]) > .25 and min(p[4], q[4]) - max(p[2], q[2]) > .35:
                    bad.append(f"overlap: {p[0]!r} / {q[0]!r}")
        self.n_texts = len(T)
        return bad

    def save(self, name, out=None, png_dpi=400):
        """Write PDF, SVG (editable text) and PNG; print and return the text-check messages."""
        out = Path(out or os.environ.get("ZOYAPLOT_OUT", "out"))
        out.mkdir(parents=True, exist_ok=True)
        bad = self.check()
        for e in ("pdf", "svg"):
            self.f.savefig(out / f"{name}.{e}", dpi=600)
        self.f.savefig(out / f"{name}.png", dpi=png_dpi)
        print(name, f"{self.w} x {self.h} mm, {self.n_texts} texts, {len(bad)} issues")
        print("\n".join(bad[:25]))
        return bad
