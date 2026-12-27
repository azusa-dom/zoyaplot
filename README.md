# zoyaplot

[![tests](https://github.com/azusa-dom/zoyaplot/actions/workflows/tests.yml/badge.svg)](https://github.com/azusa-dom/zoyaplot/actions/workflows/tests.yml)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-0F4D92.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-5B6673.svg)](LICENSE)

中文 · [English](README.en.md) · [**交互主页**](https://azusa-dom.github.io/zoyaplot/)

**和 AI 一起做论文图表。尺寸按毫米排，数字逐组对回源表，每一版都由你看过再定稿。**

[![三维曲面同步旋转，随后拖动时间轴，观察四列误差图与剖面的联动](docs/assets/gallery/wave-demo.gif)](https://azusa-dom.github.io/zoyaplot/#wave-live)

这是用模拟数据做的一张论文图，160 mm 宽、六个面板。点动图可以[在浏览器里旋转曲面、拖动时间轴](https://azusa-dom.github.io/zoyaplot/#wave-live)，也可以直接从某个时相开始：[0%](https://azusa-dom.github.io/zoyaplot/#phase-0) · [20%](https://azusa-dom.github.io/zoyaplot/#phase-20) · [40%](https://azusa-dom.github.io/zoyaplot/#phase-40) · [60%](https://azusa-dom.github.io/zoyaplot/#phase-60) · [80%](https://azusa-dom.github.io/zoyaplot/#phase-80)。这张图的数据和代码见[样例 4](#ex-wave)。

<a id="toc"></a>

## 目录

从上往下读是一条完整的路：先看它检查什么，自己画一张，再让 AI 帮你改，投稿前逐项核对。赶时间就直接跳到需要的那一行。

| 部分 | 适合这样的你 | 直接跳到 |
|---|---|---|
| **[1　它替你盯住什么](#watch)** | 想先知道它有什么用 | [常见麻烦与对策](#troubles) · [核对脚本的真实输出](#output) |
| **[2　自己画第一张图](#draw)** | 会运行 Python | [三步出图](#quickstart) · [换成你的数据](#own-data) |
| **[3　让 AI 帮你改图](#with-ai)** | 手上有图或表要改 | [装进助手](#assistant) · [发出请求](#start) · [先看样张](#review) · [改稿对照](#compare) · [练习找错](#practice) |
| **[4　从草图到签收](#workflow)** | 图要放进论文 | [16 步协作](#steps) · [签收清单](#signoff) |
| **[5　图表样例](#gallery)** | 想找接近的图型照着改 | [影像与剖面](#ex-spatial) · [散点与误差](#ex-agreement) · [时间序列](#ex-temporal) · [三维曲面](#ex-wave) · [更多图型](#more) · [重做样例](#setup) |
| **[6　查阅](#reference)** | 遇到问题，或想看细节 | [常见问题](#faq) · [详细文档](#docs) · [仓库结构](#files) |

<a id="watch"></a>

## 1　它替你盯住什么

让 AI 出一张图只要几秒，确认它画对了却很费眼睛。zoyaplot 把能自动核对的部分交给脚本，把判断留给作者。

<a id="troubles"></a>

### 投稿前的常见麻烦

| 投稿前常见的麻烦 | zoyaplot 怎么处理 |
|---|---|
| 图缩进版面后，字小得看不清 | 画布直接用毫米。按 160 mm 排的图，导出就是 160 mm，图里的 7 pt 印出来就是 7 pt |
| 有一条记录分错了组，总数却对得上 | 逐组比较图中计数和源表，写明是哪个面板、哪一组错了 |
| 两张要对比的热图用了不同色标 | 比较单位、上下限、色图和归一化方式，不一致就报错 |
| 字号、线宽、字体不合要求 | 从导出的 SVG 和 PDF 里读出实际数值，逐项给出 PASS 或 FAIL |
| AI 改了几轮，面板或字段不见了 | 每轮另存一版，新旧两版同宽并排，合并前先说明会丢掉什么 |
| 编辑来信要求改一个标签 | 一次导出可编辑的 SVG、PDF 和 PNG，表格保留 LaTeX 源码 |

<a id="output"></a>

### 核对脚本的真实输出

仓库里的这份示例故意写错了两处：四条记录的总数没变，但有一条分错了组；两张热图一张用百分数，一张用小数。

```text
$ python -m zoyaplot.audit examples/audit/fail.json
FAIL         counts a: combined: source=0, plotted=1; segmental: source=1, plotted=0
FAIL         heatmaps strain: unit: b=%, c=fraction; vmin: b=-20, c=-0.2; vmax: b=10, c=0.1
Declared data only. Rendered figures and scientific validity require author review.
```

如果你已经在用 [SciencePlots](https://github.com/garrettj403/SciencePlots) 之类的样式包，可以接着用。zoyaplot 负责版面尺寸、数值核对和改稿记录。

[↑ 回到目录](#toc)　·　下一部分　[2　自己画第一张图](#draw)

<a id="draw"></a>

## 2　自己画第一张图

这一部分只用 Python，不需要 AI 助手。

<a id="quickstart"></a>

### 三步出第一张图

需要 Python 3.10 或更高版本。暂时不想装软件，可以先看[五分钟图解](docs/FIRST_FIGURE_zh.md)。

**第 1 步　安装**

```bash
git clone https://github.com/azusa-dom/zoyaplot.git
cd zoyaplot
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
```

Windows 用户把第四行换成 `.venv\Scripts\activate`。

**第 2 步　画一张示例图**

```bash
python examples/first_figure.py
```

终端会显示 `first_figure 160 x 52 mm, 16 texts, 0 issues`，意思是图幅 160 × 52 mm，检查了 16 处文字，没有发现过小、重叠或出界。打开 `examples/out/first_figure.png`，你会看到：

![横轴为时间、纵轴为信号的折线图，峰值直接标在曲线旁](docs/assets/examples/first_figure.png)

**第 3 步　检查导出的文件**

```bash
python scripts/check.py examples/out/first_figure.svg examples/out/first_figure.pdf --panel-labels a
```

每一行都是 `PASS` 就可以了。读取 PDF 字体需要 Poppler，macOS 上用 `brew install poppler` 安装；没装的话，把命令里的 PDF 去掉，先查 SVG。脚本检查的是图幅、字号、线宽、配色和字体嵌入，[检查范围](docs/CHECKS.md)里写了每一项的含义。

<a id="own-data"></a>

### 换成你自己的数据

新建 `my_figure.py`，复制下面的代码，改掉两组数字和坐标轴名称：

```python
from zoyaplot import Fig

fig = Fig()                                  # 默认宽 160 mm，也可以写 Fig(90, 60)
fig.head(4.1, "a", "My first result")        # 面板字母和标题
ax = fig.content_ax()                        # 按边距放好一个坐标轴
ax.plot([0, 1, 2, 3], [1.2, 1.9, 3.1, 2.8], marker="o")
ax.set(xlabel="Time (s)", ylabel="Signal (a.u.)")
fig.save("my_figure", out="out")             # 同时写出 SVG、PDF 和 PNG
```

运行 `python my_figure.py`，结果在 `out/` 里。`ax` 就是普通的 Matplotlib 坐标轴，你熟悉的画法都能用。多面板、热图和流程图的写法见[更多图型](#more)。

[↑ 回到目录](#toc)　·　下一部分　[3　让 AI 帮你改图](#with-ai)

<a id="with-ai"></a>

## 3　让 AI 帮你改图

图和表都适用。从安装开始，到你能自己看出一处错误为止。

<a id="assistant"></a>

### 装进 Codex 或 Claude Code

**Codex**　将仓库克隆到本地，打开根目录，让助手读取其中的 `AGENTS.md`。制图与制表技能都在仓库里。

**Claude Code**　在 Claude Code 中依次运行以下命令，再发送下一节的请求。

```text
/plugin marketplace add azusa-dom/zoyaplot
/plugin install zoyaplot@zoyaplot
```

安装 Python 包和安装助手技能是两个独立步骤。

<a id="start"></a>

### 用自己的材料开始

先按[上一节](#assistant)把 zoyaplot 装进助手。把下面方括号里的内容换成你的材料，删掉不适用的行，再发给能访问这些文件的助手。也可以在[交互版](https://azusa-dom.github.io/zoyaplot/#request)填写路径、选择图或表，直接复制生成的请求。

```text
请用 zoyaplot 帮我修改 [这里填写图号、表号或名称]。
正文和图表注释在 [这里输入你的手稿路径]。
源数据和变量说明在 [这里输入你的数据路径]。
原稿和批注在 [这里输入你的原图、原表或批注路径]。
我希望读者重点比较 [这里写下希望读者比较的内容]。

先核对各面板和各列的数据来源，把有疑问的地方列出来，等我确认。
按论文实际栏宽试排代表性面板、表头和前几行，给我看样张。
保留原始数据、全部面板和字段。若有重复，先说明合并会丢失什么。
每轮另存修改稿，和原稿同宽展示，等我回复后再继续。由我确认最终版本。
```

新做图表时，把“修改”换成“制作”，用手绘草图代替原稿。文件已经附在对话里时，直接写附件名。想先练练手，可以在本页[练习核对数据](#practice)，无需安装 Python。

<a id="review"></a>

### 先看一版样张

拿不准怎么排时，让助手用同一份数据试两种布局。例如，一版让同一方法的结果上下对齐，另一版把同一实验条件下的不同方法放在一起。看过实际大小的样张，再决定更方便比较的是哪一版。确认布局后还要核对填入数据的完整稿。

**一轮改稿对话　·　共用图例和标注样本量**

> **作者**　图里的 b、c 贴近一点，横轴对齐，图例能共用就共用。表里把样本量放到组名旁边。
>
> **AI**　我核对了图注。b 里蓝色表示方法 A，c 里蓝色表示对照组。合用图例会把两个含义混在一起。另外，表里同一组的两个指标，有效样本量不一样。
>
> **作者**　那就先保留两套图例，横轴对齐。把每个指标的有效样本量写在对应列里。新旧两版按相同栏宽排在一起给我看。

收到这条回复后，助手另存修改稿，展示同宽对照，等待作者选版。发现面板或列可能重复时，先说明各自提供了哪些信息、合并会丢失什么，由作者决定是否保留。批注、选版和定稿意见记录在 `CHECK.md` 中。

<a id="compare"></a>

### 看一次同宽改稿

作者的批注是“把同一时相的曲面、误差图和剖面上下对齐，我想沿着一列读到底。” 试着在两张图里找 20% 时相。初稿要从左上跳到右侧的 d 面板。改稿把误差图移到 c，沿第二列就能找到对应的剖面。

| 初稿 · 160 × 129 mm | 改稿 · 160 × 117 mm |
|:---:|:---:|
| ![初稿，平滑误差在中排右侧](docs/assets/gallery/wave-draft.png) | ![改稿，三个层次按时相对齐](docs/assets/gallery/wave.png) |

两版用的是同一份模拟数据。改稿让三行共用时相标注，少占 12 mm 高度，保留六个面板、相同的取样点和色限。

<a id="practice"></a>

### 用模拟数据练习找错

这张练习图故意把一条记录分错了组。先按右表逐行计数，再指出需要纠正的记录编号。每行只算一次，三个类别都要显示。

<table>
<tr><th>待核对的练习稿</th><th>记录编号</th><th>源数据分组</th></tr>
<tr><td rowspan="4" width="66%"><img src="docs/assets/practice/counts_challenge_660.png" alt="教学错误稿，依次显示 global 3、combined 1、segmental 0"></td><td>demo-01</td><td>global</td></tr>
<tr><td>demo-02</td><td>segmental</td></tr>
<tr><td>demo-03</td><td>global</td></tr>
<tr><td>demo-04</td><td>global</td></tr>
</table>

**核对答案与修改意见**

`demo-02` 属于 `segmental`，图中却把它计入了 `combined`。三组应为 **3、0、1**。错误稿的总数也是 4，单看总数会漏掉这个错误。请助手回到分组代码重新计算，并与源表逐组核对。下图是按源表重算的结果。

![重新分组后的计数图](docs/assets/examples/coauthor_counts_660.png)

[↑ 回到目录](#toc)　·　下一部分　[4　从草图到签收](#workflow)

<a id="workflow"></a>

## 4　从草图到签收

第 3 部分适合改一两处。图要放进论文时，按下面的步骤从头走一遍，最后逐项签收。

<a id="steps"></a>

### 完整协作步骤

每个项目先做一次样式确认。做图用 [zoyaplot-figure](skills/zoyaplot-figure/SKILL.md)，排表或压缩版面用 [compact-paper](skills/compact-paper/SKILL.md)。图表可以共用审核记录。只做表格时，用表头、分组和样例行代替面板草图。

| 步骤 | 负责方 | 可以直接使用的批注 |
|---|---|---|
| 0 确认样式 | 作者确认 | 先试排 [面板或表头与样例行]，按 [目标栏宽] 给我看，我确认风格后再继续。 |
| 1 说明比较目标 | 作者 | 我想让 [目标读者] 比较 [比较对象]。请对照正文列出你不确定的地方。 |
| 2 标注草图 | 作者 | 按我附上的草图整理阅读顺序和分组，先指出可能引起误读的地方。 |
| 3 选择素材 | 作者 | 材料在 [这里输入你的路径]。请标明各项来源并保留 [不可删改的内容]。 |
| 4 核对任务范围 | 作者确认 | 把尺寸、内容、素材版本和未决事项整理到 brief.md，等我确认。 |
| 5 搭建布局 | 助手 | 先按确认的内容给我看布局，我确认后再填入全量数据。 |
| 6 确认结构 | 作者确认 | 请按 [这里写下结构批注] 修订布局，给我看修改后的样张。 |
| 7 填入数据 | 助手 | 用已确认的数据生成完整稿，保留脚本和可编辑源文件。 |
| 8 核对数值 | 作者确认 | 逐项列出实际数值和对应的源文件、行列或计算步骤。 |
| 9 检查实际渲染 | 助手 | 打开最新渲染，按位置列出问题、原因和建议，先不要改动。 |
| 10 按批注修改 | 助手 | 只修改 [这里写下同意修改的地方]。另存新版本，其余内容保留。 |
| 11 选择版本 | 作者确认 | 把候选版本按相同宽度排在一起，并列出每版尚未解决的问题。 |
| 12 组装源文件 | 助手 | 将选中的版本组装为可编辑文件，再按论文实际栏宽导出。 |
| 13 手动精修 | 作者 | 我在 [文件名] 里手动调整了 [具体内容]，请保留这份文件并记录差异。 |
| 14 检查印刷与色觉 | 作者 | 打印和色觉检查结果为 [这里填写结果或未执行的原因]。请写入 CHECK.md。 |
| 15 运行技术检查 | 助手 | 运行适用的检查，逐项列出结果和未覆盖的内容。 |
| 16 核对图表注与签收 | 作者确认 | 请给出图表注、文件清单与最终预览。等我确认具体版本后再记录签收意见。 |

方法图要先明确输入、输出和参照量。图像面板要核对物理尺度和显示窗宽。热图要说明色限与中心，表格要先核对单位、分母、表头和表注。

<a id="signoff"></a>

### 审图与签收清单

把清单复制到项目的 `CHECK.md`，每个版本单独记录。未执行的检查请写明原因，定稿决定由作者填写。

- [ ] 已记录图表编号、版本、目标栏宽和用途。
- [ ] 已核对原文、图表注、源文件和变量定义，能区分实测与模拟内容。
- [ ] 已核对数值、单位、分母、区间、分组、零值和缺失处理。
- [ ] 已检查轴限、色标、图像比例和各组颜色、符号的含义。
- [ ] 已按实际尺寸对照新旧稿，确认没有遗漏面板、字段和引用。
- [ ] 已核对图像去标识与素材使用授权，记录未覆盖事项。
- [ ] 已保存可编辑源、导出文件、复现命令、手动修改和检查结果。

```text
版本 [填写图表编号和版本]    尚待核对 [填写未完成的项目]
作者 [姓名]    日期 [日期]    决定 [待审核 / 需修改 / 批准此版本]
```

[↑ 回到目录](#toc)　·　下一部分　[5　图表样例](#gallery)

<a id="gallery"></a>

## 5　图表样例

四组图表都由模拟数据生成，编号和合订 PDF 一致。

[四组图表合订 PDF](docs/assets/gallery/plates.pdf) · [可独立编译的 LaTeX 表格](docs/assets/gallery/gallery-tables.tex)

<a id="ex-spatial"></a>

### 样例 1　影像面板、局部剖面与分组曲线

左侧的图像和剖面共用取样位置，右侧按组对齐曲线。图像的物理比例、取样范围和色标可以在同一页核对。

[![环形模拟模型、位移场、角度剖面和分组时间曲线](docs/assets/gallery/spatial.png)](docs/assets/gallery/spatial.pdf)

**表 1 · 分组表头与多条件对照**

[![按特征宽度分组，分别列出取样宽度和位置变化下的数值](docs/assets/gallery/table-1.png)](docs/assets/gallery/gallery-tables.pdf)

[绘图脚本](examples/gallery/spatial.py) · [可编辑 SVG](docs/assets/gallery/spatial.svg) · [表格源码](examples/gallery/spatial.tex)

<a id="ex-agreement"></a>

### 样例 2　配对散点图、误差分布与区间图

每列对应一种方法，估计值和误差上下对齐。表中保留各分组和总体结果，便于查阅样本量、分位数和超出给定范围的计数。

[![配对散点、误差分布和按目标范围分层的均值与标准差](docs/assets/gallery/agreement.png)](docs/assets/gallery/agreement.pdf)

**表 2 · 分层结果、总体结果与分母**

[![分组和总体误差的九列表格](docs/assets/gallery/table-2.png)](docs/assets/gallery/gallery-tables.pdf#page=2)

[绘图脚本](examples/gallery/agreement.py) · [可编辑 SVG](docs/assets/gallery/agreement.svg) · [表格源码](examples/gallery/agreement.tex)

<a id="ex-temporal"></a>

### 样例 3　时间序列、误差热图与参数比较

每列的曲线与热图沿时间轴对齐。不同条件下的热图共用色标，三个汇总指标各自保留纵轴和单位。

[![时间序列、逐次试验误差热图和多参数性能曲线](docs/assets/gallery/temporal.png)](docs/assets/gallery/temporal.pdf)

**表 3 · 重复试验的均值、标准差与四分位数**

[![分噪声水平报告波形和峰值误差的八列表格](docs/assets/gallery/table-3.png)](docs/assets/gallery/gallery-tables.pdf#page=3)

[绘图脚本](examples/gallery/temporal.py) · [可编辑 SVG](docs/assets/gallery/temporal.svg) · [表格源码](examples/gallery/temporal.tex)

<a id="ex-wave"></a>

### 样例 4　三维形变与角向平滑误差

页首的动图就是这一张，宽 160 mm、高 117 mm。沿同一列从三维曲面读到误差图，再看虚线位置的剖面。右侧展示局部变化和不同平滑窗宽的频率响应。

[![保留四个时相和六个面板的论文原图](docs/assets/gallery/wave.png)](docs/assets/gallery/wave.pdf)

**跟着一个时相，从三维曲面读到表 4。** 打开[交互图](https://azusa-dom.github.io/zoyaplot/#wave-live)点“复位”，第二列就是 20% 时相。窗宽为 60° 时，面板 c 的均方根误差为 0.551 mm，论文原图按两位小数显示为 0.55 mm。把首列时相拖到 20%，同一个结果会移到第一列。每一列都比前一列晚 20 个百分点，走完一个周期后回到起点。

沿误差图中的虚线拖动，面板 d 会切换到所选角度的完整时间曲线。改变窗宽，面板 f 会标出对应的增益曲线。网页与 [Python 原图](examples/gallery/wave.py) 使用同一套数学模拟，可以和[论文原图](https://azusa-dom.github.io/zoyaplot/#wave-paper)对照着看。

[WebGL 渲染](docs/shell-renderer.js) · [交互计算](docs/shell-model.js) · [绘图代码](examples/gallery/wave.py) · [可编辑 SVG](docs/assets/gallery/wave.svg) · [剖面数据](docs/assets/gallery/profiles.csv) · [统计结果](docs/assets/gallery/wave.csv) · [表格源码](examples/gallery/wave.tex)

**表 4 · 四个时相、三种窗宽的十一列对照表**

[![按时相和窗宽列出网格误差、最大位移与谐波增益](docs/assets/gallery/table-4.png)](docs/assets/gallery/gallery-tables.pdf#page=4)

<a id="more"></a>

### 更多图型

| 方法与测量 | 图像与数据 |
|:--|:--|
| ![拟议验证设计中的测量、参照与组织定位](docs/assets/recipes/graphviz_framework_screen.png)<br>[拟议验证设计中的测量、参照与组织定位](docs/GRAPHVIZ.md) | ![按已知像素间距校准图像比例](docs/assets/examples/geometry_comparison.png)<br>[按已知像素间距校准图像比例](examples/geometry_comparison.py) |
| ![心肌应变测量示意流程](docs/assets/recipes/flowchart_strain.png)<br>[心肌应变测量示意流程](recipes/flowchart_strain.py) | ![构造图像块与共享色标](docs/assets/recipes/image_tiles_and_scale.png)<br>[构造图像块与共享色标](recipes/image_tiles_and_scale.py) |
| ![两个构造信号具有相同的 RMSE](docs/assets/examples/compact_paper.png)<br>[两个构造信号具有相同的 RMSE](docs/COMPACT_PAPER.md) | ![小多图与对齐的指标表](docs/assets/recipes/small_multiples_and_table.png)<br>[小多图与对齐的指标表](recipes/small_multiples_and_table.py) |

<a id="setup"></a>

### 在本地重做全部样例

先完成[三步出第一张图](#quickstart)的安装，再运行：

```bash
python -m examples.gallery
```

图表和数据保存在 `examples/out/gallery/`。再次运行时用 `--out` 指定新目录。加 `--tables` 可编译表格和图表合订 PDF，需安装 Tectonic 和 Poppler。

[↑ 回到目录](#toc)　·　下一部分　[6　查阅](#reference)

<a id="reference"></a>

## 6　查阅

<a id="faq"></a>

### 常见问题

**终端里出现 `findfont: Failed to find font weight ... Noto Sans SC`。**
图里只有英文时可以忽略。要在图中排中文，请安装带有常规和粗体两种字重文件的思源黑体或 Noto Sans SC。

**字还是偏小，想要更大的版本。**
在命令前加上 `ZOYAPLOT_PROFILE=zoya-screen`，例如 `ZOYAPLOT_PROFILE=zoya-screen python examples/first_figure.py`。同一张图会换成适合屏幕和幻灯片的大字版。检查时也带上 `--profile zoya-screen`。

**期刊要求单栏 90 mm。**
写 `Fig(90, 60)`，两个数字依次是宽和高，单位毫米。

**检查结果里有 `NOT_CHECKED`。**
脚本读不懂那一处的写法，需要你亲眼核对。把结果记进 `CHECK.md` 即可。

**我只想让 AI 快速出一版草稿。**
直接告诉它“快速出一版”。它会从最接近的样例改起，标明这是草稿，并列出跳过了哪些确认步骤。

<a id="docs"></a>

### 详细文档

| 你想… | 看这里 |
|---|---|
| 不装软件，先看懂一次改图 | [五分钟图解](docs/FIRST_FIGURE_zh.md) |
| 亲手改对一张故意画错的图 | [全流程练习](docs/PRACTICE_zh.md) |
| 了解每一步怎么批注、怎么签收 | [作者操作手册](docs/GUIDE_zh.md) |
| 照着做一张统计图或框架图 | [操作参考](docs/COAUTHOR_zh.md) |
| 安装技能，做表格和紧凑版面 | [技能安装](docs/COMPACT_PAPER.md) |
| 切换样式，查命令 | [安装与工具参考](docs/TOOLS_zh.md) |
| 画有箭头的框架图 | [Graphviz 示意图](docs/GRAPHVIZ.md) |
| 核对计数与色标 | [图中数据核对](docs/scientific-audit.md) |
| 看懂 SVG 和 PDF 的检查结果 | [自动检查](docs/CHECKS.md) |
| 查样例用的公式和数值 | [模拟数据与复现说明](docs/GALLERY.md) |
| 解决安装和导出的报错 | [操作参考里的常见问题](docs/COAUTHOR_zh.md#troubleshoot) |

<a id="files"></a>

### 仓库里有什么

| 位置 | 内容 |
|---|---|
| [`zoyaplot/`](zoyaplot) | Python 包：毫米画布、流程图组件、计数与色标核对 |
| [`skills/`](skills) | 给 Codex 和 Claude Code 用的制图、制表技能 |
| [`examples/`](examples) · [`recipes/`](recipes) | 可以直接改数据的绘图脚本 |
| [`scripts/check.py`](scripts/check.py) | SVG 和 PDF 检查 |
| [`profiles/`](profiles) · [`tokens/`](tokens) | 字号、线宽和配色设置 |
| [`dist/`](dist) | Matplotlib 样式文件、draw.io 图形库、调色板 |
| [`docs/`](docs) | 教程、练习和交互主页的源码 |

用着不顺手，或者想要新的图型，欢迎开 [issue](https://github.com/azusa-dom/zoyaplot/issues)，附上草图或图片会更快说清楚。

原创代码和工作流采用 [MIT 许可](LICENSE)。第三方素材的来源与使用范围见 [CREDITS](CREDITS.md)。

[↑ 回到目录](#toc)
