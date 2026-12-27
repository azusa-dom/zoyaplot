"""Synthetic signal, not a measurement. Uses the active figure profile."""
import os
from pathlib import Path

from zoyaplot import Fig,Theme
from zoyaplot._config import load_tokens


def draw():
    th=Theme(load_tokens()).apply()
    wide=th.tokens.get("profile") in ("v107", "zoya-screen")
    fig=Fig(th=th) if wide else Fig(th.layout["widths"][0],48,th=th)
    if wide:
        fig.head(4.1 if th.tokens["profile"]=="v107" else 5.0,"a","Synthetic signal",x=th.margin)
    else:
        fig.head(5,"a","Synthetic signal")
    ax=fig.content_ax() if wide else fig.ax(14,10,fig.w-19,27)
    ax.plot([0,1,2,3,4],[0,2,5,3,1],color=th.NAVY,marker="o",markersize=4 if wide else 3)
    ax.set(xlabel="Time (s)",ylabel="Signal (a.u.)",xticks=range(5),ylim=(-.5,5.55))
    if wide:
        ax.set_yticks([0,1,2,3,4,5])
        ax.yaxis.labelpad=3.5
        ax.text(2.145,4.94,"Peak: 5 a.u.",fontsize=min(th.FS, 9.15),weight="bold",color=th.NAVY,va="center")
    return fig


if __name__=="__main__":
    out=Path(os.environ.get("ZOYAPLOT_OUT",Path(__file__).parent/"out"))
    if draw().save("first_figure",out=out,png_dpi=450,preview=True):
        raise SystemExit("Review the text warnings above.")
