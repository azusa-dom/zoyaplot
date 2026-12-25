# 构件库与 recipe

多面板数据图和代码生成的流程图不从空白写起。先在下表找版式最接近的 recipe，复制到本图的 `source/`，只替换标着 `DATA` 的数据块和文字，版面数字保留，再按需要调整。

| recipe | 版式 | 用到的构件 |
|---|---|---|
| `recipes/image_tiles_and_scale.py` | 同视野图像块 + 原生像素放大 + 线剖面；同一场在多个尺度下的叠加图 + 两张汇总曲线 | `Fig.img` `label` `scale_bar` `box` `frame` `contour` `overlay` `head_scale` `span` `tag` `key` |
| `recipes/flowchart_strain.py` | 状态条下的编号节点流程 + 每步的约束与未定项；构造几何与示意曲线；证据点阵 + 方法对照表 | `cols` `node` `link` `band` `cell` `dot_matrix` `text_table` `span` |
| `recipes/small_multiples_and_table.py` | 一个场的剖面、时空图、时间曲线；每列一个 case 的小多图 + 对齐的指标表 | `Fig.ax` `dot` `span` `tag` `head_scale` `metric_table` |

三份 recipe 的内容都是构造的，图上标了 *illustrative*；换成真实数据后把这个标注改成数据来源。

## 构件

`from zoyaplot import *` 后可用：

- **画布** `Fig(w, h)`：毫米坐标，y 从上往下。`ax(x, y, w, h)` 放坐标轴；`t(x, y, text)` 放文字；`head(y, letter, title, right=)` 画面板头；`rule(y)` 画面板分隔线；`head_scale(y, cmap, lo, hi, label)` 把色标放进面板头；`img(...)` 放图像块；`save(name)` 导出 PDF/SVG/PNG 并打印文字检查。
- **图像块** `label`（描边标签）、`scale_bar`、`frame`、`box`（放大区域框）、`contour`、`ring_mask`、`overlay`（灰度图上叠加着色场）。
- **曲线标注** `span`（双向箭头，标宽度/幅度/延迟）、`dot`、`tag`（直接标注，替代图例，可带引线）、`key`（手工图例）。
- **指标表** `metric_table`：与上方小多图列对齐的文字表，强调格用强调色，其余按行内幅度套令牌浅色。
- **流程图**（`zoyaplot/flow.py`）`cols`（等宽列）、`node`（带编号的圆角节点，返回带 `l r t b` 边中点锚点的 `Box`）、`link`（锚点之间的箭头，`via` 走折线）、`band`（阶段条）、`cell`（令牌浅色格）、`gate`（关卡菱形）、`dot_matrix`（行标签 × 列的实心/空心点阵）、`text_table`（文字表）。节点里每行文字控制在节点宽度以内，放不下就拆成下方的矩阵行。
- **主题** `K NAVY RED TEAL GREY PALE FS`、`TH.cmap('seq' | 'div')`（seq 白→蓝，反向主动用 `seq_r`）、`TH.size`。

`save()` 打印的文字检查覆盖三类问题：小于最小字号、超出画布、文字互相重叠。`0 issues` 只说明这三类没有命中；数值、配色语义和整体观感仍要打开 PNG 看。

## 个人 profile

默认 `v107`，`zoya-screen` 为可选大字版。用 `$ZOYAPLOT_PROFILE` 选择仓库预设或一个目录；`personal` 才读取本机 `~/.zoyaplot/profile/`，`none` 是早期基础令牌。profile 目录里放一份 `tokens.json`，只写要覆盖的键，其余沿用仓库默认值。它还可以设：

- `base_style: false`，不加载 `dist/zoya.mplstyle`，从 Matplotlib 默认值起；
- `rc`，最后应用的 rcParams；
- `color.cmaps`，命名色图，值为 hex 列表或 `[位置, hex]` 列表。

同一份 recipe 因此可以出两种外观。`ZOYAPLOT_PROFILE=none` 保留早期投稿示例；新图默认 v107 紧凑排版。生成样式和检查时选择同一个 profile，如 `python scripts/build.py --profile paper --out /tmp/zoyaplot-paper-style` 与 `python scripts/check.py --profile paper figure.svg --panel-labels a,b`。把 profile 和软件版本一同记录；不要把本机私有配置或路径打入公开包。

仓库自带一份 `profiles/paper/`：作者论文图的风格，黑色文字、刻度朝内的闭合坐标框、9 / 7.4 / 6 pt 字号和 `ecc`、`displacement` 等命名色图。用 `ZOYAPLOT_PROFILE=paper python recipes/…` 套用；recipe 的版面数字按默认令牌调好，换 profile 后看一眼 `save()` 的文字检查再微调。

## 中文

图内文字默认英文。需要中文时直接写中文：主题会在 `tokens.type.family_cjk` 里找第一款已安装的字体（思源黑体 / Noto Sans CJK SC 优先，其次是系统的苹方、冬青黑体、微软雅黑、黑体）作为字形后备，西文和数字仍用 Arial。系统自带的 `.ttc` 中文字体在 Matplotlib 里通常只有常规字重，中文标题会保持常规粗细；需要粗体中文时安装 Noto Sans SC 的分字重字体文件。只用 `plt.style.use("dist/zoya.mplstyle")` 的脚本自己加一行 `plt.rcParams["font.family"] = ["sans-serif", "<已安装的中文字体>"]`。
