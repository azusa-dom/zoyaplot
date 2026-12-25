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
import argparse
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "zoyaplot"))
from _config import DEFAULT_PROFILE, colour_whitelist, compile_maps, load_tokens, palette, rgb, tint


def matplotlib_style(T):
    """Compile a profile in isolation, including the neutral base of legacy profiles."""
    C, ty, ln = T["color"], T["type"], T["line_pt"]
    s = ty["size_pt"]
    core, extra, _ = palette(T)
    style = f"""# zoyaplot {T['version']} — generated from tokens/zoya_tokens.json + {T.get("profile", "base")}, do not edit by hand
# use: plt.style.use(['science', 'nature', 'no-latex', 'dist/zoya.mplstyle'])
font.family: sans-serif
font.sans-serif: {', '.join(dict.fromkeys([*ty['family'], 'Liberation Sans', 'DejaVu Sans']))}
font.size: {s['body']}
axes.titlesize: {s['title']}
axes.labelsize: {s.get('label', s['body'])}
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
"""
    rc = T.get("rc", {})
    if rc:
        lines = [line for line in style.splitlines() if line.split(":", 1)[0].strip() not in rc]
        for key, value in rc.items():
            if isinstance(value, (list, tuple)):
                value = ", ".join(map(str, value))
            value = "standard" if key == "savefig.bbox" and value is None else str(value)
            if "\n" in key + value or "\r" in key + value:
                raise ValueError("multiline style overrides are not supported")
            if "#" in value:
                value = '"' + value + '"'
            lines.append(f"{key}: {value}")
        style = "\n".join(lines) + "\n"
    return style


def build(tokens, dist):
    T, DIST = tokens, Path(dist)
    C = T["color"]
    core, extra, report = palette(T)
    maps = compile_maps(T)
    whitelist = colour_whitelist(T, core, extra)
    DIST.mkdir(parents=True, exist_ok=True)
    (DIST / "templates").mkdir(exist_ok=True)
    (DIST / "colormaps.json").write_text(json.dumps({"tokens_version": T["version"], "maps": maps}, indent=2) + "\n")
    (DIST / "allowed_colors.json").write_text(json.dumps(whitelist, indent=1))
    ty, ln = T["type"], T["line_pt"]
    s = ty["size_pt"]
    (DIST / "zoya.mplstyle").write_text(matplotlib_style(T), encoding="utf-8")

    gpl = ["GIMP Palette", "Name: zoyaplot", "Columns: 6", "#"]
    names = {v["hex"]: k for k, v in C["core"].items()}
    for h in dict.fromkeys(core + extra + whitelist["neutral"] + whitelist["tints"] + whitelist["allowed"]):
        r, g, b = rgb(h)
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
    # mxlibrary contains a JSON text node. Each JSON item contains its own XML.
    payload = html.escape(json.dumps(items), quote=False)
    (DIST / "zoya_drawio_library.xml").write_text("<mxlibrary>" + payload + "</mxlibrary>\n")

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
             f"Core ({len(core)}): " + ", ".join(core), f"Extended ({len(extra)}): " + (", ".join(extra) or "none"), "",
             "| source | colour | result | reason |", "|---|---|---|---|"]
    lines += [f"| {a} | #{b} | {c} | {d} |" for a, b, c, d in report]
    (DIST / "palette_report.md").write_text("\n".join(lines) + "\n")
    print(f"core {len(core)} + extended {len(extra)}; allowed {len(whitelist['allowed'])}; written to {DIST}")
    for a, b, c, d in report:
        print(f"  {a:10s} #{b} {c:15s} {d}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", help="v107 (default), zoya-screen, zoya-paper, paper, none, or a profile directory")
    parser.add_argument("--out", type=Path, help="output directory (required for a custom profile)")
    args = parser.parse_args(argv)
    try:
        tokens = load_tokens(args.profile)
        out = args.out
        path = Path(tokens["_profile"]).resolve() if tokens["_profile"] else None
        canonical = path == ROOT / "profiles" / DEFAULT_PROFILE
        if out is None:
            if canonical:
                out = ROOT / "dist"
            elif path is None:
                out = ROOT / "dist/profiles/legacy"
            elif path.parent == ROOT / "profiles":
                out = ROOT / "dist/profiles" / path.name
            else:
                parser.error("use --out to choose a separate directory for a custom profile")
        if not canonical and out.resolve() == ROOT / "dist":
            parser.error(f"dist/ is reserved for the {DEFAULT_PROFILE} default; select a separate --out")
        build(tokens, out)
        # The copy travels with the skill, which may be installed without Python packaging.
        if canonical and out.resolve() == ROOT / "dist":
            (out / "zoya-base.mplstyle").write_text(matplotlib_style(load_tokens("none")), encoding="utf-8")
            skill = ROOT / "skills/compact-paper/assets/tokens.json"
            if skill.parent.is_dir():
                skill.write_bytes((path / "tokens.json").read_bytes())
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
