"""The v107 default leaves the larger screen and legacy paper profiles selectable."""
from pathlib import Path
from unittest.mock import patch
import json
import os
import tempfile
import runpy
import unittest

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from zoyaplot._config import load_tokens

ROOT=Path(__file__).resolve().parents[1]


class ScreenStyle(unittest.TestCase):
    def test_profile_keeps_print_distinct(self):
        paper=load_tokens("zoya-paper")
        screen=load_tokens("zoya-screen")
        self.assertEqual(paper["type"]["min_pt"],4.55)
        self.assertEqual(screen["type"]["min_pt"],8.0)
        self.assertEqual(paper["type"]["size_pt"]["panel"],8.2)
        self.assertEqual(screen["type"]["size_pt"]["panel"],12)
        self.assertEqual(paper["color"]["core"],screen["color"]["core"])

    def test_first_chart_uses_the_selected_profile_width(self):
        ns=runpy.run_path(str(ROOT/"examples/first_figure.py"))
        for selected,wh in ((None,(160,52)),("v107",(160,52)),("zoya-screen",(160,59)),("zoya-paper",(94,48)),("none",(90,48)),("paper",(90,48))):
            with self.subTest(selected=selected), patch.dict(os.environ), matplotlib.rc_context():
                if selected is None:
                    os.environ.pop("ZOYAPLOT_PROFILE",None)
                else:
                    os.environ["ZOYAPLOT_PROFILE"]=selected
                f=ns["draw"]()
                try:
                    self.assertEqual((f.w,f.h),wh)
                    self.assertEqual(f.check(),[])
                finally:
                    plt.close(f.f)


    def test_screen_layout_and_preview_leave_data_limits_unchanged(self):
        from zoyaplot import Fig, Theme
        with patch.dict(os.environ), matplotlib.rc_context():
            os.environ["ZOYAPLOT_PROFILE"]="zoya-screen"
            f=Fig(th=Theme(load_tokens()).apply())
            self.assertEqual((f.w,f.h),(160,59))
            spans=f.columns(3)
            self.assertAlmostEqual(spans[0][0],f.th.margin)
            self.assertAlmostEqual(spans[1][0]-spans[0][0]-spans[0][1],f.th.gutter)
            self.assertEqual(f.th.size["body"],9.4)
            a=f.content_ax()
            a.plot([-20,0,90],[58,.4,.03])
            a.set(xlim=(-25,105),ylim=(-4,70),xticks=[-20,40,100],yticks=[0,20,70],
                  xlabel="Position (mm)",ylabel="Signal")
            xlim,ylim=a.get_xlim(),a.get_ylim()
            f.head(5,"a","Default screen style")
            check=f.preview_report()
            self.assertEqual([r["width_px"] for r in check["widths"]],[600,660,800])
            self.assertTrue(all(r["minimum_nominal_px"]>=10 for r in check["widths"]))
            self.assertEqual(check["off_canvas_text_count"],0)
            self.assertEqual((a.get_xlim(),a.get_ylim()),(xlim,ylim))
            self.assertEqual(f.check(),[])
            json.dumps(check)
            plt.close(f.f)

    def test_legacy_home_profile_is_explicit_and_not_modified(self):
        from zoyaplot._config import profile_dir
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ), patch("zoyaplot._config.Path.home", return_value=Path(d)):
            os.environ.pop("ZOYAPLOT_PROFILE",None)
            custom=Path(d)/".zoyaplot"/"profile"
            custom.mkdir(parents=True)
            cfg=custom/"tokens.json"
            cfg.write_text('{"type":{"min_pt":2}}')
            self.assertEqual(profile_dir().name,"v107")
            self.assertEqual(load_tokens()["type"]["min_pt"],7.0)
            self.assertEqual(load_tokens("personal")["type"]["min_pt"],2)
            self.assertEqual(cfg.read_text(),'{"type":{"min_pt":2}}')
