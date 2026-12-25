# v107 · Default manuscript style

[简明使用方法与可编辑表格](COMPACT_PAPER.md) · [Previous large-type profile](../profiles/zoya-screen/tokens.json)

The renderer, checker and style compiler use [v107](../profiles/v107/tokens.json) when no profile is specified. `Fig()` starts at 160 × 52 mm. Pass another height when dictated by the comparison. The Graphviz example selects v107 unless `--style screen` or `--style paper` is specified. Historical teaching recipes may select their own style to reproduce a particular exercise.

| Usage | Profile | Body / panel letter |
|---|---|---|
| Default figures and supplements | `v107` | 7.72 / 10.05 pt |
| Screen or projection | `zoya-screen` | 9.4 / 12 pt |
| Reproduce earlier print layouts | `zoya-paper`, `paper` | See the corresponding profile |

Explicit CLI options override `ZOYAPLOT_PROFILE`. Use `none` to select bare tokens, or `personal` to load an existing local profile. Use the same profile for export and checks.

`Fig.preview_report()` estimates nominal type size at 600, 660 and 800 px. In the v107 first-figure example the smallest text is 7 pt, about 9.26, 10.19 and 12.35 px respectively. Inspect the actual PDF at print size as well. Whitespace checks must preserve data bounds and image geometry.

`python scripts/build.py --profile v107` regenerates Matplotlib, draw.io, Inkscape and the portable skill's profile copy. The generated `zoya-base.mplstyle` keeps the historical profiles independent of manuscript defaults. Reinstall after changing bundled assets.
