"""Three-column figure of the same prospective validation design (Graphviz)."""
import numpy as np
from matplotlib.patches import Rectangle

from zoyaplot import Fig,Theme
from zoyaplot._config import load_tokens
from zoyaplot.graphviz import Edge,Node,fit,layout,place


def draw(backend="auto", profile="zoya-screen"):
    th=Theme(load_tokens(profile)).apply()
    compact=profile=="v107"
    # Same topology and horizontal ROI positions. Reflow vertical space at print size.
    scale=.88 if compact else 1.
    f=Fig(160,87*scale,th=th)
    title_pt=th.size["title"] if compact else 10.05
    line_pt=th.FS if compact else 8.9
    note_pt=th.size["note"]
    blue,green,red=th.NAVY,th.TEAL,th.RED
    grey=th.NOTE
    palette={"cine":blue,"motion":green,"tissue":red}
    f.head(4.9*scale,"a","Three inputs, one matched comparison",x=1.55)
    names=(("cine","reference","lge"),("fit","motion","lock"),("matched",))
    nodes=[Node(n,w,h*scale) for row,w,h in zip(names,(40,50,39),(8.4,8.4,31.3)) for n in row]
    edges=[
        Edge("cine","fit","cine"),Edge("fit","matched","cine"),
        Edge("reference","motion","motion"),Edge("motion","matched","motion"),
        Edge("lge","lock","tissue"),Edge("lock","matched","tissue"),
    ]
    result,source=layout(nodes,edges,names,backend=backend,**th.layout["diagram"])
    box=(1.8,7.3*scale,155.5,35.1*scale)
    pos=place(f,result,*box,colors=palette,lw=.75 if compact else 1.)
    xy=fit(result,*box)
    words={
        "cine":("Routine cine","Intensity and contours",blue),
        "reference":("DENSE or tagging","Motion-encoded scan",green),
        "lge":("LGE","Tissue contrast",red),
        "fit":("Infer motion and strain","Image cues + priors",blue),
        "motion":("Derive reference strain","Decode or track motion",green),
        "lock":("Lock the tissue ROI","Before seeing the cine result",red),
    }
    for n,(title,body,color) in words.items():
        x,y=pos[n]
        f.t(x,y-1.05*scale,title,title_pt,weight="bold",ha="center",color=color)
        f.t(x,y+2.72*scale,body,note_pt+.6,ha="center",color=grey)
    match={
        "cine":("Cine estimate","Estimated strain"),
        "motion":("Motion reference","Reference-derived strain"),
        "tissue":("Comparison region","One locked tissue ROI"),
    }
    for route in result.routes:
        if route.edge.head!="matched":continue
        x,y=xy(route.tip)
        title,body=match[route.edge.role]
        f.t(x+2.25,y-1.08*scale,title,title_pt,weight="bold",color=palette[route.edge.role])
        f.t(x+2.25,y+2.52*scale,body,note_pt+.5,color=grey)
    f.rule(43.2*scale,.78,x0=1.55,x1=158.55)
    f.head(48.6*scale,"b","Two region definitions",x=1.55)
    f.head(48.6*scale,"c","Lock the comparison",x=82.2)
    f.rule(50.3*scale,.47,x0=1.55,x1=76.9)
    f.rule(50.3*scale,.47,x0=82.2,x1=158.55)
    f.o.plot([79.5,79.5],[45.9*scale,82.55*scale],lw=.42,color=th.RULE)
    for y,title,left,right,color in [
        (55.6*scale,"LGE tissue ROI: test amplitude",.24,.54,red),
        (68.35*scale,"Ref. deficit: extent (optional)",.43,.73,green),
    ]:
        x0,x1=2.05,75.9
        f.t(x0,y,title,th.size["body"],weight="bold",color=color)
        f.c.add_patch(Rectangle((x0,y+2.3*scale),x1-x0,5.2*scale,fc="#"+th.tokens["color"]["schematic"]["blue_tint"],ec=grey,lw=.40))
        f.c.add_patch(Rectangle((x0+(x1-x0)*left,y+2.3*scale),(x1-x0)*(right-left),5.2*scale,fc=color,alpha=.29,ec="none"))
        xx=np.linspace(x0,x1,110)
        f.o.plot(xx,y+4.9*scale+.66*np.sin(np.linspace(.8,22,110)),color=grey,lw=.55)
        for v in (left,right):
            x=x0+(x1-x0)*v
            f.o.plot([x,x],[y+2.3*scale,y+7.5*scale],color=color,lw=.70)
    f.t(2.05,81.0*scale,"Same wall position; different ROI origins.",note_pt+.2,color=grey)
    rows=[
        ("Position","Same anatomy"),
        ("Support","Same ROI size and wall layer"),
        ("Phase","Same start and target phase"),
        ("Component","Same strain definition"),
    ]
    for i,(h,s) in enumerate(rows):
        y=(55.7+i*4.75)*scale
        f.t(82.4,y,h,line_pt+.15,weight="bold")
        f.t(106.4,y,s,line_pt)
        f.rule(y+1.7*scale,.4,color=th.RULE,x0=82.4,x1=158.55)
    f.t(82.4,76.0*scale,"Amplitude",line_pt+.05,weight="bold",color=blue)
    f.t(106.4,76.0*scale,"Cine − reference (pp)",line_pt)
    f.t(82.4,81.05*scale,"Extent",line_pt+.05,weight="bold",color=green)
    f.t(106.4,81.05*scale,"Centre offset and overlap",line_pt)
    f.t(1.55,85.5*scale,"Schematic. Prespecify tolerances and reference uncertainty; pp, percentage points.",note_pt,color=grey)
    return f,result,source
