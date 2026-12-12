# zoya_nature_style

**Nature-level, editable vector figures with a human-in-the-loop workflow.**
draw.io for frameworks · SciencePlots for data panels · Inkscape for the final manual polish — all driven by **one design-token file**.

[中文手册](docs/GUIDE_zh.md) · [Agent skill](skills/zoya-nature-figure/SKILL.md) · [Palette report](dist/palette_report.md) · [Specimen](dist/specimen_A4.pdf)

## What is inside

| Path | What it is |
|---|---|
| `tokens/zoya_tokens.json` | The single source: colours (with semantic roles), type scale 8/7/6/5 pt, line weights, 90/140/190 mm widths, grid, corner radius, arrow style |
| `palettes/sources.json` | Published scientific palettes collected for integration (NPG/ggsci, Paul Tol, Okabe–Ito, Crameri colour maps), each with its source |
| `scripts/build.py` | Generates every tool file below from the tokens (standard library only) |
| `dist/zoya.mplstyle` | matplotlib style, stacked on SciencePlots |
| `dist/zoya_drawio_library.xml` | draw.io shape library: cards, title bars, arrow, panel label, text levels |
| `dist/zoya_palette.gpl` | Inkscape palette |
| `dist/templates/zoya_{90,140,190}mm.svg` | Inkscape templates with 1 mm grid, margin guides and four layers |
| `dist/specimen_A4.pdf` | One-page specimen for the 100 % print check |
| `scripts/check.py` | Automated check: width, height, font sizes (from SVG), fonts embedded and sans-serif, live text, line widths, colours within tokens, bold lowercase panel letters |
| `skills/zoya-nature-figure/` | Agent skill: 16 steps, 11 done by the human, 3 gates; the agent stops and waits at every human step |

## Palette integration rule

Core colours are the author's own low-saturation palette. Colours from published palettes are added only if they are **not yellow, orange-yellow or olive**, **not over-saturated**, and **perceptually distinct** (CIELAB ΔE ≥ 22) from every colour already kept; at most 12. Okabe–Ito is used as a colour-blind reference only. Every decision is listed in `dist/palette_report.md`.

## Quick start

```bash
pip install -r requirements.txt
python scripts/build.py          # regenerate dist/ after editing the tokens
python scripts/specimen.py       # print dist/specimen_A4.pdf at 100 %
python examples/example_panels.py
python scripts/check.py examples/out/example.svg examples/out/example.pdf
```

```python
import matplotlib.pyplot as plt, scienceplots
plt.style.use(['science', 'nature', 'no-latex', 'dist/zoya.mplstyle'])
```

### As a Claude Code plugin

```
/plugin marketplace add <your-github-user>/zoya_nature_style
/plugin install zoya-nature-style@zoya_nature_style
```
Then ask: "make a figure with zoya-nature-figure". To build further skills of your own, see [docs/MAKING_SKILLS.md](docs/MAKING_SKILLS.md).

## Credits

See [CREDITS.md](CREDITS.md). Palettes and colour maps belong to their authors; this project only integrates them under the rules above.

## Licence

MIT, see [LICENSE](LICENSE).
