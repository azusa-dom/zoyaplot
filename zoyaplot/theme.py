"""Active style: repo tokens, overridden by a personal profile when one is present.

Lookup order for the profile directory (it must contain tokens.json):
  1. $ZOYAPLOT_PROFILE   a directory, or the name of a profile shipped in profiles/ (e.g. "paper");
                         "none" disables any profile
  2. ~/.zoyaplot/profile
  3. no profile: tokens/zoya_tokens.json as shipped
A profile's tokens.json is merged key by key over the shipped tokens. Extra keys it may set:
  base_style  false = start from Matplotlib defaults instead of dist/zoya.mplstyle
  rc          Matplotlib rcParams applied last
  color.cmaps named colour maps, each a list of hex stops or [position, hex] pairs

Chinese, Japanese and Korean text: the first installed font in tokens type.family_cjk is added as a
glyph fallback behind the Latin family, so Latin text stays in Arial and CJK text gets a standard
sans (Noto Sans CJK / Source Han Sans, then the platform's system font).
"""
import json
import os
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, to_hex, to_rgb

ROOT = Path(__file__).resolve().parents[1]


def profile_dir():
    env = os.environ.get("ZOYAPLOT_PROFILE")
    if env == "none":
        return None
    for d in ([Path(env).expanduser(), ROOT / "profiles" / env] if env else []) + [Path.home() / ".zoyaplot" / "profile"]:
        if (d / "tokens.json").is_file():
            return d
    return None


def _merge(base, over):
    out = dict(base)
    for k, v in over.items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def load_tokens():
    t = json.loads((ROOT / "tokens/zoya_tokens.json").read_text())
    d = profile_dir()
    if d:
        t = _merge(t, json.loads((d / "tokens.json").read_text()))
    t["_profile"] = str(d) if d else None
    return t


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
        self.margin = t["layout_mm"]["margin"]

    def cmap(self, name):
        """'seq' and 'div' always exist; a profile may redefine them and add others."""
        m = self.tokens["color"].get("cmaps", {}).get(name)
        if m is None:
            m = {"seq": [self.NAVY, "FFFFFF"], "div": [self.NAVY, "FFFFFF", self.RED]}[name]
        h = lambda v: "#" + v.lstrip("#")
        return LinearSegmentedColormap.from_list(name, [(s[0], h(s[1])) if isinstance(s, list) else h(s) for s in m])

    def apply(self):
        if self.tokens.get("base_style", True):
            plt.style.use(str(ROOT / "dist/zoya.mplstyle"))
        mpl.rcParams.update({"pdf.fonttype": 42, "svg.fonttype": "none", **self.tokens.get("rc", {})})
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
