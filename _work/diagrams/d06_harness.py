# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from svgkit import *
OUT = sys.argv[1]
W, H = 1640, 960
s = Svg(W, H)
s.title("图 6　智能体运行管控（Harness）：一次运行是怎么转的", "大模型只出“纸条”，动手的是运行管控；它每一步都记账，该停就停，该等人就等人")

# 左：本体给的五样东西
s.text(40, 132, "从本体拿", 17, SUB, 700)
five = [("上下文", "触发对象周围的一小块对象和关系", BLUE), ("工具箱", "对象查询、函数、动作（白名单内）", GREEN), ("边界", "提交条件、权限、自治等级、预算", ORANGE), ("触发器", "对象新增、状态变化、阈值越线", PURPLE), ("记忆", "对象上的事实、过去的决策记录", TEAL)]
y = 150
for t, d, pal in five:
    s.card(40, y, 300, 96, t, d, pal, 17.5, 13.5, fill=pal["soft"], pad=12)
    y += 108
# 中：循环
CX0, CW, GAP = 380, 187.5, 30
def cx(i): return CX0 + i * (CW + GAP)
R1, R2, CH = 150, 392, 158
steps1 = [("① 被叫醒", "事件触发，带着触发它的那个对象；也可以是人点名交办", PURPLE), ("② 组装上下文", "取对象子图、挑出对口的技能、带上相关记忆", BLUE), ("③ 大模型想下一步", "出计划，或写一张“纸条”：要用哪个工具、填什么参数", PURPLE), ("④ 过护栏", "工具在白名单吗？权限够吗？提交条件过吗？步数和预算还有吗？", ORANGE)]
for i, (t, d, pal) in enumerate(steps1):
    s.card(cx(i), R1, CW, CH, t, d, pal, 17, 13.5, fill="#FFFFFF", pad=12, sw=1.8)
    if i < 3: s.arrow([(cx(i) + CW + 3, R1 + CH / 2), (cx(i + 1) - 3, R1 + CH / 2)], LINE, 2.6, head=10)
steps2 = {3: ("⑤ 执行，或转提案", "查对象、调函数：直接执行。提动作：看自治等级，自动做，或存成提案等人批", GREEN), 2: ("⑥ 记下这一步", "轨迹：输入、输出、依据、耗时、花费", TEAL), 1: ("⑦ 看结果", "结果递回大模型，判断做完没有", PURPLE), 0: ("做完了：收尾", "写决策记录、更新对象、发出事件；这次运行结束", GRAY)}
for i, (t, d, pal) in steps2.items():
    s.card(cx(i), R2, CW, CH, t, d, pal, 17, 13.5, fill="#FFFFFF", pad=12, sw=1.8)
s.arrow([(cx(3) + CW / 2, R1 + CH + 3), (cx(3) + CW / 2, R2 - 3)], LINE, 2.6, head=10)
s.arrow([(cx(3) - 3, R2 + CH / 2), (cx(2) + CW + 3, R2 + CH / 2)], LINE, 2.6, head=10)
s.arrow([(cx(2) - 3, R2 + CH / 2), (cx(1) + CW + 3, R2 + CH / 2)], LINE, 2.6, head=10)
s.arrow([(cx(1) - 3, R2 + CH / 2), (cx(0) + CW + 3, R2 + CH / 2)], LINE, 2.6, head=10)
# ⑦ 回到 ③
mx = cx(2) + CW / 2
s.arrow([(cx(1) + CW / 2, R2 - 3), (cx(1) + CW / 2, 350), (mx, 350), (mx, R1 + CH + 3)], PURPLE["stroke"], 2.8)
s.label((cx(1) + CW / 2 + mx) / 2, 350, "没做完：带着结果再转一圈", 14, PURPLE["title"], weight=600)
# 左列 → 循环
s.arrow([(342, 198), (376, 198)], LINE, 2.4, head=9)

# 右：三种产出
RX, RW = 1250, 350
outs = [(150, "提案", "动作 + 理由 + 证据，进“待决策收件箱”。人同意、驳回，或改了再批", ORANGE), (330, "已执行的动作", "走本体事务：先回写外部系统，成功后提交，留一条决策记录", GREEN), (510, "轨迹", "供回放和评测；评测结果决定这类动作能不能升到自动", TEAL)]
for yy, t, d, pal in outs:
    s.card(RX, yy, RW, 150, t, d, pal, 18, 14, fill=pal["soft"], pad=14, sw=1.8)
ex = cx(3) + CW
s.arrow([(ex + 2, 430), (ex + 16, 430), (ex + 16, 225), (RX - 3, 225)], ORANGE["stroke"], 2.6)
s.label(ex + 16, 318, "要人批", 13, ORANGE["title"], weight=600)
s.arrow([(ex + 2, 470), (RX - 3, 470)], GREEN["stroke"], 2.6)
s.text(ex + 4, 492, "自动", 13, GREEN["title"], 600)
bx = cx(2) + CW / 2
s.arrow([(bx, R2 + CH + 3), (bx, 600), (RX - 3, 600)], TEAL["stroke"], 2.6)

# 底部：断路
s.rect(40, 704, 1560, 118, RED["soft"], RED["stroke"], 1.6, 14)
s.text(60, 738, "什么时候叫停（断路器）", 18.5, RED["title"], 700)
chips = ["步数超限", "花费超限", "同一工具连续失败", "原地打转", "试图越权", "等人超时"]
xx = 60
for c in chips:
    w = tw(c, 15.5) + 30
    s.rect(xx, 756, w, 36, "#FFFFFF", RED["stroke"], 1.2, 18)
    s.text(xx + w / 2, 780, c, 15.5, RED["title"], 600, "middle")
    xx += w + 12
s.text(xx + 14, 780, "→　停下、告警、把现场交给人；轨迹完整保留", 15.5, INK, 500)
s.rect(40, 838, 1560, 82, GRAY["soft"], LINE, 1.4, 14)
s.mtext(60, 870, "运行管控自己不懂业务：对象、规则、动作、权限全在本体里。所以换大模型、换智能体开发框架、加新智能体，本体和规矩都不用动；", 15.5, 1520, fill=INK)
s.mtext(60, 896, "智能体一多，所有智能体共用这一层：同一套循环、同一套护栏、同一本账。", 15.5, 1520, fill=INK)
s.save(OUT)
