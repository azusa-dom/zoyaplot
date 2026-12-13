"""Build every tool file from one token source.

    python scripts/build.py            # writes dist/

Outputs (dist/):
  zoya.mplstyle               matplotlib style (stack on SciencePlots ['science','nature','no-latex'])
  zoya_palette.gpl            Inkscape / GIMP palette
  zoya_drawio_library.xml     draw.io shape library (File > Open Library)
  templates/zoya_{90,140,190}mm.svg   Inkscape templates with grid, guides and layers
  allowed_colors.json         colour whitelist read by check.py
  palette_report.md           which published colours were kept or dropped, and why
Standard library only.
"""
import colorsys, json, math, html
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
T = json.loads((ROOT / "tokens/zoya_tokens.json").read_text())
SRC = json.loads((ROOT / "palettes/sources.json").read_text())
C = T["color"]


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lab(h):
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = map(lin, rgb(h))
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return 116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))


def de(a, b):
    return math.dist(lab(a), lab(b))


def forbidden(h):
    hh, l, s = colorsys.rgb_to_hls(*rgb(h))
    deg = hh * 360
    return s >= C["forbidden_min_saturation"] and 0.08 < l < 0.95 and any(
        lo <= deg <= hi for lo, hi in C["forbidden_hue_ranges_deg"])


def tint(h, a):  # mix with white
    return "".join(f"{round(255 - (255 - v * 255) * a):02X}" for v in rgb(h))


def build_palette():
    core = [v["hex"] for v in C["core"].values()]
    chosen, report = list(core), []
    # round-robin across published palettes so no single source dominates
    pals = [(n, p["colors"]) for n, p in SRC["palettes"].items() if n != "zoya_core"]
    order = [(n, cols[i]) for i in range(max(len(c) for _, c in pals)) for n, cols in pals if i < len(cols)]
    for name, h in order:
        if True:
            if h in ("000000", "FFFFFF"):
                continue
            if forbidden(h):
                report.append((name, h, "dropped", "yellow / orange-yellow / olive hue"))
                continue
            if colorsys.rgb_to_hls(*rgb(h))[2] > 0.9:
                report.append((name, h, "dropped", "over-saturated for the restrained style"))
                continue
            if name == "okabe_ito":
                report.append((name, h, "reference only", "colour-blind check, not used as palette"))
                continue
            near = min(chosen, key=lambda c: de(c, h))
            d = de(near, h)
            if d < 22:
                report.append((name, h, "merged", f"too close to {near} (dE={d:.0f})"))
            elif len(chosen) >= 12:
                report.append((name, h, "not needed", "extended palette full (12)"))
            else:
                chosen.append(h)
                report.append((name, h, "added", f"nearest kept {near} (dE={d:.0f})"))
    return core, chosen[len(core):], report


def main():
    DIST.mkdir(exist_ok=True)
    (DIST / "templates").mkdir(exist_ok=True)
    core, extra, report = build_palette()
    # Compile separate continuous maps; do not add their samples to the categorical whitelist.
    def resolve(key):
        section, role = key.split(".")
        value = C[section][role]
        return value["hex"] if isinstance(value, dict) else value
    maps = {}
    for role, spec in C["maps"].items():
        stops = [resolve(k) for k in spec["stops"]]
        samples = []
        for i in range(256):
            x = i / 255 * (len(stops) - 1)
            left = min(int(x), len(stops) - 2)
            alpha = x - left
            samples.append("".join(f"{round(255*(a*(1-alpha)+b*alpha)):02X}"
                                   for a, b in zip(rgb(stops[left]), rgb(stops[left+1]))))
        if any(forbidden(h) for h in samples):
            raise ValueError(f"{role}: continuous map crosses a forbidden hue; revise its stops")
        maps[role] = {"name": spec["name"], "kind": spec["kind"], "colors": samples, "bad": resolve(spec["bad"])}
    (DIST / "colormaps.json").write_text(json.dumps({"tokens_version": T["version"], "maps": maps}, indent=2) + "\n")
    neutral = list(dict.fromkeys(C["neutral"].values()))
    tints = [tint(h, a) for h in core for a in C["tints"]]
    allowed = sorted(set(core + extra + neutral + tints))
    (DIST / "allowed_colors.json").write_text(json.dumps(
        {"core": core, "extended": extra, "neutral": neutral, "tints": tints, "allowed": allowed}, indent=1))

    ty, ln = T["type"], T["line_pt"]
    s = ty["size_pt"]
    (DIST / "zoya.mplstyle").write_text(f"""# zoyaplot {T['version']} — generated from tokens/zoya_tokens.json, do not edit by hand
# use: plt.style.use(['science', 'nature', 'no-latex', 'dist/zoya.mplstyle'])
font.family: sans-serif
font.sans-serif: {', '.join(ty['family'])}, Liberation Sans, DejaVu Sans
font.size: {s['body']}
axes.titlesize: {s['title']}
axes.labelsize: {s['body']}
xtick.labelsize: {s['body']}
ytick.labelsize: {s['body']}
legend.fontsize: {s['body']}
mathtext.fontset: custom
axes.prop_cycle: cycler('color', {[*core, *extra]})
lines.linewidth: {ln['data']}
axes.linewidth: {ln['axis']}
xtick.major.width: {ln['axis']}
ytick.major.width: {ln['axis']}
grid.linewidth: {ln['min']}
patch.linewidth: {ln['frame']}
xtick.direction: out
ytick.direction: out
xtick.top: False
ytick.right: False
xtick.minor.visible: False
ytick.minor.visible: False
axes.spines.top: False
axes.spines.right: False
text.color: {C['neutral']['text']}
axes.edgecolor: {C['neutral']['axis']}
axes.labelcolor: {C['neutral']['text']}
xtick.color: {C['neutral']['axis']}
ytick.color: {C['neutral']['axis']}
savefig.bbox: standard
savefig.dpi: 600
svg.fonttype: none
pdf.fonttype: 42
ps.fonttype: 42
""")

    gpl = ["GIMP Palette", "Name: zoyaplot", "Columns: 6", "#"]
    names = {v["hex"]: k for k, v in C["core"].items()}
    for h in [*core, *extra, *neutral, *tints]:
        r, g, b = (round(v * 255) for v in rgb(h))
        gpl.append(f"{r:3d} {g:3d} {b:3d}\t{names.get(h, '')} #{h}".rstrip())
    (DIST / "zoya_palette.gpl").write_text("\n".join(gpl) + "\n")

    # draw.io library: 1 mm = 3.7795 px at draw.io's 96 dpi
    px = 96 / 25.4
    r_mm, fam = T["layout_mm"]["corner_radius"], ty["family"][0]
    pt2px = 96 / 72
    def cell(style, w, h, value="", edge=False):
        geo = (f'<mxGeometry width="{w:.1f}" height="{h:.1f}" relative="1" as="geometry">'
               f'<mxPoint x="0" y="{h/2:.1f}" as="sourcePoint"/><mxPoint x="{w:.1f}" y="{h/2:.1f}" as="targetPoint"/></mxGeometry>'
               if edge else f'<mxGeometry width="{w:.1f}" height="{h:.1f}" as="geometry"/>')
        kind = 'edge="1"' if edge else 'vertex="1"'
        return (f'<mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
                f'<mxCell id="2" value="{html.escape(value)}" style="{style}" {kind} parent="1">{geo}</mxCell></root></mxGraphModel>')
    font = f"fontFamily={fam};fontColor=#{C['neutral']['text']};"
    items = []
    for key in ("primary", "accent", "secondary", "teal", "grey"):
        h = C["core"][key]["hex"]
        w, hgt = 40 * px, 25 * px
        st = (f"rounded=1;absoluteArcSize=1;arcSize={r_mm*px:.1f};whiteSpace=wrap;html=1;"
              f"fillColor=#{tint(h, 0.15)};strokeColor=#{h};strokeWidth={ln['frame']*pt2px:.2f};{font}"
              f"fontSize={s['body']*pt2px:.1f};verticalAlign=top;spacingTop=2;")
        items.append({"title": f"card {key}", "w": w, "h": hgt, "xml": cell(st, w, hgt, f"<b>Title</b><br>body text")})
    for key in ("primary", "accent"):
        h = C["core"][key]["hex"]
        st = (f"rounded=1;absoluteArcSize=1;arcSize={r_mm*px:.1f};html=1;fillColor=#{h};strokeColor=none;"
              f"fontFamily={fam};fontColor=#FFFFFF;fontStyle=1;fontSize={s['title']*pt2px:.1f};")
        items.append({"title": f"title bar {key}", "w": 40 * px, "h": 5 * px, "xml": cell(st, 40 * px, 5 * px, "Title")})
    st = (f"endArrow=block;endFill=1;endSize=4;html=1;strokeWidth={T['arrow']['width_pt']*pt2px:.2f};"
          f"strokeColor=#{C['neutral']['axis']};exitX=1;exitY=0.5;entryX=0;entryY=0.5;")
    items.append({"title": "arrow (edge midpoints)", "w": 15 * px, "h": 2 * px, "xml": cell(st, 15 * px, 2 * px, edge=True)})
    st = (f"text;html=1;fontFamily={fam};fontStyle=1;fontSize={s['panel']*pt2px:.1f};fontColor=#000000;"
          "align=left;verticalAlign=top;")
    items.append({"title": "panel label", "w": 4 * px, "h": 4 * px, "xml": cell(st, 4 * px, 4 * px, "a")})
    for lvl in ("title", "body", "note"):
        st = f"text;html=1;whiteSpace=wrap;{font}fontSize={s[lvl]*pt2px:.1f};" + ("fontStyle=1;" if lvl == "title" else "")
        items.append({"title": f"text {lvl} {s[lvl]} pt", "w": 30 * px, "h": 4 * px, "xml": cell(st, 30 * px, 4 * px, f"{lvl} {s[lvl]} pt")})
    # Semantic primitives share the same tokens; their geometry remains individually editable.
    def compound(title, shapes, edges=()):
        root = ['<mxCell id="0"/><mxCell id="1" parent="0"/>',
                '<mxCell id="group" value="" style="group;" vertex="1" connectable="0" parent="1">'
                f'<mxGeometry x="0" y="0" width="{40*px}" height="{25*px}" as="geometry"/></mxCell>']
        for ident, x, y, width, height, label in shapes:
            st = (f"whiteSpace=wrap;html=0;fillColor=#{tint(C['semantic']['estimator'], .15)};"
                  f"strokeColor=#{C['semantic']['estimator']};strokeWidth={ln['frame']*pt2px};"
                  f"{font}fontSize={s['body']*pt2px};")
            root.append(f'<mxCell id="{ident}" value="{html.escape(label)}" style="{st}" vertex="1" parent="group">'
                        f'<mxGeometry x="{x*px}" y="{y*px}" width="{width*px}" height="{height*px}" as="geometry"/></mxCell>')
        for i, (src, dst) in enumerate(edges):
            st = (f"edgeStyle=orthogonalEdgeStyle;endArrow=block;endFill=1;strokeColor=#{C['neutral']['axis']};"
                  f"strokeWidth={T['arrow']['width_pt']*pt2px};exitX=1;exitY=0.5;entryX=0;entryY=0.5;")
            root.append(f'<mxCell id="edge{i}" style="{st}" edge="1" parent="group" source="{src}" target="{dst}">'
                        '<mxGeometry relative="1" as="geometry"/></mxCell>')
        items.append({"title": title, "w": 40*px, "h": 25*px,
                      "xml": '<mxGraphModel><root>'+''.join(root)+'</root></mxGraphModel>'})
    compound("feature grid (illustrative)", [(f"f{i}{j}", 3+j*7, 3+i*6, 6, 5, "") for i in range(3) for j in range(4)])
    compound("temporal stack (illustrative)", [(f"t{i}", 3+i*5, 3+i*5, 24, 12, f"t{i+1}") for i in range(3)])
    compound("branch (connect endpoints)", [("input", 1, 9, 12, 7, "Input"), ("top", 25, 1, 14, 7, "A"),
                                           ("bottom", 25, 17, 14, 7, "B")], [("input", "top"), ("input", "bottom")])
    (DIST / "zoya_drawio_library.xml").write_text("<mxlibrary>" + json.dumps(items) + "</mxlibrary>\n")

    L = T["layout_mm"]
    for W in L["widths"]:
        H = L["max_height"]
        guides = "".join(
            f'<sodipodi:guide position="{x},0" orientation="1,0" inkscape:label="margin"/>' for x in (L["margin"], W - L["margin"]))
        layers = "".join(
            f'<g inkscape:groupmode="layer" id="layer_{n}" inkscape:label="{n}"/>' for n in ("1_background", "2_panels", "3_text", "4_annotations"))
        (DIST / "templates" / f"zoya_{W}mm.svg").write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<!-- zoyaplot {T['version']}: {W} mm wide, max height {H} mm; grid 1 mm, margin {L['margin']} mm, gutter {L['gutter']} mm -->
<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
     xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
     width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">
  <sodipodi:namedview id="namedview" inkscape:document-units="mm" showgrid="true" showguides="true">
    <inkscape:grid id="grid1" type="xygrid" units="mm" spacingx="1" spacingy="1" empspacing="{L['gutter'] * 5}"/>
    {guides}
  </sodipodi:namedview>
  {layers}
</svg>
''')

    lines = ["# Palette integration report", "",
             f"Generated by scripts/build.py from palettes/sources.json (tokens {T['version']}).", "",
             f"Core ({len(core)}): " + ", ".join(core), f"Extended ({len(extra)}): " + ", ".join(extra) or "none", "",
             "| source | colour | result | reason |", "|---|---|---|---|"]
    lines += [f"| {a} | #{b} | {c} | {d} |" for a, b, c, d in report]
    (DIST / "palette_report.md").write_text("\n".join(lines) + "\n")
    print(f"core {len(core)} + extended {len(extra)}; allowed {len(allowed)}; written to {DIST}")
    for a, b, c, d in report:
        print(f"  {a:10s} #{b} {c:15s} {d}")


if __name__ == "__main__":
    main()
