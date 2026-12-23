"""Draw the whole-system architecture figure used by the project report.

Output: docs/assets/architecture.png
Run with the system Python (matplotlib is not a project dependency):
    python scripts/make_architecture_diagram.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "assets" / "architecture.png"

for font in ("msyh.ttc", "msyhbd.ttc"):
    candidate = Path("C:/Windows/Fonts") / font
    if candidate.exists():
        font_manager.fontManager.addfont(str(candidate))
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

C = {
    "green": "#17654D",
    "dark": "#102E27",
    "ink": "#17352D",
    "muted": "#5B6D65",
    "light": "#EDF4F0",
    "pale": "#F6F8F7",
    "white": "#FFFFFF",
    "line": "#C7D5CE",
}

W, H = 168.0, 118.0
fig = plt.figure(figsize=(9.7, 6.7), dpi=260)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(-4.0, H)
ax.axis("off")


def box(x, y, w, h, *, fill=C["white"], edge=C["line"], lw=1.0, radius=1.2, z=2):
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle=f"round,pad=0,rounding_size={radius}",
            linewidth=lw, edgecolor=edge, facecolor=fill, zorder=z,
        )
    )


def text(x, y, s, size=9, color=C["ink"], weight="normal", ha="left", va="center", z=5):
    ax.text(x, y, s, fontsize=size, color=color, fontweight=weight,
            ha=ha, va=va, zorder=z)


def chip(x, y, w, h, label, size=8.2, *, fill=C["pale"], edge=C["line"], color=C["ink"]):
    box(x, y, w, h, fill=fill, edge=edge, lw=0.9, radius=0.9, z=3)
    text(x + w / 2, y + h / 2, label, size=size, color=color, ha="center")


def arrow(x1, y1, x2, y2, color=C["line"], width=1.4):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1), (x2, y2),
            arrowstyle="-|>", mutation_scale=11,
            linewidth=width, color=color, shrinkA=0, shrinkB=0, zorder=4,
        )
    )


# ---------------------------------------------------------------- title
text(6, 112.0, "AutoChat 系统架构", 21, C["dark"], "bold")
text(6, 106.0, "分层桌面客户端：React 界面 + Qt 原生外壳 + Python 服务与模型编排", 10.4, C["muted"])

LEFT_X, LEFT_W = 6.0, 96.0


def layer(y, h, title, caption, chips, *, strong=False):
    box(LEFT_X, y, LEFT_W, h,
        fill=C["light"] if strong else C["white"],
        edge=C["green"] if strong else C["line"],
        lw=1.8 if strong else 1.0)
    text(LEFT_X + 3.2, y + h - 3.9, title, 10.6, C["green"], "bold")
    if caption:
        text(LEFT_X + 3.2 + len(title) * 4.9, y + h - 3.9, caption, 8.4, C["muted"])
    if chips:
        n = len(chips)
        gap = 1.6
        cw = (LEFT_W - 6.4 - gap * (n - 1)) / n
        for i, label in enumerate(chips):
            chip(LEFT_X + 3.2 + i * (cw + gap), y + 2.4, cw, h - 9.4, label,
                 fill=C["white"] if strong else C["pale"],
                 edge=C["green"] if strong else C["line"])


# ---------------------------------------------------------------- left stack
layer(92.0, 12.0, "用户入口", "三种形态共享同一会话",
      ["悬浮气泡 54 px", "轻面板", "完整工作台"])
arrow(54, 91.4, 54, 88.4)

layer(74.0, 13.6, "界面层", "React 19 + TypeScript + Vite",
      ["会话与原文", "分析卡片与依据", "候选编辑与复制", "设置 · 人格"])
arrow(54, 73.4, 54, 70.4)

box(LEFT_X, 63.6, LEFT_W, 6.0, fill=C["pale"])
text(LEFT_X + 3.2, 66.6,
     "桥接层   QWebChannel 白名单动作 · 快照 schema v2 · 仅传递密钥“已配置”状态",
     8.8, C["ink"])
arrow(54, 63.0, 54, 60.0)

layer(45.0, 14.0, "桌面壳", "PySide6 6.11 / QtWebEngine",
      ["原生窗口 · 气泡拖动与置顶", "加载打包本地资产", "密码框 → 凭据管理器"])
arrow(54, 44.4, 54, 41.4)

layer(22.0, 18.0, "服务层", "Python UIService（界面无关的状态与编排）",
      ["会话与上下文版本", "任务编排 · 取消", "快照与结果校验", "复制前二次校验"], strong=True)
arrow(54, 21.4, 54, 18.4)

box(LEFT_X, 3.0, LEFT_W, 14.4, fill=C["white"])
text(LEFT_X + 3.2, 14.4, "能力层", 10.6, C["green"], "bold")
text(LEFT_X + 3.2 + 4 * 4.9, 14.4, "模型编排、状态与本地资源", 8.4, C["muted"])
mods = [
    ("模型编排", "cli · dynamic\njev_reply"),
    ("会话与回放", "replay ·\nsession_store"),
    ("人格与语气", "personas ·\npersona_files"),
    ("凭据", "credentials\nkeyring"),
    ("结果与评分", "scorecard\n· dynamic_ui"),
]
gap = 1.5
mw = (LEFT_W - 6.4 - gap * 4) / 5
for i, (name, detail) in enumerate(mods):
    x = LEFT_X + 3.2 + i * (mw + gap)
    box(x, 4.4, mw, 8.4, fill=C["pale"], edge=C["line"], lw=0.9, radius=0.9, z=3)
    text(x + mw / 2, 10.9, name, 8.8, C["green"], "bold", ha="center")
    text(x + mw / 2, 7.4, detail, 7.4, C["ink"], ha="center", va="center")

# ---------------------------------------------------------------- right: pipeline
RX, RW = 108.0, 54.0
box(RX, 40.0, RW, 64.0, fill=C["light"], edge=C["green"], lw=1.8)
text(RX + 3.2, 99.6, "动态模式调用链", 10.8, C["green"], "bold")
text(RX + 3.2, 95.4, "正常路径：DeepSeek 两次 + Jev 一次", 8.4, C["muted"])

steps = [
    ("DeepSeek · 提议", "提出可能潜台词，附逐字引用", C["white"], C["ink"], C["muted"]),
    ("程序 · 校验", "核验引文来源、去重、过滤越界项", C["white"], C["ink"], C["muted"]),
    ("Jev · 判断", "支持度 / 证据状态 / 回复方向", C["green"], C["white"], "#D8EBE2"),
    ("DeepSeek · 措辞", "依据 wording_brief 生成候选", C["white"], C["ink"], C["muted"]),
    ("候选 → 用户核对", "可修改、可复制；不写入历史、不发送", C["pale"], C["ink"], C["muted"]),
]
top = 86.0
for i, (name, detail, fill, color, sub) in enumerate(steps):
    y = top - i * 10.2
    box(RX + 3.2, y, RW - 6.4, 8.2,
        fill=fill, edge=C["green"] if fill != C["white"] else C["line"],
        lw=1.0, radius=0.9, z=3)
    text(RX + 5.2, y + 5.5, name, 9.2, color, "bold")
    text(RX + 5.2, y + 2.5, detail, 7.8, sub)
    if i < len(steps) - 1:
        arrow(RX + RW / 2, y - 0.2, RX + RW / 2, y - 2.0, C["muted"], 1.2)

# ---------------------------------------------------------------- external deps
box(RX, 2.6, RW, 33.0, fill=C["white"])
text(RX + 3.2, 31.8, "外部依赖与本地数据", 10.8, C["green"], "bold")
deps = [
    ("DeepSeek Flash API", "提议 · 措辞"),
    ("TypeSafe Jev API", "jev-1.13.0 / chat-zh-v1"),
    ("Windows 凭据管理器", "密钥不进入网页层"),
    ("本地文件", "data/sessions · results"),
]
for i, (name, detail) in enumerate(deps):
    bottom = 5.0 + (3 - i) * 6.4
    box(RX + 3.2, bottom, RW - 6.4, 5.4, fill=C["pale"], edge=C["line"],
        lw=0.9, radius=0.8, z=3)
    text(RX + 5.2, bottom + 3.5, name, 8.8, C["ink"], "bold")
    text(RX + 5.2, bottom + 1.5, detail, 7.8, C["muted"])

# link: capability layer -> external deps (right side, clear of the service box)
arrow(LEFT_X + LEFT_W + 0.6, 12.0, RX - 0.6, 12.0, C["line"])
text(LEFT_X + LEFT_W + 1.4, 13.4, "调用 / 读写", 7.6, C["muted"])

# ---------------------------------------------------------------- security band
ax.add_patch(Rectangle((6.0, -3.2), 156.0, 3.0, facecolor=C["dark"], edgecolor="none", zorder=6))
text(9.0, -1.7,
     "安全边界：原文由用户手动录入 · 不读取微信 · 不监听新消息 · 不自动发送（send_status = not_sent）",
     8.6, "#D8EBE2", z=7)

fig.savefig(OUT, dpi=200, facecolor="white")
print(OUT)
