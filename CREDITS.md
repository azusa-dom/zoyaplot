# Credits and sources

| Resource | Used for | Reference |
|---|---|---|
| SciencePlots (J. D. Garrett) | Style layers in the panel and composite examples | https://github.com/garrettj403/SciencePlots |
| ggsci NPG palette (N. Xiao) | Candidate colours, inspired by *Nature Reviews Cancer* | https://search.r-project.org/CRAN/refmans/ggsci/html/pal_npg.html |
| Paul Tol, *Colour Schemes*, SRON/EPS/TN/09-002 | Colour-blind-safe candidate colours | https://sronpersonalpages.nl/~pault/data/colourschemes.pdf |
| Okabe & Ito, Color Universal Design; Wong B. (2011) *Nat Methods* 8:441 | Colour-blind reference | https://jfly.uni-koeln.de/color/ |
| Crameri F., Shephard G. E., Heron P. J. (2020) *Nat Commun* 11:5444 | Background on colour maps; optional external `cmcrameri`, not installed by default | https://pypi.org/project/cmcrameri/ |
| Rougier N. P., Droettboom M., Bourne P. E. (2014) Ten Simple Rules for Better Figures. *PLoS Comput Biol* 10:e1003833 | Critique checklist | https://doi.org/10.1371/journal.pcbi.1003833 |
| ChenLiu-1996/figures4papers (CC BY-NC 4.0) | Core palette provenance; see the [upstream licence](https://github.com/ChenLiu-1996/figures4papers/blob/main/LICENSE) | https://github.com/ChenLiu-1996/figures4papers |
| Anthropic skill-creator (Apache-2.0) | Tool used to create and test skills; not bundled | https://github.com/anthropics/skills |

## What a release needs to verify

The MIT licence covers the original zoyaplot code and workflow. It does not
relicense upstream material, fonts, datasets or figures. The palette inventory
(`palettes/sources.json` in Git, `zoyaplot/_assets/palettes/sources.json` in the wheel)
describes the core palette as derived from figures4papers. That project identifies
its licence as CC BY-NC 4.0. Review the provenance and intended use before
redistributing the palette. If permission is unclear, seek it or replace the
affected palette and regenerate the styles, examples and previews.

The inventory records an earlier source check (2026-12-12). Some candidate
values are explicitly labelled “recalled” or only partially checked. Verify those
entries against the original references before a release. A successful build
tests neither colour provenance nor accessibility.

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

## Optional Graphviz diagram backend

[Graphviz](https://graphviz.org/license/) supplies graph layout under the Eclipse Public License 2.0. The optional pinned [Viz.js JavaScript wrapper](https://github.com/mdaines/viz-js/blob/v3/LICENSE) is MIT; its Graphviz engine retains upstream terms. No optional executable, WASM bundle, clinical images or upstream icons are distributed with this project.
