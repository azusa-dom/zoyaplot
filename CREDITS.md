# Credits and sources

| Resource | Used for | Reference |
|---|---|---|
| SciencePlots (J. D. Garrett) | Base matplotlib style | https://github.com/garrettj403/SciencePlots |
| ggsci NPG palette (N. Xiao) | Candidate colours, inspired by *Nature Reviews Cancer* | https://search.r-project.org/CRAN/refmans/ggsci/html/pal_npg.html |
| Paul Tol, *Colour Schemes*, SRON/EPS/TN/09-002 | Colour-blind-safe candidate colours | https://sronpersonalpages.nl/~pault/data/colourschemes.pdf |
| Okabe & Ito, Color Universal Design; Wong B. (2011) *Nat Methods* 8:441 | Colour-blind reference | https://jfly.uni-koeln.de/color/ |
| Crameri F., Shephard G. E., Heron P. J. (2020) *Nat Commun* 11:5444 | Sequential / diverging colour maps via `cmcrameri` (MIT) | https://pypi.org/project/cmcrameri/ |
| Rougier N. P., Droettboom M., Bourne P. E. (2014) Ten Simple Rules for Better Figures. *PLoS Comput Biol* 10:e1003833 | Critique checklist | https://doi.org/10.1371/journal.pcbi.1003833 |
| ChenLiu-1996/figures4papers (CC BY-NC 4.0) | Inspiration for the restrained core palette (colour values only) | https://github.com/ChenLiu-1996/figures4papers |
| Anthropic skill-creator (Apache-2.0) | Tool used to create and test skills; not bundled | https://github.com/anthropics/skills |

Palette status in `palettes/sources.json`: "verified" values were checked against a source on 2026-12-12; "recalled" values should be re-checked against the original before a release.

## Workflow additions in 0.2.0

The following projects informed specific design choices. The new prose, SVG checker,
Zoya draw.io components and plotting adapter are independently implemented here;
these repositories' runners, prompts, code and reference images are not bundled.

| Project | What informed zoyaplot | Integration boundary |
|---|---|---|
| [plbbl/academic-diagram-skill](https://github.com/plbbl/academic-diagram-skill) | Scientific relationships, semantic shapes, tracing every connector and inspecting rendered output | Retains Zoya's author sketch, tokens and three-round limit. Its MIT license excludes third-party reference figures; no such images are redistributed. |
| [Marsilea-viz/marsilea](https://github.com/Marsilea-viz/marsilea) and [official skill](https://github.com/Marsilea-viz/marsilea-skill) | Aligned matrix/annotation composition | Optional external Python dependency (MIT); independently written example and token adapter. |
| [zhoy0409-debug/polish-sci-figures](https://github.com/zhoy0409-debug/polish-sci-figures) | Data-aware chart choice, calibration and image provenance | Adapts the workflow ideas to MRI; no Studio or duplicate-image detection engine is bundled. |
| [sidiangongyuan/paper-figure-to-figma](https://github.com/sidiangongyuan/paper-figure-to-figma) | Protected objects, stable IDs, uncertainty and whole/detail revision checks | Keeps draw.io/SVG/Inkscape; does not import its typography defaults or Figma/PPT automation. |
| [tsinghua-fib-lab/LiveFigure](https://github.com/tsinghua-fib-lab/LiveFigure) | Reusable drawing primitives and visual feedback | Conceptual inspiration only; no source copied and no license for code reuse assumed. |

Sources reviewed 2026-12-13. Upstream capabilities are not a guarantee of zoyaplot
behavior. See `docs/CHECKS.md` for the actual checker scope. The default continuous
maps are custom interpolations of Zoya token colours, not Crameri maps, and are not
claimed to be perceptually uniform. cmcrameri remains an available external dependency
for separately evaluated author-selected mappings; it is not the default heatmap path.
