# 操作参考：人和 AI 一起做科研图

**如果你请 AI 帮你作图，人一定要参与。不然图可以画得很整齐，却不好看，也不一定讲对。** 好看不是装饰多，而是读者不放大就知道先看哪里、两组怎么比、这张图在支持哪句话。作者知道哪条证据最重要、哪些细节不能省。zoyaplot 负责可复用的样式、布局和导出；AI 可以写代码、排版和查漏；作者负责判断并签收。工具本身不依赖 AI，两套示例也可以自己运行。

第一次用？先走[五分钟图解](FIRST_FIGURE_zh.md)。这里是安装之后回查细节用的参考手册。

[English companion](COAUTHOR_en.md) · [返回首页](../README.md) · [完整 Step 0–16](GUIDE_zh.md)

- [0. 开工前：告诉 AI 什么](#roles)
- [1. 安装与选择样式](#setup)
- [2. 实战 A：科研统计图](#counts)
- [3. 实战 B：Graphviz 科研框架图](#framework)
- [4. 在 600、660、800 px 同宽审图](#review)
- [5. 最后导出、签收和复现](#signoff)
- [6. 失败时怎么救](#troubleshoot)

<a id="roles"></a>

## 0. 开工前：告诉 AI 什么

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
用这个仓库的 zoyaplot-figure 帮我作图。第一轮不要画成品。
先用五行回答：主张、比较对象、每个面板的作用、证据来源、缺什么。
把必须由我决定的选项列清楚。我确认后再写可复现代码。
默认用 zoya-screen；请给同宽 600 / 660 / 800 px 预览和可编辑源码。
每次只改批准的对象，报告改了什么、没改什么、还没查什么。
不要为了排版改变源数据、组别、单位、坐标范围、色标或科学含义。
```

<a id="setup"></a>

## 1. 安装与选择样式

Python ≥ 3.10。在 macOS / Linux 运行；已下载此分支源码就从创建虚拟环境开始。GitHub 仓库首页可能显示默认分支的旧文件，复现这里请检出指定分支。Windows PowerShell 的激活命令是 `.venv\Scripts\Activate.ps1`；以下单行环境变量写法是 bash/zsh，PowerShell 要先单独设置相应环境变量。

```bash
git clone --branch zoya/readable-defaults https://github.com/azusa-dom/zoyaplot.git
cd zoyaplot
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
python examples/first_figure.py
python scripts/check.py examples/out/first_figure.svg --panel-labels a
```

安装 Python 包不等于安装 AI 技能。用 Codex 或其他能读本地文件的助手时，请它先看 [AGENTS.md](../AGENTS.md) 和 [zoyaplot-figure 技能](../skills/zoyaplot-figure/SKILL.md)，并指定允许访问的文件。Graphviz 才需要额外布局后端。

| 目的 | 选哪套 |
|---|---|
| 日常审稿、聊天、GitHub、网页 | 默认 [`zoya-screen`](../profiles/zoya-screen/tokens.json)。正文 9.4 pt，面板字母 12 pt，留边与分图间距共享。 |
| 投稿或印刷，已知最终栏宽 | 显式选 [`zoya-paper`](../profiles/zoya-paper/tokens.json) 或 `paper`；先看期刊对尺幅、字体和嵌入的要求。 |
| 复现老项目 | `none` 是旧基础令牌，`personal` 读取个人配置。不认识的显式配置会报错，不会悄悄换成另一套。 |

对比两个版本要看**相同显示宽度**。投稿还需按最终物理宽度看 PDF，不能拿可随意放大的 SVG 当印刷验收。复现另一套样式：

```bash
ZOYAPLOT_PROFILE=paper ZOYAPLOT_OUT=examples/out/paper python examples/first_figure.py
python scripts/check.py --profile paper examples/out/paper/first_figure.svg --panel-labels a
```

<a id="counts"></a>

## 2. 实战 A：科研统计图

### A1. 先定比较，不先套模板

[模拟源表](../examples/audit/records.csv)有 4 行。每行一条模拟记录，恰有一个互斥类别。图让读者看到 `global=3`、`segmental=1`、`combined=0`。这里用从零开始的计数柱，不画比例、区间或 P 值，因为任务是对账，不是估计总体。保留零计数类别，不把“没有记录”说成“真实世界不存在”。

```text
读 examples/audit/records.csv，先检查唯一 ID 和类别定义。
这张图只展示四条合成记录的分布。按 global、combined、segmental 顺序。
纵轴是 Records，柱从 0 开始；保留零类别。不改成百分比，不计算 P 值。
请先回报分母、分组和选柱图的理由。我确认后，画成紧凑的单面板，
保留轴上关键刻度和单位，把数字贴到柱端。标题不要重复一段图注。
从实际柱形对象读取柱高生成审计清单，另留原始源表快照。
```

作者确认 `record_id` 是分母单位，每条记录只计一次，类别顺序不按柱高重排。如果真实数据是“同一患者不同时间点”或“同一篇论文多标签”，别直接套此代码：先明确患者/时点/报告哪个是单位；再决定是否应画配对点、参考方法差值、一致性或各组区间。**柱子能画出来，不等于它回答了正确的问题。**

### A2. 出初稿，从实际画出来的柱上取值

```bash
python examples/coauthor_counts.py
python -m zoyaplot.audit examples/out/coauthor/coauthor_counts.audit.json
python scripts/check.py --profile zoya-screen examples/out/coauthor/coauthor_counts.svg --panel-labels a
python scripts/preview_widths.py examples/out/coauthor/coauthor_counts.png --out examples/out/review/counts
```

[脚本](../examples/coauthor_counts.py)通过 `Fig()` 和 `fig.content_ax()` 继承大字紧排配置。交付 SVG、PDF、PNG、预览 JSON、审计清单和合成源表快照。程序用 `capture_bars()` 读实际柱高。复杂热图可以用 `capture_heatmap()` 提取实际色限、色图和归一化；清单仍需作者提供单位、确定要比较哪些图。详见[数据核对指南](scientific-audit.md)。

分别运行下面两条，它们都应该以 **1** 退出。故意出错的文件名带 `_bad`，不会覆盖正确图：

```bash
python examples/coauthor_counts.py --demo-error
python -m zoyaplot.audit examples/out/coauthor/coauthor_counts_bad.audit.json
```

应该看见 `combined: source=0, plotted=1` 和 `segmental: source=1, plotted=0`。错误版总数仍是 4，外观也可能通过，科学内容却不对。作者核对三根柱与图注，再打开 `examples/out/review/counts/coauthor_counts-660px.png`。

![660 px 合成计数图：三根柱的实际计数分别为 3、0、1，零类别没有被删掉。](assets/examples/coauthor_counts_660.png)

这是工具实际导出的 660 px 预览，不是重新美化过的稿子。零高度的中间柱仍保留类别和数字。

### A3. 把修改缩到一个具体对象

比如“**panel a｜660 px｜左侧轴变得太挤：请给 Records 留一点空间，移近外框空隙，保留从 0 开始的轴、分组顺序和柱端数字；给同宽前后图，重跑数据核对。**”修改前保留上一版。只要提议涉及截轴、省类别或更换统计量，就回 A1 重新确认，不当作排版微调。真实用例逐组抽查（尤其零值、边界值、缺失）的数量与标签，不能只对总数。`NOT_CHECKED` 要记录缺什么证据，不是 `PASS`。


<a id="framework"></a>

## 3. 实战 B：Graphviz 科研框架图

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
python scripts/check.py --profile zoya-screen --panel-labels a,b,c recipes/out/zoya_screen_graphviz_framework.svg
python scripts/preview_widths.py recipes/out/zoya_screen_graphviz_framework.png --out examples/out/review/framework
```

入口脚本历史名字带 `paper`，但不传 `--style` 就是默认屏幕版。审稿要复现小字号出版图，另跑：

```bash
python recipes/zoya_paper_graphviz_framework.py --backend viz --style paper
python scripts/check.py --profile zoya-paper --panel-labels a,b,c recipes/out/zoya_paper_graphviz_framework.svg
```

[入口](../recipes/zoya_paper_graphviz_framework.py)负责选择样式与导出；屏幕版的实际节点、箭头及文字在 [`zoya_screen_graphviz_framework.py`](../recipes/zoya_screen_graphviz_framework.py)。Graphviz 布局和走线，列顺序、节点文字、预留空间、图注仍需人为确定。DOT 只保存拓扑和布局输入，完整图面在 Python 中；可编辑 SVG 用于最后的手工精修。先在 Python 改逻辑然后重跑。若最后在 Inkscape 手改 SVG，另存 `*_final_manual.svg` 并写下改动，防止重跑覆盖。[后端细节](GRAPHVIZ.md)

![Graphviz 科研框架示例，用三列展示估计、运动参考和组织区域。](assets/recipes/graphviz_framework_screen.png)

### B3. 沿箭头实际读一遍，再反馈

打开 `examples/out/review/framework/zoya_screen_graphviz_framework-660px.png`。遮住图注，能否只靠图看出“LGE 划区域而不是量应变”？再忽略颜色看一遍。检查每条箭头落到哪个节点、有没有穿过文字、什么空隙刚好能分隔路径，什么纯属浪费。优先调整节点预留宽度与列关系，不要直接压到 5 pt。有效反馈例如：“**panel a｜660 px｜右边空一整行，但输入和输出仍容易混。共享匹配条件只放一处，保留三条不同的输入，不加第四列。给同宽前后图并逐条复查箭头。**”

<a id="review"></a>

## 4. 在 600、660、800 px 同宽审图

必须有人实际打开新旧 PNG，不能只读 `0 issues`。宽度工具会按比例缩图，不裁边、不拉伸，PNG 至少宽 800 px。原稿与修改稿输出到各自目录，比较“600 对 600、660 对 660、800 对 800”，查看器关闭自动适配，按 100% 看。**提高 DPI 只会增加源图像素，不会让文字在相同显示宽度下变大。**

| 审什么 | 实际怎么判断 | 不牺牲科学内容的改法 |
|---|---|---|
| 字号与层次 | 600 px 能否一眼看到该比较哪里？单位、节点职责、零值和关键注释都看得见吗？到 800 px 是更清楚，还是这时才看清？ | 共享字号层级；缩短标签或者留出必要空间。删重复标题，别普遍调小。 |
| 信息密度 | 标题下面是证据还是装饰？相同的比较是否对齐？相邻面板是否重复一个结论？ | 改列宽与顺序；共用真正同义的图例；解释写图注，保留单位、范围与统计定义。 |
| 留白与边界 | 分别观察外边、面板间隙和面板内空隙。四边和刻度有被切吗？轴内低值区是否有科学意义？ | 先缩外沿和无用间距，再挪图例或注释。不改有用的零线和坐标范围。箭头需要的间隙不是浪费。 |
| 信息完整 | 灰度、色觉模拟下是否仍能分组？文字会不会挡住点、误差线或箭头末端？PDF 与预览同版吗？ | 结合文字、线型或形状编码；挪注释；出图后复查实际文件。 |

`*.preview.json` 的 `widths` 是名义字体像素估计，`off_canvas_text_count` 是文字越界计数，`insets_mm` 是文字和轴外沿的估计。不是逐像素空白统计，也不是实际字形高度。仍要看 PNG 的真实密度、线宽和色差，也要用最终栏宽核查 PDF。[默认样式的实际测量](readable-defaults.md)

```text
redo: panel ___，在 ___ px 时，___（具体的字、箭头或空隙）有问题。
期望：___（例如左边少留一点空，把标签移到图形旁，但坐标和原值不动）。
不可改：___。保留上一版，给同宽前后图、更新后的脚本、修改记录和两类检查。
```

满意用 `pass`，通过但仍有清楚的留项用 `pass with notes: …`。不要用“看着差不多”代替作者对证据与图注的判断。


<a id="signoff"></a>

## 5. 最后导出、签收和复现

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
- **授权签收**：引用是署名，**不等于授权**。逐项保存原始链接、作者、许可内容、是否能改作/再分发/商用、要求如何署名。来源不明就用自己画的几何图或已获授权的素材。临床原图、身份信息和受限论文图不提交到公开仓库。查看[来源清单](../CREDITS.md)。
- **交给下一位编辑的人**：核对源数据或受控入口、脚本、环境版本、实际使用的 profile、SVG/PDF/PNG。框架图额外留 DOT 拓扑。在 Inkscape 或 draw.io 做了手改要留源文件和变更说明，不要只交 PNG。发布前从源重跑一次并与最终图对照。

<a id="troubleshoot"></a>

## 6. 失败时怎么救

| 问题 | 先做什么 |
|---|---|
| GitHub 首页还是旧 README，找不到 `coauthor_counts.py` | 网页切到 `zoya/readable-defaults`；本地确认检出了同一分支，别混用默认分支的代码和本页的路径。 |
| `ModuleNotFoundError`、样式是旧的、电脑上“有装却找不到” | 确认当前终端用的是本项目虚拟环境，在根目录重新运行 `python -m pip install .`。检查是不是设置了旧 `ZOYAPLOT_PROFILE`，导出和检查要用同一套。 |
| `dot` 不在 PATH，或 viz 报依赖缺失 | 已装原生 Graphviz 时用 `dot -V` 验证，选 `--backend dot`；否则回到项目根目录按 B2 装 WASM 并选 `--backend viz`。 |
| 缩到 600 px 太小，提高 DPI 没用 | 优先增大角色字号、换列、缩短文字和移走重复图例，重排之后才改变画布高度。不是整张同比例放大。 |
| 文字变大后遮挡或切边 | 为特定标签留位置；必要时给对应面板更多空间。不要用 `bbox_inches="tight"` 试图掩盖布局问题，不要裁掉单位或偷偷换轴。 |
| PDF 字体未核验、中文变方块 | 确认系统装了可用且允许嵌入的字体，换机器复看文字和符号。没有 `pdffonts` 时先查 SVG，记录 PDF 字体仍未确认。 |
| 数据审计 `FAIL` | 回源表逐组对照，保留错误原版，修正数据映射或捕获绘图对象的逻辑，不要直接改掉审计报告。 |
| `NOT_CHECKED`，找不到许可，只有一张截图 | 写下待确认，找原表、原始矢量或授权证据。只能作示意时，换成确定可用的材料并明确标注。 |
| 还是不像你的参考图 | 拿同宽截图标三处：哪级字号太小、哪块太空、哪条科学关系没讲明白。写清哪些能改、哪些不许动。作者选择结构，AI 再重排。 |

下一张图从 [A 的数据单](#counts)或 [B 的节点表](#framework)开始，不必每次重新讨论整套风格。
