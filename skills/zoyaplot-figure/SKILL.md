---
name: zoyaplot-figure
description: Guide an author through editable scientific figures using one design-token system across draw.io, Matplotlib and Inkscape. Use for new paper figures, method diagrams, data panels, calibrated image panels, redesign and preflight. Optional Marsilea supports aligned composite heatmaps. Preserve author-led decisions, sketches and sign-off. Triggers on any request to make, draw or revise a figure with zoyaplot, in Chinese or English (用 zoyaplot 做图, 画流程图, 论文图); one sentence is enough to start.
---

# zoyaplot-figure

把作者想表达的科学信息变成可追溯、可编辑的论文图。保留 Step 0 + 16 步主线；新增能力在需要的步骤内启用，不另开一套流程。👤 表示作者操作或判断，🔒 表示作者确认后才能继续；不代替作者完成这些步骤。

样式来自 `tokens/zoya_tokens.json` 与当前 profile 的令牌，`scripts/build.py` 生成 `dist/`。本技能的 `references/` 随整个技能目录一起保留；不能只复制这个文件。运行脚本时使用仓库根目录和该项目的 Python 环境。

## 协作方式

用户说“代练”或“陪练”时，先用 [全流程代练](../../docs/PRACTICE_zh.md)。每次只交当前一关，等学员自己下判断；没有执行权限就走静态路线，不提前给折叠答案。

**人和 AI 必须一起做。** 第一次用先看 [5 分钟图解](../../docs/FIRST_FIGURE_zh.md)。开始正式项目后，参考 [中文协作手册](../../docs/COAUTHOR_zh.md) 或 [English guide](../../docs/COAUTHOR_en.md)。作者决定证据、主次、比较、图面风格与授权；助手负责可复现地生成和核对，不代替作者拍板。**每次出新图或修改稿后**，给实际渲染及可编辑源；需要选版时把新旧版本同宽对比，在 600/660/800 px 查看字号、密度和留白。等作者确认或给有对象的返工意见再推进，不把“脚本通过”“自己看过”或无回复当作终稿签收。没人确认时，保留“草稿/待作者审核”。任何版式修改都不能擅改数据、单位、轴限、色标、引用或科学关系。

为作者制作新的研究图时走正式流程，作者一句话即可启动，不需要在口令里重复规则：从 Step 1 开始（本课题还没冻结样式时先做 Step 0），先问核心信息、读者和草图，拿到回复后再动手；到 👤 步骤停下，三道关卡和签收等作者回复；图型由助手从需求判断并读对应参考；图内文字默认英文；每版另存 `versions/vNN`。

作者明确说“快速出一版”或“先看个样子”时走快速草稿：从最接近的 recipe 起稿，用构件按毫米排版，文字检查清零并打开 PNG 自查后交付，同时列出跳过了哪些作者确认。快速草稿只标为草稿，之后可以从任意一步接回正式流程。

图表一起制作时，按 [compact-paper](../compact-paper/SKILL.md) 同步展示表头与样例行、完整表格、数值核对及修订对照。将作者对图和表的决定记录在同一份 `CHECK.md` 中，分别注明适用对象。确认某幅图的布局不代表批准其他图表或数据。

每一步简短说明目标、已准备好的文件、作者要做什么、怎样算完成。已有信息直接沿用，不重复提问。不相关的检查项写“不适用 + 原因”，不要求作者为不存在的数据或图像补材料。

```text
── Step N/16 · 步骤名 · 👤 作者 / 🤖 助手 ──
目标：
已准备：
需要你做：
完成标准：
回复：pass / pass with notes: … / redo: …
```

到 👤 步骤展示准备好的结果并停下。作者回复按原话和日期记入 `CHECK.md`，标为 `author manual judgement`；助手产物标为 `model proposal` 并写模型名。结果只另存 `versions/vNN`，不覆盖旧版本。没有运行、没有看过的图不能写“已验证”。

## Step 0 · 设计系统 👤🔒（每个课题一次）

助手运行 `python scripts/build.py` 和 `python scripts/specimen.py`。作者在目标显示宽度核对字号、密度和留白；投稿图另外按最终栏宽、100% 打印核对小字、细线、颜色；导入 draw.io 形状库和 Inkscape 色板/模板，确认三端一致。确认 reference / estimator / error 的语义分配，再冻结 tokens。若要用热图，一并检查连续色图和灰度表现；这些是自定义色图，不宣称感知均匀。之后的样式修改只进入 tokens 并升版本。

## 阶段一 · 先把要讲的事情说清楚

1. 👤 **信息。** 作者用一句话说明读者要记住什么，指定读者，每个 panel 各说一句作用。方法图由助手先核对相关正文、实现与结果版本，读 [方法图](references/method-diagrams.md)，把不确定的科学关系列出来；不以参考图替代证据。
2. 👤 **草图。** 作者画 2–3 个缩略布局，决定阅读顺序、主体和面积。助手可解释一个合适参考的构图方式，或指出草图中的歧义；正式布局仍以作者草图为依据。旧图改造时，先明确保留哪些部分。
3. 👤 **素材。** 作者选择真实图像和数据，标出可复用及必须保留的元素。包含 MRI、分割、位移场或其他科学图像时读 [图像面板](references/image-panels.md)，助手整理源文件与显示记录，作者确认选择。禁止生成患者图像或从截图编造测量值。
4. 🤖 **需求单** → 👤🔒。把已有信息合到一份 `brief.md`：尺寸、panel 及作用、数据/素材版本、布局、保护元素、未确认项和标为 *illustrative* 的示意对象。方法图附科学关系；热图附行列与色标定义；图像附显示政策。只填写适用部分，作者一次确认。

## 阶段二 · 从草图搭出能读懂的结构

5. 🤖 **骨架。** 按草图、毫米画布和 Zoya 库搭建原生 draw.io 对象。按科学对象选卡片、特征网格、时序堆叠或分支组件，不把所有东西都塞成方框。新增组件也从 tokens 取样式。保持稳定对象 ID；逐条检查连接起终点、方向和分支，导出实际尺寸 PDF。 需要直接用代码出流程图或总览图时，读 [构件库与 recipe](references/recipes.md)，从 `recipes/flowchart_strain.py` 起稿，用 `zoyaplot.flow` 的节点、连线、阶段条和点阵按毫米排版，同样先交结构给作者确认。需由 Graphviz 自动走线时，先确认节点和边的科学含义，再读 [Graphviz 后端](../../docs/GRAPHVIZ.md) 并运行对应 recipe。
6. 👤🔒 **关卡 1：结构。** 作者确认阅读顺序、视觉重心、面积比例和科学关系；可直接圈改或编辑 `.drawio`。未确定的训练/推理分支、参考来源或条件不能靠排版“补齐”。

## 阶段三 · 把真实结果放进去

7. 🤖 **面板。** 普通曲线、散点、Bland–Altman 等用 Matplotlib 与项目样式。仅在复现依赖 SciencePlots 的示例时另装该依赖。多面板数据图（图像块、小多图、指标表、带标注的曲线）先读 [构件库与 recipe](references/recipes.md)，从最接近的 recipe 起稿，用 `zoyaplot` 构件按毫米排版，`save()` 的文字检查清零后再进审图。需要共享行列的热图、侧边统计和分组注释时才读 [组合数据面板](references/composite-panels.md) 并选 Marsilea；排版一律按 [版面与审美规则](references/design-craft.md)；图像按已确认的显示政策处理。每个数据面板保留脚本、源文件/版本、分析单位、预处理和随机种子（有随机过程时），导出 SVG + PDF。只在现有草图内、确有图型选择问题时，用同一份分析展示少量候选，不改变统计方法去追求更好看的差异。
8. 👤🔒 **关卡 2：数据。** 助手准备图面数值与源数据/正文对照，作者抽查。核对分析单位、配对/重复测量、统计量与区间、轴范围、缺失值、色标范围和方向；图像再核对病例、时相、物理尺度与显示条件。排版与平滑不应暗示超出证据的准确性。

## 阶段四 · 看实际成图，再做局部修改

9. 🤖 **审图。** 读 [视觉复查](references/visual-review.md) 与 [版面与审美规则](references/design-craft.md)，先过一遍其中的 7 条检查表，打开最新实际渲染，在 600、660、800 px 分别用同宽 PNG 比较，并查看实际稿件栏宽，再放大密集区、逐条查线。需要实际缩图用 `scripts/preview_widths.py`。按 Rougier 准则、作者反馈和 tokens 列“对象/位置—观察到的问题—建议”，本步不编辑。
10. 🤖 **修改。** 只改相关对象，逐项记“已改 / 未改及原因”，保留保护元素与其他人工修改。修改源 → 导出新版本 → 重新打开复查，同时看相邻元素是否受影响。9 ⇄ 10 最多三轮；仍有问题就明确交给作者，不把轮数用完当成通过。
11. 👤🔒 **关卡 3：选版本。** 同尺寸并排展示候选与剩余问题，作者选择或指定组合。已认可的部分继续保留；选择记录进入 `CHECK.md`。

## 阶段五 · 组装与作者精修

12. 🤖 **组装。** 将选定骨架、数据和图像放入 `dist/templates/zoya_<W>mm.svg`，按背景/面板/文字/标注分层。保留文字、对象 ID、图像尺度和热图色标记录。检查缩放后的真实字号、线宽、panel 间距，保存 `F*_assembled_vNN.svg` 并打开实际渲染。
13. 👤 **Inkscape 精修。** 作者依次检查：对齐；当前 profile 的面板间距与外边距（以不遮挡、不裁剪为前提）；术语/上下标/单位；箭头连接；令牌配色与已经确认的连续色标；视觉层级；无信息装饰。保存 `F*_final_manual.svg`。此后助手只评论该文件，不修改它。
14. 👤 **纸面与色觉。** 按 100% 打印，检查小字细线；灰度打印与色盲模拟，检查颜色区别；遮住图注，确认仍能读出 Step 1 的信息。缺失值不能只靠与零值相近的颜色表示。

## 阶段六 · 检查、解释与签收

15. 🤖 **自动检查。** 运行 `python scripts/check.py F.svg F.pdf --panel-labels a,b`（列表按本图调整），按 [检查范围](../../docs/CHECKS.md) 解释结果。`PASS` 只表示支持的检查通过；`FAIL` 和 `NOT_CHECKED` 必须逐项列出。需要手调时回 Step 13，再重做受影响的 Step 14 检查；助手不修改人工终稿。绘图软件的实际渲染、数据正确性和完整可编辑性还需要人工验收。
16. 👤🔒 **图注与签收。** 助手起草图注并生成全稿图总览，作者逐句确认图注、跨图语义色/字体/线宽、缩写与符号一致性。未自动覆盖的项目保留人工验收证据；未解决项不能伪装成自动通过。作者在 `CHECK.md` 写 `author approved + 日期`，再打包。

## 交付

```text
F3_name/
├── brief.md, sketch.jpg
├── source/    .drawio、面板脚本、数据/图像来源与显示记录、tokens 版本
├── versions/  v01 … vNN
├── review/    关卡批注、实际渲染预览、问题与修改记录
├── final/     F3.svg、F3.pdf、F3.png (600 dpi)、F3_final_manual.svg
└── CHECK.md   自动检查、未覆盖项、纸面检查、溯源和签收
```

## 样式与真实性

- 不用黄、橙黄或橄榄色。离散颜色用令牌白名单；连续色图用 `dist/colormaps.json` 和明确的区域/范围记录，不全局放开任意颜色。
- panel 字母粗体小写，正文为可编辑无衬线文字。论文图采用紧凑排版（正文 7.72 pt、面板字母 10.05 pt），可选大字版 `zoya-screen` 与历史 `zoya-paper` / `paper`。紧凑比较与配套可编辑表格参见 [compact-paper](../compact-paper/SKILL.md)。保持原有作者确认步骤。
- 字号从 SVG/PDF 及最终物理尺寸核对，不从 PNG 猜测。真实图像允许位图，示意结构、连线和标签保持可编辑。
- 不编造数据、图片、来源、作者决定或验收结果；示意内容标 *illustrative*。参考图的科学内容和第三方版权不转移到本项目。

设计借鉴与许可边界见仓库 `CREDITS.md`。六份参考文件仅在相应图型/步骤需要时读取。
