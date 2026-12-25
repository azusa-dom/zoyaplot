# zoyaplot

用 Python 按毫米排版多面板科研图，用同一份数据生成可编辑的 LaTeX 表格。下面三组示例全部使用模拟数据。

[English](README.en.md) · [在线图册](https://azusa-dom.github.io/zoyaplot/) · [图表合订 PDF](docs/assets/gallery/plates.pdf) · [复现示例](#setup) · [下载三张表的 LaTeX 源码](docs/assets/gallery/gallery-tables.tex) · [教程与技能](#guides)

<a id="gallery"></a>

## 01　空间平均会掩盖多少局部变化？

[![模拟环形模型在三个时相的形变与位移场。角度剖面与色带共轴，分区曲线和等高线展示平均范围的影响。](docs/assets/gallery/spatial.png)](docs/assets/gallery/spatial.pdf)

固定局部峰的半高全宽为 30°，取样扇区从 15° 扩大到 120°，保留的局部对比度从 **94.5% 降到 26.6%**。表 1 进一步考察了扇区中心偏离峰值时的变化。

[![表 1。三种特征宽度、四种扇区宽度和三种中心偏移。](docs/assets/gallery/table-1.png)](docs/assets/gallery/gallery-tables.pdf)

[绘图脚本](examples/gallery/spatial.py) · [SVG](docs/assets/gallery/spatial.svg) · [PDF](docs/assets/gallery/spatial.pdf) · [数据](docs/assets/gallery/spatial.csv) · [模型与读图方法](docs/GALLERY.md#spatial)

## 02　相关性很高，误差还会随目标值变化吗？

[![同一组模拟目标的估计值、误差、经验累积分布和分层均值及标准差。](docs/assets/gallery/agreement.png)](docs/assets/gallery/agreement.pdf)

中间一列的相关系数为 **0.967**，总体平均误差只有 **+0.05 mm**。按目标值分层后，最低组平均高估 1.56 mm，最高组平均低估 1.76 mm。表 2 保留各组的样本量、误差分布和超出示例阈值的计数。

[![表 2。同一批目标上三种误差机制的分层和总体结果，含误差分位数及超过 2 mm 的频数。](docs/assets/gallery/table-2.png)](docs/assets/gallery/gallery-tables.pdf)

[绘图脚本](examples/gallery/agreement.py) · [SVG](docs/assets/gallery/agreement.svg) · [PDF](docs/assets/gallery/agreement.pdf) · [配对数据](docs/assets/gallery/targets.csv) · [指标定义](docs/GALLERY.md#agreement)

## 03　波形误差更小，峰值也更准吗？

[![四种平滑窗口的信号和逐次试验误差图，下方比较十二种窗宽下的波形、峰值大小与时刻误差。](docs/assets/gallery/temporal.png)](docs/assets/gallery/temporal.pdf)

在噪声标准差为 0.24 时，窗口从 5 帧增至 11 帧，平均波形 RMSE 从 **0.107 降至 0.099**，峰值幅度 MAE 却从 **0.083 增至 0.231**。表 3 同时给出峰值时刻误差的中位数、四分位数和超过两帧的比例。

[![表 3。三档噪声和四种窗口下的波形与峰值误差，每种条件均使用 96 次配对试验。](docs/assets/gallery/table-3.png)](docs/assets/gallery/gallery-tables.pdf)

[绘图脚本](examples/gallery/temporal.py) · [SVG](docs/assets/gallery/temporal.svg) · [PDF](docs/assets/gallery/temporal.pdf) · [完整窗宽扫描](docs/assets/gallery/sweep.csv) · [模拟与配对](docs/GALLERY.md#temporal)

<a id="start"></a>
<a id="setup"></a>

## 在本地复现

使用 Python 3.10 或更高版本。在 macOS 或 Linux 终端运行以下命令。绘图只需要 Python 环境，不需要对话助手。

```bash
git clone https://github.com/azusa-dom/zoyaplot.git
cd zoyaplot
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
python -m examples.gallery
```

打开 `examples/out/gallery/` 即可查看 PNG、SVG、PDF、CSV 和表格源码。再次运行时用 `python -m examples.gallery --out examples/out/revision` 指定一个新目录，避免覆盖已修改的文件。

只想改表格时，可直接下载 [单文件 LaTeX](docs/assets/gallery/gallery-tables.tex) 和 [三页 PDF](docs/assets/gallery/gallery-tables.pdf)。[复现指南](docs/GALLERY.md) 说明如何从模拟数据重新编译表格、检查导出结果及替换自己的数据。

<a id="guides"></a>

## 按任务选择教程

| 任务 | 从这里开始 |
|---|---|
| 第一次使用 | [五分钟读图](docs/FIRST_FIGURE_zh.md) · [安装与第一张图](docs/TOOLS_zh.md#快速上手) · [排查问题](docs/COAUTHOR_zh.md#troubleshoot) |
| 处理自己的论文 | [定义比较对象与分析单位](docs/COAUTHOR_zh.md#roles) · [紧凑排版和表格技能](docs/COMPACT_PAPER.md) · [完整制图流程](docs/GUIDE_zh.md) |
| 绘制其他图型 | [影像与小多图](docs/TOOLS_zh.md#图廊) · [Graphviz 方法图](docs/GRAPHVIZ.md) · [Matplotlib、draw.io 与 Inkscape](docs/TOOLS_zh.md#切换样式) |
| 检查数据和文件 | [六轮找错练习](docs/PRACTICE_zh.md) · [核对计数与色标](docs/scientific-audit.md) · [SVG 和 PDF 检查范围](docs/CHECKS.md) |

原创代码和工作流采用 [MIT 许可](LICENSE)。第三方素材的来源与使用范围见 [CREDITS](CREDITS.md)。
