# zoyaplot

[可视化作图向导 · 网页版](https://azusa-dom.github.io/zoyaplot/) · [English](README.en.md)

用 zoyaplot 把论文里的科学比较排清楚。**默认 v107**，统计图、框架图和矢量模板共用紧凑的毫米版式。配套的 **`$compact-paper`** 提供 v108 结构的可编辑黑白表格，按数据和研究问题逐图逐表排版。

[![构造示例。两种近似有相同的 RMSE，峰值大小和时刻却不同。曲线和黑白表格共用源数组。](docs/assets/examples/compact_paper.png)](docs/COMPACT_PAPER.md)

[安装紧凑图表技能](docs/COMPACT_PAPER.md) · [复现这张图和表](examples/compact_paper.py) · [LaTeX 表格样式](skills/compact-paper/assets/compact-tables.tex) · [切换到大字版](#styles)

**如果用 AI 作图，请把它当合作者，不要让它一次包办。** 你决定图要说明什么、数字靠不靠谱、哪里应该先被看到；AI 画初稿、按你的反馈改、复跑和检查。好看和正确都需要你亲眼确认。

- [三步启动](#start) · [先看改前改后](#before-after)
- [六轮实战：从读表到签收](#practice)
- [安装与运行](#setup) · [换成自己的数据](#your-data)
- [科研框架图](#framework) · [图廊](#gallery) · [样式与跨工具编辑](#styles)
- [同宽审图](#review) · [导出与验收](#signoff)
- [完整 Step 0–16](#workflow) · [常见问题](#troubleshoot)

<a id="start"></a>

## 三步启动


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


<a id="before-after"></a>

## 先看改前改后

两张图都是 **660 px 宽**、来自同一张合成表。改稿没有改数字、组序或坐标，只把标签放大、把上下空边收紧。实际审图时，请把两版放到同样宽再比较；只把预览放大，不算把字改大。

| 初稿：字小、画布偏高 | 改稿：字号够大、版式更紧 |
| --- | --- |
| ![初稿：三组计数相同，但字号较小，空边较多](docs/assets/examples/coauthor_counts_draft_660.png) | ![改稿：数据不变，标签字号更大，上下留白更少](docs/assets/examples/coauthor_counts_660.png) |

<a id="practice"></a>

## 六轮实战：从读表到签收

零基础先做这节。不用为了练习先安装软件：直接往下看图、读表、给反馈。**第 3 轮另有一张故意画错数据的图**，和上面只改版式的初稿不是同一张。参考答案也直接显示；想自己做，读到「参考答案」时先停一下。


### 开始前：拿好两样东西

1. [练习数据：records.csv](examples/audit/records.csv)（4 条合成记录，不涉及真实患者）。点开后用 GitHub 文件页右上角的下载图标。每一行代表一条记录，表头不算，三类名称是 `global`、`combined`、`segmental`。如果某一类没出现，也要画出来。
2. [版式参考：一张紧凑的曲线图](docs/assets/examples/first_figure_v107.png)。只参考它字好读、留白不多；别把里面的曲线、数字搬进作业。

**本次目标：** 做一张让人一眼能看懂三类各有多少条记录的柱图。顺序按上面，左边标“记录数”或 `Records`，从零开始。不要把计数改成百分比。

有能访问项目文件、能运行代码的 Codex 或 AI，就复制下面这段。在普通聊天里也能练：看本页的示例图，你负责读表、找错、下修改指令，助手只做提问和检查，不假装生成新文件。

```text
请当我的 zoyaplot 科研作图陪练。按这页做：
https://github.com/azusa-dom/zoyaplot#practice
用这里的合成 records.csv。先确认你能否读表、运行代码并生成文件。不能运行就走静态练习。
从第 1 轮开始，一次只问一件事（第一轮的三问也逐条问）。等我回答、确认后，再继续；不要提前给下方的参考答案。
第 2 轮先给草图，等我批注再画。第 3 轮给标明“故意含错”的真实初稿，不告诉我错在哪组。
我必须指出字号、密度、留白和一处数据错误，再请你动手。
修完给同宽前后图、逐组对账、PNG/SVG/PDF 和重跑记录，等我逐项核查并签收。
未得到我的明确同意只标“待签收”，不覆盖初稿；没有执行的检查如实标未运行。
```

<a id="round-1"></a>

### 第 1 轮｜你先当作者，答清三个问题

陪练逐条问你，每问一句都等你回答：**想让读者看懂什么？一行数据算什么？图给谁看？** 给自己的研究作图时，这三句比选颜色重要。

**停一下，自己写：** “我想比较 ___。一行算 ___。这图先给 ___ 看。” 再打开 CSV，数一下共有多少条、哪些组出现过。别先看答案。


**参考答案 · 第 1 轮**


我想比较三个报告类别的记录数。一行是一条记录、按 `record_id` 认，不把表头算进去；同一条记录只进一组。图先给合作者在屏幕上看。总数是四，还得逐组数。没有记录的组也保留。



### 第 2 轮｜先批草图，不急着画成品

让助手只交草图或文字排版，不要填柱高。你的任务是判断读者先看哪里，哪件事会误导。

```text
[一句描述比较对象的标题]             [合成示例]
  记录数 │ 在这里放三根柱，数字贴在柱端
         │
       0 └── global ── combined ── segmental
```

**停一下，回一句批注。** 比如“零组保留一个类别名和 0，横轴按原顺序；不要另加大图例。” 你至少要检查单位、零点、组序，得自己说“可以画初稿”。


**参考答案 · 草图检查清单**


三个类别排在一条轴上，比较的是记录数，柱从 0 起，不用颜色替代标签；数据数字写在柱旁边，不再复制一份成表。标题说画的是什么，不提前说“效果很好”之类的结论。



<a id="round-3"></a>

### 第 3 轮｜看实际初稿，自己找错

[打开 660 px 的故障初稿](docs/assets/practice/counts_challenge_660.png)。这张图是程序实际画出的**教学错误版本**，不能用于报告或发表。

![待检查的初稿。图面已标明 PRACTICE ONLY: CONTAINS AN ERROR。](docs/assets/practice/counts_challenge_660.png)

**先自己举证，不要往下读参考答案。** 左边开 CSV，右边看初稿，按下面格式给陪练发批注。字号、密度、留白是三件事：字能不能读、内容的位置是否合适、哪里空得没必要。

```text
字号：在 660 px 图里，我最难读的是 ___。
密度：标签和数字应该放在 ___，不用另外占一块地方。
留白：现在 ___ 方向太空，应该 ___，但不能裁掉坐标轴。
科学问题：初稿把 ___ 画成 ___；源表里 ___ 说明应该是 ___。
不可改：三组名称、顺序、记录数的单位和从 0 开始的轴。
```

**判断题：** 初稿三根柱加起来和 CSV 行数相同，能不能签过？如果不能，你能指出哪条记录支持你的判断吗？


**参考答案 · 错组定位**


不能。`demo-02` 的类别是 `segmental`，不是 `combined`。初稿把它错画在 `combined`，造成中间组 **多 1 条**、末组 **少 1 条**，所以总数仍是 4。正确的逐组计数是 **3 / 0 / 1**。

字小的具体对象是柱端数字和下方组名；把数字紧贴对应柱端，零值保留下来，不用另放大图例。图上方和下方那两大片外沿空白可以缩，但不能借裁轴改变原来的比较。



<a id="round-4"></a>

### 第 4 轮｜先修科学错误，再收版式

把第 3 轮的批注发给助手后，让它做两件事：

1. **回到源记录，修正分组映射，重新画柱。** 不要只把图上的两个数字对调，也不要手改通过报告。正确图要从 CSV 重新算柱高。
2. **只改你圈出的版式。** 数字和标签放大，减少上下空白；保留轴、组序与单位。初稿、改稿另存，发两个同样宽的 PNG。

**停一下：** 在两张图上分别读三组，检查它是不是把数据修对了，而不是只把字放大。用一句话解释“改完后为什么还能公平比较”。


**参考成品 · 同宽对照**


[故障初稿 PNG](docs/assets/practice/counts_challenge_660.png) · [改正后 PNG](docs/assets/examples/coauthor_counts_660.png)

![数据和布局修正后的示例。](docs/assets/examples/coauthor_counts_660.png)

两张都是 660 px 宽。改稿由 338 px 高降到 243 px；不是整体放大。柱顶数值现在为 3、0、1，组名、组序、单位和零起点不动；第 3 轮要求修正的错组是唯一的数据改动。

要对照能编辑与能提交的文件，可下载 [SVG](docs/assets/practice/counts_answer.svg) 或 [PDF](docs/assets/practice/counts_answer.pdf)。它们是参考答案，不要拿去冒充自己的练习产物。



<a id="round-5"></a>

### 第 5 轮｜对源表，核文件，再重跑

请陪练发一张逐组对照（源表多少、实际画多少），不要只汇报“共 4 条”。人工再确认 `demo-02` 属于哪组。自己打开三种文件：

- **PNG**：先看三组和坐标轴。等宽比较，确认大小和留白。
- **SVG**：用于继续改图。打开后确认文字没有变成方框、边没被切。
- **PDF**：用于交付。看是否和 PNG 同版；按实际用图宽度看字，不要仅靠无限放大。

问助手：**“你能用同一份 CSV 和脚本再出一次吗？发我运行命令、对照结果、文件名。不要覆盖已审核的版本。”** 需要让助手实际执行，而不是只把代码贴给你。重复运行可写入新目录，然后再审一遍得到的图。


**能运行代码的陪练：复现命令和检查结果**


先在[安装 Python 依赖](#setup)，再用下面的命令。不在同一个目录覆盖版本。第一个是一项**应当失败的练习**，不用拿它交稿。脚本会写出故障图，并且应报错分组、返回 1。运行它后另起一条命令画最终版。

```bash
ZOYAPLOT_PROFILE=zoya-screen ZOYAPLOT_OUT=examples/out/practice-draft python examples/coauthor_counts.py --practice-draft
ZOYAPLOT_PROFILE=zoya-screen ZOYAPLOT_OUT=examples/out/practice-final python examples/coauthor_counts.py
python scripts/preview_widths.py examples/out/practice-draft/coauthor_counts_practice_draft.png --out examples/out/practice-review
python scripts/preview_widths.py examples/out/practice-final/coauthor_counts.png --out examples/out/practice-review
python -m zoyaplot.audit examples/out/practice-final/coauthor_counts.audit.json
python scripts/check.py --profile zoya-screen examples/out/practice-final/coauthor_counts.svg examples/out/practice-final/coauthor_counts.pdf --panel-labels a
ZOYAPLOT_PROFILE=zoya-screen ZOYAPLOT_OUT=examples/out/practice-replay python examples/coauthor_counts.py
cmp examples/out/practice-final/coauthor_counts.audit.json examples/out/practice-replay/coauthor_counts.audit.json
```

初稿 `FAIL`：`combined: source=0, plotted=1`；`segmental: source=1, plotted=0`。最终版和重跑版的逐组核对应该通过，`cmp` 没有输出表示数据核对清单相同。它不会保证 PDF 元数据或像素逐字节一样。PDF 字体检查需 `pdffonts`，缺工具就记“未核”，不要写通过。仍要人打开最后的图片看。配色和字库不会让一个错误变成正确。

这份练习脚本只处理公开合成表；换成真数据要重新确认分母、分组和授权，别照抄画法。两张图的源脚本见 [coauthor_counts.py](examples/coauthor_counts.py)。



没有代码执行能力时，可以用上面的已生成参考文件核对并练习判断；请标记 **“静态练习通过，实际重跑未做”**，不要宣称自己生成、复跑了图。

### 第 6 轮｜你签收，AI 才能叫它终稿

自己写一句图注，交代这只是四条合成记录的分类计数，不是真实数据或研究结论。新建 `CHECK.md` 或把下面这段留在对话里，**最后一行由你来填**：

```text
练习版次 / 日期：
原表版本：records.csv（合成，仅练习）
科学问题：___；我用第 ___ 条记录核对。
版式改动：___；我在 ___ px 宽度看的。
PNG / SVG / PDF：我亲眼检查了 ___；未核的是 ___。
复跑：执行过 / 未执行；结果或未执行原因 ___。
我的决定：通过 / 退回（还要改 ___）。签名 ___。
```

如果还不能签，就说“退回，只改 ___；其他不动”。人没明确通过，图就是“待签收”。练完这轮，再用你自己的表重复同样的六步。[换成自己的数据](#your-data) · [做科研框架图](#framework)

<a id="setup"></a>

## 安装与运行

用 Python 3.10 或更高版本。以下命令适用于 macOS 和 Linux。已有源码时在仓库根目录从第三行开始。

```bash
git clone https://github.com/azusa-dom/zoyaplot.git
cd zoyaplot
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
python examples/first_figure.py
python scripts/check.py examples/out/first_figure.svg --panel-labels a
```

![v107 模拟信号图：峰值数字贴在曲线上，坐标文字可直接阅读。](docs/assets/examples/first_figure_v107.png)

打开 `examples/out/first_figure.png`。快速上手默认用 **160 × 52 mm** 的 v107 版式，旁边还有同名 SVG 和 PDF。[示例脚本](examples/first_figure.py)中，`Fig()` 和 `fig.content_ax()` 都从同一份默认配置读取画布与紧凑留边。脚本也导出 `first_figure.preview.json`，报告 600、660、800 px 下的名义字号和外沿。不想改原有排版时，`ZOYAPLOT_PROFILE=none` 仍可生成原 90 × 48 mm 的版本。

| 接下来想做什么 | 在项目根目录运行 |
|---|---|
| 跟着作者–AI 协作流程画一张统计图 | `python examples/coauthor_counts.py` · [完整步骤](#practice) |
| 按 600/660/800 px 看同一张图 | `python scripts/preview_widths.py examples/out/first_figure.png --out examples/out/review` |
| 对照 CSV 核对各组计数 | `python -m zoyaplot.audit examples/audit/pass.json` |
| 直接检查一张已有的图 | `python scripts/check.py figure.svg figure.pdf --panel-labels a,b` |

安装包提供绘图 API、内置样式和 `zoyaplot.audit`。`scripts/`、示例、AI 技能和设计模板随源码提供，请保留项目目录。PDF 字体检查另需 Poppler 的 `pdffonts`；只查 SVG 不需要它。

<a id="your-data"></a>

## 换成自己的数据

在本地用 AI 时先让它读 [仓库指引](AGENTS.md) 和 [作图 Skill](skills/zoyaplot-figure/SKILL.md)。安装 Python 包不会自动装 Skill；能读本地文件的助手可以直接读这两份。不用 AI 也能运行示例。

先写一句只包含一个主张的话。比如“这四条模拟记录多集中在 global 这一类”，别写“探索一下数据，画一张高级的图”。还没有结果的研究写“这张图说明应如何验证”，不要让方法图看起来像已经完成了实验。让助手先说清主张和比较规则，你纠正后再让它作图。

| 材料 | 你提供什么 | AI 可以做什么 | 必须由你决定什么 |
|---|---|---|---|
| 读者与场合 | 同行或跨学科；稿件栏宽或网页显示宽度；读者要记住的一句话 | 提议图型和面板次序 | 主图回答哪个问题，什么移到附图 |
| 源证据 | 允许访问的源表、数据字典及版本；图像来源、缩放和授权 | 对账、照批准的方法导出、找出歧义 | 原始记录是否可用；分组、排除和指标是否正确 |
| 比较计划 | 一行数据代表什么；是否配对、单位、分母、统计量、区间、缺失策略 | 建议这些如何映射到轴、图例、色标、误差线 | 是否能比较；哪些轴限/色标应共用；能下什么结论 |
| 构图参照 | 草图和一两张参考图，指出要学字号、分图密度、阅读顺序还是配色 | 分析参考的字号层级、列宽与间距，给出结构稿 | 哪些必须接近参考、哪些允许不同；素材是否可复用 |
| 禁止改动 | 例如“不重算统计，原轴和颜色语义保留，只动 panel b” | 列出“可动 / 不可动 / 需确认”，保留前后版本 | 任何改变科学含义的操作必须由你批准 |

拿不到的资料标“待核”。**AI 不得为让图完整而补造样本、P 值、误差线、医学影像、验证结果或出处；不得悄悄改分母、删异常值、截轴、换成对数、重新归一化或把不同单位画到同一色标。** 示意可用确定的合成数据，图面和图注都要标明。含隐私的原始材料只放在作者允许的受控工具和位置。

可以直接复制给助手：

```text
先读这个仓库的 AGENTS.md 和 skills/zoyaplot-figure/SKILL.md。用 zoyaplot-figure 帮我作图。第一轮不要画成品。
先用五行回答：主张、比较对象、每个面板的作用、证据来源、缺什么。
把必须由我决定的选项列清楚。我确认后再写可复现代码。
默认用 v107，请给同宽 600 / 660 / 800 px 预览和可编辑源码。
每次只改批准的对象，报告改了什么、没改什么、还没查什么。
不要为了排版改变源数据、组别、单位、坐标范围、色标或科学含义。
```

### 从练习图迁移到真实统计图

1. **先确认比较单位。** 一行是患者、时间点，还是报告？同一患者的多次观测不能自动算作独立患者。把分母、缺失规则、是否配对、单位与统计量写进需求单。
2. **让图型回答问题。** 练习是类别计数才用柱图；如果要展示同一患者两次测量，先考虑配对点；如果要看两种测量方法的差异，需要先定义差值和适用的分析，不能直接套计数柱图。
3. **从实际绘图对象核对。** 柱图可以用 `capture_bars()` 读实际柱高，热图用 `capture_heatmap()` 取实际色限与归一化，再和独立源表核对。两张热图如果宣称可直接比较，明确单位、色标范围和中心；用同一份汇总同时填两边不算对账。
4. **把合成、实测、示意说清楚。** 图面和图注标明性质。医学图像别从截图猜像素间距或给毫米标尺；用受控、允许的文件，公开仓库不要放临床身份信息或受限原图。

逐组核对不通过时，回到数据映射修正，不要手改报告。更多核对示例见[数据核对接口](docs/scientific-audit.md)，不用跳过去也能完成上面的练习。

<a id="framework"></a>

## 科研框架图：从节点表到可编辑 SVG

### B1. 先审节点和箭头，再审图

下例是**拟议的验证设计**，不是临床结果。常规 cine 推断的应变、DENSE/tagging 提供的运动参考、LGE 描定的组织区域各有不同角色。组织信号不是应变参考；匹配位置、空间范围、相位和应变分量后，才进入拟议的幅度比较。框架图不应出现未经证实的准确率或“检验已通过”的图标。

| 输入和箭头 | 你要审什么 |
|---|---|
| cine → 推断运动 → 计算 cine 应变 | 什么是输入，什么是推断步骤？训练用过的资料有没有误画成推理输入？ |
| DENSE / tagging → 获得参考运动 → 参考应变 | 哪个量是运动，哪个量是进一步算的应变？参考有测量误差，别把它写成无误差真值。 |
| LGE → 划定组织区域 → 锁定 ROI | 这条箭头规定“在哪里评估”，不是把组织信号当成应变。组织 ROI 和另定义的功能缺损要分开说明。 |
| 三条路径 → 预设条件下的比较 | 每条箭头为什么汇到这里？分不出颜色时，仍看得懂角色吗？ |

```text
用 Graphviz 做三列、白底、紧排的独立科研图，不做 PPT 页。
先交节点表（输入 / 操作 / 输出 / 证据）和箭头表（从 / 到 / 含义），不要先画成品。
这是拟议验证：cine 估计、参考运动、组织 ROI 分开；LGE 只划定比较区域。
不给患者影像或准确率。每个箭头要说明方向和意义；三列标签尽量短，
颜色只辅助区分，不是唯一线索。不要用来源不清的图标与素材。
等我确认关系表再重跑 recipe，把可编辑 SVG、PDF、PNG、DOT 和 Python 都保留。
请给 600/660/800 px 预览，逐项核查字号、留白、连接箭头和图注。
```

不确定怎么给草图时，就把三条路径手写成几行箭头。用动词写边的含义，比如估计、推导、划定、对照。只有对读图有用的步骤上主图，参数与次级验证移到图注或附图；不要塞进大卡片，也别为了紧凑抹掉不同方法的角色。

### B2. 运行实际的布局算法，保留编辑源

任选一个后端：电脑已装 Graphviz 且 `dot -V` 有版本输出，后面改用 `--backend dot`（不用 npm）。否则有 Node.js/npm 就按下列方式安装锁定的 WASM 后端。它装在本项目下面，排版和导出不上传到网站。基础统计图不需要这个后端。

```bash
npm ci --prefix optional/graphviz --ignore-scripts
python recipes/zoya_paper_graphviz_framework.py --backend viz
python scripts/check.py --profile v107 --panel-labels a,b,c recipes/out/zoya_v107_graphviz_framework.svg
python scripts/preview_widths.py recipes/out/zoya_v107_graphviz_framework.png --out examples/out/review/framework
```

入口脚本历史名字带 `paper`，但不传 `--style` 就是默认 v107 三列版。加 `--style screen` 可切换大字版。以下命令复现历史四列版。

```bash
python recipes/zoya_paper_graphviz_framework.py --backend viz --style paper
python scripts/check.py --profile zoya-paper --panel-labels a,b,c recipes/out/zoya_paper_graphviz_framework.svg
```

[入口](recipes/zoya_paper_graphviz_framework.py)负责选择样式与导出；三列版的实际节点、箭头及文字在 [`zoya_screen_graphviz_framework.py`](recipes/zoya_screen_graphviz_framework.py)。Graphviz 布局和走线，列顺序、节点文字、预留空间、图注仍需人为确定。DOT 只保存拓扑和布局输入，完整图面在 Python 中；可编辑 SVG 用于最后的手工精修。先在 Python 改逻辑然后重跑。若最后在 Inkscape 手改 SVG，另存 `*_final_manual.svg` 并写下改动，防止重跑覆盖。[后端细节](docs/GRAPHVIZ.md)

![Graphviz 科研框架示例，用三列展示估计、运动参考和组织区域。](docs/assets/recipes/graphviz_framework_v107.png)

### B3. 沿箭头实际读一遍，再反馈

打开 `examples/out/review/framework/zoya_v107_graphviz_framework-660px.png`。遮住图注，能否只靠图看出“LGE 划区域而不是量应变”？再忽略颜色看一遍。检查每条箭头落到哪个节点、有没有穿过文字、什么空隙刚好能分隔路径，什么纯属浪费。优先调整节点预留宽度与列关系，不要直接压到 5 pt。有效反馈例如：“**panel a｜660 px｜右边空一整行，但输入和输出仍容易混。共享匹配条件只放一处，保留三条不同的输入，不加第四列。给同宽前后图并逐条复查箭头。**”

<a id="gallery"></a>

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
<td><b>普通数据面板</b>（90 mm 宽）· Matplotlib + <code>zoya.mplstyle</code>。图中保留原版字号，用于对照历史出图样式。<br><code>python -m pip install ".[examples]"</code><br><code>python examples/example_panels.py</code></td>
<td><b>组合热图</b> · Marsilea 后端。矩阵、侧边样本数和色条共享行列与毫米间距，深色格子自动换白字。<br><code>python -m pip install ".[composite]"</code><br><code>python examples/example_composite.py</code></td>
</tr>
</table>


<a id="styles"></a>

## 切换样式与跨工具编辑

[全局默认与 600/660/800 px 实测](docs/readable-defaults.md)

默认是 [`v107`](profiles/v107/tokens.json)，白底蓝红对照，面板字母 10.05 pt，标题 8.35 pt，正文 7.72 pt，刻度 7 pt。先确定要比较的对象，再决定画布的高宽与面板位置。网页或投影需要更大的文字时选 [`zoya-screen`](profiles/zoya-screen/tokens.json)。历史印刷版仍可选 `zoya-paper` 和 `paper`。

```bash
ZOYAPLOT_PROFILE=paper ZOYAPLOT_OUT=examples/out/paper python examples/first_figure.py
python scripts/check.py --profile paper examples/out/paper/first_figure.svg --panel-labels a
python scripts/build.py --profile paper --out examples/out/paper-style
```

`--profile` 优先于 `ZOYAPLOT_PROFILE`。未指定时使用 `v107`。如需旧的本机个人配置，显式用 `personal` 读取 `~/.zoyaplot/profile/tokens.json`（文件不会改动）。也可指定含 `tokens.json` 的目录；自定义编译请用独立的 `--out`。找不到显式指定的配置时会报错。[配置说明](skills/zoyaplot-figure/references/recipes.md)

**迁移旧脚本**：`TH.cmap("seq")` 与 `TH.cmap("sequential")` 现在都从白过渡到蓝。若要低值深、高值浅，用 `TH.cmap("seq_r")`。重新出图时核对旧脚本中的 `.reversed()`、色条和图注，避免把方向反转两次。默认色图没有感知均匀性保证，请在最终尺寸下检查灰度和色觉可读性。

### 在三个工具里使用同一套样式

| 工具 | 仓库提供的文件 | 用法 |
|---|---|---|
| Matplotlib | [zoya.mplstyle](dist/zoya.mplstyle) | `plt.style.use("dist/zoya.mplstyle")`，或直接使用 `Fig` |
| draw.io | [形状库](dist/zoya_drawio_library.xml) | 选择 File → Open Library，打开 XML 文件 |
| Inkscape | [色板](dist/zoya_palette.gpl) · [分层模板](dist/templates/) | 导入色板，按最终版心宽度选择模板 |

`dist/` 已包含 v107 的默认文件。改了默认配置后运行 `python scripts/build.py --profile v107` 重新生成，再用 `python scripts/specimen.py` 生成新的 A4 样张。如果你在别的项目中使用已安装的包，也要重新安装。已有绘图文件不会自动改色。

<a id="review"></a>

## 同宽审图：字号、密度和留白

必须有人实际打开新旧 PNG，不能只读 `0 issues`。宽度工具会按比例缩图，不裁边、不拉伸，PNG 至少宽 800 px。原稿与修改稿输出到各自目录，比较“600 对 600、660 对 660、800 对 800”，查看器关闭自动适配，按 100% 看。**提高 DPI 只会增加源图像素，不会让文字在相同显示宽度下变大。**

| 审什么 | 实际怎么判断 | 不牺牲科学内容的改法 |
|---|---|---|
| 字号与层次 | 600 px 能否一眼看到该比较哪里？单位、节点职责、零值和关键注释都看得见吗？到 800 px 是更清楚，还是这时才看清？ | 共享字号层级；缩短标签或者留出必要空间。删重复标题，别普遍调小。 |
| 信息密度 | 标题下面是证据还是装饰？相同的比较是否对齐？相邻面板是否重复一个结论？ | 改列宽与顺序；共用真正同义的图例；解释写图注，保留单位、范围与统计定义。 |
| 留白与边界 | 分别观察外边、面板间隙和面板内空隙。四边和刻度有被切吗？轴内低值区是否有科学意义？ | 先缩外沿和无用间距，再挪图例或注释。不改有用的零线和坐标范围。箭头需要的间隙不是浪费。 |
| 信息完整 | 灰度、色觉模拟下是否仍能分组？文字会不会挡住点、误差线或箭头末端？PDF 与预览同版吗？ | 结合文字、线型或形状编码；挪注释；出图后复查实际文件。 |

`*.preview.json` 的 `widths` 是名义字体像素估计，`off_canvas_text_count` 是文字越界计数，`insets_mm` 是文字和轴外沿的估计。不是逐像素空白统计，也不是实际字形高度。仍要看 PNG 的真实密度、线宽和色差，也要用最终栏宽核查 PDF。[默认样式的实际测量](docs/readable-defaults.md)

```text
redo: panel ___，在 ___ px 时，___（具体的字、箭头或空隙）有问题。
期望：___（例如左边少留一点空，把标签移到图形旁，但坐标和原值不动）。
不可改：___。保留上一版，给同宽前后图、更新后的脚本、修改记录和两类检查。
```

满意用 `pass`，通过但仍有清楚的留项用 `pass with notes: …`。不要用“看着差不多”代替作者对证据与图注的判断。


<a id="signoff"></a>

## 导出、验收和复现

为每张正式图保留一份 `CHECK.md`，复制下面这份清单：

```text
图号 / 版本 / 出图命令：
用途 / 最终物理宽度 / 屏幕目标 600、660、800 px：
主张、源表和版本；图中合成、示意与实测分别在哪里：
不可变条件（单位、轴限、色标、分组、分母、缺失处理）：
画面修改 / 科学内容修改（分开记录，可以是“无”）：
自动检查原始结果 PASS / FAIL / NOT_CHECKED；人工核对的依据与范围：
医学图像去标识及裁剪/重采样；第三方图像、图标、字体、配色的授权：
可编辑源及最终 SVG/PDF/PNG；若手改 SVG，有哪些更改，重跑会不会覆盖：
作者、日期、签收决定：
```

- **证据签收**：源表、图和稿件的样本数、分母、单位、方向、统计区间和图注一致。说明做了哪些比较、证明了什么、没有证明什么；自动检查通过不等于科学结论成立。
- **外观签收**：用 600/660/800 px 看 PNG，按稿件最终大小看 SVG/PDF；需要时打印 100%，不选“缩放到页面”。检查字体未被替换、四边没截断、负号和 μ 等符号完整、箭头真正指到正确对象。PDF 自动检查另需 Poppler 的 `pdffonts`，只核字体记录。
- **授权签收**：引用是署名，**不等于授权**。逐项保存原始链接、作者、许可内容、是否能改作/再分发/商用、要求如何署名。来源不明就用自己画的几何图或已获授权的素材。临床原图、身份信息和受限论文图不提交到公开仓库。查看[来源清单](CREDITS.md)。
- **交给下一位编辑的人**：核对源数据或受控入口、脚本、环境版本、实际使用的 profile、SVG/PDF/PNG。框架图额外留 DOT 拓扑。在 Inkscape 或 draw.io 做了手改要留源文件和变更说明，不要只交 PNG。发布前从源重跑一次并与最终图对照。

<a id="workflow"></a>

## 完整 Step 0–16：做一组正式科研图

六轮练习适合第一张图；要把多个面板组装到稿件里，就用下面的流程。作者在结构、数据、选版和签收几个节点停下来判断，不等到导出才一次性重做。

<p align="center">
  <img src="docs/assets/workflow.png" alt="zoyaplot 总览图。a：Step 0 + 16 的矩阵，列出每一步由作者还是 AI 动手、哪几步需要作者签字、使用的工具和留下的文件。b：按实际尺寸绘制的令牌颜色、字号、线宽和版面宽度，以及 build.py 编译出的文件。c：check.py 能判定的项目与留给作者验收的项目。" width="100%">
</p>

这张总览图用 zoyaplot 自己的毫米画布和令牌绘制（190 × 121 mm，源码 [`docs/assets/make_workflow.py`](docs/assets/make_workflow.py)）：
- **a**：Step 0 + 16 矩阵——每一步谁动手、哪几步要你签字（带编号的菱形是三道关卡）、用哪个工具、留下什么文件；
- **b**：原版示例的令牌颜色、字号和线宽，以及 `build.py` 编译出的文件；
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

### Step 0 · 确认设计系统

运行 `python scripts/build.py` 和 `python scripts/specimen.py`，检查生成的 `dist/`。draw.io 导入形状库，Inkscape 导入色板与模板，打印实际尺寸样张。

默认 `v107` 适用于紧凑论文图。按实际栏宽检查文字和线宽，需要更大字号时明确选 `zoya-screen`。同一项目内保持颜色含义一致。

热图使用单独的白→蓝或蓝→白→红色图，范围和中心要写明；不从离散色板随机拼一条渐变。默认色图没有感知均匀或色盲可及性保证，需一起做打印与色觉检查。

你确认后冻结课题 tokens。以后改样式就更新项目实际使用的令牌、记录版本，再重新生成；已完成图使用的旧 tokens 也要保留。

### 1–4：把信息、草图和真实素材交清楚

#### 1 · 信息

告诉 AI：读者看完要记住的一句话、目标读者、每个 panel 的作用。方法图先让 AI 对照最新论文和实现，核对“谁输入给谁、什么是预测、什么是参考、训练和推理是否一致”。AI 列出的歧义由你决定，不用它自己补模块。

#### 2 · 草图

画 2–3 个缩略布局，定阅读顺序、主体和面板大小，不要求好看。AI 可以用一个合适的参考图解释构图，但正式布局仍以你的草图为准。旧图重绘时明确哪些可换、哪些必须保留。

#### 3 · 素材

你选择真实数据与图像，AI 整理来源和版本。MRI 面板要记病例/序列/时相/切片、方向、像素间距、裁剪、显示窗和插值；位移或应变图还需坐标系、单位、分量与参考时刻。找不到的项目写未知，不从截图猜。纯示意图只填适用项。

#### 4 · 确认 brief

AI 把前面的信息整理成一份需求单，而不是再问一轮同样的问题。核对尺寸、面板、数据版本、保护元素、未确认项；方法图有关系说明，热图有行列与色标，图像有显示政策。示意部分标 illustrative。你回复 pass、带意见通过，或要求重做。

### 5–6：骨架和结构关卡

#### 5 · AI 搭骨架

按你的草图和实际毫米尺寸，用原生 draw.io 对象绘制。特征网格、时序堆叠、分支组件按科学对象选择；示意的格子数与层数不能伪装成实际维度或时间点。对象有稳定 ID，连线有明确起终点。AI 导出 PDF 给你。

#### 6 · 你审结构

确认阅读顺序、视觉重心、面板面积和科学关系。暂时放下颜色细节。可以圈改 PDF，也可以自己拖动 draw.io 对象；结构确认后再填数据。

### 7–8：数据面板和数据关卡

#### 7 · AI 生成面板

普通曲线、散点、Bland–Altman 用 Matplotlib；热图和侧边注释需要共享行列时才用 Marsilea。图像使用已确认的显示政策。每个数据面板保存脚本、源版本、预处理和有需要时的随机种子，导出 SVG/PDF。

热图按 ID 对齐矩阵与注释，不能只看数组长度。保留空间/时间顺序；不默认对心肌节段聚类，也不把病例内节段当作独立病例重新计算统计。缺失值不填零。若比较图型，用同一份分析结果，避免作图时悄悄换估计量。

#### 8 · 你核对数据

AI 准备图面数值与源数据/正文对照，你抽查统计量、区间、配对关系、样本单位、坐标轴和色标。图像再看时相、方向、尺度与显示范围。两张图被缩成一样宽，不代表物理尺度相同。平滑的运动场不自动证明节段 strain 准确。

### 9–11：看真实渲染，再改图选版

#### 9 · AI 审图

打开实际渲染，先看整体和论文尺寸，再放大密集区，逐条追踪箭头。意见写成“对象/位置、观察到的问题、建议”，不凑分数。本步不修改文件。

#### 10 · AI 局部修改

只改相关对象，保持你要求保留的元素与人工修改。另存新版本、导出并重新打开，检查相邻对象有没有受到影响。每条意见记已改或未改原因，最多三轮；仍有问题就带到下一步，不算自动通过。

#### 11 · 你选版本

各版按同一尺寸并排展示，你选择或指定组合，例如 v02 的 a 加 v03 的 b。未确认的科学含义和有分歧的修改由你决定。

### 12–14：组装、手工精修和纸面检查

#### 12 · AI 组装

骨架和面板放入 Inkscape 模板，分背景、面板、文字、标注图层。检查缩放后的真实字号与线宽，保留物理尺度、对象 ID 和热图色标记录，产出 assembled 版本并查看渲染。

#### 13 · 你精修

依次核对对齐、留白、术语/单位/上下标、箭头、颜色、层级、无信息装饰。连续色图按已确认范围使用，不逐个手改色块。另存 `F*_final_manual.svg`；此后 AI 只能评论，不能覆盖人工终稿。

#### 14 · 你做纸面与色觉检查

按 100% 打印，检查最小字与细线；灰度打印和色盲模拟，检查组别/数值区分；缺失值不能和零混淆。遮住图注，看是否能说出第 1 步的信息。检查结果进入 CHECK.md。

### 15–16：自动检查与签收

#### 15 · AI 检查文件

```bash
python scripts/check.py F3.svg F3.pdf --panel-labels a,b
```

panel 列表按实际图调整。`PASS` 是支持的检查通过；`FAIL` 是发现错误；`NOT_CHECKED` 是需要渲染或人工验收。检查器读取 SVG 的单位、组变换、继承样式、颜色和描边，PDF 部分仅检查字体记录。

复杂 CSS、foreignObject、位图等会出现未检查项，这不等于图无效，也不能当作通过。看 [检查范围](docs/CHECKS.md)，对每个未覆盖项记录对象、验收方式、结果和作者决定，保留原始自动状态。发现错误回第 13 步由你修改，并重做受影响的第 14 步检查。

#### 16 · 你确认图注与全稿一致性

AI 起草图注并生成全稿图总览，你核对每句科学含义、缩写、颜色与符号、跨图字体线宽和角色色。确认问题已解决、未覆盖项有验收证据，在 CHECK.md 写“作者已确认 + 日期”，再打包。

### 文件保留和下一次返修

保留 brief、草图、source、每一版、审图记录、最终 SVG/PDF/600 dpi PNG 和人工终稿。来源/显示记录与绘图 recipe 随图保留；数据脚本中的统计分析不能被手工排版覆盖。

作者意见按原话和日期记录为 `author manual judgement`。AI 的代码、修改建议与草稿标为 `model proposal` 并记录模型，不冒充作者判断。

只改旧图一个局部时，先复用已经确认的 brief、tokens 与保护项，重新执行受影响的制图和验收步骤；不重做没有变化的分析，不越过需要作者重新确认的关卡。

<a id="troubleshoot"></a>

## 常见问题

| 问题 | 先做什么 |
|---|---|
| `ModuleNotFoundError`、样式是旧的、电脑上“有装却找不到” | 确认当前终端用的是本项目虚拟环境，在根目录重新运行 `python -m pip install .`。检查是不是设置了旧 `ZOYAPLOT_PROFILE`，导出和检查要用同一套。 |
| `dot` 不在 PATH，或 viz 报依赖缺失 | 已装原生 Graphviz 时用 `dot -V` 验证，选 `--backend dot`；否则回到项目根目录按[框架图示例](#framework)装 WASM 并选 `--backend viz`。 |
| 缩到 600 px 太小，提高 DPI 没用 | 优先增大角色字号、换列、缩短文字和移走重复图例，重排之后才改变画布高度。不是整张同比例放大。 |
| 文字变大后遮挡或切边 | 为特定标签留位置；必要时给对应面板更多空间。不要用 `bbox_inches="tight"` 试图掩盖布局问题，不要裁掉单位或偷偷换轴。 |
| PDF 字体未核验、中文变方块 | 确认系统装了可用且允许嵌入的字体，换机器复看文字和符号。没有 `pdffonts` 时先查 SVG，记录 PDF 字体仍未确认。 |
| 数据审计 `FAIL` | 回源表逐组对照，保留错误原版，修正数据映射或捕获绘图对象的逻辑，不要直接改掉审计报告。 |
| `NOT_CHECKED`，找不到许可，只有一张截图 | 写下待确认，找原表、原始矢量或授权证据。只能作示意时，换成确定可用的材料并明确标注。 |
| 还是不像你的参考图 | 拿同宽截图标三处：哪级字号太小、哪块太空、哪条科学关系没讲明白。写清哪些能改、哪些不许动。作者选择结构，AI 再重排。 |

## 来源与许可

zoyaplot 的原创代码与工作流采用 [MIT](LICENSE)。配色、字体、数据、影像及其来源有各自的条款，引用不等于授权。再分发前查看 [来源与许可清单](CREDITS.md) 和 [色板来源记录](palettes/sources.json)。

[返回目录](#zoyaplot)
