"""SVG style/geometry preflight and PDF font checks. See docs/CHECKS.md.

Exit 0: supported checks passed; 1: failure; 2: incomplete coverage.
"""
import argparse
import json
import math
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "zoyaplot"))
from _config import colour_whitelist, compile_maps, load_tokens, map_spec

NUM = r'[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[eE][-+]?\d+)?'
I = (1., 0., 0., 1., 0., 0.)
DRAW = {'path', 'line', 'polyline', 'polygon', 'rect', 'circle', 'ellipse'}
INHERITED = {'font-size', 'font-family', 'font-weight', 'fill', 'stroke', 'stroke-width', 'visibility', 'color'}


def multiply(a, b):
    return (a[0]*b[0]+a[2]*b[1], a[1]*b[0]+a[3]*b[1], a[0]*b[2]+a[2]*b[3],
            a[1]*b[2]+a[3]*b[3], a[0]*b[4]+a[2]*b[5]+a[4], a[1]*b[4]+a[3]*b[5]+a[5])


def transform(value):
    matrix, rest = I, value
    for match in re.finditer(r'([A-Za-z]+)\s*\(([^)]*)\)', value):
        name, raw = match.groups()
        ns = [float(v) for v in re.findall(NUM, raw)]
        if re.sub(NUM, '', raw).strip(' ,\t\r\n'):
            raise ValueError('invalid transform arguments')
        if name == 'matrix' and len(ns) == 6:
            m = tuple(ns)
        elif name == 'translate' and len(ns) in (1, 2):
            m = (1, 0, 0, 1, ns[0], ns[1] if len(ns) == 2 else 0)
        elif name == 'scale' and len(ns) in (1, 2):
            m = (ns[0], 0, 0, ns[-1], 0, 0)
        elif name == 'rotate' and len(ns) in (1, 3):
            c, s = math.cos(math.radians(ns[0])), math.sin(math.radians(ns[0]))
            m = (c, s, -s, c, 0, 0)
            if len(ns) == 3:
                x, y = ns[1:]
                m = multiply(multiply((1, 0, 0, 1, x, y), m), (1, 0, 0, 1, -x, -y))
        elif name in ('skewX', 'skewY') and len(ns) == 1:
            v = math.tan(math.radians(ns[0]))
            m = (1, 0, v, 1, 0, 0) if name == 'skewX' else (1, v, 0, 1, 0, 0)
        else:
            raise ValueError('unsupported transform ' + name)
        matrix = multiply(matrix, m)
        rest = rest.replace(match.group(), '', 1)
    if rest.strip(' ,\t\r\n') or not all(math.isfinite(v) for v in matrix):
        raise ValueError('invalid transform')
    return matrix


def scales(m):
    aa, bb, ab = m[0]**2+m[1]**2, m[2]**2+m[3]**2, m[0]*m[2]+m[1]*m[3]
    d = math.sqrt(max(0, (aa-bb)**2+4*ab**2))
    return math.sqrt(max(0, (aa+bb-d)/2)), math.sqrt(max(0, (aa+bb+d)/2))


def length(value, em=16):
    match = re.fullmatch(r'\s*('+NUM+r')\s*(px|pt|mm|cm|in|pc|em|%)?\s*', str(value))
    if not match:
        raise ValueError('unsupported length ' + str(value))
    factors = {'px': 1, 'pt': 96/72, 'mm': 96/25.4, 'cm': 960/25.4, 'in': 96, 'pc': 16, 'em': em, '%': em/100}
    return float(match[1])*factors[match[2] or 'px']


def color(value):
    v = value.strip().lower()
    if v in ('none', 'transparent'):
        return None
    names = {'black': '000000', 'white': 'FFFFFF', 'gray': '808080', 'grey': '808080', 'red': 'FF0000', 'green': '008000', 'blue': '0000FF', 'yellow': 'FFFF00'}
    if v in names:
        return names[v]
    if re.fullmatch(r'#[0-9a-f]{3,4}', v):
        return ''.join(c*2 for c in v[1:4]).upper()
    if re.fullmatch(r'#[0-9a-f]{6}(?:[0-9a-f]{2})?', v):
        return v[1:7].upper()
    match = re.fullmatch(r'rgba?\((.*)\)', v)
    if match:
        parts = re.split(r'[,\s/]+', match[1].strip())
        if len(parts) not in (3, 4):
            raise ValueError('unsupported colour ' + value)
        ns = [float(p[:-1])*255/100 if p.endswith('%') else float(p) for p in parts[:3]]
        if not all(math.isfinite(n) for n in ns):
            raise ValueError('invalid colour ' + value)
        return ''.join(f'{round(max(0, min(255, n))):02X}' for n in ns)
    raise ValueError('unsupported colour ' + value)


class Report:
    def __init__(self):
        self.items = {}

    def add(self, name, status, detail):
        item = self.items.setdefault(name, {'name': name, 'status': 'PASS', 'details': []})
        rank = {'PASS': 0, 'NOT_CHECKED': 1, 'FAIL': 2}
        if rank[status] > rank[item['status']]:
            item['status'] = status
        if detail and (status != 'PASS' or len(item['details']) < 3):
            item['details'].append(detail)

    def rows(self):
        return list(self.items.values())


class Rules:
    def __init__(self, profile=None):
        self.tokens = load_tokens(profile)
        self.allowed = set(colour_whitelist(self.tokens)["allowed"]) | {"000000", "FFFFFF"}
        self.maps = compile_maps(self.tokens)


def check_svg(path, panel_labels=None, *, rules=None):
    rules = Rules() if rules is None else rules
    T = rules.tokens
    r = Report()
    try:
        text = Path(path).read_text()
        text = re.sub(r'<!DOCTYPE\s+svg\s+PUBLIC\s+"[^"]*"\s+"[^"]*"\s*>', '', text)
        if '<!DOCTYPE' in text or '<!ENTITY' in text:
            raise ValueError('DTD/entities unsupported')
        root = ET.fromstring(text)
        if any('%' in root.get(k, '') or 'em' in root.get(k, '') for k in ('width', 'height')):
            raise ValueError('absolute root dimensions required')
        w, h = length(root.attrib['width'])*25.4/96, length(root.attrib['height'])*25.4/96
        vb = [float(x) for x in re.split(r'[,\s]+', root.get('viewBox', '').strip())] if root.get('viewBox') else [0, 0, w*96/25.4, h*96/25.4]
        if len(vb) != 4 or min(w, h, vb[2], vb[3]) <= 0:
            raise ValueError('invalid viewport')
        sx, sy = w/vb[2]*72/25.4, h/vb[3]*72/25.4
        aspect = root.get('preserveAspectRatio', 'xMidYMid meet')
        if aspect != 'none':
            sx = sy = max(sx, sy) if 'slice' in aspect else min(sx, sy)
        base = (sx, 0, 0, sy, 0, 0)
    except (ValueError, KeyError, ET.ParseError, OSError) as e:
        return [{'name': 'SVG input', 'status': 'FAIL', 'details': [str(e)]}]
    r.add('width', 'PASS' if any(abs(w-x) <= .5 for x in T['layout_mm']['widths']) else 'FAIL', f'{w:.2f} mm')
    r.add('height', 'PASS' if h <= T['layout_mm']['max_height']+.1 else 'FAIL', f'{h:.2f} mm')
    ids = {el.get('id'): el for el in root.iter() if el.get('id')}
    texts, labels = [], []
    # Stylesheets can live in defs; inspect them before skipping non-rendered definitions.
    for el in root.iter():
        tag = el.tag.split('}')[-1]
        if tag == 'style' and re.search(r'(?:font|fill|stroke\s*:|stroke-width|color|transform|display|visibility|opacity)', el.text or ''):
            r.add('SVG coverage', 'NOT_CHECKED', 'stylesheet requires computed CSS; inline styles supported')

    def visit(el, inherited, parent_matrix, cmap=None, chain=()):
        tag = el.tag.split('}')[-1]
        loc = el.get('id') or f'{tag} (no id)'
        if tag in ('defs', 'metadata', 'title', 'desc', 'namedview'):
            return
        if tag == 'style':
            return
        if tag in ('foreignObject', 'svg', 'symbol', 'filter', 'textPath', 'switch') and el is not root:
            r.add('SVG coverage', 'NOT_CHECKED', f'{loc}: {tag} requires rendered inspection')
            return
        own = {k: v for k, v in el.attrib.items() if k in INHERITED or k in ('font', 'opacity', 'display', 'vector-effect')}
        for decl in el.get('style', '').split(';'):
            if ':' in decl:
                key, val = decl.split(':', 1); own[key.strip()] = val.strip()
        if own.get('display') == 'none' or own.get('opacity') == '0':
            return
        state = dict(inherited)
        try:
            font = own.pop('font', None)
            if font:
                match = re.search(r'('+NUM+r'(?:px|pt|mm|cm|in|pc|em|%))(?:/[^\s]+)?\s+(.+)', font)
                if not match:
                    raise ValueError('unsupported font shorthand')
                own['font-size'], own['font-family'] = match[1], match[2]
                own['font-weight'] = '700' if re.search(r'\b(bold|[7-9]00)\b', font[:match.start()]) else '400'
            for key in INHERITED:
                if key in own and own[key] not in ('inherit', 'unset'):
                    state[key] = own[key]
            if 'font-size' in own and own['font-size'] not in ('inherit', 'unset'):
                state['font-size'] = length(own['font-size'], float(inherited['font-size']))
            matrix = multiply(parent_matrix, transform(el.get('transform', '')))
            if 'transform' in own:
                raise ValueError('CSS transform requires rendered inspection')
        except (ValueError, OverflowError) as e:
            r.add('SVG coverage', 'NOT_CHECKED', f'{loc}: {e}')
            return
        if el.get('data-zoya-cmap'):
            cmap = el.get('data-zoya-cmap')
            try:
                lo, hi = float(el.attrib['data-zoya-vmin']), float(el.attrib['data-zoya-vmax'])
                norm = el.attrib['data-zoya-norm']
                if not (math.isfinite(lo) and math.isfinite(hi) and lo < hi):
                    raise ValueError('unknown map or invalid limits')
                spec = map_spec(rules.maps, cmap)
                kind = spec['kind']
                if norm != ('linear' if kind == 'sequential' else 'two-slope'):
                    raise ValueError('normalization does not match map kind')
                if norm == 'two-slope' and not lo < float(el.attrib['data-zoya-center']) < hi:
                    raise ValueError('invalid diverging center')
                r.add('colormap contract', 'PASS', f'{loc}: {cmap} {lo:g}..{hi:g}; verify data mapping at Gate 2')
            except (KeyError, ValueError) as e:
                r.add('colormap contract', 'FAIL', f'{loc}: {e}'); cmap = None
        if tag == 'image':
            r.add('raster content', 'NOT_CHECKED', f'{loc}: provenance, calibration and display policy need manual review')
        if tag == 'use':
            href = el.get('href', el.get('{http://www.w3.org/1999/xlink}href', ''))
            if not href.startswith('#') or href[1:] not in ids or href in chain or len(chain)>30:
                r.add('SVG coverage', 'NOT_CHECKED', f'{loc}: unresolved or recursive use'); return
            try:
                offset = (1, 0, 0, 1, length(el.get('x', 0)), length(el.get('y', 0)))
                visit(ids[href[1:]], state, multiply(matrix, offset), cmap, chain+(href,))
            except ValueError as e:
                r.add('SVG coverage', 'NOT_CHECKED', f'{loc}: {e}')
            return
        low_scale, high_scale = scales(matrix)
        if tag in ('text', 'tspan') and state.get('visibility') not in ('hidden', 'collapse'):
            direct = ((el.text or '') + ''.join(child.tail or '' for child in el)).strip()
            if direct:
                texts.append(direct)
                low, high = float(state['font-size'])*low_scale, float(state['font-size'])*high_scale
                ok = low >= T['type']['min_pt']-.05 and high <= T['type']['max_pt']+.05
                r.add('font sizes', 'PASS' if ok else 'FAIL', f'{loc}: {low:.3g}–{high:.3g} pt ({direct[:40]})')
                family = state.get('font-family', '')
                serif = bool(re.search(r'times|roman|(?<!-)\bserif\b|cambria|georgia', family, re.I))
                sans = bool(re.search(r'arial|helvetica|sans|hei|pingfang|yahei|hiragino|gothic|noto|source ?han', family, re.I))
                r.add('sans-serif family', 'FAIL' if serif else 'PASS' if sans else 'NOT_CHECKED', f'{loc}: {family or "unspecified"}')
                target = T['type']['size_pt']['panel']
                selected = (el.get('data-zoya-role') == 'panel-label' or
                            (panel_labels is not None and direct.lower() in panel_labels) or
                            (panel_labels is None and len(direct)==1 and direct.isalpha() and abs(high-target)<.1))
                if selected:
                    bold = state.get('font-weight') in ('bold', '700', '800', '900')
                    ok = len(direct)==1 and direct in 'abcdefghijklmnopqrstuvwxyz' and bold and abs(low-target)<.1 and abs(high-target)<.1
                    labels.append(direct)
                    r.add('panel labels', 'PASS' if ok else 'FAIL', f'{loc}: {direct}, weight={state.get("font-weight")}, {low:.3g} pt')
        if tag in DRAW or tag in ('text', 'tspan'):
            for prop in ('fill', 'stroke'):
                value = state.get(prop, 'black' if prop=='fill' else 'none')
                if value.lower() == 'currentcolor':
                    value = state.get('color', 'black')
                try:
                    c = color(value)
                    permitted = rules.allowed
                    if prop=='fill' and cmap and tag in DRAW:
                        spec = map_spec(rules.maps, cmap)
                        permitted = permitted | set(spec['colors']) | {spec['bad']}
                    if c:
                        r.add('colours', 'PASS' if c in permitted else 'FAIL', f'{loc}: {prop}=#{c}')
                except ValueError as e:
                    r.add('colours', 'NOT_CHECKED', f'{loc}: {e}')
            if state.get('stroke', 'none') != 'none':
                try:
                    if own.get('vector-effect', el.get('vector-effect', 'none')) != 'none':
                        raise ValueError('vector-effect needs rendered inspection')
                    sw = length(state.get('stroke-width', '1'))
                    if sw > 0:
                        r.add('SVG line widths', 'PASS' if sw*low_scale >= T['line_pt']['min']-.001 else 'FAIL', f'{loc}: minimum {sw*low_scale:.4g} pt')
                except ValueError as e:
                    r.add('SVG line widths', 'NOT_CHECKED', f'{loc}: {e}')
        for prop in ('filter', 'mask', 'marker-start', 'marker-mid', 'marker-end'):
            if own.get(prop, el.get(prop, 'none')) != 'none':
                r.add('SVG coverage', 'NOT_CHECKED', f'{loc}: {prop} needs rendered inspection')
        for child in el:
            visit(child, state, matrix, cmap, chain)

    visit(root, {'font-size': 16., 'font-weight': '400', 'fill': 'black', 'stroke': 'none', 'stroke-width': '1'}, base)
    r.add('live text present', 'PASS' if texts else 'FAIL', f'{len(texts)} text runs; not proof that all labels are editable')
    if not labels:
        r.add('panel labels', 'FAIL', 'no panel labels found; use data-zoya-role="panel-label" or --panel-labels')
    if panel_labels is not None and set(labels) != set(panel_labels):
        r.add('panel labels', 'FAIL', f'expected {panel_labels}; found {labels}')
    return r.rows()


def check_pdf(path):
    try:
        p = subprocess.run(['pdffonts', str(path)], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as e:
        return [{'name': 'PDF fonts', 'status': 'NOT_CHECKED', 'details': [str(e)]}]
    if p.returncode:
        return [{'name': 'PDF fonts', 'status': 'FAIL', 'details': [p.stderr.strip()]}]
    rows = [line.split() for line in p.stdout.splitlines()[2:] if line.strip()]
    if not rows or any(len(row)<8 for row in rows):
        return [{'name': 'PDF fonts', 'status': 'NOT_CHECKED', 'details': ['no parseable font records; outlined text cannot be verified']}]
    embedded = all(row[-5] == 'yes' for row in rows)
    serif = [row[0] for row in rows if re.search(r'Times|Serif|Roman|CMR|STIX|Computer', row[0], re.I) and 'sans' not in row[0].lower()]
    known = all(re.search(r'Arial|Helvetica|Sans|hei|pingfang|yahei|hiragino|gothic|noto|source ?han', row[0], re.I) for row in rows)
    return [
        {'name': 'PDF fonts embedded', 'status': 'PASS' if embedded else 'FAIL', 'details': [', '.join(row[0] for row in rows)]},
        {'name': 'PDF sans-serif family', 'status': 'FAIL' if serif else 'PASS' if known else 'NOT_CHECKED', 'details': serif or ['font records only; inspect rendered glyphs']},
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files', nargs='+', type=Path)
    parser.add_argument('--panel-labels', help='expected labels, e.g. a,b')
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--profile', help='v107 (default), zoya-screen, zoya-paper, paper, none, or a profile directory')
    args = parser.parse_args(argv)
    try:
        rules = Rules(args.profile)
    except (OSError, TypeError, ValueError, KeyError) as exc:
        parser.error(str(exc))
    expected = args.panel_labels.split(',') if args.panel_labels else None
    output = []
    for path in args.files:
        if not path.is_file():
            checks = [{'name': 'input', 'status': 'FAIL', 'details': ['file does not exist']}]
        elif path.suffix.lower() == '.svg':
            checks = check_svg(path, expected, rules=rules)
        elif path.suffix.lower() == '.pdf':
            checks = check_pdf(path)
        else:
            checks = [{'name': 'input', 'status': 'FAIL', 'details': ['expected .svg or .pdf']}]
        output.append({'file': str(path), 'checks': checks})
    if args.json:
        print(json.dumps(output, ensure_ascii=False, indent=2))
    else:
        for item in output:
            print(item['file'])
            for row in item['checks']:
                print(f"{row['status']:12s} {row['name']}: " + '; '.join(row['details']))
    statuses = {row['status'] for item in output for row in item['checks']}
    return 1 if 'FAIL' in statuses else 2 if 'NOT_CHECKED' in statuses else 0


if __name__ == '__main__':
    raise SystemExit(main())
