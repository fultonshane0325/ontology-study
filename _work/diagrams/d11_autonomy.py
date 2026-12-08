# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from svgkit import *
OUT = sys.argv[1]
W, H = 1640, 950
s = Svg(W, H)
s.title("图 11　放权阶梯：智能体像新员工，信任是一类动作一类动作挣出来的", "等级定在“动作类别”上，不定在整个智能体上；升级看证据，降级是自动的")

s.text(40, 136, "每类动作单独定级，一级一级往上走", 17, INK, 700)
s.mtext(40, 162, "越往上，人参与得越少。能不能上一级，看下面的“上线门槛”；出了问题，自动往下退。", 14, 520, fill=SUB)

levels = [("0 级", "人做，系统记", "系统只提供界面和记录", "人：全部判断和操作", GRAY),
          ("1 级", "智能体给建议", "给出建议和依据，人自己去做", "人：判断、操作", BLUE),
          ("2 级", "提案待批", "智能体把动作备好；人点同意，系统才执行", "人：批、改、驳回", ORANGE),
          ("3 级", "自动做，可撤销", "先做后报；人抽查；错了能撤销或补救", "人：抽查、撤销", GREEN),
          ("4 级", "全自动", "只按策略审计、抽样复盘", "人：定策略、看审计", PURPLE)]
SW, GAP, BASE, STEP, H0 = 228, 10, 590, 62, 170
for i, (lv, t, d, who, pal) in enumerate(levels):
    x = 40 + i * (SW + GAP); y = BASE - H0 - i * STEP
    s.rect(x, y, SW, BASE - y, pal["soft"], pal["stroke"], 1.8, 12)
    w_ = tw(lv, 14) + 20
    s.rect(x + 12, y + 12, w_, 26, pal["stroke"], None, 0, 13)
    s.text(x + 12 + w_ / 2, y + 30, lv, 14, "#FFFFFF", 700, "middle")
    s.text(x + 12 + w_ + 9, y + 32, t, 17, pal["title"], 700)
    s.mtext(x + 14, y + 66, d, 14, SW - 28, fill=INK)
    s.rect(x + 12, y + 122, SW - 24, 34, "#FFFFFF", pal["stroke"], 1.1, 8)
    s.text(x + 24, y + 144, who, 14, ORANGE["title"], 700)
# 台阶下的基线
s.line(40, BASE + 10, 40 + 5 * SW + 4 * GAP, BASE + 10, LINE, 2)
s.text(40, BASE + 34, "人管得多", 13.5, SUB, 600)
s.text(40 + 5 * SW + 4 * GAP, BASE + 34, "人管得少", 13.5, SUB, 600, "end")
s.arrow([(130, BASE + 29), (1120, BASE + 29)], LINE, 1.6, head=8, dash="6 5")

# 右：最高能到几级
MX, MY = 1250, 110
s.rect(MX, MY, 350, 520, "#FFFFFF", LINE, 1.5, 14)
s.text(MX + 18, MY + 34, "这类动作最高能到几级", 17.5, INK, 700)
s.text(MX + 18, MY + 58, "看两件事：后果重不重，能不能撤销", 13.5, SUB)
cells = [("后果轻 · 能撤销", "最高 4 级", "调整配送时间、催办提醒", PURPLE), ("后果轻 · 不能撤销", "最高 3 级", "发对内通知、出报表", GREEN), ("后果重 · 能撤销", "最高 3 级，抽查加密", "同组设备间改排、冻结批次", GREEN), ("后果重 · 不能撤销", "最高 2 级，永远要人批", "质量放行、对外承诺交期、付款、向设备下发工艺参数", ORANGE)]
cy = MY + 76
for i, (cond, mx_, ex, pal) in enumerate(cells):
    h_ = 118 if i == 3 else 94
    s.rect(MX + 16, cy, 318, h_, pal["soft"], pal["stroke"], 1.3, 10)
    s.text(MX + 28, cy + 27, cond, 15, INK, 700)
    s.text(MX + 28, cy + 51, mx_, 14.5, pal["title"], 700)
    s.mtext(MX + 28, cy + 74, "例：" + ex, 13, 296, fill=SUB)
    cy += h_ + 10

# 下：升与降
BY = 664
s.rect(40, BY, 770, 250, GREEN["soft"], GREEN["stroke"], 1.6, 14)
s.text(60, BY + 36, "往上升：要过“上线门槛”", 18.5, GREEN["title"], 700)
ups = ["拿历史事件回放：违反规则 0 次", "和人的决定一致率达到约定值", "连续多次提案被原样采纳，没被人改", "错了有办法撤销或补救", "花费在预算内"]
uy = BY + 68
for u in ups:
    s.text(64, uy, "✓", 16, GREEN["stroke"], 700); s.text(88, uy, u, 15.5, INK, 500); uy += 29
s.mtext(60, uy + 8, "证据由评测给出，不靠感觉；由这条流程的业务负责人签字放行。", 14, 730, fill=SUB)

s.rect(830, BY, 770, 250, RED["soft"], RED["stroke"], 1.6, 14)
s.text(850, BY + 36, "往下降：自动触发", 18.5, RED["title"], 700)
downs = ["出了错，或被人投诉、撤销", "一致率或成功率下滑", "相关规则、动作或本体定义改了", "数据源或大模型换了", "触发了断路器"]
dy = BY + 68
for d in downs:
    s.text(854, dy, "↓", 16, RED["stroke"], 700); s.text(878, dy, d, 15.5, INK, 500); dy += 29
s.mtext(850, dy + 8, "先降下来，查清楚、重新评测通过了再升。降级不用开会。", 14, 730, fill=SUB)
s.save(OUT)
