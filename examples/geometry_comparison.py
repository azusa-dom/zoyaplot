"""Diagonally unequal pixels: the readable front-page version of the ring test."""
import os
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
from matplotlib.patches import Circle
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from zoyaplot import Fig,Theme
from zoyaplot._config import load_tokens
from zoyaplot.parts import scale_bar


def draw():
    fig=Fig(160,64.5,th=Theme(load_tokens("zoya-screen")).apply())
    fig.head(5.2,"a","Stretch to fill",x=2.0)
    fig.head(5.2,"b","Preserve physical scale",x=105.0)
    rows,cols=45,100
    dy,dx=1.4,.7
    x=(np.arange(cols)+.5)*dx
    y=(np.arange(rows)+.5)*dy
    r=np.hypot(x[None,:]-35,y[:,None]-31.5)
    phantom=.20+.55*(r<26)-.29*(r<17)
    extent=(0,70,63,0)
    left=fig.img(2,8.0,85.6,46.8,phantom,ext=extent,aspect="auto",cmap="gray",
                 vmin=0,vmax=1,interp="nearest")
    right=fig.img(105.0,8.0,52.0,46.8,phantom,pixel_spacing_mm=(dy,dx),cmap="gray",
                  vmin=0,vmax=1,interp="nearest")
    for a in (left,right):
        a.add_patch(Circle((35,31.5),26,ec=fig.th.RED,fc="none",lw=.95))
        scale_bar(a,65,53,length=10)
        a.text(65,55.9,"10 mm",fontsize=8.55,color="white",ha="right",va="top")
    fig.t(2.0,59.25,"Circle looks elliptical",fig.th.size["body"],weight="bold")
    fig.t(105.0,59.25,"1 mm is equal in x and y",fig.th.size["body"],weight="bold")
    fig.t(2.0,63.1,"Same synthetic image: 1.4 mm per row; 0.7 mm per column.",fig.th.size["note"],color=fig.th.NOTE)
    fig.f.canvas.draw()
    vectors=right.transData.transform([(0,0),(1,0),(0,1)])
    assert np.isclose(np.linalg.norm(vectors[1]-vectors[0]),np.linalg.norm(vectors[2]-vectors[0]))
    return fig


if __name__=="__main__":
    out=Path(os.environ.get("ZOYAPLOT_OUT",Path(__file__).parent/"out"))
    if draw().save("geometry_comparison",out=out,png_dpi=450,preview=True):
        raise SystemExit("Review the layout warnings.")
