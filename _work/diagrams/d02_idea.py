# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from svgkit import *
OUT = sys.argv[1]
W, H = 1640, 850
s = Svg(W, H)
s.title("图 2　核心理念：四层分工、三个大脑、一条红线", "本体是业务大脑，大模型是推理大脑，智能体是执行的手脚；人在最上面做决定")

# 左：四层 + 人
LX, LW = 60, 820
layers = [
    ("人", "决策者：定规矩、批提案、选方案、处理例外", ORANGE, 96),
    ("智能体 + 运行管控", "执行的手脚：等事件叫它开工，按技能一步步做；每一步改系统都只能调受控的动作", GREEN, 110),
    ("大模型", "推理大脑：读上下文、理解、权衡、出多步计划；它只能“请求”用工具，不能自己动手", PURPLE, 110),
    ("本体", "业务大脑：有哪些对象、怎么关联、眼下什么状态、按什么规矩、能做哪些动作", BLUE, 110),
    ("记录系统与设备", "ERP、MES、WMS、设备控制……记已经发生的事，把账记准、把设备控好", GRAY, 110),
]
y = 110; pos = {}
for name, desc, pal, h in layers:
    s.rect(LX, y, LW, h, pal["fill"], pal["stroke"], 2, 14)
    s.text(LX + 24, y + 40, name, 23, pal["title"], 700)
    s.mtext(LX + 24, y + 70, desc, 15.5, LW - 48, fill=INK)
    pos[name] = (y, h); y += h + 44

def mid(n): return pos[n][0] + pos[n][1] / 2
def top(n): return pos[n][0]
def bot(n): return pos[n][0] + pos[n][1]

# 层间箭头（成对：上行 / 下行），放在层与层之间的空隙里
pairs = [
    ("人", "智能体 + 运行管控", "提案 + 证据", "批准 / 驳回 / 新规矩", GREEN, ORANGE),
    ("智能体 + 运行管控", "大模型", "下一步该调哪个工具", "上下文 + 工具说明 + 技能", PURPLE, GREEN),
    ("大模型", "本体", "对象子图、函数结果", "查对象 / 调函数 / 提动作", BLUE, GREEN),
    ("本体", "记录系统与设备", "数据接成对象", "动作回写", TEAL, GREEN),
]
for up_name, down_name, up_label, down_label, cu, cd in pairs:
    y1, y2 = bot(up_name), top(down_name)
    xa, xb = LX + 250, LX + 570
    s.arrow([(xa, y2 - 3), (xa, y1 + 3)], cu["stroke"], 2.8)
    s.arrow([(xb, y1 + 3), (xb, y2 - 3)], cd["stroke"], 2.8)
    s.text(xa - 14, (y1 + y2) / 2 + 5, up_label, 14.5, cu["title"], 600, "end")
    s.text(xb + 14, (y1 + y2) / 2 + 5, down_label, 14.5, cd["title"], 600, "start")

# 红线：从大模型右侧绕过本体直连记录系统，被打叉
rx = LX + LW + 46
s.add(f'<path d="M{LX + LW} {mid("大模型"):.0f} L{rx} {mid("大模型"):.0f} L{rx} {mid("记录系统与设备"):.0f} L{LX + LW + 6} {mid("记录系统与设备"):.0f}" stroke="{RED["stroke"]}" stroke-width="3" fill="none" stroke-dasharray="9 6"/>')
cy = mid("本体")
s.add(f'<circle cx="{rx}" cy="{cy:.0f}" r="20" fill="#FFFFFF" stroke="{RED["stroke"]}" stroke-width="3"/>')
s.text(rx, cy + 9, "✕", 24, RED["stroke"], 700, "middle")
s.mtext(rx + 30, cy - 22, "红线：不许绕过本体直连。权限、规则、审计都在本体这一层；绕过去就没人拦，事后也查不清", 14.5, 150, fill=RED["title"], weight=600)

# 右：五个问题 → 五样东西
TX, TW = 1130, 470
s.rect(TX, 110, TW, 470, "#FFFFFF", LINE, 1.5, 14)
s.text(TX + 22, 148, "智能体每转一圈都要回答的五个问题", 19, INK, 700)
s.text(TX + 22, 174, "本体用五样东西一个个接住", 14.5, SUB)
rows = [
    ("它眼里的业务长什么样？", "上下文", "相关的一小块对象和关系", BLUE),
    ("它能动什么？", "工具箱", "动作 + 函数 + 对象查询", GREEN),
    ("谁来拦它？", "边界", "提交条件、动作权限、预算", ORANGE),
    ("谁叫它开工？", "触发器", "对象新增、状态变化、阈值越线", PURPLE),
    ("上一圈的事记不记得？", "记忆", "记在对象上的事实和决策记录", TEAL),
]
ry = 196
for q, a, d, pal in rows:
    s.rect(TX + 18, ry, TW - 36, 66, pal["soft"], pal["stroke"], 1.2, 10)
    s.text(TX + 34, ry + 28, q, 15.5, INK, 500)
    s.text(TX + 34, ry + 51, d, 13.5, SUB)
    w = tw(a, 17) + 28
    s.rect(TX + TW - 34 - w, ry + 17, w, 32, pal["stroke"], None, 0, 16)
    s.text(TX + TW - 34 - w / 2, ry + 39, a, 17, "#FFFFFF", 700, "middle")
    ry += 74

# 公式
s.rect(TX, 604, TW, 200, GRAY["soft"], LINE, 1.5, 14)
s.text(TX + 22, 640, "两个公式", 19, INK, 700)
s.mtext(TX + 22, 674, "智能工业系统 ＝ 记录系统之上，加本体 + 智能体 + 运行管控", 16, TW - 44, fill=INK, weight=600)
s.mtext(TX + 22, 728, "业务处理 ＝ 本体 + 运行管控 + 大模型", 16, TW - 44, fill=INK, weight=600)
s.mtext(TX + 22, 762, "原来的系统不替换，回去做最拿手的事", 14.5, TW - 44, fill=SUB)

s.save(OUT)
