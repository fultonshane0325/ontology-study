# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from svgkit import *
OUT = sys.argv[1]
W, H = 1640, 1040
s = Svg(W, H)
s.title("图 10　元数据驱动：改配置就是改系统，界面、接口、智能体工具都从本体“长”出来", "AI 生成的也是配置，不是代码，所以能检查、能审阅、能回滚、能重放")
TOP, SEC = 150, 466

# 左：三种来源
s.text(40, 132, "本体定义从哪来", 17.5, INK, 700)
src = [("人来配", "在建模工作台里点选、填写。适合规则清楚、改动不大的日常调整。\n例：给“工单”加一个“加急原因”", BLUE),
       ("AI 建模助手生成", "读表结构、文档、访谈记录，出对象、关系、状态、动作的草案，并标出拿不准的地方。\n例：“我要管模具寿命”→ 一套草案", PURPLE),
       ("安装解决方案包", "行业模板一键装，再把数据源重新绑定到本厂的系统。\n例：装“设备点检”包，绑本厂台账", TEAL)]
ch = (SEC - 2 * 14) / 3
yy = TOP
for t, d, pal in src:
    s.card(40, yy, 300, ch, t, d, pal, 17.5, 14, fill=pal["soft"], pad=12, sw=1.6)
    s.arrow([(342, yy + ch / 2), (378, yy + ch / 2)], LINE, 2.4, head=9)
    yy += ch + 14

# 两道关
s.rect(380, TOP, 250, SEC, ORANGE["soft"], ORANGE["stroke"], 1.8, 14)
s.text(505, TOP + 34, "在分支上过两道关", 17.5, ORANGE["title"], 700, "middle")
gates = [("设计检查（自动）", "反面模式、命名、权限缺口、会影响哪些应用和智能体。不合格不能送审"),
         ("提案审阅（人）", "业务负责人看规则对不对；本体负责人看模型好不好。改动前后有对比"),
         ("发布", "生成新版本；数据自动迁移；随时能回滚到上一版")]
gh = (SEC - 54 - 14 - 2 * 16) / 3
gy = TOP + 54
for i, (t, d) in enumerate(gates):
    s.card(394, gy, 222, gh, t, d, ORANGE, 16.5, 13.5, fill="#FFFFFF", pad=11)
    if i < 2: s.arrow([(505, gy + gh + 2), (505, gy + gh + 15)], ORANGE["stroke"], 2.2, head=8)
    gy += gh + 16
MIDY = TOP + SEC / 2
s.arrow([(632, MIDY), (668, MIDY)], LINE, 2.8, head=10)

# 中：本体定义
s.rect(670, TOP, 260, SEC, BLUE["fill"], BLUE["stroke"], 2.4, 14)
s.text(800, TOP + 36, "本体定义", 20, BLUE["title"], 700, "middle")
s.text(800, TOP + 60, "一份声明式配置，带版本", 13.5, SUB, anchor="middle")
defs = ["对象类型 · 属性 · 链接", "接口 · 值类型", "状态机 · 事件", "动作 · 规则 · 提交条件", "函数登记 · 指标", "权限策略 · 自治等级", "智能体 · 技能", "页面的定制覆盖"]
dy = TOP + 78
for d in defs:
    s.rect(688, dy, 224, 39, "#FFFFFF", BLUE["stroke"], 1.1, 8)
    s.text(800, dy + 25.5, d, 14.5, INK, 600, "middle")
    dy += 47
s.arrow([(932, MIDY), (968, MIDY)], LINE, 2.8, head=10)

# 右：长出来的六样
s.text(970, 132, "引擎读了这份配置，自动长出六样东西", 17.5, INK, 700)
outs = [("① 存储与索引", "建模式、建索引、同步数据；改模式时自动迁移。\n不用人写建表脚本", TEAL),
        ("② 接口与开发包", "查询接口、动作接口、按应用生成的类型化开发包。\n外部系统和自写应用都走它", TEAL),
        ("③ 界面", "列表、详情、表单、看板、甘特、地图、趋势图。\n标准页面零配置，要改再覆盖", GREEN),
        ("④ 智能体的工具", "每个动作、函数、对象查询自动成为工具，说明取自元数据。\n加一个动作，智能体就多一样本事", GREEN),
        ("⑤ 权限与审计", "每次读写自动过权限、自动留痕，不用各个应用自己写。\n新对象一出生就受保护", ORANGE),
        ("⑥ 问数的语义", "名称、别名、描述、指标进入检索，能被大白话问到。\n新对象当天就能问", PURPLE)]
ow = (630 - 14) / 2
for i, (t, d, pal) in enumerate(outs):
    r, c = divmod(i, 2)
    s.card(970 + c * (ow + 14), TOP + r * (ch + 14), ow, ch, t, d, pal, 17, 14, fill=pal["soft"], pad=12, sw=1.6)

# 对应表
MY = TOP + SEC + 50
s.text(40, MY, "元数据怎么变成界面（举例）", 17.5, INK, 700)
maps = [("标为“突出”的属性", "列表的列、详情页顶部的卡片"), ("取值不多的属性", "筛选器"), ("值类型和约束", "输入时的校验"), ("动作的参数", "表单里的控件"),
        ("提交条件", "按钮能不能点 + 不能点时的提示"), ("状态机", "看板的分栏、“下一步能做什么”"), ("实现了“可排程”接口", "直接出现在甘特图里"), ("时间序列 / 地理位置", "趋势图 / 地图")]
mw = (1560 - 3 * 12) / 4
for i, (a, b_) in enumerate(maps):
    r, c = divmod(i, 4)
    x, y = 40 + c * (mw + 12), MY + 18 + r * 90
    s.rect(x, y, mw, 78, "#FFFFFF", LINE, 1.3, 10)
    s.text(x + 14, y + 30, a, 15, BLUE["title"], 700)
    s.text(x + 14, y + 57, "→ " + b_, 14.5, INK, 500)

# 扩展深度
DY = MY + 18 + 2 * 90 + 12
s.rect(40, DY, 1560, 124, GRAY["soft"], LINE, 1.4, 14)
s.text(60, DY + 32, "三种扩展深度，都登记回本体、走同一套治理", 17, INK, 700)
deep = [("只配置", "新对象、新表单、新看板、新规则", GREEN), ("少量逻辑", "表达式、规则块、流程块", TEAL), ("专业代码", "函数、连接器、自定义界面组件", PURPLE)]
dw = (1520 - 2 * 44) / 3
for i, (t, d, pal) in enumerate(deep):
    x = 60 + i * (dw + 44)
    s.rect(x, DY + 48, dw, 60, "#FFFFFF", pal["stroke"], 1.4, 10)
    s.text(x + 14, DY + 74, t, 16, pal["title"], 700)
    s.text(x + 14, DY + 96, d, 13.5, SUB)
    if i < 2: s.arrow([(x + dw + 6, DY + 78), (x + dw + 38, DY + 78)], LINE, 2.2, head=9)
s.h = DY + 124 + 36
s.el[0] = f'<rect x="0" y="0" width="{s.w}" height="{s.h}" fill="#FFFFFF"/>'
s.save(OUT)
