"""Active style: repo tokens, overridden by a personal profile when one is present.

Lookup order for the profile directory (it must contain tokens.json):
  1. $ZOYAPLOT_PROFILE   a directory, or the name of a profile shipped in profiles/ (e.g. "paper");
                         "none" disables any profile
                         "personal" selects ~/.zoyaplot/profile explicitly
  2. v107 (compact manuscript typography). Select zoya-screen for larger labels. Use "none" for the legacy bare tokens.
A profile's tokens.json is merged key by key over the shipped tokens. Extra keys it may set:
  base_style  false = start from Matplotlib defaults instead of dist/zoya-base.mplstyle
  rc          Matplotlib rcParams applied last
  color.cmaps named colour maps, each a list of hex stops or [position, hex] pairs

Chinese, Japanese and Korean text: the first installed font in tokens type.family_cjk is added as a
glyph fallback behind the Latin family, so Latin text stays in Arial and CJK text gets a standard
sans (Noto Sans CJK / Source Han Sans, then the platform's system font).
"""
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, to_hex

from ._config import ROOT, compile_maps, load_tokens, map_spec, palette, profile_dir


def blend(c0, c1, f):
    """Colour a fraction f of the way from c0 to c1."""
    a, b = (mpl.colors.to_rgba_array(c)[0, :3] for c in (c0, c1))
    return to_hex(a + (b - a) * f)


def cjk_font(names):
    """First of `names` that Matplotlib can find, or None."""
    from matplotlib import font_manager
    have = {f.name for f in font_manager.fontManager.ttflist}
    return next((n for n in names if n in have), None)


class Theme:
    def __init__(self, t=None):
        self.tokens = t = t or load_tokens()
        c, n, z = t["color"]["core"], t["color"]["neutral"], t["type"]["size_pt"]
        h = lambda v: "#" + v.lstrip("#")
        self.K, self.RULE = h(n["text"]), h(n["rule"])
        self.NAVY, self.RED = h(c["primary"]["hex"]), h(c["accent"]["hex"])
        self.TEAL, self.GREY = h(c["teal"]["hex"]), h(c["grey"]["hex"])
        self.PALE = h(n["pale"]) if "pale" in n else blend("#FFFFFF", self.NAVY, .15)
        self.NOTE = h(n.get("note", n["text"]))
        self.size = {"panel": z["panel"], "title": z["title"], "body": z["body"], "note": z["note"],
                     "label": z.get("label", z["body"]), "head_note": z.get("head_note", z["body"])}
        self.FS, self.min_pt = z["body"], t["type"]["min_pt"]
        self.layout = t["layout_mm"]
        self.margin = self.layout["margin"]
        self.gutter = self.layout["gutter"]

    def cmap(self, name):
        """Get the generated colour map by role, including explicit reversed names."""
        spec = map_spec(compile_maps(self.tokens), name)
        result = ListedColormap(["#" + c for c in spec["colors"]], name=spec["name"])
        return result.with_extremes(bad="#" + spec["bad"])

    def apply(self):
        t = self.tokens
        if t.get("base_style", True):
            plt.style.use(str(ROOT / "dist/zoya-base.mplstyle"))
        else:
            plt.style.use("default")
        ty, ln, neutral = t["type"], t["line_pt"], t["color"]["neutral"]
        size = ty["size_pt"]
        core, extra, _ = palette(t)
        mpl.rcParams.update({
            "font.family": "sans-serif",
            "font.sans-serif": list(dict.fromkeys([*ty["family"], "Liberation Sans", "DejaVu Sans"])),
            "font.size": size["body"], "axes.titlesize": size["title"],
            "axes.labelsize": size.get("label", size["body"]),
            "xtick.labelsize": size["body"], "ytick.labelsize": size["body"],
            "legend.fontsize": size["body"],
            "axes.prop_cycle": mpl.cycler(color=["#" + c for c in core + extra]),
            "lines.linewidth": ln["data"], "axes.linewidth": ln["axis"],
            "xtick.major.width": ln["axis"], "ytick.major.width": ln["axis"],
            "grid.linewidth": ln["min"], "patch.linewidth": ln["frame"],
            "text.color": "#" + neutral["text"].lstrip("#"),
            "axes.labelcolor": "#" + neutral["text"].lstrip("#"),
            "axes.edgecolor": "#" + neutral["axis"].lstrip("#"),
            "xtick.color": "#" + neutral["axis"].lstrip("#"),
            "ytick.color": "#" + neutral["axis"].lstrip("#"),
            "pdf.fonttype": 42, "svg.fonttype": "none", **t.get("rc", {})
        })
        self.cjk = cjk_font(self.tokens["type"].get("family_cjk", []))
        if self.cjk:
            fam = mpl.rcParams["font.family"]
            mpl.rcParams["font.family"] = [f for f in fam if f != self.cjk] + [self.cjk]
        return self


_active = None


def theme(reload=False):
    global _active
    if _active is None or reload:
        _active = Theme().apply()
    return _active
