"""Generate docs/assets/workflow.svg — the README workflow diagram.

Colours come from tokens/zoya_tokens.json so the diagram follows the same
design system as the figures. Run:  python docs/assets/make_workflow.py
"""
import json
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[2]
T = json.loads((ROOT / "tokens" / "zoya_tokens.json").read_text())["color"]
C = {k: "#" + v["hex"] for k, v in T["core"].items()}
N = {k: "#" + v for k, v in T["neutral"].items()}
TEXT, RULE = N["text"], N["rule"]
BLUE, RED, TEAL, GREY = C["primary"], C["accent"], C["teal"], C["grey"]
FONT = ("-apple-system,BlinkMacSystemFont,'PingFang SC','Hiragino Sans GB',"
        "'Microsoft YaHei','Segoe UI',Helvetica,Arial,sans-serif")

W, H = 1320, 610
X0 = 112            # first column x
COL_W, GAP = 158, 12
HEAD_Y, HEAD_H = 92, 58
AUTH_Y, AI_Y, LANE_H = 168, 380, 166
out = []


def tint(hex_, a):
    h = hex_.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    mix = lambda c: round(255 - (255 - c) * a)
    return f"#{mix(r):02X}{mix(g):02X}{mix(b):02X}"


def text(x, y, s, size=12.5, weight=400, fill=TEXT, anchor="start", extra=""):
    out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
               f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def lines(x, y, rows, size=12.5, lh=18, **kw):
    for i, r in enumerate(rows):
        text(x, y + i * lh, r, size=size, **kw)


def colx(i):
    return X0 + i * (COL_W + GAP)


def card(i, lane_y, title, rows, color, chips=None, h=None):
    x, y = colx(i) + 6, lane_y + 14
    w = COL_W - 12
    h = h or LANE_H - 28
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="#FFFFFF" '
               f'stroke="{tint(color, .35)}" stroke-width="1"/>')
    out.append(f'<rect x="{x}" y="{y + 12}" width="3" height="18" rx="1.5" fill="{color}"/>')
    text(x + 13, y + 26, title, size=13.5, weight=650, fill=color)
    lines(x + 13, y + 50, rows, size=12, lh=18)
    if chips:
        cy = y + 50 + len(rows) * 18 - 4
        for j, (label, c) in enumerate(chips):
            out.append(f'<rect x="{x + 11}" y="{cy + j * 24}" width="{w - 22}" height="19" rx="9.5" '
                       f'fill="{tint(c, .12)}" stroke="{tint(c, .45)}" stroke-width=".8"/>')
            text(x + w / 2, cy + j * 24 + 13.5, label, size=11, weight=600, fill=c, anchor="middle")
    return x, y, w, h


def gate(i, label):
    """Teal diamond between the AI card and the author card of column i."""
    cx = colx(i) + COL_W / 2
    cy = (AUTH_Y + LANE_H + AI_Y) / 2
    out.append(f'<line x1="{cx}" y1="{AI_Y + 14}" x2="{cx}" y2="{AUTH_Y + LANE_H - 14}" '
               f'stroke="{TEAL}" stroke-width="1.2" stroke-dasharray="3 3"/>')
    out.append(f'<rect x="{cx - 9}" y="{cy - 9}" width="18" height="18" transform="rotate(45 {cx} {cy})" '
               f'fill="#FFFFFF" stroke="{TEAL}" stroke-width="1.6"/>')
    text(cx + 16, cy + 4.5, label, size=11.5, weight=650, fill=TEAL)


def link(i, up=True):
    cx = colx(i) + COL_W / 2
    a, b = (AI_Y + 14, AUTH_Y + LANE_H - 14) if up else (AUTH_Y + LANE_H - 14, AI_Y + 14)
    out.append(f'<line x1="{cx}" y1="{a}" x2="{cx}" y2="{b + (6 if up else -6)}" stroke="{RULE}" '
               f'stroke-width="1.2" marker-end="url(#ah-grey)"/>')


# ---------- canvas ----------
out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           f'font-family="{FONT}">')
out.append('<title>zoyaplot workflow: Step 0 + 16 steps</title>')
out.append('<defs>'
           f'<marker id="ah-grey" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
           f'<path d="M0 0L10 5L0 10z" fill="{RULE}"/></marker>'
           f'<marker id="ah-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
           f'<path d="M0 0L10 5L0 10z" fill="{BLUE}"/></marker>'
           f'<marker id="ah-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
           f'<path d="M0 0L10 5L0 10z" fill="{RED}"/></marker>'
           '</defs>')
out.append(f'<rect width="{W}" height="{H}" rx="16" fill="#FFFFFF"/>')

# title + legend
text(32, 48, "zoyaplot · 从想法到论文图", size=22, weight=700)
text(32, 72, "Step 0 + 16 步 · 作者做科学判断，AI 做准备、绘制与检查 · 三道作者关卡", size=13, fill=GREY)
lx = W - 430
for k, (lab, c, kind) in enumerate([("作者主导", RED, "bar"), ("AI 执行", BLUE, "bar"), ("作者关卡", TEAL, "diamond")]):
    x = lx + k * 138
    if kind == "bar":
        out.append(f'<rect x="{x}" y="38" width="22" height="14" rx="4" fill="{tint(c, .14)}" stroke="{c}" stroke-width="1"/>')
    else:
        out.append(f'<rect x="{x + 5}" y="39" width="12" height="12" transform="rotate(45 {x + 11} 45)" fill="#FFF" stroke="{c}" stroke-width="1.6"/>')
    text(x + 30, 50, lab, size=12.5)

# lane backgrounds
for y, lab, c in [(AUTH_Y, "作者", RED), (AI_Y, "AI", BLUE)]:
    out.append(f'<rect x="24" y="{y}" width="{W - 48}" height="{LANE_H}" rx="12" fill="{tint(c, .055)}"/>')
    text(62, y + LANE_H / 2 + 6, lab, size=16, weight=700, fill=c, anchor="middle")

# phase headers (timeline)
phases = [("0", "设计令牌", "每个课题一次"), ("1–4", "讲清楚", "信息 · 草图 · 素材"),
          ("5–6", "搭结构", "可编辑骨架"), ("7–8", "放结果", "按面板类型绘制"),
          ("9–11", "看图改图", "最多三轮"), ("12–14", "组装精修", "Inkscape 手工终稿"),
          ("15–16", "检查签收", "交付全部源文件")]
line_y = HEAD_Y + 12
out.append(f'<line x1="{colx(0) + 20}" y1="{line_y}" x2="{colx(6) + COL_W - 10}" y2="{line_y}" '
           f'stroke="{tint(BLUE, .35)}" stroke-width="2" marker-end="url(#ah-blue)"/>')
for i, (num, name, sub) in enumerate(phases):
    cx = colx(i) + COL_W / 2
    out.append(f'<rect x="{cx - 26}" y="{line_y - 11}" width="52" height="22" rx="11" fill="{BLUE}"/>')
    text(cx, line_y + 4.5, num, size=12, weight=700, fill="#FFFFFF", anchor="middle")
    text(cx, line_y + 34, name, size=15, weight=700, anchor="middle")
    text(cx, line_y + 52, sub, size=11.5, fill=GREY, anchor="middle")

# author lane
card(0, AUTH_Y, "定共同语言", ["确认配色语义", "字号与线宽", "100% 打印样张", "确认后冻结 tokens"], RED)
card(1, AUTH_Y, "给出要讲的事", ["读者记住哪一句", "画 2–3 张缩略草图", "挑真实数据与图像", "确认 brief.md"], RED)
card(2, AUTH_Y, "审结构", ["阅读顺序与主角", "面板比例", "箭头的科学含义", "PDF 上批注即可"], RED)
card(3, AUTH_Y, "核数据", ["抽查数值与区间", "分析单位与轴范围", "色标、尺度、窗宽", "纯示意只核关系"], RED)
card(4, AUTH_Y, "选版本", ["同尺寸并排对比", "选一版或指定组合", "裁定未确认含义"], RED)
card(5, AUTH_Y, "手工精修", ["对齐、留白、术语", "F*_final_manual.svg", "100% · 灰度 · 色盲", "遮住图注能读懂"], RED)
card(6, AUTH_Y, "签收", ["图注与正文一致", "全稿颜色语义统一", "记录人工验收"], RED)

# AI lane
card(0, AI_Y, "编译三端样式", ["tokens → mplstyle", "draw.io 形状库", "Inkscape 模板/色板", "连续色图"], BLUE)
card(1, AI_Y, "整理与核对", ["对照正文核关系", "记录来源与版本", "MRI 显示参数", "合成需求单"], BLUE)
card(2, AI_Y, "搭骨架", ["draw.io 原生对象", "稳定 ID", "逐条核对连线", "按毫米实尺排版"], BLUE)
card(3, AI_Y, "按面板绘制", ["每个面板留脚本"], BLUE,
     chips=[("Matplotlib", BLUE), ("Marsilea 组合热图", TEAL), ("医学图像", GREY)])
card(4, AI_Y, "看图 → 局部改", ["打开实际渲染", "只改指定对象", "保护已认可内容", "另存新版本"], BLUE)
card(5, AI_Y, "组装", ["拼入 Inkscape 模板", "复查实际字号线宽", "保留图层与活文字"], BLUE)
card(6, AI_Y, "自动检查", ["运行 check.py", "PASS · FAIL", "· NOT_CHECKED", "起草图注 · 打包"], BLUE)

# vertical relations
link(0, up=True)
link(1, up=False)
gate(2, "① 结构")
gate(3, "② 数据")
gate(4, "③ 选版")
link(5, up=True)
link(6, up=True)

# loops
px, py = colx(4) + COL_W - 80, AI_Y + LANE_H - 36
out.append(f'<rect x="{px}" y="{py}" width="62" height="19" rx="9.5" fill="{tint(BLUE, .1)}"/>')
text(px + 31, py + 13.5, "↻ ≤3 轮", size=11, weight=600, fill=BLUE, anchor="middle")
# FAIL: check (col 6 AI) back to manual polish (col 5 author), routed through the gap
sx = colx(6) + 34
ex = colx(5) + COL_W - 34
my = (AUTH_Y + LANE_H + AI_Y) / 2 + 8
out.append(f'<path d="M{sx} {AI_Y + 14} V{my} H{ex} V{AUTH_Y + LANE_H - 8}" fill="none" '
           f'stroke="{RED}" stroke-width="1.3" stroke-dasharray="4 3" stroke-linejoin="round" marker-end="url(#ah-red)"/>')
text((sx + ex) / 2, my - 6, "FAIL 回 13", size=11, weight=700, fill=RED, anchor="middle")

# deliverables strip
dy = AI_Y + LANE_H + 22
text(32, dy + 16.5, "每张图交付", size=13, weight=700)
items = ["brief.md", "草图", "draw.io / py 源文件", "数据与图像显示记录", "tokens 版本",
         "历次版本与审图意见", "SVG · PDF · 600 dpi PNG", "CHECK.md"]
x = 130
for it in items:
    w = 24 + sum(12 if ord(ch) > 0x2E80 else 6.8 for ch in it)
    out.append(f'<rect x="{x}" y="{dy}" width="{w}" height="24" rx="12" fill="{tint(GREY, .1)}"/>')
    text(x + w / 2, dy + 16.5, it, size=12, anchor="middle")
    x += w + 8

out.append("</svg>")
dst = Path(__file__).with_name("workflow.svg")
dst.write_text("\n".join(out), encoding="utf-8")
print(dst)
