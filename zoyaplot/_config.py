"""Shared, standard-library-only token resolution for styles and preflight."""
import colorsys
import json
import math
import os
import re
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE / "_assets" if (PACKAGE / "_assets").is_dir() else PACKAGE.parent
DEFAULT_PROFILE = "zoya-screen"
MAP_ALIASES = {"seq": "sequential", "div": "diverging"}


def profile_dir(profile=None):
    choice = os.environ.get("ZOYAPLOT_PROFILE") if profile is None else profile
    if choice == "none":
        return None
    if choice == "personal":
        path = Path.home() / ".zoyaplot" / "profile"
        if not (path / "tokens.json").is_file():
            raise ValueError("The personal profile does not contain tokens.json.")
        return path
    if choice:
        path = Path(choice).expanduser()
        options = [path] if path.is_absolute() or len(path.parts) != 1 else [ROOT / "profiles" / path, path]
        for path in options:
            if (path / "tokens.json").is_file():
                return path
        raise ValueError(f"profile {choice!r} does not contain tokens.json")
    default = ROOT / "profiles" / DEFAULT_PROFILE
    if not (default / "tokens.json").is_file():
        raise RuntimeError(f"Missing bundled default profile {DEFAULT_PROFILE!r}. Reinstall zoyaplot.")
    return default


def read_json(path):
    obj = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(obj, dict):
        raise ValueError(f"{path.name} must contain a JSON object")
    return obj


def merge(base, over):
    result = dict(base)
    for key, value in over.items():
        result[key] = merge(result[key], value) if isinstance(result.get(key), dict) and isinstance(value, dict) else value
    return result


def load_tokens(profile=None):
    tokens = read_json(ROOT / "tokens/zoya_tokens.json")
    path = profile_dir(profile)
    if path is not None:
        over = read_json(path / "tokens.json")
        tokens = merge(tokens, over)
        # When a profile moves a palette role, linked defaults should move too.
        # Explicit semantic colours can still be given in the profile.
        for semantic, core in {"reference": "grey", "estimator": "primary", "error": "accent"}.items():
            changed = over.get("color", {}).get("core", {}).get(core, {})
            if "hex" in changed and semantic not in over.get("color", {}).get("semantic", {}):
                tokens["color"]["semantic"][semantic] = changed["hex"]
        ty = over.get("type", {})
        if "max_pt" not in ty and ty.get("size_pt"):
            tokens["type"]["max_pt"] = max(tokens["type"]["max_pt"], *tokens["type"]["size_pt"].values())
        layout = tokens["layout_mm"]
        if "width" in layout and "widths" not in over.get("layout_mm", {}):
            layout["widths"] = sorted(set(layout["widths"]) | {layout["width"]})
    tokens["_profile"] = str(path) if path else None
    return tokens


def hex6(value):
    value = value.lstrip("#").upper() if isinstance(value, str) else ""
    if not re.fullmatch(r"[0-9A-F]{6}", value):
        raise ValueError(f"expected six-digit RGB hex, got {value!r}")
    return value


def rgb(value):
    h = hex6(value)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lab(h):
    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = map(lin, rgb(h))
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return 116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))


def forbidden(color, hex_value):
    hue, light, sat = colorsys.rgb_to_hls(*(c / 255 for c in rgb(hex_value)))
    return sat >= color["forbidden_min_saturation"] and 0.08 < light < 0.95 and any(
        lo <= hue * 360 <= hi for lo, hi in color["forbidden_hue_ranges_deg"]
    )


def tint(hex_value, amount):
    return "".join(f"{round(255 - (255 - value) * amount):02X}" for value in rgb(hex_value))


def palette(tokens):
    color = tokens["color"]
    core = [hex6(spec["hex"]) for spec in color["core"].values()]
    report, chosen = [], list(core)
    if color["extended_from_palettes"]:
        source = read_json(ROOT / "palettes/sources.json")
        palettes = [(name, p["colors"]) for name, p in source["palettes"].items() if name != "zoya_core"]
        for i in range(max((len(c) for _, c in palettes), default=0)):
            for name, cols in palettes:
                if i >= len(cols):
                    continue
                h = hex6(cols[i])
                if h in ("000000", "FFFFFF"):
                    continue
                if forbidden(color, h):
                    result = ("dropped", "yellow / orange-yellow / olive hue")
                elif colorsys.rgb_to_hls(*(v / 255 for v in rgb(h)))[2] > .9:
                    result = ("dropped", "over-saturated for the restrained style")
                elif name == "okabe_ito":
                    result = ("reference only", "colour-blind check, not used as palette")
                else:
                    distance, near = min((math.dist(lab(c), lab(h)), c) for c in chosen)
                    if distance < 22:
                        result = ("merged", f"too close to {near} (dE={distance:.0f})")
                    elif len(chosen) >= 12:
                        result = ("not needed", "extended palette full (12)")
                    else:
                        chosen.append(h)
                        result = ("added", f"nearest kept {near} (dE={distance:.0f})")
                report.append((name, h, *result))
    return core, chosen[len(core):], report


def colour_whitelist(tokens, core=None, extra=None):
    if core is None or extra is None:
        core, extra, _ = palette(tokens)
    c = tokens["color"]
    neutral = list(dict.fromkeys(hex6(v) for v in c["neutral"].values()))
    tints = [tint(h, a) for h in core for a in c["tints"]]
    roles = [hex6(v) for section in ("semantic", "table", "schematic") for v in c.get(section, {}).values()]
    return {"core": core, "extended": extra, "neutral": neutral, "tints": tints,
            "allowed": sorted(set(core + extra + neutral + tints + roles))}


def canonical_map(name):
    stem, suffix = (name[:-2], "_r") if name.endswith("_r") else (name, "")
    return MAP_ALIASES.get(stem, stem) + suffix


def _samples(stops):
    n = len(stops)
    if n < 2:
        raise ValueError("a colormap needs at least two stops")
    if all(isinstance(v, str) for v in stops):
        stops = [(i / (n - 1), v) for i, v in enumerate(stops)]
    elif not all(isinstance(v, (list, tuple)) and len(v) == 2 for v in stops):
        raise ValueError("colormap stops must be hex values or [position, hex] pairs")
    pos = [float(v) for v, _ in stops]
    if pos[0] != 0 or pos[-1] != 1 or not all(a < b for a, b in zip(pos, pos[1:])):
        raise ValueError("colormap stop positions must increase strictly from 0 to 1")
    colors = [rgb(value) for _, value in stops]
    result, segment = [], 0
    for i in range(256):
        x = i / 255
        while x > pos[segment + 1]:
            segment += 1
        f = (x - pos[segment]) / (pos[segment + 1] - pos[segment])
        result.append("".join(f"{round(a * (1 - f) + b * f):02X}" for a, b in zip(colors[segment], colors[segment + 1])))
    return result


def compile_maps(tokens):
    c = tokens["color"]
    def resolve(key):
        section, role = key.split(".")
        value = c[section][role]
        return hex6(value["hex"] if isinstance(value, dict) else value)
    overrides = {}
    for key, stops in c.get("cmaps", {}).items():
        role = canonical_map(key)
        if role in overrides or role.endswith("_r"):
            raise ValueError(f"ambiguous colormap {key!r}; reversed maps are generated")
        overrides[role] = stops
    kinds = {canonical_map(k): v for k, v in c.get("cmap_kinds", {}).items()}
    maps = {}
    for role, spec in c["maps"].items():
        stops = overrides.pop(role, None)
        values = _samples(stops if stops is not None else [resolve(key) for key in spec["stops"]])
        if any(forbidden(c, h) for h in values):
            raise ValueError(f"{role}: colormap crosses a forbidden hue; revise its stops")
        maps[role] = {"name": spec["name"], "kind": spec["kind"], "colors": values, "bad": resolve(spec["bad"])}
    for role, stops in overrides.items():
        kind = kinds.get(role, "sequential")
        if kind not in ("sequential", "diverging"):
            raise ValueError(f"invalid colormap kind for {role!r}")
        # Named scientific overrides are explicitly scoped to data regions, not a
        # reason to relax the project palette (e.g. the paper displacement ramp).
        maps[role] = {"name": role, "kind": kind, "colors": _samples(stops), "bad": resolve("neutral.rule")}
    return maps


def map_spec(maps, name):
    role = canonical_map(name)
    if not role.endswith("_r"):
        return maps[role]
    spec = maps[role[:-2]]
    return dict(spec, name=spec["name"] + "_r", colors=spec["colors"][::-1])
