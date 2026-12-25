# zoyaplot

**和 AI 一起制作、审阅和修改论文图表**

作者决定图表要表达什么、哪些数据可以比较，以及最终采用哪种版式。AI 根据原文、数据和草图制作样稿，按批注修改，保留每一版的源文件。**内容和风格都需要作者看过实际图表后确认。**

[English](README.en.md) · [开始使用](#start) · [逐轮审核](#review) · [图表样例](#gallery) · [安装与复现](#setup) · [在线指南](https://azusa-dom.github.io/zoyaplot/)

<a id="start"></a>

## 开始使用

[克隆或下载仓库](https://github.com/azusa-dom/zoyaplot)后，用 Codex 打开项目目录，或在 Claude Code 中[安装插件](docs/COMPACT_PAPER.md#claude-code)。准备好论文中引用这张图或表的段落、数据及说明。如果是改稿，附上原图、原表和可编辑源文件。可以用手绘草图说明布局，也可以在已有图上直接圈出要改的位置。

新做图表时，先说明最想让读者看到的比较，再和助手商量怎么排。下面以修改已有图表为例，文件名和图表编号可替换成自己的。

```text
用 zoyaplot 帮我修改图 3 和表 2。正文在 results.tex，数据在 results.csv。
先读正文和图表注释，列出各面板、各列对应的数据，以及你不确定的地方。
按我在原稿上的批注，先试排两个面板，表格先排表头和前几行。等我看过样张再排整版。
保留原始数据和全部面板。每轮都给我看实际修改结果，等我回复后再继续。
```

只做图时可用 [zoyaplot-figure](skills/zoyaplot-figure/SKILL.md)。处理表格或需要紧凑排版时用 [compact-paper](skills/compact-paper/SKILL.md)。同一篇稿件可以配合使用两个技能，已经确认过的要求沿用即可。

<a id="review"></a>

## 从草稿到定稿

第一次合作时，先选一张有代表性的图或几行表格，按论文实际栏宽试排。拿不准怎样排，可以让 AI 用同一份数据试两种方案，例如按方法分列和按实验条件分列，放在一起看。把你希望保留的细节说清楚，例如同一组方法在全文使用相同的点形和线型，表里把单位放在列头。样张确认后，其他图表沿用这套风格，布局仍由各自的内容决定。

| 阶段 | AI 交给你的材料 | 由你确认 |
|---|---|---|
| 明确内容 | 正文与图表对应的段落、数据来源、待核对的定义 | 读者要比较的对象、分析单位、主要结果和证据边界 |
| 确定风格 | 实际栏宽下的字体、线型、颜色、表头和样例行 | 字号是否清楚，重点是否突出，哪些规则应用到全文 |
| 确认布局 | 面板草图、行列分组、图例和脚注位置 | 阅读顺序、相邻比较、需要保留的面板与字段 |
| 核对数据 | 渲染后的初稿、图中数值和表格单元格与源数据的对照 | 分母、单位、坐标范围、色限、区间定义和缺失值 |
| 选择版本 | 同宽的新旧稿、逐项修改记录和未解决的问题 | 接受哪一版、哪些局部要改、哪些内容不许再动 |
| 确认定稿 | 最终尺寸的 PDF、图注与表注、可编辑源文件、复现命令和检查结果 | 科学含义、排版和交付文件均无误后，明确批准具体版本 |

每到需要你判断的地方，助手都应停下来等你回复。你可以直接在图上批注，也可以用自然语言回复。确认草图后，助手可以制作初稿。填入数据后，你还需要审阅完整图表。**只有你明确同意的版本才能定稿。**

### 一轮改稿示例

> **作者**　图里的 b、c 贴近一点，横轴对齐，图例能共用就共用。表里把样本量放到组名旁边。
>
> **AI**　我核对了图注。b 里蓝色表示方法 A，c 里蓝色表示对照组。合用图例会把两个含义混在一起。另外，表里同一组的两个指标，有效样本量不一样。
>
> **作者**　那就先保留两套图例，横轴对齐。把每个指标的有效样本量写在对应列里。新旧两版按相同栏宽排在一起给我看。

收到这条回复后，助手另存修改稿，展示同宽对照，等待作者选版。发现面板或列可能重复时，先说明各自提供了哪些信息、合并会丢失什么，由作者决定是否保留。批注、选版和定稿意见记录在 `CHECK.md` 中。

[看一次同宽改稿](docs/FIRST_FIGURE_zh.md) · [用模拟数据练习找错](docs/PRACTICE_zh.md) · [完整协作步骤](docs/GUIDE_zh.md) · [审图与签收清单](docs/COAUTHOR_zh.md#signoff)

<a id="gallery"></a>

## 图表样例

这三组示例使用模拟数据。选参考图时，可以直接告诉助手你喜欢哪一处排法。点击图表可以打开 PDF。表 2 展示完整的分层排版，表 1 和表 3 可按需展开。

### 影像面板、局部剖面与分组曲线

左侧的图像和剖面共用取样位置，右侧按组对齐曲线。图像的物理比例、取样范围和色标可以在同一页核对。

[![环形模拟模型、位移场、角度剖面和分组时间曲线](docs/assets/gallery/spatial.png)](docs/assets/gallery/spatial.pdf)

<details>
<summary>表 1 · 分组表头与多条件对照</summary>

[![按特征宽度分组，分别列出取样宽度和位置变化下的数值](docs/assets/gallery/table-1.png)](docs/assets/gallery/gallery-tables.pdf)

</details>

[绘图脚本](examples/gallery/spatial.py) · [可编辑 SVG](docs/assets/gallery/spatial.svg) · [表格源码](examples/gallery/spatial.tex)

### 配对散点图、误差分布与区间图

每列对应一种方法，估计值和误差上下对齐。表中保留各分组和总体结果，便于查阅样本量、分位数和超出给定范围的计数。

[![配对散点、误差分布和按目标范围分层的均值与标准差](docs/assets/gallery/agreement.png)](docs/assets/gallery/agreement.pdf)

**表 2 · 分层结果、总体结果与分母**

[![分组和总体误差的九列表格](docs/assets/gallery/table-2.png)](docs/assets/gallery/gallery-tables.pdf)

[绘图脚本](examples/gallery/agreement.py) · [可编辑 SVG](docs/assets/gallery/agreement.svg) · [表格源码](examples/gallery/agreement.tex)

### 时间序列、误差热图与参数比较

每列的曲线与热图沿时间轴对齐。不同条件下的热图共用色标，三个汇总指标各自保留纵轴和单位。

[![时间序列、逐次试验误差热图和多参数性能曲线](docs/assets/gallery/temporal.png)](docs/assets/gallery/temporal.pdf)

<details>
<summary>表 3 · 重复试验的均值、标准差与四分位数</summary>

[![分噪声水平报告波形和峰值误差的八列表格](docs/assets/gallery/table-3.png)](docs/assets/gallery/gallery-tables.pdf)

</details>

[绘图脚本](examples/gallery/temporal.py) · [可编辑 SVG](docs/assets/gallery/temporal.svg) · [表格源码](examples/gallery/temporal.tex)

[三组图表合订 PDF](docs/assets/gallery/plates.pdf) · [可独立编译的 LaTeX 表格](docs/assets/gallery/gallery-tables.tex) · [更多图型](docs/TOOLS_zh.md#图廊) · [方法图](docs/GRAPHVIZ.md)

<a id="setup"></a>

## 安装与复现

要在本地运行绘图脚本，请使用 Python 3.10 或更高版本。以下命令适用于 macOS 和 Linux。如果已经在仓库根目录，从创建虚拟环境开始。

```bash
git clone https://github.com/azusa-dom/zoyaplot.git
cd zoyaplot
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
python -m examples.gallery
```

图表和数据保存在 `examples/out/gallery/`。再次运行时用 `--out` 指定新目录。加 `--tables` 可编译表格和图表合订 PDF，需安装 Tectonic 和 Poppler。安装 Python 包和安装助手技能是两个独立步骤。

[技能安装](docs/COMPACT_PAPER.md) · [模拟数据与复现说明](docs/GALLERY.md) · [核对计数与色标](docs/scientific-audit.md) · [SVG 和 PDF 检查](docs/CHECKS.md) · [常见问题](docs/COAUTHOR_zh.md#troubleshoot)

原创代码和工作流采用 [MIT 许可](LICENSE)。第三方素材的来源与使用范围见 [CREDITS](CREDITS.md)。
