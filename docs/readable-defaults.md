# 版面尺寸与预览 · Manuscript layout and preview widths

[图表实例](GALLERY.md) · [中文工具参考](TOOLS_zh.md) · [English reference](TOOLS_en.md)

`Fig()` 从 160 × 52 mm 的单幅图开始。多面板图用 `Fig(160, height)` 指定整体高度。按实际测量任务决定共享坐标、窗口大小和读图次序。以下参数属于项目样式，投稿时请核对实际模板。

| Purpose | Body / panel label | How to select |
|---|---|---|
| [Manuscript](../profiles/v107/tokens.json) | 7.72 / 10.05 pt | Use `Fig()` without an environment override |
| [Screen or projection](../profiles/zoya-screen/tokens.json) | 9.4 / 12 pt | `ZOYAPLOT_PROFILE=zoya-screen` |
| Reproduce older figures | [Print](../profiles/zoya-paper/tokens.json) or [paper](../profiles/paper/tokens.json) | `ZOYAPLOT_PROFILE=zoya-paper` or `ZOYAPLOT_PROFILE=paper` |

For scripts that accept `--profile`, that option takes precedence over `ZOYAPLOT_PROFILE`. Use `none` for the original base tokens, `personal` for a saved local profile or a directory containing `tokens.json`. Use the same settings when drawing and checking. The gallery uses the manuscript profile explicitly for reproducibility. Individual teaching examples can select their own settings.

`Fig.preview_report()` estimates nominal type size at 600, 660 and 800 px. At 160 mm, a 7 pt label spans about 9.26, 10.19 and 12.35 nominal pixels respectively. Inspect the actual image and the PDF at its intended width. Shrinking the whole page to one column also shrinks the labels. Reflow the panels when needed.

Run `python scripts/build.py` with `ZOYAPLOT_PROFILE` unset to refresh the Matplotlib, draw.io and Inkscape assets and the portable skill's profile. Legacy styles read `zoya-base.mplstyle`. Reinstall the Python package to update the assets available outside the checkout.
