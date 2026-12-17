"""Compact five-panel standalone figure; all signals and observations are synthetic."""
from pathlib import Path
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
os.environ.setdefault("ZOYAPLOT_PROFILE","zoya-paper")
from zoyaplot import Fig,span,theme

W,H=160.,99.5
SEED=1218
DT=15.
NOISE=.8
FORMAT=lambda v: f"{v:.1f}".replace("-","−")
T=np.arange(80.,421.,1.)
PEAK_TIMES=np.array([177.,200.,225.,250.,266.,293.])
PEAKS=np.array([6.65,8.35,7.65,8.1,9.5,7.5])
WIDTHS=np.array([105.,99.,113.,106.,102.,111.])
FWHM=np.sqrt(8*np.log(2))


def time_courses():
    return -PEAKS[:,None]*np.exp(-.5*((T[None,:]-PEAK_TIMES[:,None])/(WIDTHS[:,None]/FWHM))**2)


def circular_average(series,span_deg,step):
    if span_deg==0:return series
    half=int(round(span_deg/(2*step)))
    return sum(np.roll(series,i) for i in range(-half,half+1))/(2*half+1)


def sampling_losses():
    u=np.random.default_rng(SEED).random(2048)
    nearest=np.minimum(u,1-u)
    cadence=np.array([20.,40.,80.])
    width=np.array([40.,65.,95.])
    distances=nearest[None,None,:]*cadence[None,:,None]
    simulated=100*(1-np.exp(-.5*(distances/(width[:,None,None]/FWHM))**2))
    return width,cadence,np.median(simulated,axis=-1)


def expected_filter(sigma):
    t=np.arange(0.,481.,DT)
    true=-8.5*np.exp(-.5*((t-240.)/(61./FWHM))**2)
    if sigma:
        h=np.arange(-int(np.ceil(4*sigma/DT)),int(np.ceil(4*sigma/DT))+1)*DT
        kernel=np.exp(-.5*(h/sigma)**2)
        kernel/=kernel.sum()
    else:kernel=np.array([1.])
    filtered=np.convolve(true,kernel,mode="same")
    ix=np.argmin(abs(t-240.))
    loss=100*(1-abs(filtered[ix]/true[ix]))
    sd=NOISE*np.linalg.norm(kernel)
    return t,true,kernel,filtered,loss,sd


def panel(f,x,y,letter,head):
    f.t(x,y,letter,8.2,weight="bold")
    f.t(x+3.8,y,head,7.1,weight="bold")


def axes(f,x,y,w,h,closed=False):
    a=f.ax(x,y,w,h)
    for n in ("top","right"):a.spines[n].set_visible(closed)
    a.tick_params(direction="out" if not closed else "in",top=closed,right=closed,pad=1.5)
    a.xaxis.labelpad=1.7
    a.yaxis.labelpad=2.1
    return a


def rule(f,x1,x2,y,lw=.45,color="black"):
    f.o.plot([x1,x2],[y,y],color=color,lw=lw,solid_capstyle="butt")


def tint(f,key):return "#"+f.th.tokens["color"]["schematic"][key]


def draw():
    f=Fig(W,H)
    p=f.th
    navy,red,green,ink,grey=p.NAVY,p.RED,p.TEAL,p.K,p.NOTE
    muted=tint(f,"group")
    # a. Spatial averaging of exactly one synthetic circumferential profile.
    panel(f,2.2,4.15,"a","Spatial averaging")
    a=axes(f,11.75,7.2,40.35,32.5)
    th=np.arange(0.,360.,.5)
    def G(c,s):return np.exp(-.5*((((th-c)+180.)%360.-180.)/s)**2)
    ec=-17+7.1*G(137,11)-4.1*G(210,17)+2.5*G(280,15)+1.5*np.sin(np.deg2rad(5*th+10))+.8*np.sin(np.deg2rad(17*th))
    for (span_deg,col,text),y in zip(((0,green,"Pointwise"),(40,navy,"40° average"),(80,red,"80° average")),(-10.25,-11.55,-12.85)):
        z=circular_average(ec,span_deg,.5)
        a.plot(np.r_[th,360],np.r_[z,z[0]],color=col,lw=1.02)
        a.text(8,y,text,fontsize=5.25,color=col,va="center")
        a.text(354,y,f"max {FORMAT(z.max())}",ha="right",va="center",fontsize=5.25,weight="bold",color=col)
    a.set(xlim=(0,360),ylim=(-25.8,-7.7),xticks=[0,180,360],xticklabels=["0°","180°","360°"],
          yticks=[-25,-20,-15,-10],xlabel="Angle around wall",ylabel="Circ. strain (%)")

    # b. Wider temporal sampling intervals reduce the peak of a fast pulse.
    panel(f,57.3,4.15,"b","Frame interval")
    a=axes(f,66.4,7.2,38.6,32.5)
    width,cadence,loss=sampling_losses()
    xx=np.arange(3.)
    for j,(freq,col) in enumerate(zip(cadence,(green,navy,red))):
        dx=(j-1)*.24
        a.bar(xx+dx,loss[:,j],width=.215,color=col,zorder=2)
        for x,y in zip(xx+dx,loss[:,j]):
            a.text(x,y+1.20,f"{y:.0f}",fontsize=4.65,color=col,va="bottom",ha="center",weight="bold")
    for x,col,freq in zip((-.37,.51,1.38),(green,navy,red),cadence):
        a.plot(x,54,"s",ms=2.45,color=col,linestyle="none",clip_on=True)
        a.text(x+.085,54,f"{freq:.0f} ms",fontsize=5.05,color=col,va="center")
    a.set(xlim=(-.54,2.49),ylim=(0,58.5),xticks=xx,xticklabels=[f"{x:g}" for x in width],
          yticks=[0,15,30,45],xlabel="True peak FWHM (ms)",ylabel="Median peak lost (%)")

    # c and d use exactly the same six time courses; no clinical cohort.
    sig=time_courses()
    mean=sig.mean(axis=0)
    fixed=225.
    own=PEAK_TIMES[4]
    vfix=float(sig[4,abs(T-fixed).argmin()])
    vown=float(sig[4].min())
    panel(f,110.6,4.15,"c","Fixed time vs own peak")
    a=axes(f,119.6,7.2,37.5,32.5)
    a.plot(T,mean,color=muted,lw=.90)
    a.plot(T,sig[4],color=ink,lw=1.10)
    a.axvline(fixed,ls=(0,(2.0,1.9)),color=ink,lw=.45)
    a.plot(fixed,vfix,"s",color=navy,ms=3.8)
    a.plot(own,vown,"o",color=red,ms=3.8)
    a.text(214,vfix+.2,"225 ms\n"+FORMAT(vfix)+"%",color=navy,ha="right",va="center",fontsize=5.35,weight="bold")
    a.text(283,vown+.05,"Own peak\n"+FORMAT(vown)+"%",color=red,va="center",fontsize=5.35,weight="bold")
    a.text(310,-4.05,"Slice mean",color=grey,fontsize=5.15)
    a.set(xlim=(95,420),ylim=(-11.35,.3),xticks=[100,200,300,400],yticks=[0,-4,-8],
          xlabel="Time (ms), one region",ylabel="Circ. strain (%)")

    panel(f,2.2,51.1,"d","Averaging order")
    a=axes(f,11.75,54.15,40.35,34.95)
    for z in sig:a.plot(T,z,color=muted,lw=.59,alpha=.84)
    a.plot(T,mean,color=navy,lw=1.5)
    j=int(mean.argmin())
    a.plot(T[j],mean[j],"o",color=navy,ms=3.6,zorder=4)
    a.plot(PEAK_TIMES,-PEAKS,"v",color=red,ms=3.3,linestyle="none",zorder=4)
    a.text(415,-10.07,"Peak of mean  "+FORMAT(mean.min())+"%",fontsize=5.25,color=navy,ha="right",weight="bold")
    a.text(415,-11.12,"Mean of peaks  "+FORMAT(sig.min(axis=1).mean())+"%",fontsize=5.25,color=red,ha="right",weight="bold")
    a.set(xlim=(95,420),ylim=(-12.02,.3),xticks=[100,200,300,400],yticks=[0,-4,-8,-12],
          xlabel="Time (ms), six regions",ylabel="Circ. strain (%)")

    # e. One Gaussian noise/filter trade-off illustrated in three tightly aligned parts.
    panel(f,54.65,51.1,"e","Smoothing and peak error")
    f.t(158.1,51.1,"15-ms samples; 0.8-pp noise SD",5.25,ha="right",color=grey)
    a=axes(f,62.95,54.15,46.6,37.1,closed=True)
    t,true,kernel,smooth,loss_b,sd_b=expected_filter(18.)
    noise=np.random.default_rng(SEED+7).normal(0,NOISE,len(t))
    raw=true+noise
    smooth_real=np.convolve(raw,kernel,mode="same")
    a.fill_between(t,true-NOISE,true+NOISE,color=green,alpha=.17,linewidth=0)
    a.plot(t,true,color=ink,lw=.87,ls=(0,(2.6,1.8)))
    a.plot(t,raw,"o",color=green,ms=2.16,markeredgewidth=0)
    a.plot(t,smooth_real,color=red,lw=1.13)
    a.axvline(240,color=muted,lw=.47,ls=(0,(1.8,1.8)))
    a.text(118,-8.78,"•  A raw",color=green,fontsize=5.45,weight="bold")
    a.text(118,-9.78,"— B smooth",color=red,fontsize=5.45,weight="bold")
    a.plot([315,334],[-8.85,-8.85],color=ink,lw=.75,ls=(0,(2.4,1.6)))
    a.text(339,-8.85,"True",color=ink,fontsize=5.3,va="center")
    span(a,(209.5,1.05),(270.5,1.05),c=grey,lw=.52,scale=3.5)
    a.text(279,1.05,"61 ms FWHM",color=grey,fontsize=5.1,va="center")
    a.set(xlim=(105,375),ylim=(-11.2,2.05),xticks=[120,180,240,300,360],yticks=[0,-4,-8],
          xlabel="Time (ms)",ylabel="Circ. strain (%)")

    m=axes(f,120.2,54.15,37.9,19.75,closed=True)
    ss=np.array([0.,8.,12.,18.,25.,34.,46.])
    q=np.array([[expected_filter(s)[4],expected_filter(s)[5]] for s in ss])
    m.plot(q[:,0],q[:,1],"-o",color=ink,lw=.95,ms=2.05)
    for idx,ch,col in ((0,"A 0",green),(3,"B 18",red)):
        m.plot(*q[idx],"o",color=col,ms=3.85,mec=ink,mew=.32)
        m.annotate(ch,q[idx],xytext=(4,1.9),textcoords="offset points",color=col,
                   fontsize=5.5,weight="bold")
    for idx in (2,4,5,6):
        m.annotate(str(int(ss[idx])),q[idx],xytext=(2,2.2),textcoords="offset points",fontsize=4.75)
    m.text(55.5,.78,"Filter σ (ms)",ha="right",fontsize=4.95)
    m.set(xlim=(-2.2,58),ylim=(.12,.88),xticks=[0,20,40],yticks=[.2,.5,.8],
          xlabel="Peak lost (%)",ylabel="Noise SD (pp)")

    # Table values are clean expectation at the known centre, not a noisy extremum.
    X1,X2,y0=112.8,158.1,79.8
    rule(f,X1,X2,y0,lw=.79)
    for x,s in ((134.8,"Peak (%)"),(145.3,"Loss (%)"),(157.8,"SD (pp)")):
        f.t(x,82.7,s,4.83,weight="bold",ha="right")
    rule(f,X1,X2,83.9,lw=.43)
    tbl=[
        ("True",float(true.min()),0.,None,ink),
        ("A  raw",float(true.min()),0.,NOISE,green),
        ("B  smooth",float(smooth.min()),loss_b,sd_b,red),
    ]
    for i,(name,value,lost,sd,col) in enumerate(tbl):
        y=86.1+2.8*i
        if i==2:f.c.add_patch(Rectangle((X1,y-1.28),X2-X1,2.56,fc=tint(f,"error_tint"),ec="none"))
        if i!=0:rule(f,X1,X2,y-1.41,lw=.28,color=p.RULE)
        f.t(X1+.2,y,name,5.15,weight="bold",color=col,va="center")
        for x,s in [(134.8,FORMAT(value)),(145.3,f"{lost:.1f}"),(157.8,"—" if sd is None else f"{sd:.2f}")]:
            f.t(x,y,s,5.05,ha="right",va="center")
    rule(f,X1,X2,93.25,lw=.67)
    f.t(2.2,97.85,"Constructed examples. b: 2,048 sampling offsets. e: filter response at the prescribed centre; pp, percentage points.",4.6,color=grey)

    assert mean.min() > sig.min(axis=1).mean()
    assert vown < vfix and loss_b > 0 and sd_b < NOISE
    assert (np.diff(loss,axis=1)>=0).all()
    return f


if __name__=="__main__":
    if theme().tokens.get("profile")!="zoya-paper":raise SystemExit("Select zoya-paper")
    figure=draw()
    out=Path(os.environ.get("ZOYAPLOT_OUT",Path(__file__).parent/"out"))
    issues=figure.save("zoya_paper_measurement_choices",out=out,png_dpi=500)
    plt.close(figure.f)
    if issues:raise SystemExit(f"{len(issues)} layout warnings")
