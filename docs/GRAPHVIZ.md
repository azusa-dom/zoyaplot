# Graphviz 科研示意图 / Research diagrams

zoyaplot 可选接入 [Graphviz dot](https://graphviz.org/docs/layouts/dot/) 来排**有向科研框架图**：给定节点、分列与连接关系，由 Graphviz 计算节点布局、箭头终点和路径。zoyaplot 用 `v107`、`zoya-screen` 或 `zoya-paper` 的尺寸、字体与颜色将其输出为论文图；科学内容、列关系、节点预留宽度和下方图注由作者指定。不是从一句话自动推断研究方法。

## 安装与复现

继续用仓库原有的 Python 安装方法。需要画框架图时，再任选一个布局后端：

| 后端 | 设置 | 何时用 |
|---|---|---|
| 系统 Graphviz | 已安装 `dot`，且命令在 PATH 上 | 首选，不需要 Node |
| Graphviz WASM | Node.js/npm；在项目根目录执行 `npm ci --prefix optional/graphviz --ignore-scripts` | 不想全局安装 `dot`；仅在这个目录安装 |

两个后端都运行 Graphviz 的 dot 布局。WASM 由 [Viz.js](https://github.com/mdaines/viz-js) 提供，不是在浏览器上上传图。依赖安装完成后，布局不需要联网。

```bash
python recipes/zoya_paper_graphviz_framework.py --backend auto
python scripts/check.py --profile v107 --panel-labels a,b,c \
    recipes/out/zoya_v107_graphviz_framework.svg \
    recipes/out/zoya_v107_graphviz_framework.pdf
```

用 `--backend dot` 或 `--backend viz` 指定后端。运行源码需要本项目目录；wheel 保留原生 `dot` API，不内嵌 WASM 依赖。安装目录如另有位置，用 `ZOYAPLOT_VIZ_DIR` 显式指定。默认不改变一般科研图的依赖或配色。

默认用 `v107`。加 `--style screen` 可复现原大字版，检查时选择 `--profile zoya-screen`。若要保留原先四列的出版风格，运行 `python recipes/zoya_paper_graphviz_framework.py --style paper`，然后用 `--profile zoya-paper` 检查 `zoya_paper_graphviz_framework.svg`。

`recipes/out/` 里有可复查的 DOT 拓扑、可编辑 SVG、矢量 PDF 及 PNG。同一份 DOT 专门保存自动布局的有向图；下方科研证据面板及正文不在 DOT，而在 Python recipe。可改对应 recipe 里的节点、边、分列和预留标签宽度，重新运行即重排。在你自己的脚本中，`zoyaplot.graphviz.Node/Edge/layout/place` 可直接复用。不要把任意外链、HTML 或图像路径拼进 DOT；此 API 接收结构化的节点 ID、大小和边。

示例使用纯构造示意：区分 cine 推断、DENSE/tagging 运动参考与 LGE 组织定位，不包含临床影像或准确性数据，阈值和配准仍需独立验证。这个例子的 `zoya-paper` 配置另含一个独立的五分图 recipe：`ZOYAPLOT_PROFILE=zoya-paper python recipes/zoya_paper_measurement_choices.py`。

## 上游与许可

- [Graphviz 官方许可](https://graphviz.org/license/)：Graphviz 内核为 Eclipse Public License 2.0；此包不分发原生二进制或 WASM。
- [Viz.js MIT 许可](https://github.com/mdaines/viz-js/blob/v3/LICENSE)：锁定了可选 npm 版本，由使用方独立安装。Viz.js 外层许可不替代 Graphviz 内核及其依赖许可。
- [Fletcher](https://typst.app/universe/package/fletcher/) 是在 Typst/CeTZ 中构建科研示意图的可行方案，[D2](https://github.com/terrastruct/d2) 也有自动布局。这个版本没有把两套额外工具加成强制依赖。Graphviz 更便于把布局几何接回既有的毫米坐标与矢量输出。
- [Scientific Diagrams](https://diagrams.janosh.dev/) 可参考图形结构；[Bioicons](https://github.com/duerrsimon/bioicons) 的不同图标许可各异，复用前应逐项检查。本例未复制这些图示或图标。

初次安装后，可以运行 `python -m unittest discover -s tests -v`。缺少可选布局后端时，Graphviz 端到端用例跳过；基础图表测试照常运行。本开发交付在 macOS 验证的是 Graphviz WASM 后端，不宣称测试了本机原生 `dot` 或 draw.io GUI。
