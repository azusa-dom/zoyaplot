# 模拟实验与复现指南 · Reproducing the gallery

[中文图册](../README.md) · [Gallery in English](../README.en.md) · [绘图代码 / Code](../examples/gallery) · [图表合订版 / Paired PDF](assets/gallery/plates.pdf) · [Tables · LaTeX](assets/gallery/gallery-tables.tex) · [Tables · PDF](assets/gallery/gallery-tables.pdf)

本页记录[图表样例](../README.md#gallery)的模拟设定与数值。制作自己的论文图表时，请从[作者和 AI 的协作流程](../README.md#start)开始。

四组实验都由公式或固定种子的伪随机数生成。示例中的毫米、阈值和参数用于解释模拟模型，没有使用患者影像或真实研究记录。下文的结果只适用于给定的模型和取样条件。

These examples use analytic signals and seeded noise. They illustrate measurement and layout choices. The thresholds have no clinical interpretation.

## 复现与导出 · Build and export

先按照[中文安装说明](../README.md#setup)或 [English instructions](../README.en.md#setup) 创建环境并安装项目。以下命令从仓库根目录运行，选一条即可。图和表格源码只依赖主包。第二条命令还需要 Tectonic 编译 LaTeX 和 Poppler 的 `pdftoppm` 渲染表格预览。

Choose one command after installing the project. Both write four figures, the underlying CSV files and editable table sources. The second command also compiles the tables with Tectonic and renders four previews with Poppler. Output folders must be new.

```bash
python -m examples.gallery --out examples/out/figures
python -m examples.gallery --tables --out examples/out/print
```

| 输出 / Files | 用途 / Purpose |
|---|---|
| `spatial`, `agreement`, `temporal`, `wave` | 同名 SVG、PDF、PNG 和汇总 CSV。SVG 保持标签可编辑，像素场仍为栅格图层。Each stem identifies one study. |
| `targets.csv`, `pulses.csv`, `sweep.csv`, `profiles.csv` | 配对目标、参考信号和标准噪声、完整窗宽扫描与三维曲面中部剖面。Matched observations, noise draws, filter sweep and mid-height profiles. |
| `tables.tex` + `*-rows.tex` | 分文件版。列分组与数值行分开，适合替换数据。Modular version for changing the inputs. |
| `plates.tex` | 每页包含一张图、图注和对应的表。With `--tables`, `plates.pdf` pairs each figure with its caption and table. |
| `gallery-tables.tex` | 包含宏与数值的单文件版，可独立用 Tectonic 编译。Standalone copy with all four tables. |

同一运行生成两个版本的表格，之后手动改其中一个文件不会同步到另一份。若替换数据，先改分析代码，再从新目录重新生成。For manuscript integration, keep your document class and caption rules. Copy the compatible [table macros](../skills/compact-paper/assets/compact-tables.tex), one table body and its rows into your project. The preview wrapper belongs only to the standalone example.

<a id="spatial"></a>

## 01　局部位移与取样窗口 · Angular averaging

[Figure](assets/gallery/spatial.pdf) · [Model](../examples/gallery/spatial.py) · [Table 1](assets/gallery/spatial.csv)

左上三幅图展示同一个环形网格在周期的 0%、25% 和 50% 时刻的形变。下排把向内位移画在固定的参考网格上，中心数字是该时相的最大位移（mm）。虚线夹角为 30°。左下曲线和色带共享角度轴。右上红色扇形标出平均范围，曲线分别表示中心点和扇区均值。右下等高线给出保留率，红点对应半高全宽 30° 的四种取样宽度。

The undeformed annulus has radii 16 and 29 mm. A 360 × 360 grid spans 68 mm per side. The upper row shows a deformed analytic grid with direction arrows. The lower row shows inward displacement in reference coordinates on a common 0–8 mm scale. Angle θ is in degrees clockwise from the top. At cycle fraction t and feature width w, displacement is

$$u(\theta,t) = [2 + 6\exp(-4\ln(2)(\theta/w)^2)]\sin^2(\pi t)\ \mathrm{mm}.$$

At peak phase, the point maximum is 8 mm. For a sector average centred at offset δ, the retained fraction is the mean excess above 2 mm divided by 6 mm. Integrating the Gaussian with the error function gives the table values. At w = 30°, a centred 15° window retains 94.5% of the excess. With 20° miscentring it retains 31.5%. A centred 120° window retains 26.6%. A narrower sector can be more sensitive to position.

<a id="agreement"></a>

## 02　分层误差 · Target-dependent errors

[Figure](assets/gallery/agreement.pdf) · [Model](../examples/gallery/agreement.py) · [Targets](assets/gallery/targets.csv) · [Table 2](assets/gallery/agreement.csv)

每列固定一种误差机制。上排是估计值与目标值，黑色虚线表示两者相等，下排是对应的有符号误差。下方累积分布显示误差落入各个绝对阈值的比例，分层图给出各组的均值和一个样本标准差。图中的区间描述误差离散程度，不能解读为均值的置信区间。

For each of 240 evenly spaced bin midpoints x between 4 and 20 mm, the three estimates share one standard normal draw z (NumPy seed 752).

| Mechanism | Estimate (mm) |
|---|---|
| Offset | `x + 1.4 + 0.85z` |
| Compression | `12 + 0.72(x − 12) + 0.85z` |
| Rising noise | `x + [0.25 + 0.15(x − 4)]z` |

Errors are estimate minus target. Each 4 mm interval contains 60 targets. Pearson’s r measures linear association. The empirical cumulative distribution at threshold c counts absolute errors ≤ c divided by 240. The table reports the complementary count at 2 mm. P5 and P95 are empirical percentiles. Pooled metrics are recomputed from the 240 errors for each mechanism. The three estimates of a given target are paired. For compression, r = 0.967. The pooled mean error is +0.05 mm, compared with +1.56 mm and −1.76 mm in the lowest and highest strata.

<a id="temporal"></a>

## 03　平滑与峰值 · Waveform and peak errors

[Figure](assets/gallery/temporal.pdf) · [Model](../examples/gallery/temporal.py) · [Reference and noise](assets/gallery/pulses.csv) · [All windows](assets/gallery/sweep.csv) · [Table 3](assets/gallery/temporal.csv)

每列先展示第 1 次模拟，再按相同顺序展开全部 96 次试验。热图用相同色限显示平滑信号减去参考信号的差值。下排曲线给出三个终点的均值，表 3 另列时刻绝对误差的中位数与四分位数。窗宽的选择取决于要保留的信号特征。

The 80-frame reference is the sum of Gaussian peaks with centres 30 and 50, standard deviations 4 and 7 frames, and amplitudes 1 and 0.36. A fixed 96 × 80 standard normal array (seed 391) is scaled to each noise level and reused across windows. All windows are centred circular moving averages. Width 1 is the raw signal. Panel a uses noise SD 0.12 and a common signed error scale from −0.65 to +0.65. Panel b covers every odd width from 1 to 23 frames.

Waveform RMSE is computed within each trial before averaging. Peak amplitude error is the difference of sampled maxima. Timing error uses the absolute difference between their frame indices, with the first occurrence used for ties. MAE denotes mean absolute error. At noise SD 0.24, extending the window from 5 to 11 frames changes mean RMSE from 0.107 to 0.099 and peak MAE from 0.083 to 0.231. Across the examples SD uses n − 1, and quantiles use linear interpolation.

<a id="wave"></a>

## 04　三维曲面上的角向平滑 · Angular smoothing on a shell

[图](assets/gallery/wave.pdf) · [代码](../examples/gallery/wave.py) · [剖面 CSV](assets/gallery/profiles.csv) · [统计结果 CSV](assets/gallery/wave.csv) · [两版对照](../README.md#compare)

这是一个解析曲面模型。几何参数、角度和时间仅用于演示信号处理，不代表特定器官或患者测量。初稿 `wave-draft.png` 和改稿 `wave.png` 来自同一个函数，数据及色限一致。两版的中排交换了左右顺序。改稿第 a、c、e 面板沿竖直方向共享时相，b、d、f 用于解释连续变化和窗宽效应。

Let $h$ denote normalised height, $p$ the fraction of a cycle, $\phi=2\pi p$ and $\theta$ the azimuth in radians. The shell has radius $29\sqrt{1-[0.96(1-h)]^2}+u$ mm and height coordinate $62(h-0.54)$ mm. The radial offset $u$ is relative to the undeformed radius. It need not vanish at phase zero. With $x=\theta+1.7(h-0.5)-\phi$ and $q=0.5+0.26\sin\phi$, the three components in millimetres are

$$u_2 = 2.7(0.8+0.2\cos\phi)\cos(2x),$$
$$u_3 = 1.4[0.7+0.3\cos(2\phi-0.5)]\sin(3x+\phi),$$
$$u_5 = 1.15[0.2+0.8\exp(-((h-q)/0.30)^2)]\cos(5x+1.65\sin(6h+\phi)-2\phi).$$

The 72 × 36 mesh uses the mean of the four vertex offsets for each face. The projection is orthographic. The mesh and phase–angle map share a range of ±5.5 mm. The error maps use ±2 mm. The dashed transect is at half height. The markers in the profiles and time course denote the same four samples at 0°. The signed gain for a centred angular mean of full width $w$ in degrees at order $k$ is $\sin(k\pi w/360)/(k\pi w/360)$, with limit one at zero. Panel f shows orders 1 through 8. Only 2, 3 and 5 are present in this field.

表 4 的每一行在 101 个等距高度（含端点）和 360 个角度（−180° 到 179°）上计算平滑值减原值。36,360 个网格点等权，未按曲面面积加权，也不是独立样本。P95 和 Max 取绝对误差的分位数及最大值。Field 和 Mean 是两张场分别取最大值，二者可出现在不同位置。选择 20% 时相及 60° 窗宽时，图中显示 0.55 mm，表中显示 0.551 mm，两者来自同一个未舍入的均方根误差。

### 交互与原图 · Interactive view and paper export

[旋转曲面](https://azusa-dom.github.io/zoyaplot/#wave-live) · [论文原图](https://azusa-dom.github.io/zoyaplot/#wave-paper) · [数值模型](shell-model.js) · [WebGL 网格](shell-renderer.js) · [图表绘制](shell-plots.js) · [联动控制](shell-player.js)

四个视角共用一台正交相机。拖动任意曲面或用方向键旋转，双击或按 Home 恢复相机。相机旋转不会改变坐标系内的取样角或误差值。首列时相滑块的步长为 0.1 个百分点，其余三列各晚 20、40、60 个百分点，按一个周期取余。点击“复位”会恢复四个论文时相、0° 取样角和 60° 窗宽。首页的四组原图与配表同时列在下方，保留各自的静态导出值。点击 [20%](https://azusa-dom.github.io/zoyaplot/#phase-20) 可直接将时间轴定位到该时相。

The browser rebuilds each shell from a 72 × 36 mesh and uses a depth buffer in WebGL 2. A canvas fallback projects the same 3D vertices and sorts faces by mean depth. The fallback can differ near occlusion boundaries. Error maps and RMS use a separate 360 × 101 grid. Panels b and d show an entire cycle so their phase markers move as time changes. Dragging a mid-height transect changes the local trace. Gain in panel f varies with window width and harmonic order only. The interactive readout uses three decimals to match the table.

The ordinary guide has no build step or runtime libraries. Open `docs/index.html` locally. To recreate the README animation, use Python with Playwright, Chrome and FFmpeg and run `python scripts/capture_shell_demo.py /path/to/new-preview.gif`. The optional recorder captures real pointer drags on the local page. It requires a new output file. The [parity tests](../tests/test_shell_model.py) compare browser calculations with the Python model when Node.js is installed.

## 自检与迁移 · Check before reuse

```bash
python -m unittest discover -s tests -p 'test_gallery.py'
python scripts/check.py --panel-labels a,b,c examples/out/print/agreement.svg examples/out/print/agreement.pdf
```

检查命令以上面的 `print` 目录为例，按实际输出路径调整。空间、时序与曲面图的面板分别为 `a,b,c,d`、`a,b` 和 `a,b,c,d,e,f`。这三张图含栅格层，检查器会返回 `NOT_CHECKED`，需要核对来源、采样、插值、色限和实际导出。灰度打印时，色带两端可能呈现相近的灰色。判断正负或读取绝对量值时，请对照彩色图、剖面及 CSV。详见[检查范围](CHECKS.md)。

The ends of the colour scales may look similar in grayscale. Use the colour original, profiles and CSVs to interpret values and signs. For your own data, define the unit of analysis, pairing, missing values, reference, sampling scale and uncertainty first. Keep the same axes and colour scales for comparable quantities. Recompute the tables and review the rendered pages at manuscript width. Automated checks cover file properties and specified numerical identities. They do not validate a study design.
