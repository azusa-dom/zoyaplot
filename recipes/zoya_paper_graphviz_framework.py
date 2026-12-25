"""Prospective validation framework: Graphviz arranges/routes the actual directed graph."""
import argparse
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from zoyaplot import Fig,Theme,text_table
from zoyaplot._config import load_tokens
from zoyaplot.graphviz import Edge,Node,fit,layout,place

W,H=160.,99.5
L,R=1.7,158.3


def graph():
    ranks=[("cine","encode","lge"),("fit","decode","mask"),("cs","rs","roi"),("pair",)]
    nodes=[Node(n,w,h) for rank,w,h in zip(ranks,[22,27,27,37],[9.6,9.6,9.6,35.7]) for n in rank]
    edges=[Edge(a,b,c) for a,b,c in (
        ("cine","fit","cine"),("fit","cs","cine"),("cs","pair","cine"),
        ("encode","decode","ref"),("decode","rs","ref"),("rs","pair","ref"),
        ("lge","mask","tissue"),("mask","roi","tissue"),("roi","pair","tissue"),
    )]
    return nodes,edges,ranks


def square(fig,x,y,w,h,ink,alpha=1):
    fig.c.add_patch(Rectangle((x,y),w,h,fc=ink,ec="none",alpha=alpha))


def text(fig,x,y,s,sz=5.5,color=None,*,ha="left",bold=False):
    fig.t(x,y,s,sz,ha=ha,weight="bold" if bold else "normal",color=color or fig.th.K)


def glyph(f,key,x,y,col):
    """Small vector encodings. Conceptual marks, not acquired scan thumbnails."""
    grey=f.th.NOTE
    if key=="cine":
        for i in (0,1,2):
            q=x+i*1.7
            f.c.add_patch(Rectangle((q-3.4,y-2.55),3.8,4.25,fc="#E5E9EF",ec=grey,lw=.36))
        f.o.plot([x,x+2.0,x+3.2],[y+.60,y-1.3,y+.60],color=col,lw=.50)
    elif key=="encode":
        f.c.add_patch(Rectangle((x-2.95,y-2.35),5.9,4.7,fc="#E5E9EF",ec=grey,lw=.36))
        for u in (-1.48,0,1.48):
            f.o.plot([x+u,x+u],[y-2.35,y+2.35],color=grey,lw=.3)
        for u in (-1.17,0,1.17):
            f.o.plot([x-2.95,x+2.95],[y+u,y+u],color=grey,lw=.3)
    elif key=="lge":
        f.c.add_patch(Rectangle((x-2.95,y-2.15),5.9,4.3,fc="#E5E9EF",ec=grey,lw=.36))
        square(f,x-.5,y-2.15,2.0,4.3,col,alpha=.51)
        f.o.plot([x-2.95,x-1.7,x-.6,x+1.5,x+2.95],[y+.5,y+.18,y-.73,y-.57,y+.36],color=grey,lw=.45)
    elif key in ("cs","rs"):
        f.o.plot([x-2.9,x+2.9],[y+1.4,y+1.4],color=grey,lw=.38)
        q=np.linspace(-2.8,2.8,27)
        f.o.plot(x+q,y+.95-3.65*np.exp(-.5*(q/1.1)**2),color=col,lw=.65)
    else:
        f.o.plot([x-2.8,x+2.8],[y+.7,y+.7],color=grey,lw=.44)
        f.o.plot([x-1.6,x-1.6,x+1.55,x+1.55],[y+.7,y-1.52,y-1.52,y+.7],color=col,lw=.62)


def draw(backend="auto"):
    th=Theme(load_tokens("zoya-paper")).apply()
    f=Fig(W,H,th=th)
    b,g,r=th.NAVY,th.TEAL,th.RED
    grey=th.NOTE
    grid=th.RULE
    palette={"cine":b,"ref":g,"tissue":r}
    pane=lambda x,y,letter,name:f.head(y,letter,name,x=x)
    pane(L,4.0,"a","Keep estimation, motion reference and tissue targeting separate")
    f.t(R,4.0,"Prospective design",4.75,ha="right",style="italic",color=grey)
    # The four columns and all nine arrows come from Graphviz. Artist-placed
    # labels live in the reserved node boxes; no edge coordinate is prescribed.
    nodes,edges,ranks=graph()
    arranged,source=layout(nodes,edges,ranks,backend=backend,rank_gap=10.7,lane_gap=4.8)
    bounds=(L,10.6,R-L,38.6)
    tr=fit(arranged,*bounds)
    pos=place(f,arranged,*bounds,colors=palette,lw=.62)
    for n,head in (("cine","Acquisition"),("fit","Analysis"),("cs","Derived quantity"),("pair","Matched comparison")):
        text(f,pos[n][0],8.38,head,5.7,ha="center",bold=True)
    f.rule(9.55,lw=.40,color=grid,x0=L,x1=R)
    captions={
        "cine":("Routine cine","Image series",b),
        "fit":("Infer motion","Image cues + priors",b),
        "cs":("Cine strain","From estimated motion",b),
        "encode":("DENSE / tag","Motion-encoded scan",g),
        "decode":("Recover motion","Decode or track",g),
        "rs":("Reference strain","From reference motion",g),
        "lge":("LGE","Tissue contrast",r),
        "mask":("Delineate tissue","Independent of cine fit",r),
        "roi":("Lock the ROI","Before strain scoring",r),
    }
    for key,(heading,tag,c) in captions.items():
        x,y=pos[key]
        if key in ("cine","encode","lge","cs","rs","roi"):
            glyph(f,key,x-(9.2 if key in ("cine","encode","lge") else 10.2),y-.36,c)
            x+=2.65
        text(f,x,y-.15,heading,5.9,c,ha="center",bold=True)
        text(f,x,y+2.64,tag,4.78,grey,ha="center")
    for key,fr,to in (("cine","cine","encode"),("ref","encode","lge")):
        split=(pos[fr][1]+pos[to][1])/2
        f.rule(split,lw=.33,color=grid,x0=L,x1=R-2.2)
    rows={"cine":("Cine value","Estimated from routine images"),
          "ref":("Reference value","Derived from encoded motion"),
          "tissue":("Comparison target","One locked anatomical region")}
    for route in arranged.routes:
        if route.edge.head!="pair":continue
        x,y=tr(route.tip)
        name,note=rows[route.edge.role]
        text(f,x+2.24,y-.15,name,5.75,palette[route.edge.role],bold=True)
        text(f,x+2.24,y+2.64,note,4.78,grey)
    f.rule(51.7,lw=.71,x0=L,x1=R)

    pane(L,56.1,"b","Separate tissue and functional regions")
    pane(86.6,56.1,"c","Freeze the matching conditions")
    f.rule(58.8,lw=.49,x0=L,x1=81.75)
    f.rule(58.8,lw=.49,x0=86.6,x1=R)
    f.o.plot([84.15,84.15],[53.7,94.7],lw=.32,color=grid)
    text(f,L,63.45,"Unwrapped mid-wall (schematic)",5.15,grey)
    labels=[
        (68.9,"LGE tissue ROI",r,(.29,.53),"Amplitude within locked tissue region"),
        (79.2,"Reference deficit",g,(.43,.72),"Optional: test location and extent"),
    ]
    x0,x1=25.9,81.75
    px=lambda z:x0+(x1-x0)*z
    for yy,name,ink,(start,end),note in labels:
        text(f,L,yy+.38,name,5.7,ink,bold=True)
        # Match the same position scale by construction, not patient data.
        steps=np.linspace(0,1,37)
        xx=px(steps)
        wave=yy+.48*np.sin(steps*8*np.pi+.55)
        f.c.add_patch(Rectangle((x0,yy-2.35),x1-x0,4.7,fc="#E5E9EF",ec=grey,lw=.36))
        square(f,px(start),yy-2.35,px(end)-px(start),4.7,ink,alpha=.28)
        f.o.plot(xx,wave,color=grey,lw=.51)
        for loc in (start,end):
            f.o.plot([px(loc),px(loc)],[yy-2.35,yy+2.35],color=ink,lw=.57)
        text(f,x0,yy+4.35,note,4.65,grey)
    f.rule(87.45,lw=.53,x0=x0,x1=x1)
    for z in (0.,.25,.50,.75,1.):
        f.o.plot([px(z),px(z)],[87.45,88.62],color=grey,lw=.41)
    text(f,(x0+x1)/2,91.4,"Same anatomical position scale",4.7,grey,ha="center")
    text(f,L,95.4,"Tissue contrast does not measure strain. A reference deficit is not a scar label.",4.65,grey)
    text_table(f,86.6,R,64.15,4.39,[86.65,107.45],
       ["Condition","Specify before comparison"],
       [
           ("Position","Map both estimates to the same anatomy."),
           ("Spatial support","Match ROI size and wall layer."),
           ("Timing","Match the reference and target phases."),
           ("Component","Use the same strain definition."),
       ],size=5.18)
    f.rule(83.4,lw=.55,x0=86.6,x1=R)
    text(f,86.6,87.25,"Amplitude",5.45,b,bold=True)
    text(f,107.45,87.25,"Cine minus reference in the locked ROI (pp).",5.10)
    text(f,86.6,92.0,"Location / extent",5.45,g,bold=True)
    text(f,107.45,92.0,"Centre offset / overlap against reference ROI.",5.10)
    text(f,L,98.1,"Schematic only; no clinical data or performance results. Prespecify tolerances and account for reference uncertainty.",4.6,grey)
    return f,arranged,source


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--backend",choices=("auto","dot","viz"),default="auto")
    ap.add_argument("--style",choices=("manuscript","screen","paper","v107"),default="v107",
                    help="manuscript for compact figures, screen for larger labels, paper for the original four-column diagram")
    ap.add_argument("--out",type=Path,default=Path(__file__).parent/"out")
    args=ap.parse_args()
    if args.style=="paper":
        fig,arranged,dot=draw(args.backend)
    else:
        from zoya_screen_graphviz_framework import draw as three_columns
        fig,arranged,dot=three_columns(args.backend, "zoya-screen" if args.style=="screen" else "v107")
    name=f"zoya_{args.style}_graphviz_framework"
    problems=fig.save(name,out=args.out,png_dpi=500,preview=args.style!='paper')
    plt.close(fig.f)
    (args.out/(name+".dot")).write_text(dot,encoding="utf-8")
    print(f"Graphviz backend {arranged.backend}: {len(arranged.centres)} nodes, {len(arranged.routes)} routed edges")
    if problems:raise SystemExit("Review the layout warnings above.")


if __name__=="__main__":main()
