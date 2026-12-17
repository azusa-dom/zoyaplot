# Five minutes with your first figure

[Home](../README.en.md) · [中文](FIRST_FIGURE_zh.md)

Start with four made-up records. You'll open a draft, ask for one change and save the revision. You don't need to install anything to follow this example. To make a new figure, use a tool that can actually run the plotting code.

## 1. Send this to your usual AI

```text
I'm new to zoyaplot. Use this example to walk me through my first figure:
https://github.com/azusa-dom/zoyaplot/blob/zoya/readable-defaults/docs/FIRST_FIGURE_en.md
First ask what I want to show, where my data come from and where I'll use the figure.
Show me a draft first. If you can't run the code, say so and outline the figure instead.
```

## 2. Answer three questions

**“What should people see?”** “The counts in three groups. Keep the middle group even though its count is zero.”

**“Where is the data?”** “Use the [practice file](../examples/audit/records.csv). It has counts of 3, 0 and 1, in that order. Don't add data.”

**“Where will the figure be used?”** “I want to read it in chat first. Use clear type and keep the figure short.”

If you already know those answers, include them in your first message.

## 3. Open the draft and check the values

[Open the rendered draft PNG](assets/examples/coauthor_counts_draft_660.png).

![The first draft uses small text and leaves extra space above and below the plot. The counts are 3, 0 and 1.](assets/examples/coauthor_counts_draft_660.png)

The bars read **3**, **0**, **1**. The middle category is visible even though it has no bar. Once that is right, look at the layout: the text is small and there's a lot of space above and below it.

If your AI can only send code or a written plan, use the example on this page to follow along. Don't accept a description as proof that a figure was rendered.

## 4. Ask for one change and compare

```text
Make the numbers above the bars and the axis text a little larger.
Take out the extra space at the top and bottom. Keep the counts 3, 0 and 1,
the category order and the axis scale. Keep the draft and send both
versions at the same width so I can compare them.
```

[Open draft PNG](assets/examples/coauthor_counts_draft_660.png) · [Open revised PNG](assets/examples/coauthor_counts_660.png)

![The revision keeps the same counts, with larger labels and less empty space.](assets/examples/coauthor_counts_660.png)

Both images are **660 pixels wide**. The revised one is shorter, with larger lettering, but the counts and the scale are the same. Check the three values once more before approving it.

## 5. Save the revision

Open the [revised PNG](assets/examples/coauthor_counts_660.png) and click the download icon at the upper right of the image page (`Download raw file`). It saves `coauthor_counts_660.png`. Use PNG to view a figure or place it in a draft. For your own data, keep the final image with the plotting script and the source data version. Ask for an SVG if you want to edit the labels or shapes later.

[Try the full coached exercise](PRACTICE_en.md) · [Set up the tools](TOOLS_en.md#quick-start) · [Render these exact examples](TOOLS_en.md#first-figure-run) · [Read the detailed plotting and review reference](COAUTHOR_en.md)
