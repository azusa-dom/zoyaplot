"""zoyaplot components: a millimetre canvas, image-tile and annotation marks, and a metric table.

    from zoyaplot import *
    F = Fig(190, 120); F.head(3.6, "a", "Title", right="note"); a = F.ax(10, 6, 60, 30); ...; F.save("name")

Colours and sizes come from the active theme (see theme.py for the profile lookup).
"""
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.colors import LinearSegmentedColormap

from .theme import theme, blend, Theme, profile_dir
from .canvas import Fig
from .parts import (stroke, label, scale_bar, frame, closed, contour, box, ring_mask, overlay,
                    span, dot, tag, key, ramp_colors, metric_table, DASH, DOT)

TH = theme()
K, NAVY, RED, TEAL, GREY, PALE, FS = TH.K, TH.NAVY, TH.RED, TH.TEAL, TH.GREY, TH.PALE, TH.FS
