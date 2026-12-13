# 构件库与 recipe

多面板数据图不从空白写起。先在下表找版式最接近的 recipe，复制到本图的 `source/`，只替换标着 `DATA` 的数据块和文字，版面数字保留，再按需要调整。

| recipe | 版式 | 用到的构件 |
|---|---|---|
| `recipes/image_tiles_and_scale.py` | 同视野图像块 + 原生像素放大 + 线剖面；同一场在多个尺度下的叠加图 + 两张汇总曲线 | `Fig.img` `label` `scale_bar` `box` `frame` `contour` `overlay` `head_scale` `span` `tag` `key` |
| `recipes/small_multiples_and_table.py` | 一个场的剖面、时空图、时间曲线；每列一个 case 的小多图 + 对齐的指标表 | `Fig.ax` `dot` `span` `tag` `head_scale` `metric_table` |

两份 recipe 的数据都是构造的，图上标了 *illustrative*；换成真实数据后把这个标注改成数据来源。

## 构件

`from zoyaplot import *` 后可用：

- **画布** `Fig(w, h)`：毫米坐标，y 从上往下。`ax(x, y, w, h)` 放坐标轴；`t(x, y, text)` 放文字；`head(y, letter, title, right=)` 画面板头；`rule(y)` 画面板分隔线；`head_scale(y, cmap, lo, hi, label)` 把色标放进面板头；`img(...)` 放图像块；`save(name)` 导出 PDF/SVG/PNG 并打印文字检查。
- **图像块** `label`（描边标签）、`scale_bar`、`frame`、`box`（放大区域框）、`contour`、`ring_mask`、`overlay`（灰度图上叠加着色场）。
- **曲线标注** `span`（双向箭头，标宽度/幅度/延迟）、`dot`、`tag`（直接标注，替代图例，可带引线）、`key`（手工图例）。
- **指标表** `metric_table`：与上方小多图列对齐的文字表，强调格用强调色，其余按行内幅度套令牌浅色。
- **主题** `K NAVY RED TEAL GREY PALE FS`、`TH.cmap('seq' | 'div')`、`TH.size`。

`save()` 打印的文字检查覆盖三类问题：小于最小字号、超出画布、文字互相重叠。`0 issues` 只说明这三类没有命中；数值、配色语义和整体观感仍要打开 PNG 看。

## 个人 profile

主题按这个顺序找配置：`$ZOYAPLOT_PROFILE` → `~/.zoyaplot/profile/` → 仓库自带的 `tokens/zoya_tokens.json`。profile 目录里放一份 `tokens.json`，只写要覆盖的键，其余沿用仓库默认值。它还可以设：

- `base_style: false`，不加载 `dist/zoya.mplstyle`，从 Matplotlib 默认值起；
- `rc`，最后应用的 rcParams；
- `color.cmaps`，命名色图，值为 hex 列表或 `[位置, hex]` 列表。

同一份 recipe 因此可以出两种外观。`ZOYAPLOT_PROFILE=none` 强制使用仓库默认值。`scripts/check.py` 的颜色白名单按仓库 tokens 判定，套用个人 profile 的图需要用自己的白名单另行核对。
