# Compact Paper · 紧凑科研图表

[中文首页](../README.md) · [English home](../README.en.md) · [Skill](../skills/compact-paper/SKILL.md) · [Figure profile](../profiles/v107/tokens.json) · [Table macros](../skills/compact-paper/assets/compact-tables.tex)

作者和 AI 逐轮确定图表内容与版式。先用实际栏宽试排一张图或几行表格，确认风格和结构，再填入完整数据。作者核对来源、批注修改、比较版本并确认定稿。[协作指南](../README.md#review) · [Review process](../README.en.md#review)

For a manuscript, the assistant shows a small typeset sample and waits for the author to confirm its content, grouping and style. The author then checks the populated draft against the source, reviews revisions and signs off on the chosen version.

## Choose a workflow · 选择入口

| 任务 | 使用方式 |
|---|---|
| Python 绘图 | 按毫米确定画布与坐标轴位置。单幅图的高度、行列和分面按需设置 |
| 紧凑论文图表 | `$compact-paper` 对齐要比较的对象，按实际内容分配面积。默认白底红蓝图和黑白表 |
| 完整制图协作 | `zoyaplot-figure` 保留作者参与的草图、数据核验、选版和签收流程，可同时使用紧凑排版规则 |
| 只需 LaTeX | 复制 [compact-tables.tex](../skills/compact-paper/assets/compact-tables.tex)，按文件头载入依赖。[下载独立示例](assets/gallery/gallery-tables.tex) |

## Install the skill · 安装技能

### Codex

Clone the repository, then copy the entire skill folder into your Codex skills directory. The following command stops if the destination already exists. If you already cloned the repository, run the last command from its root. The Python wheel and the skill are installed separately.

```bash
git clone https://github.com/azusa-dom/zoyaplot.git
cd zoyaplot
python3 -c 'import os,shutil,pathlib; root=pathlib.Path(os.environ.get("CODEX_HOME") or pathlib.Path.home()/".codex"); shutil.copytree("skills/compact-paper",root/"skills"/"compact-paper")'
```

在支持技能的会话里指定材料和范围，例如：

```text
$compact-paper 请对照 [手稿路径] 和 [数据路径] 检查 [图号或表号]，用红蓝对照图和紧凑黑白表排版。
先给我看面板草图、表头与样例行，等我确认结构和风格再继续。
逐项保留数据、单位、误差区间和引用。主图按实验条件对齐，表格按主要终点分组。
若有重复，先解释每处独有的信息和合并代价。另存可编辑源，并核对实际栏宽下的渲染效果。
```

```text
Use $compact-paper to lay out my figure and table at the manuscript column width.
Show the draft structure and style first. Wait for my feedback at each review.
Keep all observations, panels, intervals and citations. Group by the scientific
comparison. Flag possible duplication for author review before removing anything.
```

### Claude Code

在 Claude Code 中添加插件市场并安装 zoyaplot。Python 运行环境需另行安装。For the Python examples, keep a local checkout and follow the [setup guide](TOOLS_en.md#quick-start).

```text
/plugin marketplace add azusa-dom/zoyaplot
/plugin install zoyaplot@zoyaplot
```

## Reproduce the example · 复现示例

需要完整的多面板示例时，请查看[四组模拟实验](GALLERY.md)和[可直接编译的 LaTeX 表格](assets/gallery/gallery-tables.tex)。下面用一个小例子演示如何让图和表共用数据。

![同样的 RMSE，两种不同的峰值误差。曲线和表由同一组解析信号计算。](assets/examples/compact_paper.png)

**图和表共用一组数据。** 蓝线降低了振幅，红线把波形延后了 1/16 个周期。两者的 RMSE 均为 0.2759，只有红线保留了原峰值大小，只有蓝线保留了原峰值时刻。左图用于比较波形，右图定位误差，表格给出精确到四位小数的值。这是用正弦函数构造的教学示例。

The curves and the editable table come from the same 256 samples over one cycle. For a reference sine wave, set the delay to d = 1/16 cycles and multiply the undelayed signal by 1 − 2 sin(πd) to construct the attenuated signal. The two errors have the same RMS, √2 sin(πd), but different consequences for peak amplitude and timing. See the [script](../examples/compact_paper.py) and [LaTeX example](../examples/compact_paper.tex).

From the repository root in a Python 3.10+ virtual environment, run the following. The last line needs Tectonic with the LaTeX packages requested in the example. An existing output set is protected. Set `ZOYAPLOT_OUT` to a fresh directory for another run and use that directory for checks and compilation.

```bash
python -m pip install .
python -m examples.compact_paper
python scripts/check.py --panel-labels a,b examples/out/compact-paper/signals.svg examples/out/compact-paper/signals.pdf
(cd examples/out/compact-paper && tectonic comparison.tex)
```

`signals.csv` contains the sampled values. `signals.svg` retains live text, `signals.pdf` is the chart used by the example, and `rows.tex` supplies editable rows to `comparison.tex`. The optional blue table treatment is enabled by defining `\CompactBlueTables` before loading the style. Define `\CompactNativeCaption` to keep the document class caption settings. These are design choices. Check the target venue's requirements.

**替换成自己的研究内容时**，先确定读者要同时比较哪些对象、应固定哪些条件、哪些结论仍缺参照。为不同任务重新决定面板顺序、共享轴、列宽和标题。图表源文件要能追溯到同一批数据。独立绘图模块读取技能内的 `assets/tokens.json`，保留该目录结构。修改[论文图配置](../profiles/v107/tokens.json)后，在未设置 `ZOYAPLOT_PROFILE` 的终端运行 `python scripts/build.py` 同步参数。

For larger on-screen labels, try `ZOYAPLOT_PROFILE=zoya-screen python examples/first_figure.py` and check with `--profile zoya-screen`. The signal comparison example reads the bundled manuscript profile. See [the profile guide](readable-defaults.md).
