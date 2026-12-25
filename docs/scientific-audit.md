# Scientific Figure Audit · 图中数据核对

图里共 4 条记录，源表也是 4 条，为什么仍可能画错？[失败示例](../examples/audit/fail.json)把唯一的 **segmental** 放到了 **combined**。总数不变，分组结论却变了。另一组热图把百分数和小数放在一起，比较前也应先统一单位。

在仓库根目录、装好主依赖后运行。示例全是合成数据，不需要下载图像。

```bash
python -m zoyaplot.audit examples/audit/pass.json
python -m zoyaplot.audit examples/audit/fail.json --json
python -m zoyaplot.audit examples/audit/review.json
```

- **0 · PASS**：清单中列出的自动核对项一致。
- **1 · FAIL**：不一致或输入无效。上面第二条命令会报告 `combined: source=0, plotted=1` 和 `segmental: source=1, plotted=0`，以及热图的单位和上下限差异。
- **2 · NOT_CHECKED**：无失败，但还有需作者判断的项目。出现失败时优先返回 1，报告仍保留人工核对项。

这不是读图工具。未写入清单的项目不会被检查。脚本不会验证分类依据、从 PDF 反推数值或判断科学结论。请另做 [SVG/PDF 外观预检](CHECKS.md)，并对照最终渲染图、图注和方法。

## 换成自己的图

复制 [pass.json](../examples/audit/pass.json) 和 [records.csv](../examples/audit/records.csv) 的结构。JSON 至少包含以下一节，每节都是非空数组：

| 节 | 每项怎么填 |
| --- | --- |
| `counts` | `panel` 面板名，`source` 清单目录内的相对 CSV 路径，`plotted` 图上各类别的非负整数计数。CSV 只有 `record_id,category` 两列，一行一个独立记录，ID 不可重复。类别按原文逐项比对；图上可保留零计数类别。多标签资料应先明确记录单位，不要直接当互斥分类。 |
| `heatmaps` | `group` 标记需要直接比较的一组热图。`panels` 至少两张，每张填 `panel,unit,vmin,vmax,cmap,norm`。`norm` 选 `linear` 或 `two-slope`；后者还要填两端之间的 `center`。单位、色限、色图名称（含方向）、归一化方式和中心必须相同；不会自动换算或改图。手填时只核对色图名称，不能保证同名自定义色图内容相同；用下方函数捕获所有面板即可同时比对采样色值。 |
| `author_review` | `panel` 加来源 `origin`（`schematic`、`simulated`、`clinical`、`unknown`）或方法角色 `roles`（`training`、`inference`、`reference` 数组），也可两者都填。见 [review.json](../examples/audit/review.json)。每项始终返回 NOT_CHECKED。 |

**不要从同一份计数表同时填写 source 和 plotted。** 保存独立源记录，在绘图代码设置好色限后、导出图前读取实际绘图对象。例如：

```python
import json
from pathlib import Path
from matplotlib.figure import Figure
from zoyaplot.audit import audit, capture_bars, capture_heatmap

ax, left, right = Figure().subplots(1, 3)
labels = ["global", "combined", "segmental"]
bars = ax.bar(labels, [3, 0, 1])
b = left.imshow([[0, 1]], vmin=0, vmax=2)
c = right.imshow([[1, 2]], vmin=0, vmax=2)

folder = Path("examples/audit")  # Contains the synthetic records.csv
manifest = {
    "counts": [{"panel": "a", "source": "records.csv", "plotted": capture_bars(labels, bars)}],
    "heatmaps": [{"group": "distance", "panels": [
        capture_heatmap("b", b, "mm"), capture_heatmap("c", c, "mm")
    ]}],
}
path = folder / "my-figure.json"
with path.open("x", encoding="utf-8") as stream:
    json.dump(manifest, stream)
print(audit(path)["status"])  # PASS
```

`capture_bars` 只读取从零开始的单系列竖直计数柱；类别顺序由调用者提供。`capture_heatmap` 从 Matplotlib 图层读取色限、色图名称和 `Normalize` 或 `TwoSlopeNorm`，并生成采样 RGBA 摘要；单位由作者提供。摘要覆盖 256 个归一化位置和越界/缺失值色，不等于逐像素检查。修改图后需重新生成清单。

**作者复核**：说明哪些图是示意、模拟或实测，核对数据来源、授权和去标识化。沿箭头确认训练目标、推理输入和评估参考没有混淆。在项目的 `CHECK.md` 记录判断依据，保留脚本原始状态。不要把真实身份标识、原始临床记录或敏感报告提交到公开仓库。
