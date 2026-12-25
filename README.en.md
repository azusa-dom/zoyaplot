# zoyaplot

[**Open the interactive homepage to rotate and scrub through time**](https://azusa-dom.github.io/zoyaplot/) · [English guide](#start) · [中文](README.md)

**A workflow for preparing and reviewing scientific figures and tables with an AI assistant.**

The author decides what the evidence supports, which comparisons belong together and how the results should look. The assistant prepares drafts from the manuscript, data and sketches, then revises them in response to the author's comments. **The author reviews both content and style in the rendered output and signs off on a specific version.**

[Start a request](#start) · [Sample review](#review) · [Examples](#gallery) · [Setup](#setup)

[Compare revisions](#compare) · [Find a data error](#practice) · [Full workflow](#steps) · [Review checklist](#signoff)

### [Rotate the 3D mesh and scrub through a cycle](https://azusa-dom.github.io/zoyaplot/#wave-live)

The animation below is a recording using simulated data. Select the preview or a starting phase to drag the time slider on the homepage and compare the surfaces, error maps and profiles.

**Choose a starting phase**　[0%](https://azusa-dom.github.io/zoyaplot/#phase-0) · [20%](https://azusa-dom.github.io/zoyaplot/#phase-20) · [40%](https://azusa-dom.github.io/zoyaplot/#phase-40) · [60%](https://azusa-dom.github.io/zoyaplot/#phase-60) · [80%](https://azusa-dom.github.io/zoyaplot/#phase-80)

[![Interactive preview showing the four simulated surfaces rotating, followed by a time sweep through their error maps and profiles](docs/assets/gallery/wave-demo.gif)](https://azusa-dom.github.io/zoyaplot/#wave-live)

[Open interactive view](https://azusa-dom.github.io/zoyaplot/#wave-live) · [Paper layout](https://azusa-dom.github.io/zoyaplot/#wave-paper) · [Original PDF](docs/assets/gallery/wave.pdf) · [Data and source files](#gallery)

**Explore the time course and reproduce a table entry**

Choose **复位** (reset) to restore the paper view parameters. At 20% phase and a 60° window, panel c gives 0.551 mm RMS error. The paper rounds this to 0.55 mm. Move the slider for the first column to 20% to follow the same sample from the second column to the first. Each following column is 20 percentage points later in the cycle.

Drag along the dashed line in an error map to change the sampling angle. Panel d then shows the full time course at that location. Changing the window adjusts the averaging and highlights the corresponding gain curve in f. The browser and the [Python figure](examples/gallery/wave.py) use the same mathematical simulation.

<a id="start"></a>

## Start with your own files

Open this repository in Codex or [install the plugin](#setup) in Claude Code. Replace the bracketed text with your file paths or attachment names. Omit lines that do not apply. Send the request to an assistant that has access to the files.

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

## Review a sample

If the layout is unclear, ask for two drafts using the same data. Group one by method and the other by experimental condition. Decide which makes the comparison easier at the intended width. Once the author confirms the layout, the assistant fills in the data and returns the full draft for review.

**Example exchange about a shared legend and sample sizes**

> **Author**  Move panels b and c closer together. Align the horizontal axes and share a legend if possible. In the table, put the sample size beside each group name.
>
> **Assistant**  I checked the captions. Blue means method A in b and the control group in c. A shared legend would give the same colour two meanings. In the table, the two outcomes have different numbers of observations within each group.
>
> **Author**  Keep both legends for now and align the axes. Put the number of observations in each outcome column. Show me the original and revision at the same column width.

The assistant saves a new version, presents the two renders and waits for the author to choose. If two panels or columns seem redundant, the assistant explains what each contributes and what a merge would lose. The author decides whether to combine them. Record comments, version choices and approval in `CHECK.md`.

<a id="gallery"></a>

## Figure and table examples

All four studies use simulated data. The interactive example uses the same field as plate 4. The original layout below is 160 × 117 mm.

### Motion on a 3D shell and errors from spatial averaging

Follow one column from the shell to the signed error map and the profile along the dashed line. The right column shows changes over time and the effect of averaging on individual harmonics. The shell is a mathematical model.

[![Compact six-panel paper figure at phases 0%, 20%, 40% and 60%](docs/assets/gallery/wave.png)](docs/assets/gallery/wave.pdf)

[WebGL renderer](docs/shell-renderer.js) · [Interactive model](docs/shell-model.js) · [Python](examples/gallery/wave.py) · [Editable SVG](docs/assets/gallery/wave.svg) · [Profile data](docs/assets/gallery/profiles.csv) · [Summary data](docs/assets/gallery/wave.csv) · [Table source](examples/gallery/wave.tex)

**Table 4 · Four phases, three window widths and eleven columns**

[![Grid errors, peak offsets and gains for three angular harmonics](docs/assets/gallery/table-4.png)](docs/assets/gallery/gallery-tables.pdf#page=4)

### Image panels, profiles and grouped curves

The image tiles and profiles on the left share sampling locations. The grouped curves on the right show how the sampling window affects the measurement.

[![Simulated annular grid, displacement maps, angular profiles and time courses.](docs/assets/gallery/spatial.png)](docs/assets/gallery/spatial.pdf)

**Table 1 · Grouped headers and multiple sampling conditions**

[![Three feature widths, four sector widths and three sampling offsets.](docs/assets/gallery/table-1.png)](docs/assets/gallery/gallery-tables.pdf)

[Python](examples/gallery/spatial.py) · [Editable SVG](docs/assets/gallery/spatial.svg) · [Table source](examples/gallery/spatial.tex)

### Paired scatter plots, error distributions and intervals

Each column pairs estimates with their signed errors. The table reports both stratified and pooled results, including denominators, percentiles and counts outside a specified tolerance.

[![Estimates, residuals, empirical cumulative distributions and stratified means with standard deviations.](docs/assets/gallery/agreement.png)](docs/assets/gallery/agreement.pdf)

**Table 2 · Group estimates, pooled estimates and denominators**

[![Nine-column comparison of stratified and pooled errors.](docs/assets/gallery/table-2.png)](docs/assets/gallery/gallery-tables.pdf#page=2)

[Python](examples/gallery/agreement.py) · [Editable SVG](docs/assets/gallery/agreement.svg) · [Table source](examples/gallery/agreement.tex)

### Time series, error maps and parameter sweeps

Each trace shares its time axis with the heatmap below it. A common colour scale supports comparisons between conditions. Each summary plot has a separate vertical scale and unit.

[![Time series, trial-level heatmaps and three metrics across filter widths.](docs/assets/gallery/temporal.png)](docs/assets/gallery/temporal.pdf)

**Table 3 · Means, standard deviations and quartiles across repeated trials**

[![Waveform, amplitude and timing errors by noise level.](docs/assets/gallery/table-3.png)](docs/assets/gallery/gallery-tables.pdf#page=3)

[Python](examples/gallery/temporal.py) · [Editable SVG](docs/assets/gallery/temporal.svg) · [Table source](examples/gallery/temporal.tex)

[Figures and tables in one PDF](docs/assets/gallery/plates.pdf) · [Standalone LaTeX tables](docs/assets/gallery/gallery-tables.tex) · [Other layouts](#more)

<a id="compare"></a>

## Compare two revisions at the same width

The author wants the surface, error map and profile for each phase in a single column. Follow the 20% phase through the two layouts. In the draft, its error map is on the right in panel d. In the revision, it moves to panel c, directly below the corresponding shell. Shared phase labels save 12 mm of height.

| Draft · 160 × 129 mm | Revision · 160 × 117 mm |
|:---:|:---:|
| ![Draft with the error maps on the right](docs/assets/gallery/wave-draft.png) | ![Revision with one column per phase](docs/assets/gallery/wave.png) |

These are two layouts of the same mathematical simulation. All six panels, sampling points and colour limits are preserved.

<a id="practice"></a>

## Find a data error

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

<a id="steps"></a>

## Full workflow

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

## Review checklist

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

[Return to the request](#start) · [Sample review](#review) · [Examples](#gallery) · [Compare revisions](#compare)

<a id="more"></a>

### More layouts

| Methods and measurements | Images and data |
|:--|:--|
| ![Proposed validation design](docs/assets/recipes/graphviz_framework_screen.png)<br>[Proposed validation design](docs/GRAPHVIZ.md) | ![Image proportions from pixel spacing](docs/assets/examples/geometry_comparison.png)<br>[Image proportions from pixel spacing](examples/geometry_comparison.py) |
| ![Strain measurement diagram](docs/assets/recipes/flowchart_strain.png)<br>[Strain measurement diagram](recipes/flowchart_strain.py) | ![Image tiles with a common scale](docs/assets/recipes/image_tiles_and_scale.png)<br>[Image tiles with a common scale](recipes/image_tiles_and_scale.py) |
| ![Two signals with equal RMSE](docs/assets/examples/compact_paper.png)<br>[Two signals with equal RMSE](docs/COMPACT_PAPER.md) | ![Small multiples and an aligned table](docs/assets/recipes/small_multiples_and_table.png)<br>[Small multiples and an aligned table](recipes/small_multiples_and_table.py) |

<a id="setup"></a>

## Setup and reproduction

**Use Codex or Claude Code**

**Codex**  Open the local repository root and ask the assistant to read `AGENTS.md`. Both skills are included.

**Claude Code**  Run the following in Claude Code before sending the request.

```text
/plugin marketplace add azusa-dom/zoyaplot
/plugin install zoyaplot@zoyaplot
```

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

[Back to start](#start)
