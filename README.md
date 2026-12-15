# zoyaplot

> Zoya 的科研作图工具包：一份设计令牌，贯穿 draw.io、Matplotlib 和 Inkscape，把科学内容做成可编辑、可追溯的论文图。

[图廊](#图廊) · [从哪里开始](#从哪里开始) · [三步启动](#三步启动) · [流程总览与十七步](#流程总览与十七步) · [本地安装与上手](#本地安装与上手) · [设计令牌与检查器](#设计令牌) · [常见问题](#常见问题)

在线阅读：[作图向导（网页版）](https://azusa-dom.github.io/zoyaplot/) · [中文操作手册](docs/GUIDE_zh.md) · [AI Skill 源码](skills/zoyaplot-figure/SKILL.md)

---

## 为什么做这个工具包

论文图最常见的问题往往不在“不会画”，而在三个地方：
- 同一篇论文里的图风格不一致，改一个颜色要在三个软件里各改一遍；
- AI 生成的图看起来像样，但箭头含义、数据来源或物理尺度经不起审稿人追问；
- 最后交出去的只是一张 PNG，半年后返修时已经找不到源文件和当时的数据版本。

**zoyaplot** 用三件东西应对这些问题——**你**决定这张图要讲什么、选哪些真实素材、采用哪一版；**AI** 负责搭骨架、写绘图代码、打开实际成图检查并整理交付文件：

1. **一份设计令牌**（`tokens/zoya_tokens.json`）：编译出 Matplotlib 样式、draw.io 形状库、Inkscape 模板和色板，改一处，三端同步。
2. **一条 Step 0 + 16 步的 AI 协作流程**（以 Skill 提供）：把科学判断留给作者，把重复劳动交给 AI，并在结构、数据、选版三处设置作者关卡。
3. **一个 SVG/PDF 自动检查器**：按令牌检查字号、线宽、颜色、字体嵌入和 panel 字母，并且如实报告它检查不了的东西。

它适合医学影像、方法学和定量分析类论文的方法框架图、数据图、组合热图与图像面板。它不负责替你做统计分析，不生成患者图像，也不保证图“达到某期刊水平”——好看的图最终取决于真实数据、清楚的信息和你在 Inkscape 里的最后精修。

---

## 图廊

下面五张示例图都使用构造数据，只演示版式与令牌，不是科研结果（组合热图在图内用小字标明了 *illustrative*）。

<p align="center">
  <img src="docs/assets/recipes/flowchart_strain.png" alt="流程图示例：从电影 CMR 图像到心肌应变。a 为六个编号节点，分属观察、推断、计算三段，下方列出每步的约束和未定项；b 为三个应变方向的构造几何、示意曲线和收缩期符号；c 为各项检查能支持的结论点阵和参考方法对照表" width="100%">
</p>

**流程图**（190 mm 宽）· `zoyaplot.flow` 的编号节点、阶段条、证据点阵和文字表；几何与曲线都是构造的，图头已标明。
复现命令：`python recipes/flowchart_strain.py`

<p align="center">
  <img src="docs/assets/recipes/image_tiles_and_scale.png" alt="密集多面板示例：成组的图像块带标签、比例尺、放大框和着色叠加，各面板共享表头里的色标" width="100%">
</p>

**图像块与共享色标**（190 mm 宽）· 毫米画布 `Fig` 加图像块标注构件，保存时自动检查小字、出界和文字重叠。
复现命令：`python recipes/image_tiles_and_scale.py`

<p align="center">
  <img src="docs/assets/recipes/small_multiples_and_table.png" alt="密集多面板示例：一排小多图曲线带直接标注和双向箭头，下方是按列对齐的指标表" width="100%">
</p>

**小多图与对齐的指标表**（190 mm 宽）· 曲线直接标注，指标表的列与上方面板逐列对齐。
复现命令：`python recipes/small_multiples_and_table.py`

<table>
<tr>
<td width="50%"><img src="docs/assets/examples/example.png" alt="两面板示例：Bland–Altman 图与分区 ICC 柱图"></td>
<td width="50%"><img src="docs/assets/examples/composite.png" alt="组合热图示例：病灶宽度 × 应变反差的检测率矩阵，右侧为每行样本数"></td>
</tr>
<tr>
<td><b>普通数据面板</b>（90 mm 宽）· Matplotlib + <code>zoya.mplstyle</code>。reference 灰、estimator 蓝、一致性界限用 error 红；panel 字母 8 pt 粗体小写。<br><code>python examples/example_panels.py</code></td>
<td><b>组合热图</b> · Marsilea 后端。矩阵、侧边样本数和色条共享行列与毫米间距，深色格子自动换白字。<br><code>python examples/example_composite.py</code></td>
</tr>
</table>

---

## 从哪里开始

| 你想做的事 | 入口 | 怎么动手 |
|---|---|---|
| 让 AI 助手一步步带着画一张图 | [三步启动](#三步启动) | 装技能 → 说一句话 → 每步回复 `pass` / `redo: …` |
| 自己写脚本画数据面板 | [本地安装与上手](#本地安装与上手) | `plt.style.use("dist/zoya.mplstyle")`，用毫米定画布 |
| 做密集的多面板大图 | [构件库与 recipe](#构件库与-recipe) | 从三份 recipe 里挑一份，换成自己的数据 |
| 用代码画流程图或总览图 | [构件库与 recipe](#构件库与-recipe) | 从 `recipes/flowchart_strain.py` 起稿，用 `zoyaplot.flow` |
| 套用作者论文图风格 / 自定义配色 | [recipes.md](skills/zoyaplot-figure/references/recipes.md) | 运行前加 `ZOYAPLOT_PROFILE=paper`，或在 `~/.zoyaplot/profile/tokens.json` 覆盖键 |
| 画方法框架图 | [按图型怎么走](#按图型怎么走) | draw.io 搭骨架，Inkscape 组装 |
| 检查一张已有的 SVG / PDF | [自动检查器](#自动检查器) | `python scripts/check.py figure.svg figure.pdf` |

---

## 三步启动

这三步和下面的十七步也有一份排好版的网页：[作图向导](https://azusa-dom.github.io/zoyaplot/)，内容相同。

<p align="center">
  <img src="docs/assets/start_steps.svg" alt="三步启动：1 装技能，在 Claude Code 里输入两行命令；2 说一句话，流程由技能负责；3 每步回复 pass、pass with notes 或 redo" width="100%">
</p>

### 1. 装技能

在 Claude Code 里输入这两行，只需一次：

```text
/plugin marketplace add azusa-dom/zoyaplot
/plugin install zoyaplot@zoyaplot
```

> 使用 Codex 或其他助手：让它在克隆下来的仓库目录里工作即可。根目录的 `AGENTS.md` 会让它按同一套流程走，同样一句话启动。

### 2. 说一句话

```text
用 zoyaplot-figure 做一张心肌应变的流程图。
```

就这一句。走哪些步骤、在哪里停下等你、这种图该读哪份参考，都写在技能里，助手会从 Step 1 开始问你核心信息和草图。

想说得更具体，可以顺手带上**图宽（90 / 140 / 190 mm）**、**读者要记住的一句话**、**已有草图或数据路径**（都是可选的）：

- *方法图*：`用 zoyaplot-figure 做一张 190 mm 的方法图。我提供论文和手绘草图，先核对训练与推理关系，再搭可编辑骨架。`
- *组合热图*：`把这张检测率矩阵做成带样本数注释的热图。保持病灶宽度顺序，所有面板共享色标，不重新计算统计分析。`
- *局部修改*：`修改现有 Figure 3，只调整 panel a 的箭头，保留 panel b 的数据、坐标轴和文字。`

如果只想先看个样子，换一种说法：

```text
用 zoyaplot-figure 快速出一版心肌应变的流程图。
```

助手会从最接近的 recipe 直接出一张草稿，并告诉你跳过了哪些需要你确认的步骤；满意再接回正式流程。

### 3. 每步回复

助手每做完一步会停下，按固定格式告诉你目标、已准备的文件、需要你做什么和完成标准。你只需用以下三种回复之一推进：

| 你回复 | 含义 |
|---|---|
| `pass` | 这一步通过，进入下一步 |
| `pass with notes: …` | 通过，同时记下要带到后面的修改 |
| `redo: …` | 这一步重做，写明哪里要改 |

已经给过的信息不会被重复追问。你的原话和日期记入 `CHECK.md` 并标为作者判断，AI 的产物标为 *model proposal*，两者不会混在一起。

---

## 流程总览与十七步

<p align="center">
  <img src="docs/assets/workflow.png" alt="zoyaplot 总览图。a：Step 0 + 16 的矩阵，列出每一步由作者还是 AI 动手、哪几步需要作者签字、使用的工具和留下的文件。b：按实际尺寸绘制的令牌颜色、字号、线宽和版面宽度，以及 build.py 编译出的文件。c：check.py 能判定的项目与留给作者验收的项目。" width="100%">
</p>

这张总览图用 zoyaplot 自己的毫米画布和令牌绘制（190 × 121 mm，源码 [`docs/assets/make_workflow.py`](docs/assets/make_workflow.py)），并通过了仓库自带的 `check.py`：
- **a**：Step 0 + 16 矩阵——每一步谁动手、哪几步要你签字（带编号的菱形是三道关卡）、用哪个工具、留下什么文件；
- **b**：按实际尺寸绘制的令牌颜色、字号和线宽，以及 `build.py` 编译出的文件；
- **c**：检查器能判定的项目与留给作者验收的项目。

### Step 0 + 16 速查表

| 阶段 | 步骤 | 谁来做 | 你需要提供 | 你会拿到 |
|---|---|---|---|---|
| **准备** | **0** 设计令牌 | 👤 作者确认 | 配色语义、打印样张反馈 | 冻结的 tokens 版本与 `dist/` |
| **定内容** | **1** 信息 | 👤 作者 | 一句核心信息、读者、各 panel 作用 | 方法图的科学关系待确认清单 |
| | **2** 草图 | 👤 作者 | 2–3 张手绘缩略布局 | 草图歧义说明，可选参考构图 |
| | **3** 素材 | 👤 作者 | 真实数据与图像、必须保留的元素 | 来源、版本与图像显示参数记录 |
| | **4** 需求单 | 🤖 → 👤 确认 | 一次确认 | `brief.md` |
| **搭骨架** | **5** 骨架 | 🤖 AI | — | 原生 draw.io 骨架与实尺 PDF |
| | **6** 关卡 ① 结构 | 👤 作者 | 圈改或直接改 `.drawio` | 已确认的结构 |
| **出数据** | **7** 面板 | 🤖 AI | — | 每个面板的脚本、SVG、PDF |
| | **8** 关卡 ② 数据 | 👤 作者 | 抽查结果 | 图面数值与源数据的对照表 |
| **审与改** | **9** 审图 | 🤖 AI | — | 对象级问题清单（本步不改图） |
| | **10** 局部修改 | 🤖 AI | — | 新版本与“已改 / 未改及原因” |
| | **11** 关卡 ③ 选版 | 👤 作者 | 选一版或指定组合 | 选版记录 |
| **精修交付** | **12** 组装 | 🤖 AI | — | `F*_assembled_vNN.svg` |
| | **13** 精修 | 👤 作者 | Inkscape 中手工调整 | `F*_final_manual.svg` |
| | **14** 纸面与色觉 | 👤 作者 | 100% 打印、灰度、色盲模拟结果 | 人工验收记录 |
| | **15** 自动检查 | 🤖 AI | — | 检查报告，失败与未覆盖项清单 |
| | **16** 图注与签收 | 🤖 → 👤 签收 | 逐句确认图注 | 图注草稿、全稿图总览、交付包 |

<details>
<summary><b>展开查看各阶段详细说明（Step 0 – 16）</b></summary>

#### 0 · 先确定这套图的共同语言
每个课题只做一次。AI 运行 `build.py` 和 `specimen.py`，你核对 reference / estimator / error 的颜色语义，打印样张看小字细线，并在 draw.io、Inkscape 里确认三端显示一致。要用热图的课题，同时检查连续色图和它的灰度表现。确认后冻结令牌，此后所有样式修改只在 tokens 里进行并升版本号，已完成的图保留它当时使用的令牌版本。

#### 1–4 · 把科学信息和素材准备好
这一阶段决定图讲什么，所以主要由你来做。你先用一句话说明读者看完要记住什么，并为每个 panel 说一句作用；如果是方法图，AI 会对照最新的正文和代码，列出“谁输入给谁、什么是预测、什么是参考、训练和推理是否一致”这类尚未确认的关系，由你裁定，AI 不会自己补模块。接着你画两三张缩略草图，不需要好看，只需要定下阅读顺序、主体和面积；AI 可以解释参考图的构图，但正式布局以你的草图为准。然后你挑选真实数据和图像，AI 记录来源和版本，MRI 面板还要记录病例、序列、时相、切片、方向、像素间距、裁剪、显示窗和插值方式，找不到的项写“未知”，不从截图猜。最后 AI 把这些合成一份 `brief.md`，只包含本图适用的部分，你一次确认。

#### 5–6 · 搭骨架，先审结构
AI 按你的草图和实际毫米尺寸，用令牌样式的原生 draw.io 对象搭骨架，每个对象有稳定 ID，每条连线都有明确的起点和终点，并逐条核对方向与分支。特征网格、时序堆叠这些组件只在有科学含义时使用，示意的格子数不能冒充真实维度。你在关卡 ① 审阅读顺序、视觉重心、面积比例和箭头含义；训练/推理分支或参考来源没有定论时，不能靠排版把它“补齐”。

#### 7–8 · 放入真实结果，核对数据
AI 按面板内容选择画法：普通曲线、散点、Bland–Altman 用 Matplotlib；需要热图和侧边统计共享行列时用 Marsilea；真实图像按第 3 步确认的显示政策处理。每个数据面板都保留脚本、数据版本、分析单位和随机种子，导出 SVG 与 PDF。AI 不会为了让差异看起来更明显而改变统计方法。在关卡 ② 中，AI 准备图面数值与源数据或正文的对照表，你抽查统计量、区间、配对关系、轴范围、缺失值和色标；图像面板再核对病例、时相和物理尺度。

#### 9–11 · 看实际成图，再局部修改
这一阶段的原则是“先看再改，只改该改的”。第 9 步 AI 打开最新的实际渲染，先在论文尺寸下看整体，再放大密集区逐条查线，按[版面与审美规则](skills/zoyaplot-figure/references/design-craft.md)的七条检查表列出“对象—问题—建议”，本步不动图。第 10 步只修改相关对象，另存新版本，重新导出并复查相邻元素有没有被挤坏，你已经认可的内容受保护。9 和 10 最多循环三轮，仍有问题就交给你判断，不把“轮数用完”当成通过。第 11 步 AI 把候选版本同尺寸并排展示，你选一版或指定组合。

#### 12–14 · 组装，然后由你精修
AI 把选定的骨架、数据面板和图像拼进 Inkscape 模板，按图层组织，保留活文字与对象 ID，并复查缩放后的真实字号、线宽和 panel 间距。随后你在 Inkscape 中依次检查对齐、2 mm 面板间距和 1 mm 外边距、术语与单位、箭头连接、配色和视觉层级，删掉不承载信息的装饰，另存为 `F*_final_manual.svg`；从这一刻起 AI 只评论这个文件，不再修改它。最后你按 100% 打印、灰度打印、做色盲模拟，并遮住图注检查是否还能读出第 1 步那句核心信息。

#### 15–16 · 检查、图注与签收
AI 对最终 SVG 和同版 PDF 运行检查器，逐项列出 `FAIL` 和 `NOT_CHECKED`；需要手调时回到第 13 步，再重做受影响的纸面检查。然后 AI 起草图注并生成全稿图总览，你逐句确认图注，核对跨图的颜色语义、字体、线宽、缩写和符号是否一致，在 `CHECK.md` 写下 `author approved + 日期`，再打包交付。

</details>

### 按图型怎么走

不同图型都在同一条主线上运行，只是按需加载对应的参考规则，不需要另开流程：

| 图型 | 重点步骤 | 工具与要点 | 参考规则 |
|---|---|---|---|
| **方法框架图**（网络结构、两阶段验证） | Step 1, 5, 6 | 先列清输入输出、训练/推理、冻结模块、参考与估计量再动手；Step 7–8 只核对适用的科学关系 | [method-diagrams.md](skills/zoyaplot-figure/references/method-diagrams.md) |
| **普通数据图**（曲线、散点、Bland–Altman、柱图） | Step 7, 8 | 直接使用 `zoya.mplstyle`，按规则控制层级和毫米间距 | [design-craft.md](skills/zoyaplot-figure/references/design-craft.md) |
| **组合热图**（检测率矩阵 + 样本数注释） | Step 7 | 改用 Marsilea；固定行列顺序、写明色标范围和中心，矩阵与版本存入 recipe JSON | [composite-panels.md](skills/zoyaplot-figure/references/composite-panels.md) |
| **医学图像面板**（MRI、分割、位移场、应变图） | Step 3, 8, 12 | 组图前核对物理尺度和显示条件，避免视觉一样大、实际尺度不同 | [image-panels.md](skills/zoyaplot-figure/references/image-panels.md) |
| **修改旧图** | Step 2, 9, 10 | 先说明哪些可换、哪些必须保留，再按对象 ID 精确修改 | [visual-review.md](skills/zoyaplot-figure/references/visual-review.md) |

---

## 本地安装与上手

### 1. 安装并生成样式文件

```bash
git clone https://github.com/azusa-dom/zoyaplot.git
cd zoyaplot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt          # matplotlib、SciencePlots、cmcrameri、pdfminer.six
python scripts/build.py                  # tokens → dist/
python scripts/specimen.py               # 生成 dist/specimen_A4.pdf 打印样张
```

- **可选依赖**：组合热图需加装 `pip install -r requirements-composite.txt`（Marsilea 0.8.x）；PDF 字体检查需要 Poppler 的 `pdffonts`（macOS：`brew install poppler`）。
- `build.py` 和 SVG 检查仅依赖 Python 标准库；依赖缺失时检查器会如实报 `NOT_CHECKED`，不会假装通过。

### 2. 跑通示例与回归测试

```bash
python examples/example_panels.py
python scripts/check.py examples/out/example.svg examples/out/example.pdf --panel-labels a,b
python -m unittest discover -s tests      # 30 项回归测试
```

正常时检查器输出全为 `PASS`，退出码为 `0`。

### 3. 在自己的脚本里使用样式

```python
import matplotlib.pyplot as plt
plt.style.use("dist/zoya.mplstyle")       # 字号、线宽、配色循环、字体都来自 tokens

fig, ax = plt.subplots(figsize=(90 / 25.4, 45 / 25.4))   # 用毫米定画布
...
fig.savefig("F2.svg")                      # 文字保持为可编辑文本
fig.savefig("F2.pdf")
```

连续色图在 `dist/colormaps.json` 中（白→蓝的 sequential、蓝→白→红的 diverging），`scripts/plot_support.py` 提供了读取它们并给 SVG 区域写入色图元数据的辅助函数，供检查器识别热图区域。

### 4. 配置 draw.io 与 Inkscape

- **draw.io**：`File → Open Library` 打开 `dist/zoya_drawio_library.xml`，形状库里的卡片、特征网格、时序堆叠和分支组件都已套好令牌样式。
- **Inkscape**：导入 `dist/zoya_palette.gpl` 色板；新建图时从 `dist/templates/zoya_{90,140,190}mm.svg` 起步（已分好背景、面板、文字、标注四层）。
- 首次使用时建议把 `dist/specimen_A4.pdf` 按 100% 打印，确认 5 pt 文字和 0.25 pt 线在纸上清晰可读，再冻结本课题的令牌。

### 构件库与 recipe

`zoyaplot/` 提供了一层可直接 import 的构件：毫米画布 `Fig`、图像块标注（标签、比例尺、放大框、着色叠加）、曲线标注（双向箭头、直接标注）、与小多图对齐的指标表，以及流程图构件 `zoyaplot/flow.py`（`node`、`link`、`band`、`dot_matrix`、`text_table`）。`recipes/` 里有三份完整多面板示例，复制后替换数据块即可起稿（成图见上方[图廊](#图廊)）：

```bash
python recipes/image_tiles_and_scale.py
python recipes/small_multiples_and_table.py
python recipes/flowchart_strain.py
ZOYAPLOT_PROFILE=paper python recipes/small_multiples_and_table.py   # 套用仓库自带的论文图风格
```

- **中文字体**：图内写中文时，主题会自动挂载已安装的标准中文黑体（思源黑体优先，其次系统字体），西文仍保持 Arial。
- **个人覆盖配置**：想保留自己的配色、字号和 `rcParams` 而不改仓库，只需在 `~/.zoyaplot/profile/tokens.json` 里写要覆盖的键（完整构件清单和 profile 规则见 [recipes.md](skills/zoyaplot-figure/references/recipes.md)）。

---

## 设计令牌

| 维度 | 默认值 / 规则 |
|---|---|
| 角色色 | reference 灰 `#8C8C8C` · estimator 深蓝 `#0F4D92` · error 砖红 `#B64342`（全文同角色同色） |
| 其他核心色 | secondary `#3775BA` · soft `#E9A6A1` · teal `#42949E` · 正文与轴 `#333333` · 细线 `#BFBFBF` |
| 字体与字号 | Arial / Helvetica；panel 字母 8 pt 粗体小写，标题 7 pt、正文 6 pt、注释 5 pt |
| 线宽 | 数据 1.0 pt · 轴与框 0.5 pt · 最细 0.25 pt |
| 版面与间距 | 宽 90 / 140 / 190 mm，高 ≤170 mm；面板间距 2 mm、外边距 1 mm；间距档位 1 / 2 / 4 / 6 mm |
| 连续色图 | 白→蓝（sequential）、蓝→白→红（diverging），由角色色生成，缺失值用细线灰 |
| 禁用颜色 | 黄、橙黄、橄榄（色相 32°–80° 且饱和度 ≥0.2）；生成连续色图时同样校验 |

修改样式时只需编辑 `tokens/zoya_tokens.json`、升版本号，再运行 `python scripts/build.py`，自动重新编译 `dist/` 下的全部产物：

<details>
<summary><b>展开查看 <code>build.py</code> 生成的文件清单（7 项）</b></summary>

| 生成文件 | 用途 |
|---|---|
| `dist/zoya.mplstyle` | Matplotlib 样式 |
| `dist/zoya_drawio_library.xml` | draw.io 形状库 |
| `dist/templates/zoya_{90,140,190}mm.svg` | Inkscape 分层模板 |
| `dist/zoya_palette.gpl` | Inkscape / GIMP 色板 |
| `dist/colormaps.json` | 连续色图 |
| `dist/allowed_colors.json` | 检查器使用的离散颜色白名单 |
| `dist/palette_report.md` | 候选配色的来源、合并与剔除记录 |

</details>

> **说明**：连续色图的采样颜色不会混进离散白名单，只有声明为数据区域或色条的对象可以使用。默认色图是自定义 RGB 插值，不宣称感知均匀，也不保证灰度或色盲效果，需要在最终尺寸下验收。以上默认值仅代表 Zoya 的项目习惯，不代表任何期刊的官方规范，投稿前请核对目标刊物的当期要求。

---

## 版面与审美规则

令牌和检查器只保证“合规”，图是否好看取决于排版判断。[design-craft.md](skills/zoyaplot-figure/references/design-craft.md) 把这些判断写成了 AI 在第 5、7、9、12 步必须执行的五条核心规则：

1. **文字层级固定四档**（panel 字母 > 标题 > 轴标签 > 数值注释），同层同字号，不靠加粗换色制造层级；
2. **所有间距用毫米**而不是画布比例，否则改画布高度时色条和标题会整体漂移；
3. **附属元素贴着所属对象**，色条、标题、侧边图与主体共用对齐线；
4. **删除无信息元素**，去掉不承载信息的坐标轴、网格、边框和装饰；
5. **强调色只给一个对象**，示意数据用 5 pt 红色小字明确标明。

第 9 步审图时，AI 会按以下七问逐条回答“是 / 否 / 不适用”：
- [ ] 遮住图注能否一眼看出主角？
- [ ] 文字是否严格只有四档层级？
- [ ] 附属元素是否贴着所属对象且对齐？
- [ ] 面板内间隙是否统一、空白是否集中在边缘？
- [ ] 有没有可删的轴、框、网格和重复标注？
- [ ] 强调色是否只用在一个对象上？
- [ ] 缩到 90 mm 宽时 5 pt 文字是否仍可读？

---

## 自动检查器

```bash
python scripts/check.py figure.svg figure.pdf --panel-labels a,b
python scripts/check.py figure.svg --json > check.json
```

| 状态 | 含义 | 退出码 |
|---|---|---|
| `PASS` | 本次支持的静态检查通过 | 全部通过时 `0` |
| `FAIL` | 发现违反令牌或损坏的输入 | 有任一失败时 `1` |
| `NOT_CHECKED` | 结构、语法或依赖无法可靠检查 | 无失败但有未覆盖项时 `2` |

<details>
<summary><b>展开查看示例图的检查器实际输出</b></summary>

```text
examples/out/example.svg
PASS         width: 90.00 mm
PASS         height: 45.00 mm
PASS         colours: … fill=#0F4D92
PASS         SVG line widths: … minimum 0.5 pt
PASS         font sizes: … 6–6 pt
PASS         sans-serif family: … 'Arial'
PASS         panel labels: a, weight=700, 8 pt; b, weight=700, 8 pt
PASS         live text present: 45 text runs; not proof that all labels are editable
examples/out/example.pdf
PASS         PDF fonts embedded: …Arial-BoldMT, …ArialMT
PASS         PDF sans-serif family: font records only; inspect rendered glyphs
```

</details>

- **检查范围**：SVG 侧检查画布绝对尺寸与 `viewBox`，沿祖先的 `matrix / translate / scale / rotate / skew` 计算最终字号与线宽（非等比缩放取保守界限），识别 `#RGB`、`#RRGGBBAA`、`rgb()/rgba()` 与常见颜色名，处理父组样式继承和局部 `use` 引用，核对 panel 字母大小写/字号/粗细，并只在声明了色图元数据的区域内放行连续色图颜色；PDF 侧目前检查字体嵌入和字体族。复杂 CSS、`foreignObject`、`filter`、`mask` 等语法会报 `NOT_CHECKED`，不会用正则猜测通过。
- **边界说明**：退出码 `0` 只代表支持的静态检查通过，不代表图符合期刊要求，也不代表数据、科学关系或全部文字的可编辑性正确。重叠、裁边、标签语义和箭头含义仍需看图确认。完整边界见 [CHECKS.md](docs/CHECKS.md)。

---

## 目录结构与交付包

```text
zoyaplot/
├── tokens/zoya_tokens.json      # 样式唯一来源
├── scripts/
│   ├── build.py                 # tokens → dist/
│   ├── specimen.py              # A4 打印样张
│   ├── check.py                 # SVG / PDF 检查器
│   └── plot_support.py          # 色图与组合热图辅助
├── dist/                        # 生成的样式、形状库、模板、色板、色图
├── skills/zoyaplot-figure/
│   ├── SKILL.md                 # Step 0 + 16 步主流程
│   └── references/              # 方法图、组合面板、图像面板、视觉复查、版面规则
├── examples/                    # 普通面板与组合热图示例及输出
├── tests/test_check.py          # 检查器回归测试
└── docs/
    ├── GUIDE_zh.md              # 作者操作手册
    ├── CHECKS.md                # 检查范围与边界
    ├── MAKING_SKILLS.md         # 扩展约定
    └── assets/                  # README 流程图及其生成脚本
```

每张图的交付包结构如下，半年后返修时从 `source/` 和当时的 tokens 版本就能原样重建：

```text
F3_name/
├── brief.md, sketch.jpg
├── source/    .drawio、面板脚本、数据/图像来源与显示记录、tokens 版本
├── versions/  v01 … vNN
├── review/    关卡批注、实际渲染预览、问题与修改记录
├── final/     F3.svg、F3.pdf、F3.png (600 dpi)、F3_final_manual.svg
└── CHECK.md   自动检查、未覆盖项、纸面检查、溯源和签收
```

---

## 常见问题

<details>
<summary><b>为什么用 draw.io + Inkscape，不用 Figma 或 PowerPoint？</b></summary>

两者都直接读写 SVG，文字和对象保持可编辑，又能和 Matplotlib 的 SVG 输出无缝拼合；令牌可以编译成它们的原生形状库和模板。Figma 和 PPTX 需要额外的转换层，且不利于离线保存源文件。

</details>

<details>
<summary><b>能不能从 PNG 检查字号？</b></summary>

不能。字号和线宽必须从 SVG/PDF 及最终物理尺寸核对，PNG 只用于预览。

</details>

<details>
<summary><b>检查器报 <code>NOT_CHECKED</code> 怎么办？</b></summary>

它表示这一项脚本无法可靠判断，不是失败。在相应软件里打开核对，必要时导出原生 SVG 后重跑；人工处理的结果写进 `CHECK.md`，保留原始 `NOT_CHECKED`，不改写成 `PASS`。

</details>

<details>
<summary><b>只想用样式，不想走完 16 步？</b></summary>

可以。`dist/zoya.mplstyle`、draw.io 形状库、Inkscape 模板和检查器都能单独使用。16 步流程是给 AI 协作用的，简单的单面板图可以只走第 7、9、15 步。

</details>

<details>
<summary><b>组合热图示例报 Marsilea 未安装？</b></summary>

先运行 `pip install -r requirements-composite.txt`。Marsilea 是可选依赖，不装也不影响其他功能。

</details>

<details>
<summary><b>想改总览流程图？</b></summary>

编辑 `docs/assets/make_workflow.py` 后运行 `python docs/assets/make_workflow.py`，它从 tokens 读取配色并重新生成 `workflow.png`、`workflow.svg` 和 `workflow.pdf`，并在终端报告文字检查结果。

</details>

---

## 扩展与来源

新能力优先接进已有步骤：较长规则放进 `references/` 按需读取，新增绘图后端作为可选依赖。扩展约定见 [MAKING_SKILLS.md](docs/MAKING_SKILLS.md)。

0.2.0 版借鉴了 [academic-diagram-skill](https://github.com/plbbl/academic-diagram-skill)、[Marsilea](https://github.com/Marsilea-viz/marsilea)、[polish-sci-figures](https://github.com/zhoy0409-debug/polish-sci-figures)、[paper-figure-to-figma](https://github.com/sidiangongyuan/paper-figure-to-figma) 和 [LiveFigure](https://github.com/tsinghua-fib-lab/LiveFigure) 的部分设计方法；配色参考了 SciencePlots、ggsci NPG、Paul Tol、Okabe–Ito 和 Crameri 等来源。具体采用了什么、许可边界在哪里，见 [CREDITS.md](CREDITS.md)。本仓库没有打包这些项目的代码，也未收录其第三方论文插图。

代码和独立编写的工作流采用 [MIT License](LICENSE)。这是持续完善的个人工具，回归测试不等于跨软件全面验收或期刊认证，请保留科学判断与最终人工检查。

—— by Zoya
