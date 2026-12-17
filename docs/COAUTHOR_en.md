# Detailed reference: make scientific figures with zoyaplot

**If you use AI to help make a figure, work on it together.** AI can render a neat plot without noticing that the comparison is wrong or that the reader doesn't know where to look. You decide the claim, evidence, visual priorities, permissions and final figure. AI can write and rerun code, propose arrangements, and check repeated details. zoyaplot needs no AI to run.

New here? Follow the [five-minute visual walkthrough](FIRST_FIGURE_en.md) before using this reference.

[中文参考：两套可复现实例](COAUTHOR_zh.md) · [README](../README.en.md)

## Start with a brief

Before plotting, write down the reader, one claim, one role per panel, target screen or publication width, input sources and revisions, units, denominators and missing data, and no-change constraints. Share a sketch and specify what to borrow from references rather than telling the assistant to copy a whole picture. Ask it to return the brief before it writes the final code. Lock the scientific decisions first.

```text
Read AGENTS.md and skills/zoyaplot-figure/SKILL.md in this checkout.
Summarize the claim, each panel's job, source evidence, comparison rules and unknowns.
Wait for my approval. Do not invent data, uncertainty, citations, medical images or results.
Do not change the axis, colour scale, units, ordering, sample or statistic without approval.
Render with zoya-screen. Keep the editable sources and show before/after at equal widths.
```

Use the [quick start](TOOLS_en.md#quick-start) from this branch. `zoya-screen` is the default with larger text and compact shared gaps. Use `paper` or `zoya-paper` explicitly for manuscript artwork and review at its final physical size. Use the same profile for plotting and checking.

## Example A: a scientific count plot

The [synthetic ledger](../examples/audit/records.csv) has one unique record per row in one mutually exclusive category. Ask for counts with zero-based bars, the approved category order, a label for zero, and no invented confidence interval. Authors confirm the denominator and every group, especially zeroes. The audit captures the bars actually plotted and compares them with the source records. It cannot validate the category definitions.

```bash
python examples/coauthor_counts.py
python -m zoyaplot.audit examples/out/coauthor/coauthor_counts.audit.json
python scripts/check.py --profile zoya-screen examples/out/coauthor/coauthor_counts.svg --panel-labels a
python scripts/preview_widths.py examples/out/coauthor/coauthor_counts.png --out examples/out/review/counts
```

![Actual 660 px review PNG with counts 3, 0 and 1.](assets/examples/coauthor_counts_660.png)

Run `python examples/coauthor_counts.py --demo-error` separately. It intentionally returns 1: two groups are wrong, even though the total is still four. The incorrect figure has its own filename and must not be published. For paired data, interval estimates, or heatmaps, agree on the unit of analysis and comparable scales before reusing the layout; see the [data audit](scientific-audit.md).

## Example B: a research framework

Have the author approve a node table and a directional edge list. In this schematic, routine cine data lead to an inferred strain; DENSE or tagging supplies an independent motion reference; LGE defines where to compare, not the strain itself. Confirm which arrows describe training, inference, reference or selection. Mark the design as prospective and check licences for any imagery or icons. Learn the arrangement from references, not by embeddingoriginal artwork that you do not have permission to reuse.

Use either an installed `dot` via `--backend dot` or the optional local WASM backend below. The [technical guide](GRAPHVIZ.md) explains the options.

```bash
npm ci --prefix optional/graphviz --ignore-scripts
python recipes/zoya_paper_graphviz_framework.py --backend viz
python scripts/check.py --profile zoya-screen --panel-labels a,b,c recipes/out/zoya_screen_graphviz_framework.svg
python scripts/preview_widths.py recipes/out/zoya_screen_graphviz_framework.png --out examples/out/review/framework
```

Graphviz positions nodes and routes edges, but you and the assistant arrange the stages, choose labels and retain the scientific distinction between pathways. Keep the Python recipe and editable SVG; DOT preserves the directed graph, not the whole figure. If you adjust the SVG by hand, save a separate final copy and document those edits.

## Review and sign off

1. Open the previous and revised PNGs side by side at actual 600, 660 and 800 px width. At 600 px, look for the main claim, numeric axes, units, critical labels and arrowheads. At 800 px you should see detail, not discover the story for the first time.
2. Review type hierarchy, panel density, and edge and inter-panel gaps separately. Rearrange or shorten labels and remove repeated elements; keep meaningful axes, breathing room and distinctions. More DPI does not make type larger at the same displayed width. Preview JSON gives nominal type sizes and text bounds, not a scientific or visual verdict.
3. Give specific feedback: **“Redo panel a at 660 px: the endpoint label overlaps the arrow. Move the note and tighten the right edge; keep the grouping, arrow meaning and values. Show equal-width before/after previews.”**
4. Compare the actual export and caption with the source. Preserve unit, denominator, colour scale, uncertainty and conditions of comparison. Use grayscale as well as colour. PDF font preflight requires `pdffonts`; the visual check still belongs to you.
5. Record source revision, output profile, command, checks and open issues. `PASS` covers only checked items. Resolve or document `NOT_CHECKED` and correct `FAIL`. Before posting, verify rights to redistribute individual assets as well as privacy. A citation is not a licence. Keep restricted inputs private.

[Measured display defaults](readable-defaults.md) · [SVG/PDF preflight](CHECKS.md) · [Credits and licences](../CREDITS.md)
