# Practice a full figure review with an AI coach

[中文代练](PRACTICE_zh.md) · [Home](../README.en.md) · [Five-minute walkthrough](FIRST_FIGURE_en.md)

Your job is to get a figure right, not just to get a PNG. You'll receive a rendered draft with a deliberate error. Diagnose it, request a limited revision, and decide when the revised figure is ready.

**Get the [practice CSV](../examples/audit/records.csv)** (four synthetic records; click the download icon on its GitHub page). The categories, in order, are `global`, `combined`, `segmental`. Keep all three, including zeros. The vertical axis is a record count starting at zero. [This signal plot](assets/examples/first_figure_screen.png) is a layout reference only; its data are unrelated.

```text
Be my zoyaplot figure coach: https://github.com/azusa-dom/zoyaplot/blob/zoya/readable-defaults/docs/PRACTICE_en.md
Use the public practice CSV. Say whether you can read files and run the plotting code.
Ask one question at a time, even within a round. Wait for my answer and confirmation; don't show the answer key early.
Show a sketch before rendering. Then produce or link a clearly marked faulty training draft,
without telling me which group is wrong. I must identify one problem with each of type,
density and whitespace, and justify the data correction using the source.
After revision show equal-width previews, audit the actual plotted counts, and provide
the editable files and a rerun record. Don't call anything final until I sign off.
If you can't run code, use the static examples and report execution as not done.
```

## 1. Define the brief

Answer: What should the reader compare? What counts as one record? How will the reader view the figure? Open the CSV yourself before you give an answer.

<details>
<summary>Check after answering</summary>

Compare record counts across three groups. One unique record ID counts once, and the header is not a record. Review on screen first. Screen legibility doesn't change the denominator.

</details>

## 2. Mark up a sketch

Ask for an outline without bar heights. Check the ordering, starting zero, unit, place for the labels, and which labels can do the work of a legend. Give one concrete instruction and explicitly approve the sketch before moving on.

<details>
<summary>Example approval</summary>

“Keep the order from the assignment; keep the zero category and label it 0. The vertical axis says Records and starts at zero. Put the counts directly on the bars. OK to make the draft.”

</details>

## 3. Find the problems yourself

[Open the intentionally incorrect 660 px draft](assets/practice/counts_challenge_660.png).

![Intentionally incorrect training draft, not for publication.](assets/practice/counts_challenge_660.png)

Point out the type that is too small, one way to place information more tightly, and the space that can be removed without changing axes. Then name an incorrect group **and the source record that proves it**. Would matching the total be enough?

<details>
<summary>Open only after giving feedback</summary>

No. `demo-02` is `segmental`, but the chart puts it in `combined`. That moves one count between two groups without changing the total. Correct counts are 3, 0, 1. Increase the bar value labels and group names and remove the unused top and bottom space, while keeping the axes and labels intact.

</details>

## 4. Repair the chart and compare equal widths

Ask for a redraw from the source, not just swapping the visible labels. Save both versions. Judge the true data correction and typography separately.

<details>
<summary>Reveal the 660 px comparison and reference exports</summary>

[Faulty draft PNG](assets/practice/counts_challenge_660.png) · [Corrected PNG](assets/examples/coauthor_counts_660.png) · [SVG](assets/practice/counts_answer.svg) · [PDF](assets/practice/counts_answer.pdf)

![The corrected version uses larger labels, a shorter canvas and the corrected counts.](assets/examples/coauthor_counts_660.png)

Both are 660 px wide. Height drops from 338 px to 243 px. The source mapping is fixed; category order, units and the zero-based scale stay put.

</details>

## 5. Audit, open, and rerun

Ask for a comparison of actual plotted counts against the CSV group by group. Open the PNG for appearance, SVG for editable text, and PDF to confirm the same artwork. Ask the coach to record the commands, data version and result. Re-run in a fresh output directory and compare the resulting counts to the approved version. [Commands and expected checks](PRACTICE_zh.md#round-5) are the same for both languages. If your assistant can only chat, use the provided files and mark execution **not done**.

## 6. Sign off yourself

Write a one-line caption saying that these are four synthetic records, not research findings. Then write: “I verified the source and actual plotted counts, checked version ___ at ___ px, opened ___, and [did/did not] rerun it. I approve / I send it back because ___.” Keep the script, source version and editable files with that note. No “final” before your decision.
