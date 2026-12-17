# Setup and tool reference

[Start here, no installation needed](FIRST_FIGURE_en.md) · [Home](../README.en.md) · [Detailed reference](COAUTHOR_en.md)

## Quick start

Use Python 3.10 or later. On macOS or Linux, run the following commands. If you already have the source archive from this branch, open its root and start at line three. Select the `zoya/readable-defaults` branch on GitHub to find the files in this guide.

```bash
git clone --branch zoya/readable-defaults https://github.com/azusa-dom/zoyaplot.git
cd zoyaplot
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
python examples/first_figure.py
python scripts/check.py examples/out/first_figure.svg --panel-labels a
```

![Readable first figure with the peak labelled directly.](assets/examples/first_figure_screen.png)

The [script](../examples/first_figure.py) produces a 160 × 59 mm screen-readable synthetic signal, plus SVG and PDF. Explicitly select `ZOYAPLOT_PROFILE=none` to keep the existing compact 90 × 48 mm layout.

The installed package contains the Python API, bundled styles and `zoyaplot.audit`. Keep the checkout for the examples, style compiler, SVG/PDF checker, templates and optional AI workflow. The PDF font check needs Poppler’s `pdffonts`. SVG checking does not.

<a id="first-figure-run"></a>

## Render the before and after from the walkthrough

Run this at the root of the installed checkout. The draft flag deliberately leaves extra space so you can compare the two layouts. It does not change the plotting defaults.

```bash
python examples/coauthor_counts.py --draft-layout
python examples/coauthor_counts.py
python scripts/preview_widths.py examples/out/coauthor/coauthor_counts_draft.png --out examples/out/review/tutorial
python scripts/preview_widths.py examples/out/coauthor/coauthor_counts.png --out examples/out/review/tutorial
```

Open `examples/out/review/tutorial/coauthor_counts_draft-660px.png` and `coauthor_counts-660px.png`. The captured data match in both versions. See [coauthor_counts.py](../examples/coauthor_counts.py).

## Check the data

Both examples below contain four records. The wrong one moves the only `segmental` observation into `combined`. A check of the total alone would miss the error.

| Category | [Source CSV](../examples/audit/records.csv) | [Correct](../examples/audit/pass.json) | [Incorrect](../examples/audit/fail.json) |
|---|---:|---:|---:|
| global | 3 | 3 | 3 |
| combined | 0 | 0 | **1** |
| segmental | 1 | 1 | **0** |
| Total | 4 | 4 | 4 |

Run each example separately. The last two intentionally return nonzero exit codes.

```bash
python -m zoyaplot.audit examples/audit/pass.json
python -m zoyaplot.audit examples/audit/fail.json --json
python -m zoyaplot.audit examples/audit/review.json
```

- **0 · PASS**: the declared checks agree. Inspect the final rendering and caption.
- **1 · FAIL**: data disagree or the input is invalid. The failing example also mixes percentages and fractions across heatmaps.
- **2 · NOT_CHECKED**: human review or additional information is needed. The third example asks the author to check image provenance and distinguish training, inference and evaluation. Keep the original status when recording your decision.

For your own figure, use an independent source CSV. Capture the bar heights or heatmap settings from the actual Matplotlib objects with [`capture_bars` and `capture_heatmap`](scientific-audit.md). The audit compares declared counts, units, limits, colour map names, normalisation and centres. It cannot read values from a rendered PDF or validate the underlying classification.

## Check the artwork

```bash
python scripts/check.py --profile zoya-screen examples/out/first_figure.svg --json > examples/out/check.json
python scripts/check.py --profile zoya-screen examples/out/first_figure.pdf
```

`Fig.save()` reports possible text collisions, small type and clipping. The [file checker](CHECKS.md) inspects SVG size, type, stroke widths, colours and panel labels. For PDF it checks only font records. It uses the same three statuses as the data audit. Inspect unsupported CSS, raster layers, arrow directions and the final export at print size yourself.

For a spatial image, use verified row and column spacing or a calibrated extent. Do not infer a millimetre scale from a screenshot. Record cropping, resampling, orientation and display limits. Label schematic, simulated and measured content separately. Keep identifiable records and restricted images out of public repositories. [Image guidance](../skills/zoyaplot-figure/references/image-panels.md).

## Examples

All examples use synthetic data. The examples without extras need only the core package.

[![Method diagram showing how observations, motion estimates and strain calculations relate to validation.](assets/recipes/flowchart_strain.png)](../recipes/flowchart_strain.py)

| Example | Run from the checkout |
|---|---|
| [Author–AI count example](COAUTHOR_en.md#example-a-a-scientific-count-plot) | `python examples/coauthor_counts.py` |
| [Image calibration](../examples/geometry_comparison.py) | `python examples/geometry_comparison.py` |
| [Method diagram](../recipes/flowchart_strain.py) | `python recipes/flowchart_strain.py` |
| [Image tiles and scale bars](../recipes/image_tiles_and_scale.py) | `python recipes/image_tiles_and_scale.py` |
| [Small multiples with aligned metrics](../recipes/small_multiples_and_table.py) | `python recipes/small_multiples_and_table.py` |
| [Agreement panels](../examples/example_panels.py) | `python -m pip install ".[examples]"` then `python examples/example_panels.py` |
| [Composite heatmap](../examples/example_composite.py) | `python -m pip install ".[composite]"` then `python examples/example_composite.py` |

## Use the same style across tools

[`zoya-screen`](../profiles/zoya-screen/tokens.json) is the global default: 8–12 pt type, compact shared margins and larger scientific labels. `Fig()`, `content_ax()`, the renderer, style compiler and preflight use the same profile. `Fig.preview_report()` estimates nominal text at 600/660/800 px and checks for off-canvas text without changing data limits. Opt into [`zoya-paper`](../profiles/zoya-paper/tokens.json), `paper`, or legacy `none` for tighter publication typography. Draw and check with the same profile:

```bash
ZOYAPLOT_PROFILE=paper ZOYAPLOT_OUT=examples/out/paper python examples/first_figure.py
python scripts/check.py --profile paper examples/out/paper/first_figure.svg --panel-labels a
python scripts/build.py --profile paper --out examples/out/paper-style
```

`--profile` overrides `ZOYAPLOT_PROFILE`. With neither set, `zoya-screen` applies. Select `personal` to opt into a previously saved `~/.zoyaplot/profile/tokens.json`; the file is not modified. You can also supply a directory containing `tokens.json`. Give custom builds an explicit `--out` directory. A missing explicit profile raises an error.

**Migrating older plots:** `TH.cmap("seq")` and `TH.cmap("sequential")` now both run from white to blue. Use `seq_r` for the reverse. Recheck existing `.reversed()` calls, colour bars and captions. The default maps are not guaranteed to be perceptually uniform.

- **Matplotlib:** use `Fig` or load the [style sheet](../dist/zoya.mplstyle) with `plt.style.use("dist/zoya.mplstyle")`.
- **draw.io:** choose File → Open Library and select the [XML library](../dist/zoya_drawio_library.xml).
- **Inkscape:** import the [palette](../dist/zoya_palette.gpl) and start from a [layered SVG template](../dist/templates/).

Run `python scripts/build.py --profile zoya-screen` after editing the default tokens. Reinstall to use updated assets outside the checkout. Generate a new A4 specimen with `python scripts/specimen.py`.

## Optional AI workflow and development

The [figure skill](../skills/zoyaplot-figure/SKILL.md) starts with the reader, main message and author’s sketch. The author confirms structure, data and version before signing off on the final artwork. Keep the sources, profile, exported figures and review notes together. [Workflow overview](assets/workflow.pdf) · [Practical guide in English](COAUTHOR_en.md) · [完整中文实战](COAUTHOR_zh.md).

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build --outdir wheelhouse
```

The [CI workflow](../.github/workflows/tests.yml) builds a wheel from the source archive and runs installed examples outside the checkout. Package output goes into `wheelhouse/` because `dist/` holds the shared style assets.

## Sources and licensing

The [MIT licence](../LICENSE) covers original zoyaplot code and workflow. Check [credits and usage boundaries](../CREDITS.md) before redistributing other material. The [palette inventory](../palettes/sources.json) flags some candidate colours as recalled and names [figures4papers](https://github.com/ChenLiu-1996/figures4papers/blob/main/LICENSE) (CC BY-NC 4.0) as the source of the core palette. Verify provenance and permissions for your intended use or replace affected assets and regenerate styles and previews.

## Research diagrams (optional Graphviz)

[The Graphviz adapter](GRAPHVIZ.md) routes directed scientific diagrams with native `dot` or optional Viz.js WASM, then exports editable figures. The screen layout is the default; use `--style paper` to reproduce the original compact publication figure. No additional dependencies are required for the base plotting package.

![The readable Graphviz framework uses larger text and three compact columns.](assets/recipes/graphviz_framework_screen.png)

[Global defaults and measured 600/660/800 px previews](readable-defaults.md)

## Image scaling example

![A synthetic ring stretches into an ellipse on the left. Calibrated row and column spacing preserves the circle on the right.](assets/examples/geometry_comparison.png)

**Same pixels, different shape.** Each row spans 1.4 mm and each column 0.7 mm. Forcing the image to fill the left panel stretches a circular ring into an ellipse. The right panel uses `pixel_spacing_mm=(1.4, 0.7)` to keep the physical scale equal in both directions. A horizontal scale bar alone cannot reveal the distortion. [Reproduce this comparison](../examples/geometry_comparison.py).
