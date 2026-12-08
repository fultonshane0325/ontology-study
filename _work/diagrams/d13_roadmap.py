# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from svgkit import *
OUT = sys.argv[1]
W, H = 1640, 930
s = Svg(W, H)
s.title("图 13　落地路线：只从一条流程开始，三步走，跑顺了再接下一条", "不用先做全公司的数据治理，也不要一上来就全自动")

phases = [("第一步", "建本体，先给人用", BLUE, ["挑一条最头疼的流程", "只建它用得到的对象、关系、状态、规则、动作", "数据从现有系统接进来，够用就行", "列表、详情、表单自动生成，人先用起来", "规则和审批线由这条流程的业务负责人定"], "人在新界面里把这条流程走通；每次动作都有记录"),
          ("第二步", "接智能体，只提案", GREEN, ["动作和函数自动成为智能体的工具", "把状态变化设成触发器", "一个智能体只管流程里的一段", "所有动作都走提案，由人批", "把老师傅的做法写成技能"], "提案被原样采纳的比例稳定；人改得越来越少"),
          ("第三步", "上管控，逐类放权", ORANGE, ["每一步留轨迹，拿历史事件回放评测", "过了上线门槛的动作类别放成自动", "后果重、不能撤销的，留给人", "出错自动降级", "把成本和效果摆到台面上"], "人只处理例外和大事；问题在当天被发现、被止住")]
pw = (1560 - 2 * 46) / 3
PT, PH = 110, 372
for i, (n_, t, pal, items, done) in enumerate(phases):
    x = 40 + i * (pw + 46)
    s.rect(x, PT, pw, PH, pal["soft"], pal["stroke"], 2, 16)
    w_ = tw(n_, 15) + 24
    s.rect(x + 18, PT + 18, w_, 30, pal["stroke"], None, 0, 15)
    s.text(x + 18 + w_ / 2, PT + 39, n_, 15, "#FFFFFF", 700, "middle")
    s.text(x + 18 + w_ + 12, PT + 41, t, 20, pal["title"], 700)
    yy = PT + 84
    for it in items:
        s.add(f'<circle cx="{x + 26}" cy="{yy - 5}" r="3.2" fill="{pal["stroke"]}"/>')
        yy += s.mtext(x + 40, yy, it, 15, pw - 62, fill=INK) + 12
    s.rect(x + 16, PT + PH - 90, pw - 32, 74, "#FFFFFF", pal["stroke"], 1.3, 10)
    s.text(x + 30, PT + PH - 64, "做到什么算完成", 13.5, pal["title"], 700)
    s.text(x + 30, PT + PH - 37, done, 14.5, INK)
    if i < 2: s.arrow([(x + pw + 6, PT + PH / 2), (x + pw + 40, PT + PH / 2)], LINE, 3, head=11)
# 回环
LY = PT + PH + 40
s.arrow([(40 + 2 * (pw + 46) + pw / 2, PT + PH + 2), (40 + 2 * (pw + 46) + pw / 2, LY), (40 + pw / 2, LY), (40 + pw / 2, PT + PH + 4)], PURPLE["stroke"], 2.8, dash="8 5")
s.label(820, LY, "一条流程跑顺了，再挑下一条：本体一块一块长出来", 15.5, PURPLE["title"], weight=700)

# 下半部分
BY = LY + 44
s.rect(40, BY, 500, 320, "#FFFFFF", LINE, 1.5, 14)
s.text(60, BY + 34, "第一条流程怎么挑", 18, INK, 700)
crit = [("够疼", "常出事、常加班、常扯皮"), ("跨系统", "数据散在两三个系统里，靠人对"), ("说得清", "老师傅讲得出判断依据"), ("有主", "有负责人愿意定规则、担责任"), ("看得见", "做好做坏有数可查")]
cy = BY + 60
for a, b_ in crit:
    s.rect(60, cy, 86, 34, BLUE["fill"], BLUE["stroke"], 1.1, 17)
    s.text(103, cy + 23, a, 15, BLUE["title"], 700, "middle")
    s.text(160, cy + 23, b_, 15, INK, 500)
    cy += 50

s.rect(560, BY, 500, 320, "#FFFFFF", LINE, 1.5, 14)
s.text(580, BY + 34, "工厂里常见的起点", 18, INK, 700)
cands = ["缺料与到料延迟的处理", "设备异常的处置", "质量异常与批次处置", "插单与重排", "订单交期的答复"]
cy = BY + 60
for i, c in enumerate(cands):
    s.num(596, cy + 17, i + 1, GREEN, 13, 14)
    s.text(622, cy + 23, c, 15.5, INK, 500)
    cy += 50

s.rect(1080, BY, 520, 320, RED["soft"], RED["stroke"], 1.5, 14)
s.text(1100, BY + 34, "三件不要做的事", 18, RED["title"], 700)
donts = [("先花一年做全公司数据治理", "用到哪条流程，治到哪条流程"), ("一上来就全自动", "先提案，后放权；信任要有证据"), ("把所有表都搬进本体", "只建决策用得到的；照现实建，不照表建")]
cy = BY + 62
for a, b_ in donts:
    s.text(1104, cy + 20, "✕", 17, RED["stroke"], 700)
    s.text(1132, cy + 20, a, 16, INK, 700)
    s.text(1132, cy + 46, b_, 14, SUB)
    cy += 82
s.h = BY + 320 + 36
s.el[0] = f'<rect x="0" y="0" width="{s.w}" height="{s.h}" fill="#FFFFFF"/>'
s.save(OUT)
