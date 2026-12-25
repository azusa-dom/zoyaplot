# 安装与工具参考

[首页](../README.md) · [复现四组图表](GALLERY.md) · [检查数据](#核对图中数据) · [检查文件](#自动检查器) · [其他图型](#图廊) · [切换样式](#切换样式) · [English](TOOLS_en.md)

## 快速上手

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

![模拟信号图：峰值数字贴在曲线上，坐标文字可直接阅读。](assets/examples/first_figure_v107.png)

打开 `examples/out/first_figure.png`。图幅为 **160 × 52 mm**，同一目录有 SVG 和 PDF。[示例脚本](../examples/first_figure.py)中，`Fig()` 和 `fig.content_ax()` 都从同一份默认配置读取画布与紧凑留边。脚本也导出 `first_figure.preview.json`，报告 600、660、800 px 下的名义字号和外沿。不想改原有排版时，`ZOYAPLOT_PROFILE=none` 仍可生成原 90 × 48 mm 的版本。

| 接下来想做什么 | 在项目根目录运行 |
|---|---|
| 复现[圆环比例实验](#图像比例示例) | `python examples/geometry_comparison.py` |
| 跟着作者–AI 协作流程画一张统计图 | `ZOYAPLOT_PROFILE=zoya-screen python examples/coauthor_counts.py` · [完整步骤](COAUTHOR_zh.md#counts) |
| 按 600/660/800 px 看同一张图 | `python scripts/preview_widths.py examples/out/first_figure.png --out examples/out/review` |
| 对照 CSV 核对各组计数 | `python -m zoyaplot.audit examples/audit/pass.json` |
| 直接检查一张已有的图 | `python scripts/check.py figure.svg figure.pdf --panel-labels a,b` |
| 用论文风格、做方法图或图像组合 | [切换样式](#切换样式) · [示例脚本](#图廊) · [协作流程](#三步启动) |

安装包提供绘图 API、内置样式和 `zoyaplot.audit`。`scripts/`、示例、AI 技能和设计模板随源码提供，请保留项目目录。PDF 字体检查另需 Poppler 的 `pdffonts`；只查 SVG 不需要它。

<a id="first-figure-run"></a>

## 复现入门的两张图

在上面装好项目后，从根目录运行。这组屏幕阅读练习指定大字号。两个版本保持分组和轴限一致，初稿额外留出上下空白。

```bash
ZOYAPLOT_PROFILE=zoya-screen python examples/coauthor_counts.py --draft-layout
ZOYAPLOT_PROFILE=zoya-screen python examples/coauthor_counts.py
python scripts/preview_widths.py examples/out/coauthor/coauthor_counts_draft.png --out examples/out/review/tutorial
python scripts/preview_widths.py examples/out/coauthor/coauthor_counts.png --out examples/out/review/tutorial
```

打开 `examples/out/review/tutorial/coauthor_counts_draft-660px.png` 和 `coauthor_counts-660px.png`。两版数据清单一致；脚本与绘制过程见 [coauthor_counts.py](../examples/coauthor_counts.py)。

## 核对图中数据

总数相同，分组也可能画错。[模拟源表](../examples/audit/records.csv)里有 4 条记录。把唯一一条 `segmental` 误画到 `combined`，总数仍是 4，读者看到的结果却不同：

| 类别 | 源表 | [正确示例](../examples/audit/pass.json) | [错误示例](../examples/audit/fail.json) |
|---|---:|---:|---:|
| global | 3 | 3 | 3 |
| combined | 0 | 0 | **1** |
| segmental | 1 | 1 | **0** |
| 合计 | 4 | 4 | 4 |

```bash
python -m zoyaplot.audit examples/audit/pass.json
python -m zoyaplot.audit examples/audit/fail.json --json
python -m zoyaplot.audit examples/audit/review.json
```

三条命令请分别运行。第二条故意放入错误，还把两张待比较热图的百分数和小数混用。第三条把图像来源和训练、推理、评估参考的角色留给作者判断。

| 结果 | 退出码 | 接下来做什么 |
|---|---:|---|
| `PASS` | 0 | 本次覆盖的项目一致。继续检查最终渲染图和图注。 |
| `FAIL` | 1 | 修正不一致或无效的输入，再运行。 |
| `NOT_CHECKED` | 2 | 有项目需要人工确认，或工具缺少判断条件。在 `CHECK.md` 记录依据，保留原始状态。 |

**用自己的数据时**，从独立源记录生成 CSV，从实际绘图对象读取柱高和色标，避免用同一张汇总表填写核对的两边。[数据核对指南](scientific-audit.md)给出了 `capture_bars` 和 `capture_heatmap` 的完整示例。程序只比较清单中声明的内容，不能从 PDF 反推数据，也不能判断分类本身是否合理。

## 自动检查器

| 工具 | 能发现什么 | 仍需你核对 |
|---|---|---|
| `Fig.save()` | 过小、出界或疑似重叠的文字 | 标签是否挡住数据，缩印后是否可读 |
| `scripts/check.py` | SVG 画布、字号、线宽、颜色、面板字母；PDF 字体嵌入与字体族 | 图像是否拉伸、遮挡或裁边，箭头是否正确，PDF 是否与 SVG 同版 |
| `python -m zoyaplot.audit` | 逐类计数；同组热图的单位、色限、色图名、归一化与中心 | 数据来源与授权、分组定义、科学解释 |

```bash
python scripts/check.py examples/out/first_figure.svg --json > examples/out/check.json
python scripts/check.py examples/out/first_figure.pdf
```

只有 PNG 时，无法可靠还原文字字号和线宽。遇到复杂 CSS、栅格图或缺少 `pdffonts`，请按 [检查范围](CHECKS.md)处理。两种命令行检查使用上表的三种状态；`Fig.save()` 返回文字问题列表。

使用医学图像时，保留可信的像素间距、方向、裁剪和重采样记录。未知间距就不标毫米。不要把临床原图、身份信息或敏感核对报告提交到公开仓库。请分别标明示意、模拟和实测内容。

## 科研框架图（可选 Graphviz）

[Graphviz 后端与示例](GRAPHVIZ.md)可自动计算连线与分列。示例采用三列布局。`--style screen` 提供大字版，`--style paper` 保留之前的紧凑出版版。选装原生 `dot` 或项目内 Graphviz WASM 即可。

[![科研验证框架图，三列紧凑。](assets/recipes/graphviz_framework_v107.png)](../recipes/zoya_paper_graphviz_framework.py)

## 图廊

新图表请看[模拟实验与复现指南](GALLERY.md)。下面的示例覆盖其他图型，也都使用模拟数据或示意内容。

[![从观察到测量的示意流程](assets/recipes/flowchart_strain.png)](../recipes/flowchart_strain.py)

用 `python recipes/flowchart_strain.py` 绘制方法图。它与下方的图像块、小多图脚本都将结果写入 `recipes/out/`，保留各自的示例字号和图幅。[历史图像比例示例](../examples/geometry_comparison_print.py)

<details>
<summary>展开查看图像面板、小多图、普通数据图和组合热图</summary>

![模拟图像块、比例尺、放大框与共享色标](assets/recipes/image_tiles_and_scale.png)

**图像面板** · `python recipes/image_tiles_and_scale.py`。把标签、比例尺、局部放大和叠加层放到同一组图像上。[代码](../recipes/image_tiles_and_scale.py)

![按列对齐的曲线、误差图和指标表](assets/recipes/small_multiples_and_table.png)

**小多图和指标表** · `python recipes/small_multiples_and_table.py`。每一列展示一种扰动，表格与上方数据图对齐。[代码](../recipes/small_multiples_and_table.py)

| [一致性分析示例](../examples/example_panels.py) | [组合热图](../examples/example_composite.py) |
|---|---|
| ![Bland–Altman 图和分区 ICC 柱图](assets/examples/example.png) | ![与样本数逐行对齐的模拟热图](assets/examples/composite.png) |
| `python -m pip install ".[examples]"` | `python -m pip install ".[composite]"` |
| `python examples/example_panels.py` | `python examples/example_composite.py` |

这两份脚本使用 SciencePlots 样式，组合热图另用 Marsilea。输出保存在 `examples/out/`。演示用的 ICC 和热图数值是预设的，不是根据患者数据统计得到的。

</details>

## 切换样式

[版面尺寸与屏幕预览](readable-defaults.md)

[论文图样式](../profiles/v107/tokens.json)使用白底蓝红对照，面板字母 10.05 pt，标题 8.35 pt，正文 7.72 pt，刻度 7 pt。先确定要比较的对象，再决定画布的高宽与面板位置。网页或投影需要更大的文字时选 [`zoya-screen`](../profiles/zoya-screen/tokens.json)。历史印刷版仍可选 `zoya-paper` 和 `paper`。

```bash
ZOYAPLOT_PROFILE=paper ZOYAPLOT_OUT=examples/out/paper python examples/first_figure.py
python scripts/check.py --profile paper examples/out/paper/first_figure.svg --panel-labels a
python scripts/build.py --profile paper --out examples/out/paper-style
```

`--profile` 优先于 `ZOYAPLOT_PROFILE`。如需旧的本机个人配置，显式用 `personal` 读取 `~/.zoyaplot/profile/tokens.json`（文件不会改动）。也可指定含 `tokens.json` 的目录；自定义编译请用独立的 `--out`。找不到显式指定的配置时会报错。[配置说明](../skills/zoyaplot-figure/references/recipes.md)

**迁移旧脚本**：`TH.cmap("seq")` 与 `TH.cmap("sequential")` 现在都从白过渡到蓝。若要低值深、高值浅，用 `TH.cmap("seq_r")`。重新出图时核对旧脚本中的 `.reversed()`、色条和图注，避免把方向反转两次。默认色图没有感知均匀性保证，请在最终尺寸下检查灰度和色觉可读性。

### 在三个工具里使用同一套样式

| 工具 | 仓库提供的文件 | 用法 |
|---|---|---|
| Matplotlib | [zoya.mplstyle](../dist/zoya.mplstyle) | `plt.style.use("dist/zoya.mplstyle")`，或直接使用 `Fig` |
| draw.io | [形状库](../dist/zoya_drawio_library.xml) | 选择 File → Open Library，打开 XML 文件 |
| Inkscape | [色板](../dist/zoya_palette.gpl) · [分层模板](../dist/templates/) | 导入色板，按最终版心宽度选择模板 |

`dist/` 提供已编译的论文图样式。修改配置后，在未设置 `ZOYAPLOT_PROFILE` 的终端运行 `python scripts/build.py` 重新生成，再用 `python scripts/specimen.py` 生成新的 A4 样张。如果你在别的项目中使用已安装的包，也要重新安装。已有绘图文件不会自动改色。

## 三步启动

以下内容适合希望在对话助手中使用[制图流程](COAUTHOR_zh.md)的作者。只运行 Python 示例可以跳过这一节。

### 1. 把项目和约束交给助手

请助手读取本项目里的 [AGENTS.md](../AGENTS.md) 和 [作图技能](../skills/zoyaplot-figure/SKILL.md)，告知它可访问的数据和参考图。安装 Python 包并不会安装 AI 技能。不用 AI 也能手动运行所有示例。

### 2. 确认后再画、看过后再改

提示词中请写清分析目标与不可改动的条件。

```text
用 zoyaplot-figure 帮我画科研图。先将主张、证据、需要比较的量、
每个面板的作用和不能动的条件写出来，等我确认后再排版。
按目标栏宽紧凑排版，把 SVG、Python 源和 600 / 660 / 800 px 预览一起交给我。
不要改数据、单位、轴限或统计。修改时只动我指出的对象，保留之前的版本。
```

[看统计图的完整提问和验收](COAUTHOR_zh.md#counts) · [看 Graphviz 框架图的完整提问和验收](COAUTHOR_zh.md#framework)

### 3. 每步回复

需要作者判断时，助手应停下，说明已准备的文件、待决事项和完成标准。可以用以下三种回复推进：

| 你回复 | 含义 |
|---|---|
| `pass` | 这一步通过，进入下一步 |
| `pass with notes: …` | 通过，同时记下要带到后面的修改 |
| `redo: …` | 这一步重做，写明哪里要改 |

在 `CHECK.md` 中分别记录作者决定、日期和模型建议。把含有未公开研究内容的记录保留在受控项目目录。

---

## 逐步说明

[![作图协作流程：样式准备、结构、数据、选版、精修和签收](assets/workflow.png)](assets/workflow.pdf)

图中 b 和 c 的参数对应早期基础样式，当前尺寸请看[配置说明](readable-defaults.md)。

[打开流程图](assets/workflow.pdf) · [完整步骤](GUIDE_zh.md) · [流程图源码](assets/make_workflow.py)

<details>
<summary>展开 Step 0–16：每一步由谁负责、需要什么、交付什么</summary>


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

</details>

## 保存和复查

保存绘图脚本、实际配置、数据版本、源图和导出文件，记录手工修改与未覆盖项。返修时先用相同版本重画，再对照最终 SVG、PDF 和图注。布局可参考[审图清单](../skills/zoyaplot-figure/references/design-craft.md)。

本地运行测试并构建 Python 安装包：

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build --outdir wheelhouse
```

[自动化测试配置](../.github/workflows/tests.yml)包含源码测试、从源代码包构建 wheel、在项目目录外试跑示例和核对导出的图。`wheelhouse/` 用于安装包，`dist/` 用于样式文件，二者分开保存。

## 来源与许可

zoyaplot 的原创代码与工作流采用 [MIT](../LICENSE) 许可。第三方配色、字体、数据和图像需按各自的条款使用。[来源清单](../CREDITS.md)列出了参考项目、使用方式和许可信息。

**再发布前请核对配色来源。** [色板记录](../palettes/sources.json)里部分候选值标为 `recalled`，核心配色注明参考了 [figures4papers](https://github.com/ChenLiu-1996/figures4papers/blob/main/LICENSE)（CC BY-NC 4.0）。如不确定能否按预期用途分发，请先取得许可或替换相关素材，再重新生成样式和预览。

[扩展约定](MAKING_SKILLS.md) · [技能源码](../skills/zoyaplot-figure/SKILL.md) · [检查器说明](CHECKS.md) · [图中数据核对指南](scientific-audit.md)

## 图像比例示例

![同一个模拟圆环：左图为填满画框而拉伸成椭圆，右图按像素间距恢复等比显示。](assets/examples/geometry_comparison.png)

**同一份数据，为什么左边变成了椭圆？** 这张模拟图像的行间距是 1.4 mm，列间距是 0.7 mm。左图把图像拉满画框，横纵方向的 1 mm 显示长度不同。右图用 `pixel_spacing_mm=(1.4, 0.7)` 保留物理比例。两边都有 10 mm 标尺，只有右边的圆环形状正确。[查看代码](../examples/geometry_comparison.py) · [图像校准说明](../skills/zoyaplot-figure/references/image-panels.md)
