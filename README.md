# zoyaplot

> Zoya 的科研作图工具包：一份设计令牌，贯穿 draw.io、Matplotlib 和 Inkscape，把科学内容做成可编辑的论文图。

你决定这张图要讲什么、选哪些真实素材和采用哪一版；AI 负责搭骨架、写绘图代码、检查实际成图和整理交付。颜色、字号、线宽和版面从同一份 tokens 生成，改一处，三端同步。

[开始使用](#开始使用) · [完整流程](#从想法到终稿) · [中文操作手册](docs/GUIDE_zh.md) · [AI Skill](skills/zoyaplot-figure/SKILL.md) · [检查范围](docs/CHECKS.md) · [来源与许可](CREDITS.md)

## 一张图怎样做出来

主线仍是 Step 0 + 16 步。新增能力放在本来就需要它们的位置：方法图核对关系，数据图按需选择后端，真实图像保留显示记录。三道主要审查关卡之外，需求单、设计令牌与最终签收也需要作者确认。

```mermaid
flowchart TB
    accTitle: zoyaplot 从想法到论文图
    accDescr: 作者确定信息草图和素材，AI 按图型搭建与绘制；经过结构、数据、版本选择三道关卡，再由作者精修、检查并签收。

    design_system["0 · 确认设计令牌<br/>每个课题一次"] --> idea["1–4 · 信息 → 草图 → 素材 → 需求单<br/>作者定方向，AI 核对科学关系与来源"]
    idea --> skeleton["5–6 · 搭建骨架 → 作者审结构<br/>draw.io 原生对象与明确连接"]
    skeleton --> panel_type{"7 · 按面板内容绘制"}
    panel_type --> ordinary["普通数据图<br/>Matplotlib + SciencePlots"]
    panel_type --> composite["组合矩阵与侧边注释<br/>Marsilea · 可选"]
    panel_type --> image_panel["真实图像 / 纯示意<br/>核对显示政策 / 复用已审骨架"]
    ordinary --> data_gate["8 · 作者核对数据与图像<br/>数值、分析单位、色标、尺度"]
    composite --> data_gate
    image_panel --> data_gate
    data_gate --> review["9–11 · 看图 → 局部修改 → 作者选版<br/>最多三轮，保护已认可内容"]
    review --> finishing["12–14 · 组装 → 作者精修 → 纸面与色觉检查<br/>Inkscape · 保留可编辑文字与对象"]
    finishing --> preflight{"15 · 自动检查"}
    preflight -->|发现问题| finishing
    preflight -->|通过或未覆盖项已人工验收| sign_off["16 · 图注 + 全稿一致性 + 作者签收<br/>交付 SVG / PDF / PNG 与源文件"]

    classDef author fill:#E9A6A1,stroke:#B64342,color:#333333
    classDef agent fill:#DBE4EF,stroke:#0F4D92,color:#333333
    classDef gate fill:#FFFFFF,stroke:#42949E,color:#333333
    class design_system,idea,finishing,sign_off author
    class skeleton,ordinary,composite,image_panel,review agent
    class panel_type,data_gate,preflight gate
```

浅粉是作者主导的工作，浅蓝是 AI 准备与执行，边框节点提示选择或检查。结构不合适时在第 6 步改骨架，数据不一致时在第 8 步回查来源；迭代三轮仍有问题就交作者判断，不能把“走完步骤”当作通过。纯示意图的第 7–8 步只核对适用的科学关系，不要求不存在的数据。

## 它补上了哪些具体能力

- 方法框架图：在绘图前核对输入输出、训练/推理、参考/估计量与箭头含义；形状库增加特征网格、时序堆叠和分支组件。
- 组合数据图：普通曲线和 Bland–Altman 继续用 Matplotlib；需要热图与侧边统计共享行列时才用 Marsilea。
- 医学图像：保留病例、时相、切片、方向、尺度、裁剪、窗口与插值记录，避免组图后看起来一样大却不在同一物理尺度。
- 局部修订：明确哪些对象必须保留、哪些信息尚未确认；修改后打开新渲染复查，保护已经认可的部分。
- 可解释的质检：区分 `PASS`、`FAIL` 和 `NOT_CHECKED`，检查 SVG 的继承样式、组缩放、常见颜色写法与描边；不把无法检查的内容报成通过。

这些能力按需使用，详细说明随 Skill 一起提供，不需要另外安装一整套 Figma 或自动制图系统。

## 开始使用

### 1. 获取工具包

```bash
git clone https://github.com/azusa-dom/zoyaplot.git
cd zoyaplot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/build.py
```

普通绘图用上面的依赖即可。需要组合热图时，在同一个项目环境安装：

```bash
pip install -r requirements-composite.txt
```

`build.py` 和 SVG 检查只用 Python 标准库。PDF 字体检查需要 `pdffonts`，macOS 可安装 Poppler。各工具缺失时会明确报告，不能声称已经验收。

### 2. 让 AI 使用工作流

Claude Code 插件：

```text
/plugin marketplace add azusa-dom/zoyaplot
/plugin install zoyaplot@zoyaplot
```

Codex、OpenMausBot 或其他支持 Skill 的助手：导入整个 `skills/zoyaplot-figure/` 目录，保留 `references/`，并把仓库位置告诉它。完整库还需要 tokens、scripts 和 dist；只复制一个 SKILL.md 不能运行配套工具。

直接说你要什么即可：

> 用 zoyaplot-figure 做一张 190 mm 的方法图。我提供论文和手绘草图，先核对训练与推理关系，再搭可编辑骨架。
>
> 把这张检测率矩阵做成带样本数注释的热图。保持病灶宽度顺序，所有面板共享色标，不重新计算统计分析。
>
> 修改现有 Figure 3，只调整 panel a 的箭头，保留 panel b 的数据、坐标轴和文字。

### 3. 准备 draw.io 和 Inkscape

- draw.io：`File → Open Library`，打开 `dist/zoya_drawio_library.xml`。
- Inkscape：导入 `dist/zoya_palette.gpl`，使用 `dist/templates/zoya_<W>mm.svg`；模板提供背景、面板、文字和标注图层。
- 首次使用运行 `python scripts/specimen.py`，把 `dist/specimen_A4.pdf` 按 100% 打印，确认可读性后再冻结本课题的 tokens。

## 从想法到终稿

AI 在每步说明目标、已经准备的文件和需要你完成的事。你可以回复 `pass`、`pass with notes: …` 或 `redo: …`；已提供的信息直接沿用，不再问一遍。作者决定与 AI 提议分别记录。

### 0 · 先确定这套图的共同语言

核对 reference / estimator / error 的颜色语义、字号、线宽和版面；看真实尺寸样张并确认三端显示一致。使用热图时也检查连续色图。之后样式只在 tokens 修改，不在每个脚本里各改一份。

### 1–4 · 把科学信息和素材准备好

1. 信息：你说明读者应记住什么、读者是谁、每个 panel 的作用。方法图由 AI 对照最新正文和实现，找出科学关系中的未确认项。
2. 草图：你画 2–3 个缩略布局，定阅读顺序和重心。AI 可以解释参考图的构图，但正式布局以你的草图为准。
3. 素材：你选择真实数据与图像，指出保留元素。AI 整理来源、版本和显示参数；未知内容明确列出。
4. 需求单：AI 将以上信息合成一个 `brief.md`，仅补充本图需要的科学关系、数据/色标或图像记录，你确认后开画。

### 5–6 · 搭骨架，先审结构

5. AI 用共享令牌的原生 draw.io 对象搭建骨架，保留稳定 ID。特征网格、时序堆叠和分支有意义时才用，逐条核对连接。
6. 你审查阅读顺序、主体、panel 比例和科学关系。可以在 PDF 上批注，也可以直接调整 `.drawio`。

### 7–8 · 放入真实结果，核对数据

7. AI 按图型选择绘图方式：普通数据用 Matplotlib，组合矩阵按需用 Marsilea，图像按已确认显示政策处理。每个数据面板保留脚本与源版本，输出 SVG/PDF。
8. AI 准备图面数值与源数据/正文对照，你抽查统计量、区间、分析单位、轴范围和色标。图像还核对病例、时相、方向、尺度与窗口；纯示意只核对适用关系。

### 9–11 · 看实际成图，再局部修改

9. AI 打开新渲染：先看整体与论文尺寸，再看密集局部、逐条查线，列出真实观察到的问题。本步先给意见。
10. AI 按对象修改、另存新版本、重新导出并查看，检查邻近元素有没有被挤坏。保护你认可的内容，最多三轮。
11. AI 同尺寸并排展示版本与剩余问题，你选择一版或指定组合。未确认的科学含义由你判断。

### 12–14 · 组装，然后由你精修

12. AI 在 Inkscape 模板组装所选面板，保留图层、文字、对象、物理尺度和色标记录；复查组装后的实际字号与线宽。
13. 你依次检查对齐、留白、术语与单位、箭头、颜色、层级和装饰，另存 `F*_final_manual.svg`。之后 AI 只评论这个文件。
14. 你按 100% 打印、灰度打印并做色盲模拟，再遮住图注检查能否读出核心信息。缺失值不能和零值混淆。

### 15–16 · 检查、图注与签收

15. AI 对最终 SVG 和同版 PDF 运行检查，列出失败与未覆盖项。需要手调时回第 13 步，重新检查受影响的纸面/色觉项目；不改你的人工终稿。
16. AI 起草图注并排出全稿图总览；你核对图文、缩写、颜色语义和格式一致性，记录人工验收与签收，再打包交付。

## 数据图与检查器可以单独使用

```bash
python examples/example_panels.py
python scripts/check.py examples/out/example.svg examples/out/example.pdf --panel-labels a,b

# 可选组合热图，数据明确为示意
python examples/example_composite.py
python scripts/check.py examples/out/composite.svg examples/out/composite.pdf --panel-labels a
```

组合示例同时保存实际使用的矩阵、行列 ID、固定顺序、色标和依赖版本到 recipe JSON。示例不是科研结果。

检查结果：`PASS` 是支持的静态检查通过，`FAIL` 是发现问题，`NOT_CHECKED` 是需要其他方式验收。对应退出码为 0 / 1 / 2；有失败时优先返回 1。科学正确性、完整可编辑性、重叠/裁边和最终 PDF 外观仍需看图确认。详细边界见 [CHECKS.md](docs/CHECKS.md)。

## 一份令牌管什么

| 内容 | 默认值 / 规则 |
|---|---|
| 角色色 | reference 灰、estimator 深蓝、error 砖红；全文同一角色同色 |
| 字体与字号 | Arial / Helvetica 等无衬线体；panel 8 pt 粗体小写，标题 7、正文 6、注释 5 pt |
| 线宽 | 数据 1.0、轴/框 0.5、最小 0.25 pt |
| 版面 | 宽 90 / 140 / 190 mm，高 ≤170 mm；panel 间距 2 mm、外边距 1 mm |
| 连续色图 | 白→蓝 / 蓝→白→红，由角色色生成；单独记录范围、中心与缺失值色 |
| 禁用颜色 | 黄、橙黄、橄榄；连续色图生成时也检查 |

连续色图的采样颜色不会混进全局离散白名单。只有声明的数据区域和色条可以使用它们，图注与标签继续用角色色。默认色图是自定义 RGB 插值，不宣称感知均匀或保证灰度/色盲效果，需在最终尺寸验收。

这些是 Zoya 的项目默认值，不代表任何期刊的官方规范；投稿前核对目标刊物的当期要求。

## 文件与交付

```text
zoyaplot/
├── tokens/                    # 样式唯一来源
├── scripts/                   # 编译、样张、检查、可选绘图辅助
├── dist/                      # mplstyle、draw.io 库、Inkscape 模板、色板与连续色图
├── skills/zoyaplot-figure/     # 主工作流 + 四份按需参考
├── examples/                  # 普通面板与组合热图示例
├── tests/                     # 检查器回归测试
└── docs/                      # 中文手册、检查边界、技能扩展
```

每张图交付 `brief.md`、草图、源文件、素材/数据显示记录、tokens 版本、历次版本、审图意见和最终 SVG/PDF/600 dpi PNG。`CHECK.md` 保留自动结果、人工检查、作者原话与签收；不会把 AI 提议标为作者决定。

## 扩展与来源

新能力优先接进对应步骤；较长规则放在按需参考文件，新增绘图后端作为可选依赖。扩展约定见 [MAKING_SKILLS.md](docs/MAKING_SKILLS.md)。

本次流程借鉴 academic-diagram、Marsilea、polish-sci-figures、paper-figure-to-figma 和 LiveFigure 的部分设计方法，具体采用内容与许可范围见 [CREDITS.md](CREDITS.md)。没有把这些仓库整套打包，也未收录其第三方论文插图。

代码和独立编写的工作流采用 [MIT License](LICENSE)。这是持续完善的个人工具，回归测试不等于跨软件全面验收或期刊认证；请保留科学判断与最终人工检查。

—— by Zoya
