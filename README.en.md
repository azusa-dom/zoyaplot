# zoyaplot

Lay out multi-panel scientific figures in millimetres with Python and produce editable LaTeX tables from the same data. All three studies below use simulated data.

[中文](README.md) · [Web gallery](https://azusa-dom.github.io/zoyaplot/) · [Figures and tables in one PDF](docs/assets/gallery/plates.pdf) · [Run the examples](#setup) · [Download the LaTeX tables](docs/assets/gallery/gallery-tables.tex) · [Guides and skills](#guides)

## 01　How much local contrast survives spatial averaging?

[![A simulated annulus at three phases, with a displacement map, angular profiles, sector averages and contrast contours.](docs/assets/gallery/spatial.png)](docs/assets/gallery/spatial.pdf)

For a 30° feature, widening the centred sector from 15° to 120° reduces retained contrast from **94.5% to 26.6%**. Table 1 also shows what happens when the sampling window misses the centre of the feature.

[![Table 1. Three feature widths, four sector widths and three offsets from the peak.](docs/assets/gallery/table-1.png)](docs/assets/gallery/gallery-tables.pdf)

[Python](examples/gallery/spatial.py) · [SVG](docs/assets/gallery/spatial.svg) · [PDF](docs/assets/gallery/spatial.pdf) · [Data](docs/assets/gallery/spatial.csv) · [Model and interpretation](docs/GALLERY.md#spatial)

## 02　Can strong correlation hide a change in the direction of error?

[![Three estimates of each target, their signed errors, an empirical cumulative distribution and stratified means with standard deviations.](docs/assets/gallery/agreement.png)](docs/assets/gallery/agreement.pdf)

In the middle column, Pearson’s **r is 0.967** and the pooled mean error is **+0.05 mm**. The lowest range shows a mean overestimate of 1.56 mm and the highest a mean underestimate of 1.76 mm. Table 2 reports the sample size, error distribution and threshold exceedances in each range.

[![Table 2. Errors by target range and pooled across all targets, including percentiles and counts outside two millimetres.](docs/assets/gallery/table-2.png)](docs/assets/gallery/gallery-tables.pdf)

[Python](examples/gallery/agreement.py) · [SVG](docs/assets/gallery/agreement.svg) · [PDF](docs/assets/gallery/agreement.pdf) · [Paired data](docs/assets/gallery/targets.csv) · [Metric definitions](docs/GALLERY.md#agreement)

## 03　Does a smaller waveform error imply a better peak estimate?

[![Four smoothing windows with aligned trial errors. Three plots compare waveform, peak and timing errors over twelve widths.](docs/assets/gallery/temporal.png)](docs/assets/gallery/temporal.pdf)

At noise SD 0.24, increasing the window from 5 to 11 frames reduces mean waveform RMSE from **0.107 to 0.099** while peak amplitude MAE increases from **0.083 to 0.231**. Table 3 gives the median and quartiles of absolute timing error and the proportion above two frames.

[![Table 3. Waveform and peak errors for three noise levels and four windows with 96 paired trials per setting.](docs/assets/gallery/table-3.png)](docs/assets/gallery/gallery-tables.pdf)

[Python](examples/gallery/temporal.py) · [SVG](docs/assets/gallery/temporal.svg) · [PDF](docs/assets/gallery/temporal.pdf) · [All window widths](docs/assets/gallery/sweep.csv) · [Simulation and pairing](docs/GALLERY.md#temporal)

<a id="setup"></a>

## Reproduce the gallery

Use Python 3.10 or later. Run these commands in a macOS or Linux terminal. The examples run locally without an AI assistant.

```bash
git clone https://github.com/azusa-dom/zoyaplot.git
cd zoyaplot
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
python -m examples.gallery
```

Open `examples/out/gallery/` for the PNG, SVG, PDF, CSV and LaTeX files. For a second run, choose a fresh directory with `python -m examples.gallery --out examples/out/revision`.

To edit the tables directly, download the [standalone LaTeX file](docs/assets/gallery/gallery-tables.tex) and [three-page PDF](docs/assets/gallery/gallery-tables.pdf). The [reproduction guide](docs/GALLERY.md) covers compilation, export checks and adapting the examples to your data.

<a id="guides"></a>

## Choose a guide

| Task | Start here |
|---|---|
| Get started | [Five-minute walkthrough](docs/FIRST_FIGURE_en.md) · [Install and plot](docs/TOOLS_en.md#quick-start) |
| Work on a paper | [Define the comparison](docs/COAUTHOR_en.md) · [Compact layout and table skill](docs/COMPACT_PAPER.md) · [Figure workflow](skills/zoyaplot-figure/SKILL.md) |
| Try another layout | [Image panels and small multiples](docs/TOOLS_en.md#examples) · [Graphviz diagrams](docs/COAUTHOR_en.md#example-b-a-research-framework) · [Matplotlib, draw.io and Inkscape](docs/TOOLS_en.md#use-the-same-style-across-tools) |
| Review a figure | [Find a planted error](docs/PRACTICE_en.md) · [Counts and colour scales](docs/TOOLS_en.md#check-the-data) · [SVG and PDF checks](docs/TOOLS_en.md#check-the-artwork) |

Original code and workflow are available under the [MIT licence](LICENSE). See [credits](CREDITS.md) for third-party material.
