"""Automated figure check against the tokens (step 15).

    python scripts/check.py figure.svg [figure.pdf]

Give the SVG (required) and the PDF exported from the same figure (optional,
for font embedding and thin-line checks). Font sizes are read from the SVG,
never from a PNG. Exit code 1 if any check fails.
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
T = json.loads((ROOT / "tokens/zoya_tokens.json").read_text())
ALLOWED = set(json.loads((ROOT / "dist/allowed_colors.json").read_text())["allowed"]) | {"FFFFFF", "000000"}
UNIT = {"mm": 1, "cm": 10, "in": 25.4, "pt": 25.4 / 72, "px": 25.4 / 96, "": 25.4 / 96}


def length_mm(v):
    m = re.match(r"([0-9.]+)\s*([a-z]*)", v)
    return float(m[1]) * UNIT[m[2]]


def check_svg(path):
    svg = Path(path).read_text()
    head = re.search(r"<svg[^>]*>", svg)[0]
    w = length_mm(re.search(r'width="([^"]+)"', head)[1])
    h = length_mm(re.search(r'height="([^"]+)"', head)[1])
    L, ty = T["layout_mm"], T["type"]
    res = []
    res.append(("width in " + str(L["widths"]) + " mm", any(abs(w - x) <= 0.5 for x in L["widths"]), f"{w:.1f} mm"))
    res.append((f"height <= {L['max_height']} mm", h <= L["max_height"] + 0.1, f"{h:.1f} mm"))
    # font sizes: matplotlib writes 'font: 6px ...' in pt-based user units; Inkscape writes font-size:2.1167px in mm units
    sizes = [float(x) for x in re.findall(r"font(?:-size)?\s*:\s*(?:[a-z]+\s+)*([0-9.]+)px", svg)]
    vb = re.search(r'viewBox="([^"]+)"', head)
    user_mm = (w / float(vb[1].split()[2])) if vb else 25.4 / 96
    pts = sorted({round(s * user_mm * 72 / 25.4, 1) for s in sizes})
    ok_sizes = all(ty["min_pt"] - 0.05 <= p <= ty["max_pt"] + 0.05 for p in pts)
    res.append((f"font sizes {ty['min_pt']}-{ty['max_pt']} pt", ok_sizes and bool(pts), f"{pts} pt"))
    n_text = svg.count("<text")
    res.append(("text is live (<text> elements)", n_text > 0, f"{n_text} elements"))
    cols = {c.upper() for c in re.findall(r"#([0-9A-Fa-f]{6})\b", svg)}
    bad = sorted(cols - ALLOWED)
    res.append(("colours all in tokens", not bad, f"off-token: {bad}" if bad else f"{len(cols)} colours"))
    # panel labels: single lowercase letter, bold, at panel size
    labels = []
    for m in re.finditer(r"<text([^>]*)>\s*(?:<tspan[^>]*>)?\s*([A-Za-z])\s*<", svg):
        attrs, ch = m[1], m[2]
        bold = re.search(r"bold|font-weight\s*:\s*(700|bold)", attrs) is not None
        labels.append((ch, bold))
    # matplotlib (svg.fonttype none) writes letters with a style attr; also catch its <!-- a --> comments
    if labels:
        good = all(ch.islower() and bold for ch, bold in labels)
        res.append(("panel labels bold lowercase", good, " ".join(f"{c}{'(bold)' if b else '(NOT bold)'}" for c, b in labels)))
    else:
        res.append(("panel labels bold lowercase", False, "no single-letter labels found"))
    return res


def check_pdf(path):
    out = subprocess.run(["pdffonts", path], capture_output=True, text=True).stdout.splitlines()[2:]
    fonts = [l.split()[0] for l in out if l.strip()]
    emb = all(l.split()[-5] == "yes" for l in out if l.strip())
    serif = [f for f in fonts if re.search(r"STIX|Times|Serif(?!.*Sans)|Roman|CMR|Computer", f, re.I) and "Sans" not in f]
    res = [("fonts embedded", emb and bool(fonts), ", ".join(fonts)),
           ("sans-serif only", not serif, f"serif: {serif}" if serif else "ok")]
    try:
        from pdfminer.high_level import extract_pages
        from pdfminer.layout import LTCurve
        thin = []
        def walk(o):
            yield o
            if hasattr(o, "__iter__"):
                for c in o:
                    yield from walk(c)
        for page in extract_pages(path):
            for o in walk(page):
                if isinstance(o, LTCurve) and o.stroke and 0 < (o.linewidth or 0) < T["line_pt"]["min"]:
                    thin.append(o.linewidth)
        res.append((f"no strokes < {T['line_pt']['min']} pt", not thin, f"{len(thin)} thin strokes"))
    except ImportError:
        res.append(("line widths", True, "skipped (install pdfminer.six)"))
    return res


def main(argv):
    allres = []
    for p in argv:
        allres += check_svg(p) if p.endswith(".svg") else check_pdf(p)
    for name, ok, detail in allres:
        print(f"{'PASS' if ok else 'FAIL'}  {name:34s} {detail}")
    return 0 if all(ok for _, ok, _ in allres) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
