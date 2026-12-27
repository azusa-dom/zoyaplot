# zoyaplot

[![tests](https://github.com/azusa-dom/zoyaplot/actions/workflows/tests.yml/badge.svg)](https://github.com/azusa-dom/zoyaplot/actions/workflows/tests.yml)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-0F4D92.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-5B6673.svg)](LICENSE)

[中文](README.md) · English · [**Interactive homepage**](https://azusa-dom.github.io/zoyaplot/)

**Make paper figures and tables with an AI assistant. Lay them out in millimetres, check every group against the source table, and approve each version yourself.**

[![Interactive preview showing the four simulated surfaces rotating, followed by a time sweep through their error maps and profiles](docs/assets/gallery/wave-demo.gif)](https://azusa-dom.github.io/zoyaplot/#wave-live)

This is a six-panel paper figure, 160 mm wide, made from simulated data. Select it to [rotate the surfaces and scrub through time in your browser](https://azusa-dom.github.io/zoyaplot/#wave-live), or start from a phase: [0%](https://azusa-dom.github.io/zoyaplot/#phase-0) · [20%](https://azusa-dom.github.io/zoyaplot/#phase-20) · [40%](https://azusa-dom.github.io/zoyaplot/#phase-40) · [60%](https://azusa-dom.github.io/zoyaplot/#phase-60) · [80%](https://azusa-dom.github.io/zoyaplot/#phase-80). Its data and code are in [example 4](#ex-wave).

<a id="toc"></a>

## Contents

Read from the top and you get the whole path: see what it checks, draw a figure yourself, let an AI assistant revise yours, then review it before submission. In a hurry, jump straight to the row you need.

| Part | For you if | Jump to |
|---|---|---|
| **[1. What it watches for you](#watch)** | You want to know what it is for | [Common trouble](#troubles) · [Real checker output](#output) |
| **[2. Draw your first figure](#draw)** | You can run Python | [Three steps](#quickstart) · [Use your own data](#own-data) |
| **[3. Revise a figure with AI](#with-ai)** | You have a figure or table to fix | [Install](#assistant) · [Send a request](#start) · [Review a sample](#review) · [Compare revisions](#compare) · [Find an error](#practice) |
| **[4. From sketch to sign-off](#workflow)** | The figure is going into a paper | [16-step workflow](#steps) · [Review checklist](#signoff) |
| **[5. Figure and table examples](#gallery)** | You want a similar figure to start from | [Images and profiles](#ex-spatial) · [Scatter and errors](#ex-agreement) · [Time series](#ex-temporal) · [3D surface](#ex-wave) · [More layouts](#more) · [Rebuild them](#setup) |
| **[6. Reference](#reference)** | You are stuck or want details | [FAQ](#faq) · [Guides](#docs) · [Repository layout](#files) |

<a id="watch"></a>

## 1. What it watches for you

An AI assistant can draw a figure in seconds. Making sure the figure is right takes much longer. zoyaplot gives the checkable parts to scripts and leaves the judgement to the author.

<a id="troubles"></a>

### Common trouble before submission

| Common trouble before submission | What zoyaplot does |
|---|---|
| Text becomes unreadable once the figure is scaled to the page | The canvas is in millimetres. A 160 mm layout exports at 160 mm, and 7 pt text prints at 7 pt |
| One record is in the wrong group, but the total still adds up | Compares each plotted count with the source table and names the panel and group that differ |
| Two heatmaps meant for comparison use different scales | Compares units, limits, colour map and normalisation, and fails on a mismatch |
| Font sizes, line widths or fonts break the rules | Reads the actual values from the exported SVG and PDF and reports PASS or FAIL for each |
| A panel or column disappears after a few AI revisions | Saves each round separately, shows old and new at the same width, and says what a merge would lose |
| The editor asks for one label to change | Exports editable SVG, PDF and PNG together, and keeps tables as LaTeX source |

<a id="output"></a>

### Real output from the checker

The bundled example has two planted mistakes. One of four records is in the wrong group although the total is unchanged, and one heatmap uses percent while the other uses fractions.

```text
$ python -m zoyaplot.audit examples/audit/fail.json
FAIL         counts a: combined: source=0, plotted=1; segmental: source=1, plotted=0
FAIL         heatmaps strain: unit: b=%, c=fraction; vmin: b=-20, c=-0.2; vmax: b=10, c=0.1
Declared data only. Rendered figures and scientific validity require author review.
```

If you already use a style package such as [SciencePlots](https://github.com/garrettj403/SciencePlots), keep it. zoyaplot takes care of layout size, data checks and the revision record.

[↑ Contents](#toc)　·　Next: [2. Draw your first figure](#draw)

<a id="draw"></a>

## 2. Draw your first figure

This part uses Python only. You do not need an AI assistant.

<a id="quickstart"></a>

### Your first figure in three steps

You need Python 3.10 or later. To see the process before installing anything, read the [five-minute picture guide](docs/FIRST_FIGURE_en.md).

**Step 1. Install**

```bash
git clone https://github.com/azusa-dom/zoyaplot.git
cd zoyaplot
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
```

On Windows, replace the fourth line with `.venv\Scripts\activate`.

**Step 2. Draw the example**

```bash
python examples/first_figure.py
```

The terminal prints `first_figure 160 x 52 mm, 16 texts, 0 issues`. The figure is 160 × 52 mm, and none of its 16 pieces of text is too small, overlapping or off the canvas. Open `examples/out/first_figure.png` to see it:

![Line plot of a signal over time with the peak labelled beside the curve](docs/assets/examples/first_figure.png)

**Step 3. Check the exported files**

```bash
python scripts/check.py examples/out/first_figure.svg examples/out/first_figure.pdf --panel-labels a
```

You are done when every line says `PASS`. Reading PDF fonts needs Poppler (`brew install poppler` on macOS). Without it, leave the PDF out and check the SVG alone. The script checks figure size, font sizes, line widths, colours and font embedding. [CHECKS.md](docs/CHECKS.md) (in Chinese) explains each item.

<a id="own-data"></a>

### Use your own data

Create `my_figure.py`, paste in the code below, and change the two lists and the axis labels:

```python
from zoyaplot import Fig

fig = Fig()                                  # 160 mm wide by default; or Fig(90, 60)
fig.head(4.1, "a", "My first result")        # panel letter and title
ax = fig.content_ax()                        # one set of axes inside the margins
ax.plot([0, 1, 2, 3], [1.2, 1.9, 3.1, 2.8], marker="o")
ax.set(xlabel="Time (s)", ylabel="Signal (a.u.)")
fig.save("my_figure", out="out")             # writes SVG, PDF and PNG
```

Run `python my_figure.py` and look in `out/`. `ax` is an ordinary Matplotlib axes, so everything you already know still works. For multi-panel figures, heatmaps and diagrams, see [more layouts](#more).

[↑ Contents](#toc)　·　Next: [3. Revise a figure with AI](#with-ai)

<a id="with-ai"></a>

## 3. Revise a figure with AI

This works for figures and tables. It starts with installation and ends with you spotting a planted error yourself.

<a id="assistant"></a>

### Install in Codex or Claude Code

**Codex**  Open the local repository root and ask the assistant to read `AGENTS.md`. Both skills are included.

**Claude Code**  Run the following in Claude Code before sending the request in the next section.

```text
/plugin marketplace add azusa-dom/zoyaplot
/plugin install zoyaplot@zoyaplot
```

Install the assistant skills separately from the Python package.

<a id="start"></a>

### Start with your own files

[Install zoyaplot](#assistant) in your assistant first. Replace the bracketed text with your file paths or attachment names. Omit lines that do not apply. Send the request to an assistant that has access to the files.

```text
Use zoyaplot to revise [figure or table number and title].
Manuscript and captions [path to your manuscript]
Data and variable definitions [path to your data]
Originals and annotations [path to your artwork, tables or notes]
The main comparison is [what you want the reader to compare].

Identify the source for each panel and column. Wait for me to resolve any ambiguities.
Show representative panels, column headings and a few rows at manuscript width.
Keep all data, panels and fields. Explain what a proposed merge would lose.
Save revisions separately. Show each at the same width as the original and wait for my reply.
I will confirm the final version.
```

For new work, replace “revise” with “prepare” and supply a sketch. You can also [practise checking a chart](#practice) here without installing anything.

<a id="review"></a>

### Review a sample

If the layout is unclear, ask for two drafts using the same data. Group one by method and the other by experimental condition. Decide which makes the comparison easier at the intended width. Once the author confirms the layout, the assistant fills in the data and returns the full draft for review.

**Example exchange about a shared legend and sample sizes**

> **Author**  Move panels b and c closer together. Align the horizontal axes and share a legend if possible. In the table, put the sample size beside each group name.
>
> **Assistant**  I checked the captions. Blue means method A in b and the control group in c. A shared legend would give the same colour two meanings. In the table, the two outcomes have different numbers of observations within each group.
>
> **Author**  Keep both legends for now and align the axes. Put the number of observations in each outcome column. Show me the original and revision at the same column width.

The assistant saves a new version, presents the two renders and waits for the author to choose. If two panels or columns seem redundant, the assistant explains what each contributes and what a merge would lose. The author decides whether to combine them. Record comments, version choices and approval in `CHECK.md`.

<a id="compare"></a>

### Compare two revisions at the same width

The author wants the surface, error map and profile for each phase in a single column. Follow the 20% phase through the two layouts. In the draft, its error map is on the right in panel d. In the revision, it moves to panel c, directly below the corresponding shell. Shared phase labels save 12 mm of height.

| Draft · 160 × 129 mm | Revision · 160 × 117 mm |
|:---:|:---:|
| ![Draft with the error maps on the right](docs/assets/gallery/wave-draft.png) | ![Revision with one column per phase](docs/assets/gallery/wave.png) |

These are two layouts of the same mathematical simulation. All six panels, sampling points and colour limits are preserved.

<a id="practice"></a>

### Find a data error

The practice chart deliberately assigns one synthetic record to the wrong group. Count each row once and identify the record. Keep all three categories, including empty ones.

<table>
<tr><th>Practice draft</th><th>Record</th><th>Source group</th></tr>
<tr><td rowspan="4" width="66%"><img src="docs/assets/practice/counts_challenge_660.png" alt="Practice chart with an error. Counts shown are global 3, combined 1 and segmental 0."></td><td>demo-01</td><td>global</td></tr>
<tr><td>demo-02</td><td>segmental</td></tr>
<tr><td>demo-03</td><td>global</td></tr>
<tr><td>demo-04</td><td>global</td></tr>
</table>

**Check your answer**

`demo-02` belongs to `segmental`. The draft counts it as `combined`. The correct counts are **3, 0, 1**. Both totals are four, so checking the total alone would miss the error. Ask the assistant to correct the grouping code and regenerate the chart from the records. The corrected plot retains the empty category.

![Regenerated counts](docs/assets/examples/coauthor_counts_660.png)

[↑ Contents](#toc)　·　Next: [4. From sketch to sign-off](#workflow)

<a id="workflow"></a>

## 4. From sketch to sign-off

Part 3 is enough for one or two changes. When the figure is going into a paper, work through these steps from the start and sign off each item.

<a id="steps"></a>

### Full workflow

Use [zoyaplot-figure](skills/zoyaplot-figure/SKILL.md) for figures and [compact-paper](skills/compact-paper/SKILL.md) for tables and compact layouts. They share one review record. For tables, use grouped headers and sample rows in place of a panel sketch.

| Step | Responsibility | Suggested request |
|---|---|---|
| 0 Trial | Author review | Show [panels or header and sample rows] at [column width] and wait for my comments on style. |
| 1 Comparison | Author | I want [readers] to compare [quantities]. Check the text and flag uncertainties. |
| 2 Sketch | Author | Use my sketch to set the order and grouping. Flag anything a reader could misinterpret. |
| 3 Materials | Author | Trace the files in [path] and preserve [items that must stay]. |
| 4 Scope | Author review | Record the size, content, source versions and open questions in `brief.md`. Wait for confirmation. |
| 5 Layout | Assistant | Show the layout before inserting the full dataset. |
| 6 Structure | Author review | Apply [structural comments] and show me the revised sample. |
| 7 Full draft | Assistant | Use the agreed data. Keep the scripts and editable files. |
| 8 Values | Author review | Trace each value to a file, row and column or calculation. |
| 9 Rendering | Assistant | Inspect the latest render and locate each problem. Suggest fixes before editing. |
| 10 Revision | Assistant | Only change [agreed items] and save a separate revision. |
| 11 Selection | Author review | Show the candidates at the same width with unresolved issues for each. |
| 12 Assembly | Assistant | Assemble the selected editable version and export it at the target width. |
| 13 Manual edits | Author | I changed [items] in [file]. Keep this copy and record the differences. |
| 14 Print and colour | Author | Record [results or reasons for skipping checks] in `CHECK.md`. |
| 15 Technical review | Assistant | Run applicable checks and report what each did and did not cover. |
| 16 Caption and sign-off | Author review | Show the caption, files and final preview. Wait for my decision on that version. |

For diagrams, identify the inputs, outputs and reference quantities. Check image scale and display windows, heatmap limits and midpoint, and table units, denominators, headers and notes.

<a id="signoff"></a>

### Review checklist

Copy this list to `CHECK.md` for each version. Record any checks you could not perform. Only the author can approve the version.

- [ ] Record the figure or table number, version, target width and intended use.
- [ ] Match claims and captions to sources. Distinguish measured and simulated content.
- [ ] Check values, units, denominators, intervals, groups, zeroes and missing values.
- [ ] Check axis limits, colour scales, image geometry and encodings.
- [ ] Compare revisions at print width and account for every panel, field and citation.
- [ ] Review de-identification and permissions. Document unresolved issues.
- [ ] Save sources, exports, commands, manual edits and check results.

```text
Version [identifier]    Outstanding checks [items still to verify]
Author [name]    Date [date]    Decision [pending / revise / approve this version]
```

[↑ Contents](#toc)　·　Next: [5. Figure and table examples](#gallery)

<a id="gallery"></a>

## 5. Figure and table examples

All four studies use simulated data and are numbered as in the combined PDF.

[Figures and tables in one PDF](docs/assets/gallery/plates.pdf) · [Standalone LaTeX tables](docs/assets/gallery/gallery-tables.tex)

<a id="ex-spatial"></a>

### Example 1. Image panels, profiles and grouped curves

The image tiles and profiles on the left share sampling locations. The grouped curves on the right show how the sampling window affects the measurement.

[![Simulated annular grid, displacement maps, angular profiles and time courses.](docs/assets/gallery/spatial.png)](docs/assets/gallery/spatial.pdf)

**Table 1 · Grouped headers and multiple sampling conditions**

[![Three feature widths, four sector widths and three sampling offsets.](docs/assets/gallery/table-1.png)](docs/assets/gallery/gallery-tables.pdf)

[Python](examples/gallery/spatial.py) · [Editable SVG](docs/assets/gallery/spatial.svg) · [Table source](examples/gallery/spatial.tex)

<a id="ex-agreement"></a>

### Example 2. Paired scatter plots, error distributions and intervals

Each column pairs estimates with their signed errors. The table reports both stratified and pooled results, including denominators, percentiles and counts outside a specified tolerance.

[![Estimates, residuals, empirical cumulative distributions and stratified means with standard deviations.](docs/assets/gallery/agreement.png)](docs/assets/gallery/agreement.pdf)

**Table 2 · Group estimates, pooled estimates and denominators**

[![Nine-column comparison of stratified and pooled errors.](docs/assets/gallery/table-2.png)](docs/assets/gallery/gallery-tables.pdf#page=2)

[Python](examples/gallery/agreement.py) · [Editable SVG](docs/assets/gallery/agreement.svg) · [Table source](examples/gallery/agreement.tex)

<a id="ex-temporal"></a>

### Example 3. Time series, error maps and parameter sweeps

Each trace shares its time axis with the heatmap below it. A common colour scale supports comparisons between conditions. Each summary plot has a separate vertical scale and unit.

[![Time series, trial-level heatmaps and three metrics across filter widths.](docs/assets/gallery/temporal.png)](docs/assets/gallery/temporal.pdf)

**Table 3 · Means, standard deviations and quartiles across repeated trials**

[![Waveform, amplitude and timing errors by noise level.](docs/assets/gallery/table-3.png)](docs/assets/gallery/gallery-tables.pdf#page=3)

[Python](examples/gallery/temporal.py) · [Editable SVG](docs/assets/gallery/temporal.svg) · [Table source](examples/gallery/temporal.tex)

<a id="ex-wave"></a>

### Example 4. Motion on a 3D shell and errors from spatial averaging

This is the figure in the animation at the top of the page, 160 × 117 mm in print. Follow one column from the shell to the signed error map and the profile along the dashed line. The right column shows changes over time and the effect of averaging on individual harmonics. The shell is a mathematical model.

[![Compact six-panel paper figure at phases 0%, 20%, 40% and 60%](docs/assets/gallery/wave.png)](docs/assets/gallery/wave.pdf)

**Follow one phase from the 3D surface to Table 4.** Open the [interactive view](https://azusa-dom.github.io/zoyaplot/#wave-live) and choose **复位** (reset). At 20% phase and a 60° window, panel c gives 0.551 mm RMS error, which the paper rounds to 0.55 mm. Move the slider for the first column to 20% and the same sample moves from the second column to the first. Each following column is 20 percentage points later in the cycle.

Drag along the dashed line in an error map to change the sampling angle. Panel d then shows the full time course at that location. Changing the window adjusts the averaging and highlights the corresponding gain curve in f. The browser and the [Python figure](examples/gallery/wave.py) use the same mathematical simulation, so you can compare them with the [paper layout](https://azusa-dom.github.io/zoyaplot/#wave-paper).

[WebGL renderer](docs/shell-renderer.js) · [Interactive model](docs/shell-model.js) · [Python](examples/gallery/wave.py) · [Editable SVG](docs/assets/gallery/wave.svg) · [Profile data](docs/assets/gallery/profiles.csv) · [Summary data](docs/assets/gallery/wave.csv) · [Table source](examples/gallery/wave.tex)

**Table 4 · Four phases, three window widths and eleven columns**

[![Grid errors, peak offsets and gains for three angular harmonics](docs/assets/gallery/table-4.png)](docs/assets/gallery/gallery-tables.pdf#page=4)

<a id="more"></a>

### More layouts

| Methods and measurements | Images and data |
|:--|:--|
| ![Proposed validation design](docs/assets/recipes/graphviz_framework_screen.png)<br>[Proposed validation design](docs/GRAPHVIZ.md) | ![Image proportions from pixel spacing](docs/assets/examples/geometry_comparison.png)<br>[Image proportions from pixel spacing](examples/geometry_comparison.py) |
| ![Strain measurement diagram](docs/assets/recipes/flowchart_strain.png)<br>[Strain measurement diagram](recipes/flowchart_strain.py) | ![Image tiles with a common scale](docs/assets/recipes/image_tiles_and_scale.png)<br>[Image tiles with a common scale](recipes/image_tiles_and_scale.py) |
| ![Two signals with equal RMSE](docs/assets/examples/compact_paper.png)<br>[Two signals with equal RMSE](docs/COMPACT_PAPER.md) | ![Small multiples and an aligned table](docs/assets/recipes/small_multiples_and_table.png)<br>[Small multiples and an aligned table](recipes/small_multiples_and_table.py) |

<a id="setup"></a>

### Rebuild every example locally

Install as in [your first figure](#quickstart), then run:

```bash
python -m examples.gallery
```

Open `examples/out/gallery/` for plots, data and table sources. Choose a new output folder with `--out` when repeating the run. Add `--tables` to compile tables and the paired PDF with Tectonic and Poppler.

[↑ Contents](#toc)　·　Next: [6. Reference](#reference)

<a id="reference"></a>

## 6. Reference

<a id="faq"></a>

### FAQ

**The terminal prints `findfont: Failed to find font weight ... Noto Sans SC`.**
You can ignore it when the figure is in English. To set Chinese text, install Noto Sans SC or Source Han Sans with separate regular and bold font files.

**The text is still too small for me.**
Put `ZOYAPLOT_PROFILE=zoya-screen` in front of the command, for example `ZOYAPLOT_PROFILE=zoya-screen python examples/first_figure.py`. The same figure comes out with larger text for screens and slides. Add `--profile zoya-screen` when you run the checker.

**My journal wants a 90 mm column.**
Write `Fig(90, 60)`. The two numbers are width and height in millimetres.

**The checker reports `NOT_CHECKED`.**
The script could not read that part of the file, so look at it yourself and note the result in `CHECK.md`.

**I only want a quick draft from the assistant.**
Ask for "a quick draft". It starts from the closest example, labels the result a draft and lists the review steps it skipped.

<a id="docs"></a>

### Guides

| You want to | Read |
|---|---|
| Follow one revision without installing anything | [Five-minute picture guide](docs/FIRST_FIGURE_en.md) |
| Fix a chart with a planted error yourself | [Full practice review](docs/PRACTICE_en.md) |
| Look up a step while working with an assistant | [Detailed reference](docs/COAUTHOR_en.md) |
| Install the skills, or make tables and compact layouts | [Skill setup](docs/COMPACT_PAPER.md) |
| Switch styles or look up a command | [Setup and tool reference](docs/TOOLS_en.md) |
| Draw a framework diagram with arrows | [Graphviz diagrams](docs/GRAPHVIZ.md) |
| Check counts and colour scales | [Data checks](docs/TOOLS_en.md#check-the-data) |
| Check exported SVG and PDF files | [Artwork checks](docs/TOOLS_en.md#check-the-artwork) |
| See the formulas and numbers behind the examples | [Simulation and reproduction](docs/GALLERY.md) |

<a id="files"></a>

### What is in the repository

| Location | Contents |
|---|---|
| [`zoyaplot/`](zoyaplot) | Python package: millimetre canvas, diagram parts, count and colour-scale checks |
| [`skills/`](skills) | Figure and table skills for Codex and Claude Code |
| [`examples/`](examples) · [`recipes/`](recipes) | Plotting scripts you can refill with your own data |
| [`scripts/check.py`](scripts/check.py) | SVG and PDF checker |
| [`profiles/`](profiles) · [`tokens/`](tokens) | Font size, line width and colour settings |
| [`dist/`](dist) | Matplotlib style files, draw.io library, palettes |
| [`docs/`](docs) | Tutorials, exercises and the source of the interactive homepage |

If something gets in your way or you need another figure type, open an [issue](https://github.com/azusa-dom/zoyaplot/issues). A sketch or a picture helps.

Original code and workflow are available under the [MIT licence](LICENSE). See [credits](CREDITS.md) for third-party material.

[↑ Contents](#toc)
