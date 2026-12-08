# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from svgkit import *
OUT = sys.argv[1]
W, H = 1640, 690
s = Svg(W, H)
s.title("图 14　集团、工厂、现场三级怎么分工", "同一套本体定义，三处各管一段；高频数据不搬家，控制回路不经过大模型")
tiers = [("现场（产线旁）", GRAY, ["采集与协议转换", "时序数据就地存，按需上送摘要", "毫秒到秒级的规则就地判", "断网也能用的一小块本体", "只执行“受控指令”，过安全联锁"]),
         ("工厂", BLUE, ["工厂本体：对象、规则、动作", "智能体与运行管控", "排产、问数、业务应用", "和本厂的记录系统读写", "本厂的决策记录与评测"]),
         ("集团", PURPLE, ["共享的对象、接口、指标口径", "跨工厂的协同与对比", "解决方案包的制作与分发", "模型网关与统一评测", "总的安全策略与审计"])]
GAPX = 216
tw_ = (1560 - 2 * GAPX) / 3
TT, TH = 110, 400
for i, (t, pal, items) in enumerate(tiers):
    x = 40 + i * (tw_ + GAPX)
    s.rect(x, TT, tw_, TH, pal["soft"], pal["stroke"], 2, 16)
    s.text(x + tw_ / 2, TT + 40, t, 21, pal["title"], 700, "middle")
    yy = TT + 86
    for it in items:
        s.rect(x + 18, yy - 24, tw_ - 36, 50, "#FFFFFF", pal["stroke"], 1.1, 10)
        s.text(x + 34, yy + 7, it, 15, INK, 500)
        yy += 62
    if i < 2:
        ax = x + tw_
        s.arrow([(ax + 10, TT + 150), (ax + GAPX - 10, TT + 150)], TEAL["stroke"], 2.8, head=10)
        s.text(ax + GAPX / 2, TT + 118, "往上", 13.5, TEAL["title"], 700, "middle")
        s.text(ax + GAPX / 2, TT + 137, "对象变化、事件、摘要", 13, TEAL["title"], 500, "middle")
        s.arrow([(ax + GAPX - 10, TT + 270), (ax + 10, TT + 270)], GREEN["stroke"], 2.8, head=10)
        s.text(ax + GAPX / 2, TT + 293, "往下", 13.5, GREEN["title"], 700, "middle")
        s.text(ax + GAPX / 2, TT + 312, "本体定义、规则、动作", 13, GREEN["title"], 500, "middle")
notes = [("高频数据不搬家", "振动、温度这类秒级数据留在现场；本体里存的是引用、聚合值和越线事件", TEAL), ("控制回路不经过大模型", "实时控制仍由控制系统负责；智能体只提“受控指令”这类动作，并且默认要人批", RED), ("定义一处改，三处生效", "对象、规则、动作的定义从上往下发；各厂的数据和决策记录各自保留", BLUE)]
nw = (1560 - 2 * 16) / 3
for i, (t, d, pal) in enumerate(notes):
    s.card(40 + i * (nw + 16), TT + TH + 26, nw, 108, t, d, pal, 17, 14, fill=pal["soft"], pad=14)
s.h = TT + TH + 26 + 108 + 36
s.el[0] = f'<rect x="0" y="0" width="{s.w}" height="{s.h}" fill="#FFFFFF"/>'
s.save(OUT)
