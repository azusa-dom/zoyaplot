# For AI assistants working in this repository

When someone asks for a figure made with zoyaplot, in any wording ("用 zoyaplot 做一张图", "call this package and draw a flowchart"), follow `skills/zoyaplot-figure/SKILL.md`. The person does not need to restate its rules.

- **Default: the full workflow.** Start at Step 1 (Step 0 once per project). Ask for the core message, the reader and a sketch before drawing. Stop at every author step; the three gates (structure, data, version) and the sign-off wait for the person's reply.
- **Quick draft, only when asked** ("快速出一版", "just a draft"): start from the closest script in `recipes/`, lay it out with the `zoyaplot` components, and say in the reply which author confirmations were skipped. A quick draft is labelled a draft.
- Read the reference under `skills/zoyaplot-figure/references/` that matches the figure type; `recipes.md` lists the components and recipes.
- Draw on the millimetre canvas `zoyaplot.Fig`; `save()` prints a text check, and `python scripts/check.py figure.svg figure.pdf` checks sizes, colours and fonts. Open the rendered PNG before calling anything finished.
- Figure text is English unless the person asks otherwise. Never invent patient images or measured values; label constructed content as constructed.
