"""ILLUSTRATIVE synthetic heatmap + aligned annotations, not research findings.

Install requirements-composite.txt in a project environment, then run this file.
All displayed values and labels are saved to a recipe alongside SVG/PDF/PNG.
"""
import json
import sys
from pathlib import Path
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
plt.style.use(['science', 'nature', 'no-latex', str(ROOT / 'dist/zoya.mplstyle')])
# Constructed matrix for layout verification only. No estimator was evaluated.
widths = np.array([2, 4, 6, 8, 10])
contrasts = np.array([1, 2, 3, 4])
values = np.linspace(.05, .95, 20).reshape(4, 5)
counts = np.array([20, 24, 18, 22])
cmap = colormap('sequential')
h = ma.Heatmap(values, cmap=cmap, norm=Normalize(0, 1), width=3.1, height=1.6,
               annot=True, fmt='.2f', annot_kws={'fontsize': T['type']['size_pt']['body'], 'color': '#'+T['color']['neutral']['text']},
               legend=False)
h.add_left(mp.Labels([str(v) for v in contrasts], fontsize=6), size=.22, pad=.04)
h.add_bottom(mp.Labels([str(v) for v in widths], fontsize=6, rotation=0), size=.18, pad=.04)
h.add_right(mp.Numbers(counts, color='#'+T['color']['semantic']['reference'], show_value=True,
                       props={'fontsize':6}), size=.65, pad=.12)
h.add_title(top='ILLUSTRATIVE ONLY', bottom='Lesion width (mm)', left='Strain contrast (pp)', fontsize=6, pad=.08)
h.render()
fig = h.figure
fig.set_size_inches(140/25.4, 80/25.4)
# Leave a deliberate bottom strip for a readable vector colorbar.
for ax in fig.axes:
    pos = ax.get_position()
    ax.set_position([pos.x0, .20 + pos.y0*.74, pos.width, pos.height*.74])
main = h.get_main_ax()
for text, value in zip(main.texts, values.ravel()):
    text.set_color('#'+T['color']['neutral']['background' if value > .6 else 'text'])
main.collections[0].set_gid('heatmap_cells')
main.collections[0].set_rasterized(False)
cax = fig.add_axes([.32, .13, .38, .025])
cb = fig.colorbar(main.collections[0], cax=cax, orientation='horizontal', ticks=[0, .5, 1])
cb.set_label('Illustrative detection fraction', fontsize=6)
cb.solids.set_gid('heatmap_colorbar')
cb.solids.set_rasterized(False)
fig.text(.035, .96, 'a', fontsize=8, fontweight='bold', va='top', gid='panel_a')
fig.text(.83, .89, 'Example n', fontsize=6, ha='center')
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
