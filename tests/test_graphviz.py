"""Graph contract tests and an opt-in actual Graphviz render."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from zoyaplot.graphviz import Edge,Node,dot_source,layout

ROOT=Path(__file__).resolve().parents[1]
VIZ=ROOT/"optional/graphviz"
HAS_VIZ=bool(shutil.which("node") and (VIZ/"node_modules/@viz-js/viz/package.json").is_file())
HAS_DOT=bool(shutil.which("dot"))


class GraphContract(unittest.TestCase):
    def test_preserves_edges_and_adds_rank_constraints(self):
        nodes=[Node("cine",20,8),Node("ref",20,8),Node("match",30,15)]
        edges=[Edge("cine","match","cine"),Edge("ref","match","reference")]
        code=dot_source(nodes,edges,[["cine","ref"],["match"]])
        self.assertIn('rankdir=LR',code)
        self.assertIn('"cine" -> "ref" [style=invis',code)
        self.assertIn('"ref" -> "match";',code)

    def test_rejects_untrusted_ids_and_missing_nodes(self):
        with self.assertRaises(ValueError):dot_source([Node('x"; y',20,8)],[])
        with self.assertRaises(ValueError):dot_source([Node("x",20,8)],[Edge("x","missing")])
        with self.assertRaises(ValueError):dot_source([Node("x",0,8)],[])

    @unittest.skipUnless(HAS_DOT or HAS_VIZ,"Optional Graphviz backend not installed")
    def test_actual_engine_routes_pairing(self):
        nodes=[Node("cine",20,8),Node("ref",20,8),Node("match",30,21)]
        edges=[Edge("cine","match","cine"),Edge("ref","match","reference")]
        g,_=layout(nodes,edges,[["cine","ref"],["match"]])
        self.assertEqual([r.edge for r in g.routes],edges)
        self.assertTrue(all(len(r.controls)>=4 and r.tip[0]>r.controls[0][0] for r in g.routes))
        self.assertNotEqual(g.routes[0].tip[1],g.routes[1].tip[1])

    @unittest.skipUnless(HAS_DOT or HAS_VIZ,"Optional Graphviz backend not installed")
    def test_recipe_exports_all_styles_through_actual_backend(self):
        for mode,counts in (("v107","7 nodes, 6 routed edges"),("manuscript","7 nodes, 6 routed edges"),("screen","7 nodes, 6 routed edges"),("paper","10 nodes, 9 routed edges")):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                out=Path(directory)
                args=[sys.executable,str(ROOT/"recipes/zoya_paper_graphviz_framework.py"),
                      "--backend","dot" if HAS_DOT else "viz","--out",str(out)]
                if mode!="v107":args+=["--style",mode]
                p=subprocess.run(args,cwd=ROOT,capture_output=True,text=True,timeout=40)
                self.assertEqual(p.returncode,0,p.stderr+p.stdout)
                self.assertIn(counts,p.stdout)
                stem=out/f"zoya_{mode}_graphviz_framework"
                for ext in (".svg",".pdf",".png",".dot"):
                    self.assertGreater(stem.with_suffix(ext).stat().st_size,100)
                check=subprocess.run([sys.executable,str(ROOT/"scripts/check.py"),"--profile","v107" if mode in ("v107","manuscript") else f"zoya-{mode}",
                       "--panel-labels","a,b,c",str(stem.with_suffix(".svg"))],
                      cwd=ROOT,capture_output=True,text=True,timeout=30,env=os.environ)
                self.assertEqual(check.returncode,0,check.stderr+check.stdout)
