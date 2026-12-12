# 🎨 zoya_nature_style

> **告别“拼图三小时、改色火葬场”——用一份设计令牌（Design Tokens），带着 AI 一步步磨出 *Nature* 级可编辑科研矢量图。** ✨

你是不是也经历过这种科研作图崩溃瞬间 😩：
- 用 **draw.io** 画流程图框架、用 **Python (`matplotlib`)** 画统计曲线、最后拖进 **Inkscape** 拼版调细节……结果三个软件里的蓝色长得不一样，字号忽大忽小，线宽深浅不一；
- 让 AI 直接生成科研图？它要么给你一张文字全糊死、根本没法改的位图，要么自作主张乱排版，甚至凭空捏造数据点 🤦‍♀️；
- 投稿前夕审稿人一句 *“请把所有图的 Reference 统一换个颜色、字号缩到 6 pt”*，你得翻出十几个脚本和画布挨个重调到凌晨三点 🌙……

**`zoya_nature_style` 就是为了终结这些痛苦而生的！** 🦸‍♀️

它的核心理念只有两句话：
1. **单一事实来源（One Token to Rule Them All）🎯**：全套颜色、字号、线宽、栏宽、间距只写在 [`tokens/zoya_tokens.json`](tokens/zoya_tokens.json) 这一个文件里，**一键自动编译**出 `matplotlib` 样式表、`draw.io` 专属组件库、`Inkscape` 色板与网格模板，外加一个铁面无私的**投稿前自动质检脚本**。改一处，三端同步生效！
2. **人类当导演，AI 当苦力（Human-in-the-Loop）🤝**：内置 **0 + 16 步交互式制图 Skill**。创意、手绘草图、真实图像挑选、三道质量关卡和最终手工精修**必须由你本人拍板（👤）**；搭骨架、写绘图代码、按学术规范挑刺改图、拼底稿和跑体检**全交给 AI（🤖）**。每到需要你决定的地方，AI 会乖乖停下来问你，绝不越俎代庖、绝不伪造任何实验数据！

📚 **快捷导航**：[📖 中文人工操作手册](docs/GUIDE_zh.md) · [🤖 AI 技能定义 (`SKILL.md`)](skills/zoya-nature-figure/SKILL.md) · [🎨 色板筛选报告](dist/palette_report.md) · [🖨️ A4 打印样张](dist/specimen_A4.pdf) · [🧩 自制新技能指南](docs/MAKING_SKILLS.md)

---

## 📦 仓库里都装了什么宝贝？

```text
zoya_nature_style/
├── tokens/
│   └── zoya_tokens.json            # 💎 唯一设计源：色彩语义、8/7/6/5 pt 字阶、线宽、90/140/190 mm 版心
├── palettes/
│   └── sources.json                # 🌈 经典科研色板库（NPG、Paul Tol、Okabe–Ito、Crameri）
├── scripts/
│   ├── build.py                    # ⚙️ 编译器：零第三方依赖，从 tokens 一键生成 dist/ 下所有工具文件
│   ├── specimen.py                 # 🖨️ 样张生成器：生成 1:1 真实尺寸的 A4 打印测试页
│   └── check.py                    # 🔍 质检员：自动扫描 SVG/PDF 的尺寸、字号、活文字、线宽、配色合规性
├── dist/                           # 🎁 开箱即用的生成产物（改了 tokens 后跑 build.py 自动更新）
│   ├── zoya.mplstyle               #    ├─ Matplotlib 样式文件（叠加在 SciencePlots 之上）
│   ├── zoya_drawio_library.xml     #    ├─ draw.io 专属形状库（卡片、标题条、中点箭头、面板字母）
│   ├── zoya_palette.gpl            #    ├─ Inkscape / GIMP 专属色板（彻底告别吸管乱取色）
│   ├── templates/                  #    ├─ Inkscape 标准模板（90 / 140 / 190 mm，自带网格、参考线与 4 图层）
│   ├── allowed_colors.json         #    ├─ 合法颜色白名单（供 check.py 严格比对）
│   ├── palette_report.md           #    └─ 色板自动筛选报告（记录每个候选色为什么保留或淘汰）
│   └── specimen_A4.pdf             #    └─ 一页式 A4 视觉规范样张
├── skills/
│   └── zoya-nature-figure/SKILL.md # 🧠 16 步人机协作制图 AI Skill（含 11 个人类步骤 + 3 道审核关卡）
└── examples/
    └── example_panels.py           # 🧪 双面板 90 mm 完整绘图示例（Bland–Altman + 柱状图）
```

---

## 🚀 第一步：安装与环境准备（3 分钟搞定）

### 1. 克隆仓库并安装 Python 依赖

```bash
git clone https://github.com/azusa-dom/zoya_nature_style.git
cd zoya_nature_style

pip install -r requirements.txt
```

> 💡 **小贴士**：
> - `scripts/build.py` 只用 Python 标准库，哪怕没装第三方包也能随时重编配置。
> - `scripts/check.py` 在检查 `.svg` 时零外部依赖；如果你还想让它顺手检查导出 `.pdf` 的**字体嵌入情况**，电脑上需要有 `pdffonts` 命令（macOS 一行 `brew install poppler` 即可装好）。

### 2. 把配套装备装进 draw.io 和 Inkscape 🛠️

为了让你画框架和最后精修时“随手一拖就是顶刊规范”，先把 `dist/` 里的现成装备导进去：

- **🟦 draw.io 导入专属形状库**：
  打开 draw.io 桌面版或网页版 → 菜单栏 `File`（文件）› `Open Library...`（打开库）› 选中仓库里的 `dist/zoya_drawio_library.xml`。
  👉 *效果*：左侧栏会多出一组 **Zoya 组件**——预设好 1 mm 圆角与 15% 浅底色的主题卡片、标题条、强制锚定边中点的 0.5 pt 箭头、`8 pt` 粗体小写面板标签 `a`、以及 `7 / 6 / 5 pt` 标准文字框！
- **🖋️ Inkscape 安装色板与模板**：
  ```bash
  # macOS / Linux 一键复制到 Inkscape 用户配置目录：
  mkdir -p ~/.config/inkscape/palettes ~/.config/inkscape/templates
  cp dist/zoya_palette.gpl ~/.config/inkscape/palettes/
  cp dist/templates/zoya_*.svg ~/.config/inkscape/templates/
  ```
  👉 *效果*：重启 Inkscape 后，右下角小三角切换色板就能选 **`zoya_nature_style`**（底栏只显示合规颜色，再也不会手滑点出奇奇怪怪的色号）；点 `File` › `New from Template...` 就能直接按期刊栏宽新建 **`zoya_90mm`**（单栏）、**`zoya_140mm`**（1.5 栏）或 **`zoya_190mm`**（双栏通栏）画布，1 mm 网格、1 mm 页边距参考线和 4 个标准图层（`1_background` / `2_panels` / `3_text` / `4_annotations`）全给你铺好啦！

---

## 📣 第二步：怎么调用它？（三种姿势任你选）

你可以把它当成 **AI 制图管家** 全程陪跑，也可以只拿它当 **Python 绘图样式库** 或 **投稿前质检工具** 单独使用。

### 姿势 A：作为 Claude Code 插件 / AI Skill 全流程陪跑（🌟 最推荐！）

在 **Claude Code** 中输入以下两条斜杠命令一键安装插件：

```text
/plugin marketplace add azusa-dom/zoya_nature_style
/plugin install zoya-nature-style@zoya_nature_style
```

*(如果你使用 OpenMausBot、Codex、Cursor 等支持 `SKILL.md` 的 AI 助手，直接把 `skills/zoya-nature-figure/SKILL.md` 加入技能目录，并在本仓库工作区下对话即可！)*

**🗣️ 装好后怎么开口召唤它？** 直接像跟科研搭档说话一样发指令就行：

- 💬 **从零画新图**：
  > `用 zoya-nature-figure 帮我做论文的 Figure 3，是一张 190 mm 双栏的方法对比与误差验证图。`
- 💬 **改造旧图**：
  > `我想用 zoya-nature-figure 重新设计现有的 Figure 1 流程图，让它符合统一配色和字号规范。`
- 💬 **英文召唤也完全 OK**：
  > `Make a figure with zoya-nature-figure for my Bland–Altman validation results.`

---

### 姿势 B：只用 Python 画数据图（一行代码套用顶刊样式）📈

不想走完整 16 步、只想安安静静画个干净漂亮的数据面板？直接把 `dist/zoya.mplstyle` 叠在 `SciencePlots` 上即可：

```python
import numpy as np
import matplotlib.pyplot as plt
import scienceplots  # 必须导入以注册 'science' 和 'nature' 样式

MM = 1 / 25.4  # 毫米转英寸小助手：再也不用拿计算器算 figsize 啦！
plt.style.use(["science", "nature", "no-latex", "dist/zoya.mplstyle"])

# 新建一张严格 90 mm 单栏宽 × 45 mm 高的双面板图
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(90 * MM, 45 * MM), constrained_layout=True)

rng = np.random.default_rng(42)
x = np.linspace(0, 10, 40)
ax1.plot(x, np.sin(x), label="Estimator")                 # 自动取主色 #0F4D92 深海蓝
ax1.plot(x, np.cos(x), label="Highlight", color="#B64342") # 强调色 #B64342 克制砖红
ax1.set_xlabel("Time (s)")
ax1.set_ylabel("Strain (%)")

ax2.bar(["Basal", "Mid", "Apical"], [0.85, 0.78, 0.61], color=["#8C8C8C", "#8C8C8C", "#0F4D92"], width=0.55)
ax2.set_ylabel("Agreement (ICC)")
ax2.set_ylim(0, 1)

# 加上硬性规定的 8 pt 粗体小写面板标签 a, b
for ax, label in zip((ax1, ax2), "ab"):
    ax.text(-0.28, 1.02, label, transform=ax.transAxes, fontsize=8, fontweight="bold", va="bottom")

# 导出的 SVG 文字全部保留为可编辑活文字（svg.fonttype = none），拖进 Inkscape 随便改！
fig.savefig("my_panel.svg")
fig.savefig("my_panel.pdf")
```

你也可以直接跑仓库自带的示例体验效果：
```bash
python examples/example_panels.py
# 输出在 examples/out/example.{svg,pdf,png}
```

---

### 姿势 C：命令行工具箱单独调用 🧰

```bash
# 1️⃣ 改了 tokens/zoya_tokens.json 里的颜色或字号后，一键重编所有工具文件：
python scripts/build.py

# 2️⃣ 生成一页 A4 真实比例设计规范样张（dist/specimen_A4.pdf），拿去打印机 100% 打出来肉眼验货：
python scripts/specimen.py

# 3️⃣ 投稿前给你的成图做一次全自动硬核体检（SVG 必传，PDF 可选）：
python scripts/check.py examples/out/example.svg examples/out/example.pdf
```

跑完 `check.py`，你会看到这样清爽的体检报告 👇：
```text
PASS  width in [90, 140, 190] mm         90.0 mm
PASS  height <= 170 mm                   45.0 mm
PASS  font sizes 5-8 pt                  [6.0, 8.0] pt
PASS  text is live (<text> elements)     18 elements
PASS  colours all in tokens              4 colours
PASS  panel labels bold lowercase        a(bold) b(bold)
PASS  fonts embedded                     ArialMT, Arial-BoldMT
PASS  sans-serif only                    ok
PASS  no strokes < 0.25 pt               0 thin strokes
```
只要有一项违规（比如混进了未授权的野鸡色号、字号小于 5 pt、面板字母写成了大写 `A`、或者文字被转曲成了死路径），脚本立刻标 `FAIL` 并返回非零退出码，帮你把审稿人和编辑部会退稿的毛病全部拦在门外！🛡️

---

## 💬 第三步（重头戏！）：召唤 AI 后，它会问你什么问题？每一步怎么走？

很多人第一次用 `zoya-nature-figure` 会好奇：**“我喊完它之后会发生什么？它会不会自己一口气瞎画完？”**

**放心，绝对不会！** 🙅‍♀️ 这套工作流一共有 **Step 0 + 正式 16 步**，其中 **11 步标有 `👤`（人类主导）**，还有 **3 道 `🔒` 审核大关**。

每走一步，AI 都会在对话框里打印一张清晰的任务卡片：

```text
── Step N/16 · <步骤名> · 👤 you / 🤖 agent ──
Goal:      这一步要达成的目标
You need:  需要打开的文件或软件
Do:        具体操作清单
Done when: 验收标准
Reply:     "pass" / "pass with notes: …" / "redo: …"
```

**只要遇到 `👤` 步骤，AI 发完卡片就会立刻闭嘴原地等待！** 你随时可以用三种口令指挥它：
- ✅ **`pass`**：没毛病，进下一步！
- 📝 **`pass with notes: ...`**：这步过了，顺便记下我的微调意见（你的原话会带日期记入 `CHECK.md` 溯源档案，明确标注为 *author manual judgement* 作者人工决策，绝不跟模型的提议混为一谈！）。
- 🔄 **`redo: ...`**：不满意，按我说的新方向重做这一步！

下面就是**全流程 0 → 16 步完整通关攻略**，提前剧透 AI 在每一步会干什么、**会向你提什么问题** 👇：

---

### 🛠️ Step 0 · 设计系统定稿（每个课题只需做一次）`👤🔒`

- **🤖 AI 先帮你做**：自动运行 `build.py` 和 `specimen.py`，把所有配置文件和一页 A4 样张 `dist/specimen_A4.pdf` 准备好。
- **❓ AI 会停下来问你 3 件事**：
  1. 🖨️ *“请把 `dist/specimen_A4.pdf` 按 **100% 实际大小**打印在 A4 纸上。伸直手臂看一眼：5 pt 和 6 pt 的小字能轻松看清吗？颜色印在纸上有没有发灰？”*
  2. 🧩 *“你把形状库导进 draw.io、把色板和模板装进 Inkscape 了吗？三个软件里看到的颜色一致吗？”*
  3. 🎨 *“目前默认的语义色绑定是：**参考基准 (`reference`) = 中性灰 `#8C8C8C`**，**待评估方法 (`estimator`) = 深海蓝 `#0F4D92`**，**误差/重点突出 (`error`) = 砖红 `#B64342`**。符合你的课题习惯吗？确认后我们就把令牌冻结为 `tokens_v1` 啦！”*

---

### 💡 阶段一：构思立意（Stage 1 · Idea，你当总导演）

这一阶段 AI 绝不乱出主意，先听你把故事立住：

#### Step 1/16 · 核心信息定调（Message）`👤`
- **❓ AI 会向你发出“灵魂三连问”**：
  1. 🎯 *“如果读者看完这张图只记住**一句话**，你希望是哪句话？”*
  2. 👀 *“这张图的目标读者是谁？（挑剔的方法学审稿人、同领域研究者，还是临床医生？——这决定了图面术语和细节的深浅）”*
  3. 🧩 *“这张图计划分几个子面板（Panel）？请用**每个面板一句话**告诉我：它在你的论证链条里负责证明什么？”*

#### Step 2/16 · 手绘草图（Hand sketch）`👤`
- **❓ AI 会找你要什么**：
  - ✏️ *“请拿纸笔或 iPad 随手画 2–3 个缩略布局草图（火柴人画风完全没问题！不需要好看，只要定下面板数量、视线阅读顺序、核心主角摆哪儿、哪块大哪块小），**拍张照发给我 📸**。”*
  - ⚠️ **铁律**：你的手绘草图是排版的**唯一依据**，AI 被严格禁止自己凭空捏造版面布局！

#### Step 3/16 · 挑选真实素材（Materials）`👤`
- **❓ AI 会问你什么**：
  - 🩻 *“如果图里有真实实验或临床图像（例如 MRI cine 帧、分割掩膜、位移场、显微镜切片等），请从你自己的真实数据里挑好并告诉我文件路径——**我绝不生成或伪造任何实验/患者图像**！”*
  - ♻️ *“有没有旧图里的元素想复用？请顺便划个界限：**哪些元素必须保留，哪些允许我推翻重排？**”*

#### Step 4/16 · 制图需求单确认（Brief）`🤖 → 👤🔒`
- **🤖 AI 做什么**：把你前 3 步的回答整理成一份结构清晰的 `brief.md`（写明选 `90` / `140` / `190 mm` 哪档宽度、面板清单、图表类型、对应数据文件与版本号；凡是纯示意性质的图形都会显式标上 `*illustrative*`）。
- **❓ AI 会问你**：*“这是整理好的 `brief.md` 需求单，请过目！栏宽、数据来源和示意标注都准确吗？点头通过我们就正式开工画骨架啦🔒！”*

---

### 🦴 阶段二：搭骨架（Stage 2 · Skeleton）

#### Step 5/16 · draw.io 骨架搭建 `🤖`
- **🤖 AI 做什么**：严格照着你的手绘草图，设置好目标毫米画布宽度，**只用 Zoya 形状库里的标准组件**搭出矢量框架（此时先放占位文字），并导出 1:1 尺寸的 PDF 交给你。

#### Step 6/16 · 🔒 关卡 1：纯结构审查（Gate 1 · Structure）`👤🔒`
- **❓ AI 会请你先忘掉配色和细节，只回答 3 个结构问题**：
  1. ➡️ *“顺着 `a → b → c` 看下来，视线流动自然吗？有没有逼着眼睛来回折返绕圈？”*
  2. 👑 *“整张图最核心的主角，是不是占据了最醒目、最大的位置？”*
  3. ⚖️ *“各个面板的面积比例，跟它们在论文里的重要性匹配吗？”*
  - *(你可以直接在 PDF 上圈画批注甩给 AI，也可以亲自打开 `.drawio` 源文件拖几下框，满意后回 `pass` 过第一关！)*

---

### 📊 阶段三：数据面板绘制与核验（Stage 3 · Data panels）

#### Step 7/16 · 编写数据面板脚本 `🤖`
- **🤖 AI 做什么**：套用 `['science', 'nature', 'no-latex', 'dist/zoya.mplstyle']`，**每个数据面板单独写一个 Python 脚本**，脚本头部强制写清所用的数据文件、版本号和随机种子（`seed`），导出 `SVG` + `PDF` 双格式矢量图。

#### Step 8/16 · 🔒 关卡 2：铁面数据核对（Gate 2 · Data）`👤🔒`
- **🤖 AI 先交作业**：自动为你生成一张**「图面数值 vs 源数据 & 正文描述」逐项核对表**。
- **❓ AI 会请你抽查并确认 4 个学术底线问题**：
  1. 🔢 *“对照表我已经列好啦，请你抽查：图上画出来的每一个数字，跟原始数据表和论文正文完全对得上吗？”*
  2. 📏 *“坐标轴范围有没有故意截断（比如该从 0 开始的柱状图没从 0 开始），导致视觉上夸大了微小差异？”*
  3. 📐 *“图上展示的统计指标（均值±SD、中位数/IQR、Bland–Altman 一致性界限 LoA、ICC 具体型号等）和论文 Methods 章节写的一模一样吗？”*
  4. 🧐 *“图像的视觉呈现有没有过度暗示超出证据本身的结论？”*

---

### ✨ 阶段四：审美挑刺与多轮打磨（Stage 4 · Polish）

#### Step 9/16 · 毒舌审图清单（Critique）`🤖`
- **🤖 AI 做什么**：这一步只挑刺、绝不改文件！AI 会对照 **Rougier 等人 2014 经典论文《Ten Simple Rules for Better Figures》十条黄金准则 + 你的硬规则 + 设计令牌**，输出一张带编号的审图意见表（具体位置 / 哪里不好 / 建议怎么改）。

#### Step 10/16 · 逐条改图与版本留档（Revise）`🤖`
- **🤖 AI 做什么**：照单逐条修改，每条标明“已改”或“未改及理由”。每改一轮都新建 `versions/v01`、`v02`……**永远不覆盖任何旧版本**！（Step 9 ⇄ 10 最多循环打磨 3 轮）。

#### Step 11/16 · 🔒 关卡 3：同尺寸并排选秀（Gate 3 · Pick a version）`👤🔒`
- **🤖 AI 先铺开画卷**：把 `v01` 到 `v0N` 所有候选版本按 **1:1 完全相同的物理尺寸**并排摆在一页上给你对比。
- **❓ AI 会问你**：
  - 🏆 *“所有版本并排摆好啦！你相中了哪一版？或者想玩‘缝合怪’（比如：‘我要 v02 的面板 a + v03 的面板 b’）？另外旁边列出的这几条有争议的细节，请总导演一锤定音！”*

---

### 🎨 阶段五：人类灵魂手工精修（Stage 5 · Manual finishing）

再聪明的脚本也替代不了人类最后那 5% 的肉眼微调——这一阶段主场交还给你！

#### Step 12/16 · Inkscape 标准模板组装 `🤖`
- **🤖 AI 做什么**：把你钦点的骨架和数据面板精准塞进 `dist/templates/zoya_<W>mm.svg` 模板里，贴齐毫米网格、分装进 4 个图层（背景 / 面板 / 文字 / 标注），保留全部可编辑活文字，保存为 `F*_assembled_vNN.svg` 递到你手上。

#### Step 13/16 · Inkscape 沉浸式手工精修（约 30–60 分钟）`👤`
- **❓ AI 会发给你一份 8 项匠心打勾清单，然后安静等你修完**：
  1. 📐 **对齐**：所有面板边缘、`a/b/c` 字母严格贴合 1 mm 网格；
  2. 🌬️ **呼吸感留白**：面板间距只用 `2 mm`，四周外边距 `1 mm`，裁掉傻大空的死白区域；
  3. 🔤 **文字细节**：推敲措辞与正文术语一致，检查上下标、斜体变量和物理单位；
  4. 🏹 **强迫症箭头**：起止点精准卡在框线中点，同一列的箭头必须共线且等长；
  5. 🎨 **色板纪律**：**只准点底部 Zoya 色板赋色**，严禁拿吸管工具随手乱吸；
  6. 🏔️ **视觉层级**：让核心发现靠主色/强调色和 1.0 pt 线宽跳出来，坐标轴和参考线乖乖退到背景里；
  7. ✂️ **极简断舍离**：删掉一切不承载信息量的多余边框、阴影和“图表垃圾”；
  8. 🔐 **神圣封印**：另存为 **`F*_final_manual.svg`** —— **从这一秒起，AI 被永久剥夺修改该文件的权限**（哪怕后续查出小瑕疵，AI 也只能汇报位置请你亲手改，绝不弄乱你的精修排版！）。

#### Step 14/16 · 真纸打印与色觉无障碍实测 `👤`
- **❓ AI 会请你做完这 4 项物理世界实测后打卡确认**：
  1. 🖨️ *“**A4 纸 100% 原大彩色打印**：最小的 5 pt 注释字清晰吗？0.25 pt 的细网格/辅助线有没有断墨消失？”*
  2. 🖤 *“**黑白灰度打印一份**：如果审稿人用黑白激光打印机打出来审稿，原本靠颜色区分的曲线/组别还能分清吗？”*
  3. 👁️ *“**色盲视角模拟**（打开 Inkscape 自带色盲滤镜或免费软件 Color Oracle）：红蓝对比在红绿色盲读者眼里依然一目了然吗？”*
  4. 🙈 *“**蒙眼遮图注大考**：拿张纸盖住底下的 Caption 只看图，你能顺畅说出 Step 1 写下的那句核心结论吗？”*

---

### 🏁 阶段六：终极质检与封箱签收（Stage 6 · Close）

#### Step 15/16 · 脚本全自动硬核体检 `🤖`
- **🤖 AI 做什么**：对你的终稿运行 `python scripts/check.py F.svg F.pdf`，全面复核尺寸、字号、字体嵌入、无衬线体、活文字、最小线宽、色板白名单、粗体小写面板字母。一旦有任何一项 `FAIL`，AI 会精准报出坐标位置并退回 Step 13 请你微调。

#### Step 16/16 · 🔒 图注打磨、全稿一致性总览与签收 `👤🔒`
- **🤖 AI 先准备两样东西**：① 按顶刊规范起草一份不啰嗦的图注草稿（每条结论只陈述一次）；② 把你整篇论文的所有 Figure 排在一张总览大页上。
- **❓ AI 最后会问你**：
  1. 📝 *“图注草稿请逐句增删定稿！把图和图注连起来读一遍：图注里出现的每一个缩写、颜色指代和符号，在图上都能找得到吗？”*
  2. 🖼️ *“看一眼全稿所有图的同屏总览：同一个概念（如 Reference / Estimator / Error）在全文每一张图里颜色完全一致吗？字号和线宽气场统一吗？”*
  3. ✍️ *“全部满意的话请告诉我，我们在 `CHECK.md` 郑重签下 `author approved + 日期`，正式封箱交付🎉！”*

---

## 📁 走完流程后，你会收获一个怎样清爽的交付包？

每张图都会沉淀为一个结构极其干净、三年后返修或毕业写大论文都能一秒找回源码的文件夹：

```text
F3_strain_validation/
├── brief.md & sketch.jpg           # 📝 Step 1–2 你的原始立意与手绘草图照片
├── source/                         # 💻 全部可复现源码：.drawio 骨架、各面板 .py 脚本、锁定的 tokens 版本
├── versions/                       # 🕰️ v01 … vNN 每一轮迭代历史（完整保留，绝不覆盖）
├── review/                         # 🔍 三道关卡的批注记录、AI 审图挑刺表、修改日志 changelog
├── final/                          # 🏆 投稿终稿全家桶：F3.svg、F3.pdf、F3.png (600 dpi)、F3_final_manual.svg
└── CHECK.md                        # 📜 自动体检报告 + 纸面/色盲测试打卡 + 人机决策溯源表 + 作者签收记录
```

---

## 🎨 附录：这套设计令牌（Design Tokens）到底定了哪些规矩？

如果你想自己改 [`tokens/zoya_tokens.json`](tokens/zoya_tokens.json)，下面是目前的默认美学参数一览：

### 1. 克制低饱和核心色板 + 科学扩展规则

| 角色 | 令牌名 | 色值 (`HEX`) | 用在什么地方？ |
|---|---|---|---|
| 🟦 **主色** | `primary` / `estimator` | `#0F4D92` | 核心方法、主角对象、你重点评估的模型 |
| 🟥 **强调色** | `accent` / `error` | `#B64342` | **全图只给最需要警醒/强调的那一项**（如误差线、异常点） |
| 🩵 **辅助蓝** | `secondary` | `#3775BA` | 次要对比组别 |
| 🌸 **柔粉** | `soft` | `#E9A6A1` | 浅色次要组别 / 柔和配对组 |
| 🦚 **青绿** | `teal` | `#42949E` | 第三对比组别 |
| 🐘 **中性灰** | `grey` / `reference` | `#8C8C8C` | 金标准参考基线（Reference）、背景对照上下文 |
| 🌫️ **浅色底档** | `tints` (`30%` / `15%`) | 自动混合生成 | draw.io 卡片柔和底色、置信区间阴影带 |
| 🗺️ **连续 / 发散色图** | `cmc.batlow` / `cmc.vik` | Crameri 科学色图 | 热力图、位移场、正负误差场（感知均匀且黑白打印不失真） |

> 🚫 **三条铁血配色禁令**（写死在 `scripts/build.py` 自动过滤逻辑里，详见 [`dist/palette_report.md`](dist/palette_report.md)）：
> 1. **严禁黄、橙黄与橄榄色**（色相 `32°–80°` 直接拉黑淘汰：白底纸面打印极易发虚看不清！）；
> 2. **拒绝刺眼荧光高饱和**（HLS 饱和度 `> 0.9` 直接淘汰）；
> 3. **感知区分度硬门槛**：从 NPG、Paul Tol 等经典色板补充扩展色时，与已有任意颜色的 CIELAB 色差必须满足 **$\Delta E \ge 22$** 才准入库（最多扩至 12 色），且 `Okabe–Ito` 仅作色盲校验参考、不直接入色板。

### 2. 版面、字体与线条硬指标

- **无衬线字体**：`Arial`（备选 `Helvetica`），全矢量可编辑活文字，绝不混入衬线体。
- **四级字号阶梯**：面板字母 **`8 pt`（粗体小写 `a, b, c`）** · 小标题 **`7 pt`** · 坐标轴与正文 **`6 pt`** · 辅助注释 **`5 pt`**（严禁 `< 5 pt` 或 `> 8 pt`）。
- **四级线宽阶梯**：数据主线 **`1.0 pt`** · 坐标轴与刻度 **`0.5 pt`** · 卡片外框 **`0.5 pt`** · 极细网格/底线 **`≥ 0.25 pt`**。
- **期刊标准栏宽**：单栏 **`90 mm`** · 1.5 栏 **`140 mm`** · 双栏通栏 **`190 mm`**；最大高度 **`≤ 170 mm`**；面板间距固定 **`2 mm`**，外边距 **`1 mm`**，卡片圆角 **`1 mm`**。

---

## 🧩 想基于这套令牌扩展更多专属作图 Skill？

比如你想专门加一个画 **Bland–Altman 一致性图**、**临床森林图（Forest Plot）** 或 **心脏牛眼图（AHA 17-segment Bull's-eye）** 的子技能？超级简单！

只要遵循本仓库的三条家规（① 从 `tokens/zoya_tokens.json` 读颜色字号；② 人类步骤必须停下等待确认；③ 严格记录人机溯源），就能用 Anthropic 官方 `skill-creator` 一句话生成并自动随本插件发布。详细步骤见 👉 **[`docs/MAKING_SKILLS.md`](docs/MAKING_SKILLS.md)**。

---

## 🙏 致谢与开源协议

- 本项目集成了 [SciencePlots](https://github.com/garrettj403/SciencePlots)、[cmcrameri](https://pypi.org/project/cmcrameri/)、ggsci NPG、Paul Tol、Okabe–Ito 色觉参考以及 Rougier 等人（2014）的审图准则，各色板与工具版权归原作者所有，完整学术引用与来源清单见 **[`CREDITS.md`](CREDITS.md)**。
- 代码与工作流采用 **[MIT License](LICENSE)** 开源——祝你画图不熬夜，篇篇一投即中！🥂🎉
