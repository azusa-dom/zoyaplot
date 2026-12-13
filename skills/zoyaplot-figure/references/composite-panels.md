# 组合数据面板

在 Step 7 出现共享行列的矩阵及侧边注释时读取。单个散点、曲线、Bland–Altman 或普通柱状图继续使用 Matplotlib；不为统一工具而重写已经确认的分析。

## 数据先对齐

在 brief 的数据部分记录：文件/版本；行列 ID、顺序与标签；每个数值的含义/单位；分析单位与重复测量；缺失值；色标的 normalization、范围和中心。按 ID 对齐矩阵、分组与侧边统计，不能只核对长度。对于空间有序的节段、时间或病灶宽度，不默认聚类；若确需重排，保留排列映射并交作者确认。缺失值不可填成零。

病例内多节段不等于独立病例。作图不改变已确认的估计量、区间或统计模型，不为了显著性自动增加检验。比较图型时使用相同数据与分析结果。

## 可选后端

在任务独立的 Python 环境执行 `pip install -r requirements-composite.txt`；普通作图不需要 Marsilea。使用 `ma.Heatmap`/其他 board 和侧边 plotter，共享索引。渲染后检查完整 figure 的物理宽度，包括侧图、图例和外边距，不能只用主矩阵宽度充当总图宽。

完整合成示例：`python examples/example_composite.py`。示例数据明确为 illustrative，不是检测性能结果。

## 连续色图与令牌

`build.py` 从 tokens 的角色颜色编译 `dist/colormaps.json`。默认 sequential 为白→蓝，diverging 为蓝→白→红；它们是固定采样的自定义 RGB 插值色图，不宣称感知均匀或自动满足色觉可及性。缺失值使用定义的 bad 色，并在图注/图例说明。

使用 `scripts/plot_support.py` 的 `colormap(role)`，连续值配 `Normalize(vmin,vmax)`，有明确中性点的正负值配 `TwoSlopeNorm(vcenter,vmin,vmax)`。相关面板使用同一范围；有意不同则明确标注。不要在拼版后手工重染热图。

给热图 cells 和色条的 artist 设置稳定 gid；保存 SVG 后用 `annotate_svg` 为这些区域附 `role/vmin/vmax/norm`，发散色图还记录 `center`。检查器只在这些声明区域放行指定色图的采样颜色，不放行其他标签、边框或任意颜色。色图元数据能检查格式/范围和颜色成员，不能证明颜色对应了正确数据；Gate 2 仍核对源数据、方向和色条。Inkscape 若删除这些属性，从本图 recipe 恢复并复查，不通过删除检查来绕过。

保持热图 cells、色条和文字为矢量；特别大的矩阵若必须栅格化，说明分辨率与理由，检查器会标记 raster 的人工验收项。普通医学影像本来就允许位图。

来源：[Marsilea 官方技能](https://github.com/Marsilea-viz/marsilea-skill) 与 [polish-sci-figures](https://github.com/zhoy0409-debug/polish-sci-figures)。实际绘图 API 以安装版本为准；本项目不复制其技能运行器。
