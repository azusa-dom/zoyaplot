"""Optional Graphviz dot layout for directed scientific diagrams.

Native dot is preferred. Node with the optional, pinned Viz.js driver uses the
same Graphviz engine compiled to WASM. No mandatory dependency or network calls.
"""
from dataclasses import dataclass
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess

PT_MM = 25.4 / 72
NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]*\Z")


@dataclass(frozen=True)
class Node:
    id: str
    width_mm: float
    height_mm: float


@dataclass(frozen=True)
class Edge:
    tail: str
    head: str
    role: str = "ink"


@dataclass(frozen=True)
class Route:
    edge: Edge
    controls: tuple
    tip: tuple


@dataclass(frozen=True)
class Layout:
    bb: tuple
    centres: dict
    routes: tuple
    backend: str


def dot_source(nodes, edges, ranks=(), *, rank_gap=8, lane_gap=3.5):
    """Return editable DOT from IDs, physical label boxes and directed edges."""
    names = [n.id for n in nodes]
    known = set(names)
    pairs = [(e.tail, e.head) for e in edges]
    if not names or len(known) != len(names) or any(not NAME.fullmatch(n) for n in names):
        raise ValueError("Graphviz node IDs must be unique ASCII words starting with a letter.")
    if len(set(pairs)) != len(pairs) or any(a not in known or b not in known or a == b for a, b in pairs):
        raise ValueError("Use unique edges between distinct declared nodes.")
    bounds = [rank_gap,lane_gap,*(i for n in nodes for i in (n.width_mm,n.height_mm))]
    if any(not math.isfinite(v) or v <= 0 for v in bounds):
        raise ValueError("Node sizes and gaps must be finite positive millimetres.")
    group = [n for r in ranks for n in r]
    if len(set(group)) != len(group) or any(n not in known for n in group):
        raise ValueError("A declared node may appear in at most one rank.")
    src = [
        "digraph framework {",
        f'  graph [rankdir=LR, splines=ortho, margin=0, pad=0, ranksep={rank_gap/25.4:.5f}, nodesep={lane_gap/25.4:.5f}];',
        '  node [shape=box, label="", fixedsize=true];',
        '  edge [arrowsize=.59];',
    ]
    src += [f'  "{n.id}" [width={n.width_mm/25.4:.5f}, height={n.height_mm/25.4:.5f}];' for n in nodes]
    for r in ranks:
        src.append("  { rank=same; " + " ".join(f'"{n}";' for n in r) + " }")
        src.extend(f'  "{a}" -> "{b}" [style=invis, weight=100];' for a,b in zip(r,r[1:]) if (a,b) not in pairs)
    src += [f'  "{a}" -> "{b}";' for a,b in pairs]
    return "\n".join([*src,"}",""])


def _backend(backend, viz_dir):
    if backend not in ("auto","dot","viz"):
        raise ValueError("backend must be auto, dot or viz")
    dot=shutil.which("dot")
    if backend in ("auto","dot") and dot:
        return [dot,"-Tjson0"],"dot"
    if backend=="dot":
        raise RuntimeError("Graphviz 'dot' is not installed or is not on PATH.")
    root=Path(__file__).resolve().parents[1]
    d=Path(viz_dir or os.environ.get("ZOYAPLOT_VIZ_DIR",root/"optional/graphviz")).resolve()
    node=shutil.which("node")
    driver=d/"layout.mjs"
    if not node or not driver.is_file() or not (d/"node_modules/@viz-js/viz/package.json").is_file():
        raise RuntimeError("Install Graphviz or run 'npm ci --ignore-scripts' in optional/graphviz. See docs/GRAPHVIZ.md.")
    return [node,str(driver)],"viz"


def _point(string):
    vals=tuple(map(float,string.split(",")))
    if len(vals)!=2 or not all(map(math.isfinite,vals)):
        raise ValueError("Invalid point in Graphviz output.")
    return vals


def _parse(raw, nodes, edges, backend):
    g=json.loads(raw)
    bb=tuple(map(float,g["bb"].split(",")))
    if len(bb)!=4 or not all(map(math.isfinite,bb)) or bb[0]>=bb[2] or bb[1]>=bb[3]:
        raise ValueError("Degenerate Graphviz canvas.")
    known={n.id for n in nodes}
    gvid={n["_gvid"]:n["name"] for n in g.get("objects",[]) if n.get("name") in known and "pos" in n}
    centres={n["name"]:_point(n["pos"]) for n in g.get("objects",[]) if n.get("_gvid") in gvid}
    routes={}
    lookup={(e.tail,e.head):e for e in edges}
    for raw in g.get("edges",[]):
        ends=(gvid.get(raw["tail"]),gvid.get(raw["head"]))
        if ends not in lookup or raw.get("style")=="invis":
            continue
        end,*rest=raw["pos"].split()
        if not end.startswith("e,") or len(rest)<4 or (len(rest)-1)%3 or ends in routes:
            raise ValueError("Unexpected Graphviz spline in directed diagram.")
        routes[ends]=Route(lookup[ends],tuple(_point(v) for v in rest),_point(end[2:]))
    if centres.keys()!=known or routes.keys()!=lookup.keys():
        raise ValueError("Graphviz did not lay out every requested node and visible edge.")
    return Layout(bb,centres,tuple(routes[(e.tail,e.head)] for e in edges),backend)


def layout(nodes, edges, ranks=(), *, backend="auto", viz_dir=None, timeout=20, **spacing):
    """Run the external Graphviz backend once; keep the actual routes and DOT."""
    nodes,edges,ranks=tuple(nodes),tuple(edges),tuple(tuple(x) for x in ranks)
    source=dot_source(nodes,edges,ranks,**spacing)
    cmd,actual=_backend(backend,viz_dir)
    try:
        p=subprocess.run(cmd,input=source,capture_output=True,encoding="utf-8",timeout=timeout)
    except (OSError,subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f"Graphviz execution failed: {exc}") from exc
    if p.returncode:
        raise RuntimeError(f"Graphviz layout failed ({actual}): {p.stderr.strip()}")
    if p.stderr.strip():
        raise RuntimeError(f"Graphviz reported a layout warning: {p.stderr.strip()}")
    return _parse(p.stdout,nodes,edges,actual),source


def fit(result, x, y, w, h):
    """Make the point transform shared by the arrow layer and annotation layer."""
    import numpy as np
    left,bottom,right,top=result.bb
    sw,sh=right-left,top-bottom
    scale=min(w/sw,h/sh)
    dx=x+(w-sw*scale)/2; dy=y+(h-sh*scale)/2

    def map_point(t):return np.array((dx+(t[0]-left)*scale,dy+(top-t[1])*scale))
    return map_point


def place(fig, result, x, y, w, h, *, colors=None, lw=.62):
    """Draw Graphviz-generated splines as editable paths inside a physical box.

    Returns ID -> centre coordinates in figure millimetres for author labels.
    It does not make author-drawn diagrams or labels scientifically correct.
    """
    import numpy as np
    from matplotlib.path import Path as MplPath
    from matplotlib.patches import PathPatch,Polygon
    map_point=fit(result,x,y,w,h)
    for route in result.routes:
        pts=[map_point(i) for i in route.controls]
        tip=map_point(route.tip)
        color=(colors or {}).get(route.edge.role,fig.th.K)
        fig.o.add_patch(PathPatch(MplPath(pts,[MplPath.MOVETO]+[MplPath.CURVE4]*(len(pts)-1)),
            fill=False,color=color,lw=lw,capstyle="round",joinstyle="round"))
        v=tip-pts[-1]; length=np.linalg.norm(v)
        if length<=1.e-5:
            raise ValueError("Graphviz edge has no room for its arrowhead.")
        n=np.array([-v[1],v[0]])/length
        fig.o.add_patch(Polygon([tip,pts[-1]+.34*length*n,pts[-1]-.34*length*n],closed=True,fc=color,ec="none"))
    return {key:map_point(v) for key,v in result.centres.items()}
