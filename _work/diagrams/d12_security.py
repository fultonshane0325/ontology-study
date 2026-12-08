# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from svgkit import *
OUT = sys.argv[1]
W, H = 1640, 770
s = Svg(W, H)
s.title("图 12　安全：人和智能体过同样的四道闸", "权限、规则、审计都在本体这一层统一判定，不散在各个应用里")
TOP, CH = 110, 404
AY = TOP + CH / 2

# 请求者
s.rect(40, TOP, 250, CH, GRAY["soft"], LINE, 1.6, 14)
s.text(165, TOP + 34, "谁在请求", 18, INK, 700, "middle")
s.card(54, TOP + 52, 222, 150, "人", "账号、岗位、所属组织、被授予的角色", ORANGE, 17.5, 13.5, fill="#FFFFFF", pad=12)
s.card(54, TOP + 216, 222, 172, "智能体", "权限继承自交办它的人，或它所属的项目。只能更小，不能更大。它没有“超级账号”", GREEN, 17.5, 13.5, fill="#FFFFFF", pad=12)
s.arrow([(292, AY), (326, AY)], LINE, 2.8, head=10)

gates = [("第一道", "身份与范围", "是谁？这个应用或智能体被允许碰哪些对象类型、哪些动作、带哪些标记的数据？不在白名单里的工具根本看不见", "质量智能体根本看不到“付款”这个动作，也查不到工资数据", PURPLE),
         ("第二道", "数据权限", "能看到哪些对象（行）、哪些属性（列）。看不到的直接不出现，不是查出来再藏。给大模型的上下文同样过这一道", "一厂的质量工程师问“不合格批次有多少”，数到的只有一厂的", BLUE),
         ("第三道", "动作权限与提交条件", "这个人能提交这个动作吗？业务条件满足吗？在沙箱里可以宽，对真实数据要严。不满足就告诉他为什么", "批次还有没关闭的偏差，“放行”按钮是灰的，并写明差哪一步", ORANGE),
         ("第四道", "自治等级", "这类动作现在是自动，还是要人批？要批就存成提案，带着证据送到负责人的收件箱", "“冻结批次”已放成自动；“报废”仍要质量经理批", GREEN)]
gw = (990 - 3 * 18) / 4
for i, (n_, t, d, ex, pal) in enumerate(gates):
    x = 330 + i * (gw + 18)
    s.rect(x, TOP, gw, CH, pal["soft"], pal["stroke"], 1.8, 14)
    w_ = tw(n_, 14) + 22
    s.rect(x + 14, TOP + 14, w_, 28, pal["stroke"], None, 0, 14)
    s.text(x + 14 + w_ / 2, TOP + 33, n_, 14, "#FFFFFF", 700, "middle")
    s.text(x + 14, TOP + 72, t, 18.5, pal["title"], 700)
    s.mtext(x + 14, TOP + 102, d, 14, gw - 28, fill=INK)
    s.rect(x + 14, TOP + 202, gw - 28, 110, "#FFFFFF", pal["stroke"], 1.1, 10)
    s.text(x + 26, TOP + 224, "举例", 12.5, pal["title"], 700)
    s.mtext(x + 26, TOP + 246, ex, 13.5, gw - 52, fill=SUB)
    s.rect(x + 14, TOP + 326, gw - 28, 62, "#FFFFFF", RED["stroke"], 1.2, 10, dash="5 4")
    s.text(x + gw / 2, TOP + 352, "不过 → 拦下", 14.5, RED["title"], 700, "middle")
    s.text(x + gw / 2, TOP + 374, "并说明原因，记一笔", 13, SUB, anchor="middle")
    if i < 3: s.arrow([(x + gw + 2, AY), (x + gw + 16, AY)], LINE, 2.4, head=8)
s.arrow([(1322, AY), (1356, AY)], LINE, 2.8, head=10)

# 执行与留痕
s.rect(1360, TOP, 240, CH, TEAL["soft"], TEAL["stroke"], 1.8, 14)
s.text(1480, TOP + 34, "全过了", 18, TEAL["title"], 700, "middle")
s.card(1374, TOP + 52, 212, 150, "执行", "一个事务：先回写外部系统，成功后提交本体；失败就都不改", TEAL, 17.5, 13.5, fill="#FFFFFF", pad=12)
s.card(1374, TOP + 216, 212, 172, "留痕", "决策记录（谁、何时、凭什么、改了什么）、编辑历史、智能体运行轨迹。日志本身也受权限保护", TEAL, 17.5, 13.5, fill="#FFFFFF", pad=12)

# 原则
RY = TOP + CH + 30
rules = [("最小权限，默认从严", "先关着，按需要一点点开；不为了安全去复制对象类型", ORANGE), ("标记跟着数据走", "导出、给下游、进大模型上下文，敏感标记都带着", PURPLE),
         ("权限按业务语义定", "“质量工程师只能看本厂的批次”，而不是“能读哪张表”", BLUE), ("设备控制单独加锁", "只发受控指令，过安全联锁；默认要人批；控制回路不经过大模型", RED)]
rw = (1560 - 3 * 16) / 4
for i, (t, d, pal) in enumerate(rules):
    s.card(40 + i * (rw + 16), RY, rw, 100, t, d, pal, 17, 14, fill=pal["soft"], pad=14)
s.rect(40, RY + 118, 1560, 62, GRAY["soft"], LINE, 1.3, 12)
s.text(60, RY + 155, "为什么统一在本体层判：应用、智能体、接入方式可以有很多，规矩只有一份。绕过这一层的读写，既没人拦，事后也查不清是谁让它改的。", 15, INK)
s.h = RY + 118 + 62 + 34
s.el[0] = f'<rect x="0" y="0" width="{s.w}" height="{s.h}" fill="#FFFFFF"/>'
s.save(OUT)
