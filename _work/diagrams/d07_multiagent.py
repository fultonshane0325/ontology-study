# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from svgkit import *
OUT = sys.argv[1]
W, H = 1640, 980
s = Svg(W, H)
s.title("图 7　一个完整例子：一台设备振动越线之后", "四个智能体都是被事件叫醒的，没有人去点开；人只在两个地方做了决定")

lanes = [(40, 250, "现场", GRAY), (310, 310, "本体：对象 · 事件 · 规则 · 动作", BLUE), (640, 430, "智能体（经运行管控）", GREEN), (1090, 240, "人", ORANGE), (1350, 250, "回写到已有系统", TEAL)]
for x, w, name, pal in lanes:
    s.rect(x, 100, w, 740, pal["soft"], pal["stroke"], 1.4, 14)
    s.text(x + w / 2, 130, name, 17, pal["title"], 700, "middle")
LX = {i: (lanes[i][0], lanes[i][1]) for i in range(5)}

def step(lane, y, h, n, title, desc, pal):
    x, w = LX[lane]
    s.card(x + 10, y, w - 20, h, title, desc, pal, 15.5, 13, fill="#FFFFFF", pad=10, sw=1.5)
    s.num(x + w - 24, y + 16, n, pal, 11, 12.5)
    return (x + 10, y, w - 20, h)

b = {}
b[1] = step(0, 150, 78, 1, "08:12　加工中心 M-07", "主轴振动连续三次越线", GRAY)
b[2] = step(1, 176, 78, 2, "事件：参数越线", "规则：连续三次 → 设备状态改为“待检”", BLUE)
b[3] = step(2, 270, 100, 3, "设备智能体被叫醒", "查同类故障、备件库存、在做的任务。提案：停机检修两小时，附振动曲线和三次历史故障", GREEN)
b[4] = step(3, 286, 68, 4, "设备主管", "看证据，点“同意”", ORANGE)
b[5] = step(1, 392, 78, 5, "动作：创建维修工单", "设备状态 → 检修中（一个事务）", BLUE)
b[6] = step(4, 392, 78, 6, "设备管理：建维修单", "生产执行：锁定该设备", TEAL)
b[7] = step(1, 486, 56, 7, "事件：M-07 两小时不可用", "", BLUE)
b[8] = step(2, 486, 132, 8, "排产智能体被叫醒", "找出受影响的 6 个工序任务，在沙箱里推演。4 个换到同组设备，不影响交期：授权内，自动改。另 2 个会晚于客户交期：出两个方案（加班 / 改交期）", GREEN)
b[9] = step(3, 520, 68, 9, "计划员", "比较两个方案，选“加班”", ORANGE)
b[10] = step(1, 640, 78, 10, "动作：改排 6 个任务", "同时安排加班（一个事务）", BLUE)
b[11] = step(4, 640, 78, 11, "生产执行：更新派工", "人事：加班排班", TEAL)
b[12] = step(1, 734, 56, 12, "事件：任务已改期", "", BLUE)
b[13] = step(2, 734, 86, 13, "物料智能体 · 质量智能体", "调整配送时间；首件检验跟着改期。都在授权内，自动执行", GREEN)
b[14] = step(4, 742, 78, 14, "仓储：配送任务", "质量：检验计划", TEAL)

def R(i): x, y, w, h = b[i]; return (x + w, y + h / 2)
def L(i): x, y, w, h = b[i]; return (x, y + h / 2)
def T(i): x, y, w, h = b[i]; return (x + w / 2, y)
def B(i): x, y, w, h = b[i]; return (x + w / 2, y + h)
C = LINE
def elbow(p, q, col=C):
    mx = (p[0] + q[0]) / 2
    s.arrow([p, (mx, p[1]), (mx, q[1]), q], col, 2.4, head=10)
elbow(R(1), L(2))
elbow(R(2), L(3), BLUE["stroke"])
s.arrow([R(3), (L(4)[0], R(3)[1])], GREEN["stroke"], 2.4, head=10)
p = B(4); q = T(5)
s.arrow([p, (p[0], 376), (q[0], 376), q], ORANGE["stroke"], 2.4, head=10)
s.arrow([R(5), L(6)], BLUE["stroke"], 2.4, head=10)
s.arrow([B(5), T(7)], BLUE["stroke"], 2.2, head=9)
elbow(R(7), (L(8)[0], 530), BLUE["stroke"])
s.arrow([(R(8)[0], 554), (L(9)[0], 554)], GREEN["stroke"], 2.4, head=10)
p = B(9); q = T(10)
s.arrow([p, (p[0], 628), (q[0], 628), q], ORANGE["stroke"], 2.4, head=10)
s.arrow([R(10), L(11)], BLUE["stroke"], 2.4, head=10)
s.arrow([B(10), T(12)], BLUE["stroke"], 2.2, head=9)
elbow(R(12), (L(13)[0], 772), BLUE["stroke"])
s.arrow([(R(13)[0], 781), (L(14)[0], 781)], GREEN["stroke"], 2.4, head=10)

# 底部小结
stats = [("4 个智能体", "都是被事件叫醒的", GREEN), ("2 次人的决定", "一次批准，一次选方案", ORANGE), ("3 次回写", "涉及设备管理、生产执行、人事、仓储、质量", TEAL), ("0 次越权", "每一步都有决策记录和轨迹可查", BLUE)]
sw_ = (1560 - 3 * 16) / 4
for i, (t, d, pal) in enumerate(stats):
    s.card(40 + i * (sw_ + 16), 862, sw_, 84, t, d, pal, 19, 14, fill=pal["soft"], pad=14)
s.save(OUT)
