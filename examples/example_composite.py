"""ILLUSTRATIVE synthetic heatmap + aligned annotations, not research findings.

Install requirements-composite.txt in a project environment, then run this file.
All displayed values and labels are saved to a recipe alongside SVG/PDF/PNG.
"""
import json
import sys
from pathlib import Path
import os
os.environ.setdefault("ZOYAPLOT_PROFILE","none")
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
import scienceplots  # noqa: F401
import marsilea as ma
import marsilea.plotter as mp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from plot_support import tokens, colormap, annotate_svg

T = tokens()
OUT = ROOT / 'examples/out'
OUT.mkdir(parents=True, exist_ok=True)
plt.style.use(['science', 'nature', 'no-latex'])
sys.path.insert(0,str(ROOT))
from zoyaplot import Theme
from zoyaplot._config import load_tokens
Theme(load_tokens('none')).apply()
# Constructed matrix for layout verification only. No estimator was evaluated.
widths = np.array([2, 4, 6, 8, 10])
contrasts = np.array([1, 2, 3, 4])
values = np.linspace(.05, .95, 20).reshape(4, 5)
counts = np.array([20, 24, 18, 22])
cmap = colormap('sequential')
ink = '#'+T['color']['neutral']['text']
white = '#'+T['color']['neutral']['background']
blue = '#'+T['color']['semantic']['estimator']
FS = T['type']['size_pt']
# One 90 mm column. Hierarchy: panel letter 8 pt > title 7 pt > labels 6 pt > annotations 5 pt.
# Spacing rule: gaps inside a panel are all 1.5-2 mm; nothing floats in free whitespace.
h = ma.Heatmap(values, cmap=cmap, norm=Normalize(0, 1), width=1.9, height=1.25,
               linewidth=.6, linecolor=white,
               annot=True, fmt='.2f', annot_kws={'fontsize': FS['note'], 'color': ink},
               legend=False)
h.add_left(mp.Labels([str(v) for v in contrasts], fontsize=FS['body'], padding=3), size=.14, pad=.02)
h.add_bottom(mp.Labels([str(v) for v in widths], fontsize=FS['body'], rotation=0, padding=3), size=.14, pad=.02)
h.add_right(mp.Numbers(counts, width=.7, color=blue, show_value=True, fmt='%d',
                       props={'fontsize': FS['note']}, value_pad=2), size=.55, pad=.08)
h.add_title(left='Strain contrast (pp)', fontsize=FS['body'], pad=.04)
h.render()
fig = h.figure
H0, H, PAD = 66.0, 76.0, 8.0  # mm: Marsilea's height, final height, extra strip kept for the colorbar
fig.set_size_inches(90/25.4, H/25.4)
for ax in fig.axes:  # keep every panel's physical size; only add the strip at the bottom
    q = ax.get_position()
    ax.set_position([q.x0, (q.y0*H0 + PAD)/H, q.width, q.height*H0/H])
main = h.get_main_ax()
fig.canvas.draw()
for text, value in zip(main.texts, values.ravel()):
    text.set_color(white if value > .55 else ink)
main.collections[0].set_gid('heatmap_cells')
main.collections[0].set_rasterized(False)
# Colorbar sits directly under the matrix, same width as the matrix: one visual block.
bb = main.get_position()
# offsets below are physical distances in mm, not figure fractions
mm = 1/H
fig.text(bb.x0 + bb.width/2, bb.y0 - 6*mm, 'Lesion width (mm)', fontsize=FS['body'], ha='center', va='top')
cax = fig.add_axes([bb.x0, bb.y0 - 11.5*mm, bb.width, 1.8*mm])
cb = fig.colorbar(main.collections[0], cax=cax, orientation='horizontal', ticks=[0, .5, 1])
cb.set_label('Illustrative detection fraction', fontsize=FS['body'], labelpad=2)
cb.outline.set_linewidth(.4)
cb.solids.set_gid('heatmap_colorbar')
cb.solids.set_rasterized(False)
# Side-bar header aligned to the bars' left edge; bar axis hidden because every bar carries its value.
bars = [a for a in fig.axes if a is not main and a.get_position().x0 > bb.x1][0]
bars.set_axis_off()
fig.text(bars.get_position().x0, bb.y1 + .025, 'Example n', fontsize=FS['body'], va='bottom', ha='left')
fig.text(.02, .975, 'a', fontsize=FS['panel'], fontweight='bold', va='top', gid='panel_a')
fig.text(bb.x0, .975, 'ILLUSTRATIVE ONLY: constructed values', fontsize=FS['note'], va='top', color='#'+T['color']['semantic']['error'])
for ext in ('svg', 'pdf', 'png'):
    fig.savefig(OUT/f'composite.{ext}', dpi=600)
contract = {'role':'sequential', 'vmin':0, 'vmax':1, 'norm':'linear'}
annotate_svg(OUT/'composite.svg', {'heatmap_cells':contract, 'heatmap_colorbar':contract}, panel_ids=['panel_a'])
recipe = {'status':'ILLUSTRATIVE ONLY — constructed values, not experimental results',
          'tokens_version':T['version'], 'row_ids':contrasts.tolist(), 'column_ids':widths.tolist(),
          'values':values.tolist(), 'row_counts':counts.tolist(), 'row_order':'fixed; no clustering',
          'colormap':contract, 'source':Path(__file__).name,
          'versions':{'matplotlib':matplotlib.__version__, 'marsilea':ma.__version__}}
(OUT/'composite.recipe.json').write_text(json.dumps(recipe, ensure_ascii=False, indent=2)+'\n')
plt.close(fig)
print('written', OUT/'composite.svg')
