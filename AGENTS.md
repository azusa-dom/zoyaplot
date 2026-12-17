# For AI assistants working in this repository

When someone asks for a figure made with zoyaplot, in any wording ("用 zoyaplot 做一张图", "call this package and draw a flowchart"), follow `skills/zoyaplot-figure/SKILL.md`. The person does not need to restate its rules. For first-time users, start with the [no-install visual example](docs/FIRST_FIGURE_en.md) ([中文](docs/FIRST_FIGURE_zh.md)). For decisions about a real figure, follow the [human–AI guide](docs/COAUTHOR_en.md) ([中文](docs/COAUTHOR_zh.md)): show actual rendered drafts to the author and wait for review. Only explicit author sign-off can mark an export final.

- **Default: the full workflow.** Start at Step 1 (Step 0 once per project). Ask for the core message, the reader and a sketch before drawing. Stop at every author step; the three gates (structure, data, version) and the sign-off wait for the person's reply.
- **Quick draft, only when asked** ("快速出一版", "just a draft"): start from the closest script in `recipes/`, lay it out with the `zoyaplot` components, and say in the reply which author confirmations were skipped. A quick draft is labelled a draft.
- Read the reference under `skills/zoyaplot-figure/references/` that matches the figure type; `recipes.md` lists the components and recipes.
- Draw on the millimetre canvas `zoyaplot.Fig`; `save()` prints a text check, and `python scripts/check.py figure.svg figure.pdf` checks sizes, colours and fonts. Use the default big-type, compact `zoya-screen` profile unless the author opts into a print style. Compare old and new renders at the same 600/660/800 px widths; never alter data, axes or colour scales merely to fit.
- Figure text is English unless the person asks otherwise. Never invent patient images or measured values; label constructed content as constructed.
