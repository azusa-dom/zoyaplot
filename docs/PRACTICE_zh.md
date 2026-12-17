# zoyaplot 全流程代练：亲手改对一张图

[回首页](../README.md) · [English](PRACTICE_en.md) · [只想先看一遍？5 分钟图解](FIRST_FIGURE_zh.md)

这不是一份让 AI 一口气交成品的提示词。**你会收到一张故意画错的图。** 你要找错、给出修改意见，最后决定这张图能不能交。第一轮到第四轮可以先做，导出和签收可以留到下一次。

## 开始前：拿好两样东西

1. [练习数据：records.csv](../examples/audit/records.csv)（4 条合成记录，不涉及真实患者）。点开后用 GitHub 文件页右上角的下载图标。每一行代表一条记录，表头不算，三类名称是 `global`、`combined`、`segmental`。如果某一类没出现，也要画出来。
2. [版式参考：一张紧凑的曲线图](assets/examples/first_figure_screen.png)。只参考它字好读、留白不多；别把里面的曲线、数字搬进作业。

**本次目标：** 做一张让人一眼能看懂三类各有多少条记录的柱图。顺序按上面，左边标“记录数”或 `Records`，从零开始。不要把计数改成百分比。

有能访问项目文件、能运行代码的 Codex 或 AI，就复制下面这段。在普通聊天里也能练：看本页的示例图，你负责读表、找错、下修改指令，助手只做提问和检查，不假装生成新文件。

```text
请当我的 zoyaplot 科研作图陪练。按这页做：
https://github.com/azusa-dom/zoyaplot/blob/zoya/readable-defaults/docs/PRACTICE_zh.md
用这里的合成 records.csv。先确认你能否读表、运行代码并生成文件。不能运行就走静态练习。
从第 1 轮开始，一次只问一件事（第一轮的三问也逐条问）。等我回答、确认后，再继续；不要提前给折叠答案。
第 2 轮先给草图，等我批注再画。第 3 轮给标明“故意含错”的真实初稿，不告诉我错在哪组。
我必须指出字号、密度、留白和一处数据错误，再请你动手。
修完给同宽前后图、逐组对账、PNG/SVG/PDF 和重跑记录，等我逐项核查并签收。
未得到我的明确同意只标“待签收”，不覆盖初稿；没有执行的检查如实标未运行。
```

<a id="round-1"></a>

## 第 1 轮｜你先当作者，答清三个问题

陪练逐条问你，每问一句都等你回答：**想让读者看懂什么？一行数据算什么？图给谁看？** 给自己的研究作图时，这三句比选颜色重要。

**停一下，自己写：** “我想比较 ___。一行算 ___。这图先给 ___ 看。” 再打开 CSV，数一下共有多少条、哪些组出现过。别先看答案。

<details>
<summary>答完再看：怎样回答算过关？</summary>

我想比较三个报告类别的记录数。一行是一条记录、按 `record_id` 认，不把表头算进去；同一条记录只进一组。图先给合作者在屏幕上看。总数是四，还得逐组数。没有记录的组也保留。

</details>

## 第 2 轮｜先批草图，不急着画成品

让助手只交草图或文字排版，不要填柱高。你的任务是判断读者先看哪里，哪件事会误导。

```text
[一句描述比较对象的标题]             [合成示例]
  记录数 │ 在这里放三根柱，数字贴在柱端
         │
       0 └── global ── combined ── segmental
```

**停一下，回一句批注。** 比如“零组保留一个类别名和 0，横轴按原顺序；不要另加大图例。” 你至少要检查单位、零点、组序，得自己说“可以画初稿”。

<details>
<summary>答完再看：草图检查清单</summary>

三个类别排在一条轴上，比较的是记录数，柱从 0 起，不用颜色替代标签；数据数字写在柱旁边，不再复制一份成表。标题说画的是什么，不提前说“效果很好”之类的结论。

</details>

<a id="round-3"></a>

## 第 3 轮｜看实际初稿，自己找错

[打开 660 px 的故障初稿](assets/practice/counts_challenge_660.png)。这张图是程序实际画出的**教学错误版本**，不能用于报告或发表。

![待检查的初稿。图面已标明 PRACTICE ONLY: CONTAINS AN ERROR。](assets/practice/counts_challenge_660.png)

**先自己举证，不要打开下面的答案。** 左边开 CSV，右边看初稿，按下面格式给陪练发批注。字号、密度、留白是三件事：字能不能读、内容的位置是否合适、哪里空得没必要。

```text
字号：在 660 px 图里，我最难读的是 ___。
密度：标签和数字应该放在 ___，不用另外占一块地方。
留白：现在 ___ 方向太空，应该 ___，但不能裁掉坐标轴。
科学问题：初稿把 ___ 画成 ___；源表里 ___ 说明应该是 ___。
不可改：三组名称、顺序、记录数的单位和从 0 开始的轴。
```

**判断题：** 初稿三根柱加起来和 CSV 行数相同，能不能签过？如果不能，你能指出哪条记录支持你的判断吗？

<details>
<summary>我已交批注：看故障定位</summary>

不能。`demo-02` 的类别是 `segmental`，不是 `combined`。初稿把它错画在 `combined`，造成中间组 **多 1 条**、末组 **少 1 条**，所以总数仍是 4。正确的逐组计数是 **3 / 0 / 1**。

字小的具体对象是柱端数字和下方组名；把数字紧贴对应柱端，零值保留下来，不用另放大图例。图上方和下方那两大片外沿空白可以缩，但不能借裁轴改变原来的比较。

</details>

<a id="round-4"></a>

## 第 4 轮｜先修科学错误，再收版式

把第 3 轮的批注发给助手后，让它做两件事：

1. **回到源记录，修正分组映射，重新画柱。** 不要只把图上的两个数字对调，也不要手改通过报告。正确图要从 CSV 重新算柱高。
2. **只改你圈出的版式。** 数字和标签放大，减少上下空白；保留轴、组序与单位。初稿、改稿另存，发两个同样宽的 PNG。

**停一下：** 在两张图上分别读三组，检查它是不是把数据修对了，而不是只把字放大。用一句话解释“改完后为什么还能公平比较”。

<details>
<summary>批完后展开：同宽对照与参考成品</summary>

[故障初稿 PNG](assets/practice/counts_challenge_660.png) · [改正后 PNG](assets/examples/coauthor_counts_660.png)

![数据和布局修正后的示例。](assets/examples/coauthor_counts_660.png)

两张都是 660 px 宽。改稿由 338 px 高降到 243 px；不是整体放大。柱顶数值现在为 3、0、1，组名、组序、单位和零起点不动；第 3 轮要求修正的错组是唯一的数据改动。

要对照能编辑与能提交的文件，可下载 [SVG](assets/practice/counts_answer.svg) 或 [PDF](assets/practice/counts_answer.pdf)。它们是参考答案，不要拿去冒充自己的练习产物。

</details>

<a id="round-5"></a>

## 第 5 轮｜对源表，核文件，再重跑

请陪练发一张逐组对照（源表多少、实际画多少），不要只汇报“共 4 条”。人工再确认 `demo-02` 属于哪组。自己打开三种文件：

- **PNG**：先看三组和坐标轴。等宽比较，确认大小和留白。
- **SVG**：用于继续改图。打开后确认文字没有变成方框、边没被切。
- **PDF**：用于交付。看是否和 PNG 同版；按实际用图宽度看字，不要仅靠无限放大。

问助手：**“你能用同一份 CSV 和脚本再出一次吗？发我运行命令、对照结果、文件名。不要覆盖已审核的版本。”** 需要让助手实际执行，而不是只把代码贴给你。重复运行可写入新目录，然后再审一遍得到的图。

<details>
<summary>能运行代码的陪练：复现命令和检查结果</summary>

先在[项目根目录装好 Python 依赖](TOOLS_zh.md#快速上手)，再用下面的命令。不在同一个目录覆盖版本。第一个是一项**应当失败的练习**，不用拿它交稿。脚本会写出故障图，并且应报错分组、返回 1。运行它后另起一条命令画最终版。

```bash
ZOYAPLOT_PROFILE=zoya-screen ZOYAPLOT_OUT=examples/out/practice-draft python examples/coauthor_counts.py --practice-draft
ZOYAPLOT_PROFILE=zoya-screen ZOYAPLOT_OUT=examples/out/practice-final python examples/coauthor_counts.py
python scripts/preview_widths.py examples/out/practice-draft/coauthor_counts_practice_draft.png --out examples/out/practice-review
python scripts/preview_widths.py examples/out/practice-final/coauthor_counts.png --out examples/out/practice-review
python -m zoyaplot.audit examples/out/practice-final/coauthor_counts.audit.json
python scripts/check.py --profile zoya-screen examples/out/practice-final/coauthor_counts.svg examples/out/practice-final/coauthor_counts.pdf --panel-labels a
ZOYAPLOT_PROFILE=zoya-screen ZOYAPLOT_OUT=examples/out/practice-replay python examples/coauthor_counts.py
cmp examples/out/practice-final/coauthor_counts.audit.json examples/out/practice-replay/coauthor_counts.audit.json
```

初稿 `FAIL`：`combined: source=0, plotted=1`；`segmental: source=1, plotted=0`。最终版和重跑版的逐组核对应该通过，`cmp` 没有输出表示数据核对清单相同。它不会保证 PDF 元数据或像素逐字节一样。PDF 字体检查需 `pdffonts`，缺工具就记“未核”，不要写通过。仍要人打开最后的图片看。配色和字库不会让一个错误变成正确。

这份练习脚本只处理公开合成表；换成真数据要重新确认分母、分组和授权，别照抄画法。两张图的源脚本见 [coauthor_counts.py](../examples/coauthor_counts.py)。

</details>

没有代码执行能力时，可以用上面的已生成参考文件核对并练习判断；请标记 **“静态练习通过，实际重跑未做”**，不要宣称自己生成、复跑了图。

## 第 6 轮｜你签收，AI 才能叫它终稿

自己写一句图注，交代这只是四条合成记录的分类计数，不是真实数据或研究结论。新建 `CHECK.md` 或把下面这段留在对话里，**最后一行由你来填**：

```text
练习版次 / 日期：
原表版本：records.csv（合成，仅练习）
科学问题：___；我用第 ___ 条记录核对。
版式改动：___；我在 ___ px 宽度看的。
PNG / SVG / PDF：我亲眼检查了 ___；未核的是 ___。
复跑：执行过 / 未执行；结果或未执行原因 ___。
我的决定：通过 / 退回（还要改 ___）。签名 ___。
```

如果还不能签，就说“退回，只改 ___；其他不动”。人没明确通过，图就是“待签收”。练完这轮，再用你自己的表重复同样的六步。[回首页](../README.md) · [如何换成自己的统计图](COAUTHOR_zh.md#counts) · [如何做科研框架图](COAUTHOR_zh.md#framework)
