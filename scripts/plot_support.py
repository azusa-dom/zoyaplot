"""Optional plotting helpers. Colours come from generated token maps, never a global exemption."""
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "zoyaplot"))
from _config import canonical_map, compile_maps, load_tokens, map_spec


def tokens(profile=None):
    return load_tokens(profile)


def colormap(role='sequential', *, profile=None):
    from matplotlib.colors import ListedColormap
    config = map_spec(compile_maps(load_tokens(profile)), role)
    cmap = ListedColormap(['#'+c for c in config['colors']], name=config['name'])
    return cmap.with_extremes(bad='#'+config['bad'])


def annotate_svg(path, regions, panel_ids=(), *, profile=None):
    """Attach explicit map contracts to named artist groups, preserving editable SVG text.

    regions = {'heatmap_cells': {'role':'sequential', 'vmin':0, 'vmax':1, 'norm':'linear'}}
    Two-slope regions also require 'center'. Assign artist.set_gid(...) before saving.
    This records the plotting recipe; it does NOT verify values against source data.
    """
    path = Path(path)
    ET.register_namespace('', 'http://www.w3.org/2000/svg')
    ET.register_namespace('xlink', 'http://www.w3.org/1999/xlink')
    root = ET.parse(path).getroot()
    ids = {el.get('id'): el for el in root.iter() if el.get('id')}
    maps = compile_maps(load_tokens(profile))
    for ident, spec in regions.items():
        if ident not in ids:
            raise ValueError('missing SVG group: '+ident)
        role = canonical_map(spec['role'])
        kind = map_spec(maps, role)['kind']
        lo, hi = float(spec['vmin']), float(spec['vmax'])
        if not (math.isfinite(lo) and math.isfinite(hi) and lo < hi):
            raise ValueError('invalid colormap bounds')
        expected = 'linear' if kind == 'sequential' else 'two-slope'
        if spec['norm'] != expected:
            raise ValueError('normalization must match map kind')
        if expected == 'two-slope' and not lo < float(spec['center']) < hi:
            raise ValueError('center must lie strictly inside bounds')
        el = ids[ident]
        for key in ('vmin', 'vmax', 'norm', 'center'):
            if key in spec:
                el.set('data-zoya-'+key, str(spec[key]))
        el.set('data-zoya-cmap', role)
    for ident in panel_ids:
        if ident not in ids:
            raise ValueError('missing panel-label group: '+ident)
        for el in ids[ident].iter():
            if el.tag.split('}')[-1] in ('text', 'tspan') and (el.text or '').strip():
                el.set('data-zoya-role', 'panel-label')
    # Resolve all IDs/contracts before replacing the exported file.
    path.write_bytes(ET.tostring(root, encoding='utf-8', xml_declaration=True))
