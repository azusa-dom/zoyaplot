# zoyaplot

**A workflow for preparing and reviewing scientific figures and tables with an AI assistant.**

The author decides what the evidence supports, which comparisons belong together and how the results should look. The assistant prepares drafts from the manuscript, data and sketches, then revises them in response to the author's comments. **The author reviews both content and style in the rendered output and signs off on a specific version.**

[中文](README.md) · [Getting started](#start) · [Review process](#review) · [Examples](#gallery) · [Setup](#setup) · [Online guide](https://azusa-dom.github.io/zoyaplot/)

<a id="start"></a>

## Getting started

Open a local copy of [the repository](https://github.com/azusa-dom/zoyaplot) in Codex or [install the plugin](docs/COMPACT_PAPER.md#claude-code) in Claude Code. Bring the relevant manuscript paragraphs, captions, source data and variable definitions. For a revision, include editable originals. Mark up the current layout or share a sketch of the proposed arrangement.

For a new figure or table, start with the comparison you want readers to make. For a revision, you can refer directly to your annotations on the original.

```text
Use zoyaplot to revise Figure 3 and Table 2. Read results.tex and results.csv.
Identify the source for each panel and column. Flag any definitions that need my input.
Use my annotations to lay out two panels, the table headings and the first few rows.
Wait for my comments on content and style before laying out the full page.
Keep all data and panels. Show the rendered revision and wait for my review at each stage.
```

Use [zoyaplot-figure](skills/zoyaplot-figure/SKILL.md) for figure preparation and [compact-paper](skills/compact-paper/SKILL.md) for tables and compact layouts. The skills can share a brief and an author review record.

<a id="review"></a>

## Reviewing a draft

Start a project with one representative figure or a few table rows at the intended column width. If the best layout is unclear, ask for two drafts with the same data, one grouped by method and one by experimental condition. Agree on conventions such as line styles for each method and units in column headings. Reuse these choices across the paper while adapting each layout to the comparison.

| Stage | The assistant provides | The author decides |
|---|---|---|
| Brief | Relevant manuscript passages, data sources and unresolved definitions | Main claim, comparison, unit of analysis and limitations |
| Style | A sample showing type sizes, lines, colours, headers and rows | Legibility, emphasis and conventions to use throughout the paper |
| Structure | Panel arrangement, column groups, legend and footnote positions | Reading order, adjacent comparisons and material to preserve |
| Data | A rendered draft and a cross-check against the source | Denominators, units, axes, colour limits, interval definitions and missing values |
| Revision | Equal-width previews of successive drafts and a change log | Which version to keep, what to revise and what to leave untouched |
| Sign-off | Print-size PDF, captions, editable sources, commands and check results | Whether the specific version is ready for the manuscript |

The assistant pauses at each author decision. A marked-up image or a plain-language reply is sufficient. Approval of a sketch allows the assistant to populate the draft. Review the populated layout again before signing off.

### A sample exchange

> **Author**  Move panels b and c closer together. Align the horizontal axes and share a legend if possible. In the table, put the sample size beside each group name.
>
> **Assistant**  I checked the captions. Blue means method A in b and the control group in c. A shared legend would give the same colour two meanings. In the table, the two outcomes have different numbers of observations within each group.
>
> **Author**  Keep both legends for now and align the axes. Put the number of observations in each outcome column. Show me the original and revision at the same column width.

The assistant saves a new version, presents the two renders and waits for the author to choose. If two panels or columns seem redundant, the assistant explains what each contributes and what a merge would lose. The author decides whether to combine them. Record comments, version choices and approval in `CHECK.md`.

[Walk through one revision](docs/FIRST_FIGURE_en.md) · [Practise finding a data error](docs/PRACTICE_en.md) · [Review and sign off](docs/COAUTHOR_en.md#review-and-sign-off)

<a id="gallery"></a>

## Figure and table examples

All three examples use simulated data. Point out the features you want to reuse when sharing a reference. Click any figure for its PDF. Table 2 is shown in full. Expand Tables 1 and 3 to see other layouts.

### Image panels, profiles and grouped curves

The image tiles and profiles on the left share sampling locations. The grouped curves on the right show how the sampling window affects the measurement.

[![Simulated annular grid, displacement maps, angular profiles and time courses.](docs/assets/gallery/spatial.png)](docs/assets/gallery/spatial.pdf)

<details>
<summary>Table 1 · Grouped headers and multiple sampling conditions</summary>

[![Three feature widths, four sector widths and three sampling offsets.](docs/assets/gallery/table-1.png)](docs/assets/gallery/gallery-tables.pdf)

</details>

[Python](examples/gallery/spatial.py) · [Editable SVG](docs/assets/gallery/spatial.svg) · [Table source](examples/gallery/spatial.tex)

### Paired scatter plots, error distributions and intervals

Each column pairs estimates with their signed errors. The table reports both stratified and pooled results, including denominators, percentiles and counts outside a specified tolerance.

[![Estimates, residuals, empirical cumulative distributions and stratified means with standard deviations.](docs/assets/gallery/agreement.png)](docs/assets/gallery/agreement.pdf)

**Table 2 · Group estimates, pooled estimates and denominators**

[![Nine-column comparison of stratified and pooled errors.](docs/assets/gallery/table-2.png)](docs/assets/gallery/gallery-tables.pdf)

[Python](examples/gallery/agreement.py) · [Editable SVG](docs/assets/gallery/agreement.svg) · [Table source](examples/gallery/agreement.tex)

### Time series, error maps and parameter sweeps

Each trace shares its time axis with the heatmap below it. A common colour scale supports comparisons between conditions. Each summary plot has a separate vertical scale and unit.

[![Time series, trial-level heatmaps and three metrics across filter widths.](docs/assets/gallery/temporal.png)](docs/assets/gallery/temporal.pdf)

<details>
<summary>Table 3 · Means, standard deviations and quartiles across repeated trials</summary>

[![Waveform, amplitude and timing errors by noise level.](docs/assets/gallery/table-3.png)](docs/assets/gallery/gallery-tables.pdf)

</details>

[Python](examples/gallery/temporal.py) · [Editable SVG](docs/assets/gallery/temporal.svg) · [Table source](examples/gallery/temporal.tex)

[Figures and tables in one PDF](docs/assets/gallery/plates.pdf) · [Standalone LaTeX tables](docs/assets/gallery/gallery-tables.tex) · [Other layouts](docs/TOOLS_en.md#examples) · [Method diagrams](docs/COAUTHOR_en.md#example-b-a-research-framework)

<a id="setup"></a>

## Setup and reproduction

Use Python 3.10 or later. Run these commands on macOS or Linux. If you already have the repository open, start with the virtual environment.

```bash
git clone https://github.com/azusa-dom/zoyaplot.git
cd zoyaplot
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
python -m examples.gallery
```

Open `examples/out/gallery/` for plots, data and table sources. Choose a new output folder with `--out` when repeating the run. Add `--tables` to compile tables and the paired PDF with Tectonic and Poppler. Install the assistant skills separately from the Python package.

[Skill setup](docs/COMPACT_PAPER.md) · [Simulation and reproduction](docs/GALLERY.md) · [Data checks](docs/TOOLS_en.md#check-the-data) · [Artwork checks](docs/TOOLS_en.md#check-the-artwork)

Original code and workflow are available under the [MIT licence](LICENSE). See [credits](CREDITS.md) for third-party material.
