# 自动检查：支持范围与人工验收

```bash
python scripts/check.py figure.svg figure.pdf --panel-labels a,b
python scripts/check.py figure.svg --json > check.json
python scripts/check.py --profile paper figure.svg figure.pdf --panel-labels a,b
```

只给 SVG 也可运行，不依赖第三方 Python 包。PDF 使用外部 `pdffonts`（macOS 可通过 Poppler 安装）。检查不修改输入文件。

用与绘图相同的 profile 检查：显式 `--profile` 优先于 `ZOYAPLOT_PROFILE`。运行绘图脚本时若显式选择了其他样式，检查时也要指定。`--profile personal` 才读取本机个人配置；`--profile none` 保留早期基础样式。选择不存在的 profile 会报错；不会默默套用另一个。为合作者交接时，注明实际配置和版本。

| 状态 | 含义 | 退出码 |
|---|---|---|
| PASS | 本次支持的静态检查通过 | 全部通过时 0 |
| FAIL | 找到违反令牌或损坏输入的情况 | 有任意失败时 1 |
| NOT_CHECKED | 结构、语法或依赖无法可靠检查 | 无失败但有未覆盖项时 2 |

三种状态都是对具体检查项的描述。退出 0 不是“图已符合期刊要求”，也不是“数据、科学关系、全部文字可编辑性都正确”。PDF 和 SVG 是否来自同一最终版本需要核对导出记录和实际渲染。

## 已支持

- SVG 根画布绝对宽高与 viewBox；默认 preserveAspectRatio meet/slice 或 none。
- XML 属性、inline style、父组样式继承；常见 font shorthand、tspan；px/pt/mm/cm/in/pc/em/% 字号。最终大小叠加祖先 matrix/translate/scale/rotate/skew，非等比变换使用最小/最大尺度界限作保守检查。
- 常见原生 SVG 图形的描边，含继承、局部 use 引用与缩放。线宽用变换的最小尺度保守检查；实际显示仍需审图。
- #RGB、#RGBA、#RRGGBB、#RRGGBBAA、rgb()/rgba() 和常见颜色名；检查颜色源值，透明度混合后的外观仍需审图。
- 活文字是否存在、声明的字体族；panel 字母的大小写、当前配置的面板字号（论文图 10.05 pt，大字版 12 pt）和粗体。用 `--panel-labels a,b` 明确 panel 集合，或给文字加 `data-zoya-role="panel-label"`；默认仅将 panel 字号的单字母视为候选，避免把普通轴变量当作面板字母。
- 连续色图只在带有有效 `data-zoya-cmap/vmin/vmax/norm`（必要时 center）的图形区域内检查指定采样颜色。其他对象继续走离散色板。记录和颜色成员检查不能验证数据到颜色的数值对应关系。`seq` / `sequential` 是同一色图；反向必须明确写 `seq_r`。
- PDF 字体表的嵌入状态和可识别的无衬线字体族。缺少 pdffonts、无字体表或未知字体族都不会伪报通过。

## 明确的边界

复杂 CSS 样式表、CSS transform、foreignObject、嵌套 viewport、symbol、textPath、filter、mask、marker、无法解析的颜色/长度和外部/递归 use，会标未检查。非支持语法不要用正则猜测通过；应在相应编辑器查看，必要时导出原生 SVG，再运行检查。

真实图像或栅格化热图标记为人工验收项：核对来源、显示范围、校准、插值和分辨率。一个 `<text>` 只能证明存在活文字，不能证明其他标签没有转曲；必须打开编辑源核查对象。脚本不检查所有重叠、裁边、标签语义和箭头科学含义。

PDF 当前只检查字体记录，不再用缺少完整变换处理的 PDF 曲线线宽来声称全图线宽通过。几何与颜色以 SVG 静态检查加最终 PDF 渲染验收为准；若只有 PDF，没有 SVG 几何检查结果。

人工处理未覆盖项时，在 CHECK.md 记录具体对象、检查方式、结果和作者决定。保留原始 `NOT_CHECKED`，不能把人工决定改写成脚本 `PASS`。FAIL 修复后重跑；作者精修文件由作者修改。

## 回归验证

```bash
python -m unittest discover -s tests -v
python -m pip install ".[examples]"
python scripts/build.py
python examples/example_panels.py
python scripts/check.py --profile none examples/out/example.svg examples/out/example.pdf --panel-labels a,b
# 可选：先在独立环境安装 requirements-composite.txt
python examples/example_composite.py
python scripts/check.py --profile none examples/out/composite.svg examples/out/composite.pdf --panel-labels a
```

测试覆盖曾经漏检的组缩放小字、rgb 越界色、SVG 细线，以及单位换算、继承、引用、未支持 CSS、色图区域和依赖失败。测试不能代替真实软件的交互验收。

`Fig.preview_report()` 可报告 600/660/800 px 时的名义字号、低于建议门槛的文本数和内容边距；它不会裁图或改坐标。额外用 `Fig.save(..., preview=True)` 保存 JSON。
