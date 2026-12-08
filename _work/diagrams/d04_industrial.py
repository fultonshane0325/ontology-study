# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from svgkit import *
OUT = sys.argv[1]
W, H = 1640, 1086
s = Svg(W, H)
s.title("图 4　工业参考本体：从哪些对象起步", "照着工厂里的真实事物建，不照着某个系统的表建；用哪条流程，先建哪一块")

def cluster(x, y, w, h, name, pal, objs, note, cols=2):
    s.rect(x, y, w, h, pal["soft"], pal["stroke"], 1.8, 14)
    s.text(x + 16, y + 32, name, 18.5, pal["title"], 700)
    gap = 8; pw = (w - 32 - gap * (cols - 1)) / cols; ph = 36
    for i, o in enumerate(objs):
        r, c = divmod(i, cols)
        px, py = x + 16 + c * (pw + gap), y + 46 + r * (ph + gap)
        s.rect(px, py, pw, ph, "#FFFFFF", pal["stroke"], 1.3, 18)
        s.text(px + pw / 2, py + 24, o, 15.5, INK, 600, "middle")
    rows = (len(objs) + cols - 1) // cols
    s.mtext(x + 16, y + 46 + rows * (ph + gap) + 16, note, 13, w - 32, fill=SUB)

# 第一排
cluster(40, 100, 500, 190, "订单与计划", BLUE, ["客户", "销售订单", "订单行", "生产计划"], "客户 下单→ 销售订单 包含→ 订单行；订单行 汇成→ 生产计划")
cluster(570, 100, 500, 190, "产品与工艺", PURPLE, ["产品 / 物料", "物料清单行", "工艺路线", "工序标准"], "产品 由…组成→ 物料清单行（用量挂在关系上）；产品 按→ 工艺路线 含→ 工序标准（工时、参数、资质）")
cluster(1100, 100, 500, 190, "资源", TEAL, ["工厂 / 车间 / 产线", "设备", "测点", "模具工装", "员工 / 班组", "资质与日历"], "设备 位于→ 产线；设备 有→ 测点（时间序列）；员工 具备→ 资质", cols=3)

# 中间：生产执行（主线）
MX, MY, MWd, MH = 40, 360, 1560, 176
s.rect(MX, MY, MWd, MH, GREEN["soft"], GREEN["stroke"], 2.4, 16)
s.text(MX + 18, MY + 36, "生产执行（主线）", 20, GREEN["title"], 700)
flow = [("生产工单", "做什么、做多少、何时交\n状态：待料→生产中→待检→完工"), ("工序任务", "排程对象：哪台设备、谁、何时\n状态：待排→已排→开工→完成"), ("报工记录", "实际开始结束、数量、\n合格与不合格数"), ("在制品 / 产出批次", "当前在哪道工序；\n产出挂到批次上，可追溯")]
fw = (MWd - 36 - 3 * 40) / 4
for i, (t, d) in enumerate(flow):
    fx = MX + 18 + i * (fw + 40)
    s.card(fx, MY + 52, fw, 108, t, d, GREEN, 17.5, 13.5, fill="#FFFFFF", pad=12)
    if i < 3: s.arrow([(fx + fw + 4, MY + 106), (fx + fw + 36, MY + 106)], GREEN["stroke"], 2.6, head=10)

# 第三排
bw = (1560 - 3 * 30) / 4
cluster(40, 606, bw, 180, "供应", ORANGE, ["供应商", "采购订单", "到货单", "在途"], "供应商 供→ 物料；采购订单 到→ 到货单")
cluster(40 + (bw + 30), 606, bw, 180, "物料与仓储", ORANGE, ["物料批次", "库存", "仓库 / 库位", "出入库单"], "批次 存于→ 库位；批次 来自→ 到货单或工单")
cluster(40 + 2 * (bw + 30), 606, bw, 180, "质量", RED, ["检验单", "不合格项", "质量事件", "纠正措施"], "检验单 检→ 批次或工序任务；质量事件 涉及→ 批次")
cluster(40 + 3 * (bw + 30), 606, bw, 180, "维护与能源", GRAY, ["维修工单", "故障记录", "保养计划", "能耗计量点"], "维修工单 针对→ 设备；计量点 装在→ 设备或产线")

# 簇之间的关系（竖向箭头）
def varrow(x, y1, y2, label, pal, lx=None):
    s.arrow([(x, y1), (x, y2)], pal["stroke"], 2.8)
    s.label(lx or x, (y1 + y2) / 2, label, 14, pal["title"], weight=600)
varrow(290, 292, 358, "拆成工单", BLUE)
varrow(820, 292, 358, "按物料清单和工艺路线做", PURPLE)
varrow(1350, 292, 358, "占用资源（排程）", TEAL)
c1 = 40 + (bw + 30) + bw / 2
varrow(c1, 604, 538, "领料消耗、产出入库", ORANGE)
c2 = 40 + 2 * (bw + 30) + bw / 2
varrow(c2, 604, 538, "过程检验、放行或冻结", RED)
c3 = 40 + 3 * (bw + 30) + bw / 2
varrow(c3, 604, 538, "设备可不可用", GRAY)
s.arrow([(40 + bw + 3, 696), (40 + bw + 27, 696)], ORANGE["stroke"], 2.6, head=10)

# 下方：接口 / 动作 / 事件 / 指标
info = [
    ("接口（能力）", BLUE, ["可排程资源：设备、产线、人员、模具", "任务：工序任务、维修任务、检验任务", "可追溯：批次、序列号", "可检验 · 有位置 · 可计量"]),
    ("动作（示例）", GREEN, ["下达工单 · 改期重排 · 报工", "冻结批次 · 放行批次", "下采购单 · 加急 · 调拨", "创建维修工单 · 申请停机"]),
    ("事件（示例）", PURPLE, ["到料延迟 · 订单变更或插单", "设备故障 · 参数越线", "不合格数达线", "工单有逾期风险 · 库存低于安全线"]),
    ("指标（示例）", TEAL, ["设备综合效率 · 平均修复时间", "一次合格率 · 批次不良率", "准时交付率 · 计划达成率", "在制周转 · 单位产品能耗"]),
]
iw = (1560 - 3 * 20) / 4
for i, (t, pal, lines) in enumerate(info):
    ix = 40 + i * (iw + 20)
    s.rect(ix, 838, iw, 212, "#FFFFFF", pal["stroke"], 1.5, 14)
    s.rect(ix, 838, iw, 44, pal["fill"], pal["stroke"], 1.5, 14)
    s.text(ix + 16, 868, t, 18, pal["title"], 700)
    ly = 912
    for l in lines:
        s.add(f'<circle cx="{ix + 20}" cy="{ly - 5}" r="3" fill="{pal["stroke"]}"/>')
        ly += s.mtext(ix + 32, ly, l, 14.5, iw - 48, fill=INK) + 12
s.text(40, 824, "挂在这些对象上的四类东西", 16, SUB, 600)
s.save(OUT)
