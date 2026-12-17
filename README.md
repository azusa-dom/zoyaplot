# zoyaplot

[English](README.en.md) · [快速上手](#快速上手) · [图廊](#图廊) · [核对图中数据](#核对图中数据) · [作图向导](https://azusa-dom.github.io/zoyaplot/) · [作者手册](docs/GUIDE_zh.md)

**按论文的实际尺寸画图，核对图上的分组、色标和排版。** 用 Python 生成 SVG、PDF 和 PNG，或把同一套配色和字号带到 draw.io 与 Inkscape。可以单独用绘图和检查工具，也可以让 [AI 助手](#三步启动)按你的草图协助排版。

![同一个模拟圆环：左图为填满画框而拉伸成椭圆，右图按像素间距恢复等比显示。](docs/assets/examples/geometry_comparison.png)

**同一份数据，为什么左边变成了椭圆？** 这张模拟图像的行间距是 1.4 mm，列间距是 0.7 mm。左图把图像拉满画框，横纵方向的 1 mm 显示长度不同。右图用 `pixel_spacing_mm=(1.4, 0.7)` 保留物理比例。两边都有 10 mm 标尺，只有右边的圆环形状正确。[查看代码](examples/geometry_comparison.py) · [图像校准说明](skills/zoyaplot-figure/references/image-panels.md)

## 快速上手

用 Python 3.10 或更高版本。以下命令适用于 macOS 和 Linux。已经下载源码包？在解压后的项目根目录打开终端，从第三行开始。

```bash
git clone https://github.com/azusa-dom/zoyaplot.git
cd zoyaplot
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
python examples/first_figure.py
python scripts/check.py examples/out/first_figure.svg --panel-labels a
```

![屏幕版模拟信号图：峰值数字贴在曲线上，坐标文字可直接阅读。](docs/assets/examples/first_figure_screen.png)

打开 `examples/out/first_figure.png`。新版快速上手默认用 **160 × 59 mm** 屏幕版，旁边还有同名 SVG 和 PDF。[示例脚本](examples/first_figure.py)中，`Fig()` 和 `fig.content_ax()` 都从同一份默认配置读取画布与紧凑留边。脚本也导出 `first_figure.preview.json`，报告 600、660、800 px 下的名义字号和外沿。不想改原有排版时，`ZOYAPLOT_PROFILE=none` 仍可生成原 90 × 48 mm 的版本。

| 接下来想做什么 | 在项目根目录运行 |
|---|---|
| 复现上面的圆环对比 | `python examples/geometry_comparison.py` |
| 对照 CSV 核对各组计数 | `python -m zoyaplot.audit examples/audit/pass.json` |
| 直接检查一张已有的图 | `python scripts/check.py figure.svg figure.pdf --panel-labels a,b` |
| 用论文风格、做方法图或图像组合 | [切换样式](#切换样式) · [示例脚本](#图廊) · [协作流程](#三步启动) |

安装包提供绘图 API、内置样式和 `zoyaplot.audit`。`scripts/`、示例、AI 技能和设计模板随源码提供，请保留项目目录。PDF 字体检查另需 Poppler 的 `pdffonts`；只查 SVG 不需要它。

## 核对图中数据

总数相同，分组也可能画错。[模拟源表](examples/audit/records.csv)里有 4 条记录。把唯一一条 `segmental` 误画到 `combined`，总数仍是 4，读者看到的结果却不同：

| 类别 | 源表 | [正确示例](examples/audit/pass.json) | [错误示例](examples/audit/fail.json) |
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

**用自己的数据时**，从独立源记录生成 CSV，从实际绘图对象读取柱高和色标，避免用同一张汇总表填写核对的两边。[数据核对指南](docs/scientific-audit.md)给出了 `capture_bars` 和 `capture_heatmap` 的完整示例。程序只比较清单中声明的内容，不能从 PDF 反推数据，也不能判断分类本身是否合理。

## 自动检查器

| 工具 | 能发现什么 | 仍需你核对 |
|---|---|---|
| `Fig.save()` | 过小、出界或疑似重叠的文字 | 标签是否挡住数据，缩印后是否可读 |
| `scripts/check.py` | SVG 画布、字号、线宽、颜色、面板字母；PDF 字体嵌入与字体族 | 图像是否拉伸、遮挡或裁边，箭头是否正确，PDF 是否与 SVG 同版 |
| `python -m zoyaplot.audit` | 逐类计数；同组热图的单位、色限、色图名、归一化与中心 | 数据来源与授权、分组定义、科学解释 |

```bash
python scripts/check.py --profile zoya-screen examples/out/first_figure.svg --json > examples/out/check.json
python scripts/check.py --profile zoya-screen examples/out/first_figure.pdf
```

只有 PNG 时，无法可靠还原文字字号和线宽。遇到复杂 CSS、栅格图或缺少 `pdffonts`，请按 [检查范围](docs/CHECKS.md)处理。两种命令行检查使用上表的三种状态；`Fig.save()` 返回文字问题列表。

使用医学图像时，保留可信的像素间距、方向、裁剪和重采样记录。未知间距就不标毫米。不要把临床原图、身份信息或敏感核对报告提交到公开仓库。请分别标明示意、模拟和实测内容。

## 科研框架图（可选 Graphviz）

[Graphviz 后端与示例](docs/GRAPHVIZ.md)可自动计算连线与分列。默认框架图使用 `zoya-screen` 便于在屏幕和 README 中阅读；`--style paper` 保留之前的紧凑出版版。选装原生 `dot` 或项目内 Graphviz WASM 即可。

[![屏幕版科研验证框架图，较大字号，三列紧凑。](docs/assets/recipes/graphviz_framework_screen.png)](recipes/zoya_paper_graphviz_framework.py)

## 图廊

下面的图都使用构造数据，展示的是版式和工具用法。安装主包后可以直接运行前三份脚本，结果保存在 `recipes/out/`。

**原出版版示例** · [方法图](recipes/flowchart_strain.py)、[几何示例旧排版](examples/geometry_comparison_print.py)及下方的论文图例保留原版字号与图宽。

<details>
<summary>展开查看图像面板、小多图、普通数据图和组合热图</summary>

![模拟图像块、比例尺、放大框与共享色标](docs/assets/recipes/image_tiles_and_scale.png)

**图像面板** · `python recipes/image_tiles_and_scale.py`。把标签、比例尺、局部放大和叠加层放到同一组图像上。[代码](recipes/image_tiles_and_scale.py)

![按列对齐的曲线、误差图和指标表](docs/assets/recipes/small_multiples_and_table.png)

**小多图和指标表** · `python recipes/small_multiples_and_table.py`。每一列展示一种扰动，表格与上方数据图对齐。[代码](recipes/small_multiples_and_table.py)

| [一致性分析示例](examples/example_panels.py) | [组合热图](examples/example_composite.py) |
|---|---|
| ![Bland–Altman 图和分区 ICC 柱图](docs/assets/examples/example.png) | ![与样本数逐行对齐的模拟热图](docs/assets/examples/composite.png) |
| `python -m pip install ".[examples]"` | `python -m pip install ".[composite]"` |
| `python examples/example_panels.py` | `python examples/example_composite.py` |

这两份脚本使用 SciencePlots 样式，组合热图另用 Marsilea。输出保存在 `examples/out/`。演示用的 ICC 和热图数值是预设的，不是根据患者数据统计得到的。

</details>

## 切换样式

[全局默认与 600/660/800 px 实测](docs/readable-defaults.md)

默认是 [`zoya-screen`](profiles/zoya-screen/tokens.json)：字号 8–12 pt、大字白底，分图共用留边和间隔。它既用于 Python、框架图和内置默认示例，也用于重新生成的 Matplotlib、draw.io、Inkscape 令牌及预检。留白靠重排内容减少，不靠裁轴。旧的紧凑出版排版请显式选择 [`zoya-paper`](profiles/zoya-paper/tokens.json) 或 `paper`；`none` 是更早的基础令牌。绘图和检查选同一份配置：

```bash
ZOYAPLOT_PROFILE=paper ZOYAPLOT_OUT=examples/out/paper python examples/first_figure.py
python scripts/check.py --profile paper examples/out/paper/first_figure.svg --panel-labels a
python scripts/build.py --profile paper --out examples/out/paper-style
```

`--profile` 优先于 `ZOYAPLOT_PROFILE`。未指定时使用 `zoya-screen`。如需旧的本机个人配置，显式用 `personal` 读取 `~/.zoyaplot/profile/tokens.json`（文件不会改动）。也可指定含 `tokens.json` 的目录；自定义编译请用独立的 `--out`。找不到显式指定的配置时会报错。[配置说明](skills/zoyaplot-figure/references/recipes.md)

**迁移旧脚本**：`TH.cmap("seq")` 与 `TH.cmap("sequential")` 现在都从白过渡到蓝。若要低值深、高值浅，用 `TH.cmap("seq_r")`。重新出图时核对旧脚本中的 `.reversed()`、色条和图注，避免把方向反转两次。默认色图没有感知均匀性保证，请在最终尺寸下检查灰度和色觉可读性。

### 在三个工具里使用同一套样式

| 工具 | 仓库提供的文件 | 用法 |
|---|---|---|
| Matplotlib | [zoya.mplstyle](dist/zoya.mplstyle) | `plt.style.use("dist/zoya.mplstyle")`，或直接使用 `Fig` |
| draw.io | [形状库](dist/zoya_drawio_library.xml) | 选择 File → Open Library，打开 XML 文件 |
| Inkscape | [色板](dist/zoya_palette.gpl) · [分层模板](dist/templates/) | 导入色板，按最终版心宽度选择模板 |

`dist/` 已包含屏幕优先的默认文件。改了默认配置后运行 `python scripts/build.py --profile zoya-screen` 重新生成，再用 `python scripts/specimen.py` 生成新的 A4 样张。如果你在别的项目中使用已安装的包，也要重新安装。已有绘图文件不会自动改色。

## 三步启动

想让 AI 协助作图时，再安装技能。你负责决定科学内容、选择素材并确认结构、数据和版本。详细步骤见[网页版向导](https://azusa-dom.github.io/zoyaplot/)。

<p align="center">
  <img src="docs/assets/start_steps.svg" alt="三步启动：1 装技能，在 Claude Code 里输入两行命令；2 说一句话，流程由技能负责；3 每步回复 pass、pass with notes 或 redo" width="100%">
</p>

### 1. 装技能

在 Claude Code 里输入这两行，只需一次：

```text
/plugin marketplace add azusa-dom/zoyaplot
/plugin install zoyaplot@zoyaplot
```

> 使用 Codex 或其他助手：在项目目录中指定 [AGENTS.md](AGENTS.md) 和 [作图技能](skills/zoyaplot-figure/SKILL.md)，让助手逐步执行。安装 Python 包不会自动安装 AI 技能。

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

在 `CHECK.md` 中分别记录作者决定、日期和模型建议。把含有未公开研究内容的记录保留在受控项目目录。

---

## 逐步说明

[![作图协作流程：样式准备、结构、数据、选版、精修和签收](docs/assets/workflow.png)](docs/assets/workflow.pdf)

[打开大图](docs/assets/workflow.pdf) · [完整步骤](docs/GUIDE_zh.md) · [流程图源码](docs/assets/make_workflow.py)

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

保存绘图脚本、实际配置、数据版本、源图和导出文件，记录手工修改与未覆盖项。返修时先用相同版本重画，再对照最终 SVG、PDF 和图注。布局可参考[审图清单](skills/zoyaplot-figure/references/design-craft.md)。

本地运行测试并构建 Python 安装包：

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build --outdir wheelhouse
```

[自动化测试配置](.github/workflows/tests.yml)包含源码测试、从源代码包构建 wheel、在项目目录外试跑示例和核对导出的图。`wheelhouse/` 用于安装包，`dist/` 用于样式文件，二者分开保存。

## 来源与许可

zoyaplot 的原创代码与工作流采用 [MIT](LICENSE) 许可。第三方配色、字体、数据和图像需按各自的条款使用。[来源清单](CREDITS.md)列出了参考项目、使用方式和许可信息。

**再发布前请核对配色来源。** [色板记录](palettes/sources.json)里部分候选值标为 `recalled`，核心配色注明参考了 [figures4papers](https://github.com/ChenLiu-1996/figures4papers/blob/main/LICENSE)（CC BY-NC 4.0）。如不确定能否按预期用途分发，请先取得许可或替换相关素材，再重新生成样式和预览。

[扩展约定](docs/MAKING_SKILLS.md) · [技能源码](skills/zoyaplot-figure/SKILL.md) · [检查器说明](docs/CHECKS.md) · [图中数据核对指南](docs/scientific-audit.md)
