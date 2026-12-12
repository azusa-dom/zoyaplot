---
name: zoya-nature-figure
description: Guides a researcher step by step through making a Nature-level, editable vector journal figure with draw.io (framework), SciencePlots (data panels) and Inkscape (manual polish), using one shared design-token system. Use when the user wants to make, redesign or check a figure for a paper. The workflow stops at every human step and waits for the user's confirmation.
---

# zoya-nature-figure

A 16-step figure workflow. **11 steps are done by the human author** (marked 👤). The agent must never skip, merge or perform a 👤 step on the author's behalf. 🔒 marks a gate: do not continue until the author explicitly approves.

Repository files this skill uses (paths relative to the repo root):
- `tokens/zoya_tokens.json` – the single design source (colours, type, lines, grid)
- `dist/` – generated tool files; regenerate with `python scripts/build.py`
- `scripts/check.py` – automated check (step 15)
- `docs/GUIDE_zh.md` – the same workflow as a human manual (Chinese)

## How to run each step

For every step, print this block, then act:

```
── Step N/16 · <name> · 👤 you / 🤖 agent ──
Goal:      <one line>
You need:  <files / tools to open>
Do:        <numbered actions or checklist>
Done when: <the acceptance test>
Reply:     "pass" / "pass with notes: …" / "redo: …"
```

At a 👤 step: show the block and **stop**. Wait for the author's reply. Record the reply verbatim, with date, in `CHECK.md` under "Provenance", labelled *author manual judgement*. Anything the agent produced is labelled *model proposal* with the model name. Never label an agent output as the author's decision.

Keep every version (`versions/vNN`); never overwrite an earlier file.

## Step 0 · Design system (once per project) 👤🔒
1. 🤖 Run `python scripts/build.py` and `python scripts/specimen.py`.
2. 👤 Print `dist/specimen_A4.pdf` at 100 %. Check 5 pt and 6 pt text are readable at arm's length and colours do not look grey on paper.
3. 👤 Import: draw.io → File › Open Library › `dist/zoya_drawio_library.xml`; Inkscape → copy `dist/zoya_palette.gpl` to the palettes folder and `dist/templates/*.svg` to the templates folder. Confirm colours look the same in all three tools.
4. 👤 Assign colour semantics (reference / estimator / error) in the tokens if the defaults are wrong.
5. 🔒 Author approves → tag the tokens as `tokens_v1`. Later changes go into the tokens only, with a version bump.

## Stage 1 · Idea (author-led)
1. 👤 **Message.** One sentence the reader must remember; who the reader is; one sentence per panel on its role in the argument.
2. 👤 **Hand sketch.** 2–3 thumbnail layouts on paper or tablet: number of panels, reading order, where the main object sits, what is big and small. Photo it. The sketch is the only basis for the layout; the agent does not invent layouts.
3. 👤 **Materials.** The author chooses any real images (e.g. cine frames, segmentations, displacement fields) from their own data. The agent never generates or fabricates patient images or data. The author lists elements to keep and elements that may be overturned.
4. 🤖 **Brief** → 👤🔒. Write `brief.md`: width (90/140/190 mm), panel list, panel types, data files and versions, anything illustrative marked *illustrative*. The author approves or edits.

## Stage 2 · Skeleton
5. 🤖 **draw.io skeleton.** Build from the sketch using only the Zoya library; canvas at the target width in mm; placeholder text. Export a 100 % PDF.
6. 👤🔒 **Gate 1 · structure.** Structure only, not looks: is the reading order right, with no doubling back? Is the main object the largest element? Do panel sizes reflect importance? The author marks up the PDF or moves boxes in draw.io directly.

## Stage 3 · Data panels
7. 🤖 **Panels.** `plt.style.use(['science','nature','no-latex','dist/zoya.mplstyle'])`. One script per panel; the header records data file, version and random seed. Export SVG + PDF.
8. 👤🔒 **Gate 2 · data.** Every number matches the source data and the text (the agent prepares a comparison table, the author spot-checks); no truncated axes that exaggerate differences; statistics shown match the Methods; the figure does not imply more than the evidence supports.

## Stage 4 · Polish
9. 🤖 **Critique.** A numbered table (location / problem / suggestion) against: Rougier et al. 2014 ten rules + author rules + tokens. Do not edit files in this step.
10. 🤖 **Revise.** Mark each item "done / not done + reason"; save a new version each round. Steps 9 ⇄ 10 run at most 3 rounds.
11. 👤🔒 **Gate 3 · pick a version.** The agent places all versions side by side at the same size. The author picks one, or combines ("a from v02 + b from v03"), and rules on disputed items.

## Stage 5 · Manual finishing (author-led)
12. 🤖 **Assemble.** Place the chosen skeleton and panels into `dist/templates/zoya_<W>mm.svg`: on the grid, on the right layers (background / panels / text / annotations), with text kept live. Save `F*_assembled_vNN.svg`.
13. 👤 **Inkscape polish (30–60 min).** Tick each item:
    1. Align: panel edges and panel letters snap to the grid.
    2. Whitespace: 2 mm between panels, 1 mm around the figure; remove large empty areas.
    3. Text: wording, terms consistent with the manuscript, sub/superscripts, units.
    4. Arrows: start and end at edge midpoints; arrows in one column are collinear and equal in length.
    5. Colour: only from the Zoya palette, never the eyedropper.
    6. Hierarchy: colour and weight bring the key item forward; everything else recedes.
    7. Declutter: delete decoration that carries no information.
    8. Save as `F*_final_manual.svg`. **From now on the agent never edits this file**; it may only comment.
14. 👤 **Paper and colour-vision check.** Print at 100 % on A4 (smallest text readable? thin lines visible?); print in greyscale (are colour-only distinctions still readable?); colour-blind simulation (Inkscape colour-blindness filters or Color Oracle); cover the caption and say the step-1 message from the figure alone.

## Stage 6 · Close
15. 🤖 **Automated check.** `python scripts/check.py F.svg F.pdf`. Checks width, height ≤ 170 mm, font sizes (from SVG), fonts embedded and sans-serif, live text, strokes ≥ 0.25 pt, colours within the tokens, and bold lowercase panel letters. On failure, list the locations and return to step 13. The agent does not fix the author's manual file.
16. 👤🔒 **Caption, consistency, sign-off.** Draft the caption (each claim stated once); the author edits every sentence. Read figure and caption together: every abbreviation, colour and symbol in the caption is found in the figure. The agent lays out all figures of the manuscript on one overview page; the author checks colour semantics, type and lines are consistent across figures. The author writes "author approved + date" in `CHECK.md`.

## Delivery
```
F3_name/
├── brief.md, sketch.jpg
├── source/    .drawio, panel scripts, tokens version
├── versions/  v01 … vNN
├── review/    gate mark-ups, critiques, changelog
├── final/     F3.svg, F3.pdf, F3.png (600 dpi), F3_final_manual.svg
└── CHECK.md   check output, paper check, provenance, sign-off
```

## Hard rules
- No yellow, orange-yellow or olive. Panel labels bold lowercase a, b, c.
- Text 5–8 pt, sans-serif, editable; widths 90/140/190 mm; height ≤ 170 mm; lines ≥ 0.25 pt.
- Read font sizes from SVG or PDF, never from a PNG.
- Never fabricate data or images; mark schematic content *illustrative*.
