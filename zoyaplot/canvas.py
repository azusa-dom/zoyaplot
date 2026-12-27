"""A figure laid out in millimetres, y measured down from the top edge, with a text check on save."""
import json
import math
import os
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

from .theme import theme


class Fig:
    def __init__(self, w=None, h=None, th=None):
        self.th = th or theme()
        w = self.th.layout.get("width", self.th.layout["widths"][0]) if w is None else w
        h = self.th.layout.get("height", 59) if h is None else h
        if not all(math.isfinite(z) and z > 0 for z in (w, h)):
            raise ValueError("Figure dimensions must be finite positive millimetres.")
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

    def content_ax(self, **k):
        """Add one axes using the active profile's tight, label-aware insets."""
        q = self.th.layout.get("content_inset", {"left": 14, "top": 10, "right": 5, "bottom": 11})
        w = self.w - q["left"] - q["right"]
        h = self.h - q["top"] - q["bottom"]
        if min(w, h) <= 0:
            raise ValueError("Profile insets cannot fit this canvas; use explicit axes bounds.")
        return self.ax(q["left"], q["top"], w, h, **k)

    def columns(self, n, *, x0=None, x1=None, gap=None):
        """Equal panel spans using the shared outer margin and gutter."""
        from .flow import cols
        x0 = self.th.margin if x0 is None else x0
        x1 = self.w - self.th.margin if x1 is None else x1
        gap = self.th.gutter if gap is None else gap
        if not isinstance(n, int) or n < 1 or gap < 0 or x1 - x0 <= gap * (n - 1):
            raise ValueError("Panel gutters cannot fit in the requested span.")
        return cols(x0, x1, n, gap=gap)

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

    def img(self, x, y, w, h, im, ext=None, xlim=None, ylim=None, interp="bicubic",
            *, pixel_spacing_mm=None, origin="upper", aspect="equal", **k):
        """Place a spatial image without stretching it to fit the panel.

        Pass ext=(left, right, bottom, top) in already-scaled data coordinates,
        or pixel_spacing_mm=(row spacing, column spacing) to compute extent in mm
        from pixel edges. A calibrated upper-origin image has y=0 at its top edge.
        xlim/ylim crop in those same coordinates, not array indices.
        Use aspect='auto' only for intentionally uncalibrated/non-spatial images.
        """
        if origin not in ("upper", "lower"):
            raise ValueError("origin must be 'upper' or 'lower'")
        shape = np.shape(im)
        if len(shape) not in (2, 3) or shape[0] == 0 or shape[1] == 0:
            raise ValueError("image must have non-empty row and column dimensions")
        if pixel_spacing_mm is not None:
            if ext is not None or aspect != "equal":
                raise ValueError("pixel_spacing_mm requires no explicit extent and aspect='equal'")
            spacing = np.asarray(pixel_spacing_mm, dtype=float)
            if spacing.shape != (2,) or not np.all(np.isfinite(spacing)) or np.any(spacing <= 0):
                raise ValueError("pixel_spacing_mm must be two finite, positive values (row, column)")
            image_h, image_w = spacing * shape[:2]
            ext = (0, image_w, image_h, 0) if origin == "upper" else (0, image_w, 0, image_h)
        if ext is None:
            raise ValueError("supply ext in data coordinates or pixel_spacing_mm")
        if aspect not in ("equal", "auto"):
            raise ValueError("aspect must be 'equal' or 'auto'")
        ext = np.asarray(ext, dtype=float)
        if ext.shape != (4,) or not np.all(np.isfinite(ext)) or ext[0] == ext[1] or ext[2] == ext[3]:
            raise ValueError("extent must contain finite, distinct edges on each axis")
        limits = []
        for given, fallback in ((xlim, ext[:2]), (ylim, ext[2:])):
            lim = np.asarray(fallback if given is None else given, dtype=float)
            if lim.shape != (2,) or not np.all(np.isfinite(lim)) or lim[0] == lim[1]:
                raise ValueError("crop limits must contain two finite, distinct values per axis")
            limits.append(lim)
        a = self.ax(x, y, w, h)
        a.imshow(im, extent=ext, origin=origin, interpolation=interp, aspect=aspect, **k)
        a.set(xlim=limits[0], ylim=limits[1], xticks=[], yticks=[])
        a.set_adjustable("box")
        return a

    def _text_boxes(self):
        """Measure visible text with the actual renderer in figure millimetres."""
        self.f.canvas.draw()
        r, mm, T = self.f.canvas.get_renderer(), 25.4 / self.f.dpi, []
        for a in self.f.axes:
            lab = []
            for axis in (a.xaxis, a.yaxis) if a.axison else ():
                lo, hi = sorted(axis.get_view_interval())
                slack = 1e-9 * (hi - lo)
                lab.append(axis.label)   # Matplotlib keeps, but does not draw, ticks beyond the limits
                lab += [q for k in axis.get_major_ticks() if lo - slack <= k.get_loc() <= hi + slack for q in (k.label1, k.label2)]
            for q in list(a.texts) + lab:
                if q.get_text().strip() and q.get_visible():
                    b = q.get_window_extent(r)
                    T.append((q.get_text(), b.x0 * mm, b.y0 * mm, b.x1 * mm, b.y1 * mm, q.get_fontsize()))
        return T

    def check(self):
        """Flag undersized, overlapping or off-canvas text. Never change data limits."""
        T = self._text_boxes()
        bad = [f"small {t[5]}: {t[0]}" for t in T if t[5] < self.th.min_pt - .01]
        bad += [f"outside: {t[0]!r} {[round(v, 1) for v in t[1:5]]}" for t in T if t[1] < 0 or t[2] < 0 or t[3] > self.w or t[4] > self.h]
        for i, p in enumerate(T):
            for q in T[i + 1:]:
                if min(p[3], q[3]) - max(p[1], q[1]) > .25 and min(p[4], q[4]) - max(p[2], q[2]) > .35:
                    bad.append(f"overlap: {p[0]!r} / {q[0]!r}")
        self.n_texts = len(T)
        return bad

    def preview_report(self, widths_px=None):
        """Estimate type at browser-scaled widths; measure outer text/axes bounds.

        Pixel sizes are nominal em sizes, not glyph ink heights. Whitespace
        metrics don't count arbitrary standalone drawing paths and should be
        interpreted alongside a raster preview. This is advisory, not a
        data-limit or artwork-cropping operation.
        """
        points = self._text_boxes()
        if widths_px is None:
            widths_px = self.th.layout.get("preferred_preview_width_px", [600, 660, 800])
        widths = list(widths_px)
        if not widths or any(not math.isfinite(w) or w <= 0 for w in widths):
            raise ValueError("Preview widths must be positive pixels.")
        physical = self.w / 25.4 * 72
        target = self.th.tokens["type"].get("min_preview_em_px")
        sizes = [b[5] for b in points]
        report = {"canvas_mm":[self.w,self.h], "preview_target_em_px":target, "widths":[]}
        for width in widths:
            fonts = [pt * width / physical for pt in sizes]
            report["widths"].append({
                "width_px":width,
                "minimum_nominal_px":round(min(fonts),2) if fonts else None,
                "below_target":sum(x < target for x in fonts) if target else None,
            })
        axboxes=[]
        for a in self.f.axes:
            if a in (self.c,self.o):
                continue
            b=a.get_position()
            axboxes.append((b.x0*self.w,b.y0*self.h,b.x1*self.w,b.y1*self.h))
        bounds = [p[1:5] for p in points] + axboxes
        report["insets_mm"] = None if not bounds else dict(zip(
            ("left","top","right","bottom"),map(lambda v: round(float(v),2),(
                min(p[0] for p in bounds),self.h-max(p[3] for p in bounds),
                self.w-max(p[2] for p in bounds),min(p[1] for p in bounds)))))
        report["off_canvas_text_count"]=int(sum(x0<0 or y0<0 or x1>self.w or y1>self.h
                                                for _,x0,y0,x1,y1,_ in points))
        return report

    def save(self, name, out=None, png_dpi=600, *, preview=False):
        """Write PDF, SVG (editable text) and PNG; print and return the text-check messages."""
        out = Path(out or os.environ.get("ZOYAPLOT_OUT", "out"))
        out.mkdir(parents=True, exist_ok=True)
        bad = self.check()
        for e in ("pdf", "svg"):
            self.f.savefig(out / f"{name}.{e}", dpi=600)
        self.f.savefig(out / f"{name}.png", dpi=png_dpi)
        if preview:
            (out / f"{name}.preview.json").write_text(
                json.dumps(self.preview_report(), indent=2) + "\n", encoding="utf-8"
            )
        print(name, f"{self.w} x {self.h} mm, {self.n_texts} texts, {len(bad)} issues")
        print("\n".join(bad[:25]))
        return bad
