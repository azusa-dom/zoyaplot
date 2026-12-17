"""Synthetic signal, not a measurement. Readable by default; keep compact profiles opt-in."""
import os
from pathlib import Path

from zoyaplot import Fig,Theme
from zoyaplot._config import load_tokens


def draw():
    # README is normally narrower than a printed page. Keep print profiles
    # available while treating screen preview size as a separate design target.
    th=Theme(load_tokens()).apply()
    wide=th.tokens.get("profile")=="zoya-screen"
    fig=Fig(th=th) if wide else Fig(90,48,th=th)
    if wide:
        fig.head(5.0,"a","Synthetic signal",x=1.9)
    else:
        fig.head(5,"a","Synthetic signal")
    ax=fig.content_ax() if wide else fig.ax(14,10,71,27)
    ax.plot([0,1,2,3,4],[0,2,5,3,1],color=th.NAVY,marker="o",markersize=4 if wide else 3)
    ax.set(xlabel="Time (s)",ylabel="Signal (a.u.)",xticks=range(5),ylim=(-.5,5.55))
    if wide:
        ax.set_yticks([0,1,2,3,4,5])
        ax.text(2.145,4.94,"Peak: 5 a.u.",fontsize=9.15,weight="bold",color=th.NAVY,va="center")
    return fig


if __name__=="__main__":
    out=Path(os.environ.get("ZOYAPLOT_OUT",Path(__file__).parent/"out"))
    if draw().save("first_figure",out=out,png_dpi=450,preview=True):
        raise SystemExit("Review the text warnings above.")
