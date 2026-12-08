# -*- coding: utf-8 -*-
"""极简 SVG 画图工具：只用 rect / path / polygon / text 这些基本元素，保证各种渲染器都能画对。"""
import math, os, re, subprocess, html

FONT = "PingFang SC, Hiragino Sans GB, Microsoft YaHei, Noto Sans CJK SC, Helvetica, Arial, sans-serif"
INK = "#1B2533"; SUB = "#566275"; LINE = "#8793A6"

BLUE   = dict(fill="#EAF1FF", stroke="#2F6FED", title="#1D4FC4", soft="#F5F8FF")   # 本体
GREEN  = dict(fill="#E6F5EC", stroke="#1E8E5A", title="#14693F", soft="#F3FAF6")   # 动作 / 智能体
ORANGE = dict(fill="#FFF3E0", stroke="#E08A00", title="#9A5B00", soft="#FFF9EF")   # 人 / 决策 / 护栏
PURPLE = dict(fill="#F1ECFF", stroke="#7A5AF8", title="#5335C9", soft="#F8F5FF")   # 大模型 / 智能
GRAY   = dict(fill="#F2F4F7", stroke="#8793A6", title="#3B4657", soft="#F8F9FB")   # 已有系统
TEAL   = dict(fill="#E3F6F5", stroke="#12908A", title="#0B6B66", soft="#F1FBFA")   # 数据 / 连接
RED    = dict(fill="#FDECEC", stroke="#D93025", title="#B3261E", soft="#FFF6F5")   # 红线 / 禁止
WHITE  = dict(fill="#FFFFFF", stroke="#C9D1DC", title="#1B2533", soft="#FFFFFF")

def tw(s, size):
    """估算文字宽度（像素）。"""
    w = 0.0
    for ch in s:
        o = ord(ch)
        if o >= 0x2E80 or ch in "→←↑↓✕✓✗≈×": w += size
        elif ch in "MW@%": w += size * 0.92
        elif ch in "ilI.,:;|!'`·": w += size * 0.32
        elif ch in " ": w += size * 0.30
        elif ch in "()[]/-—+=<>≤≥": w += size * 0.45
        elif ch.isupper() or ch.isdigit(): w += size * 0.64
        else: w += size * 0.56
    return w

def wrap(s, size, maxw):
    """按宽度折行：中文可任意处断，英文单词尽量不拆。"""
    toks = re.findall(r"[A-Za-z0-9_\-\.\+/%]+|.", s)
    lines, cur = [], ""
    for t in toks:
        if tw(cur + t, size) <= maxw or not cur:
            cur += t
        else:
            lines.append(cur.rstrip()); cur = t.lstrip()
    if cur: lines.append(cur.rstrip())
    # 避免行首是标点
    for i in range(1, len(lines)):
        while lines[i] and lines[i][0] in "，。、；：？！）】》”·" and lines[i-1]:
            lines[i-1] += lines[i][0]; lines[i] = lines[i][1:]
    return [l for l in lines if l != ""]

class Svg:
    def __init__(self, w, h, bg="#FFFFFF"):
        self.w, self.h, self.el = w, h, []
        self.el.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="{bg}"/>')

    def add(self, s): self.el.append(s)

    def rect(self, x, y, w, h, fill="#fff", stroke="#000", sw=1.5, rx=10, dash=None, opacity=None):
        a = f' stroke-dasharray="{dash}"' if dash else ""
        o = f' opacity="{opacity}"' if opacity is not None else ""
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{st}{a}{o}/>')

    def text(self, x, y, s, size=18, fill=INK, weight=400, anchor="start", italic=False):
        it = ' font-style="italic"' if italic else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{it}>{html.escape(s)}</text>')

    def mtext(self, x, y, s, size=16, maxw=300, lh=None, fill=INK, weight=400, anchor="start", maxlines=None):
        """多行文字，返回占用的高度。y 是第一行基线。"""
        lh = lh or round(size * 1.42)
        lines = []
        for part in s.split("\n"):
            lines += wrap(part, size, maxw) or [""]
        if maxlines and len(lines) > maxlines:
            lines = lines[:maxlines]; lines[-1] = lines[-1][:-1] + "…"
        for i, l in enumerate(lines):
            self.text(x, y + i * lh, l, size, fill, weight, anchor)
        return len(lines) * lh

    def line(self, x1, y1, x2, y2, stroke=LINE, sw=2, dash=None):
        a = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}" stroke="{stroke}" stroke-width="{sw}" fill="none"{a}/>')

    def arrow(self, pts, stroke=LINE, sw=2.5, dash=None, head=12, both=False):
        """折线箭头，箭头用实心三角形画（不用 marker）。pts: [(x,y),...]"""
        def tri(p_from, p_to):
            ang = math.atan2(p_to[1] - p_from[1], p_to[0] - p_from[0])
            x, y = p_to
            a1, a2 = ang + math.radians(155), ang - math.radians(155)
            return (f'<polygon points="{x:.1f},{y:.1f} {x + head * math.cos(a1):.1f},{y + head * math.sin(a1):.1f} '
                    f'{x + head * math.cos(a2):.1f},{y + head * math.sin(a2):.1f}" fill="{stroke}"/>')
        # 线段末端往回缩一点，避免盖住三角形尖
        p = list(pts)
        def shrink(a, b, d):
            L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            return (b[0] - (b[0] - a[0]) * d / L, b[1] - (b[1] - a[1]) * d / L)
        end = shrink(p[-2], p[-1], head * 0.6)
        start = shrink(p[1], p[0], head * 0.6) if both else p[0]
        q = [start] + p[1:-1] + [end]
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in q)
        a = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" stroke="{stroke}" stroke-width="{sw}" fill="none" stroke-linejoin="round"{a}/>')
        self.add(tri(p[-2], p[-1]))
        if both: self.add(tri(p[1], p[0]))

    def pill(self, cx, cy, s, size=14, fill="#fff", stroke=LINE, color=INK, weight=500, padx=10, h=None):
        w = tw(s, size) + padx * 2; h = h or size + 12
        self.rect(cx - w / 2, cy - h / 2, w, h, fill, stroke, 1.2, rx=h / 2)
        self.text(cx, cy + size * 0.36, s, size, color, weight, "middle")
        return w

    def card(self, x, y, w, h, title, desc="", pal=WHITE, tsize=17, dsize=13.5, fill=None, pad=12, center=False, dcolor=SUB, tcolor=None, sw=1.3, rx=9, maxlines=None):
        """小卡片：加粗标题 + 灰色说明。"""
        self.rect(x, y, w, h, fill or pal["fill"], pal["stroke"], sw, rx)
        tx = x + w / 2 if center else x + pad
        anc = "middle" if center else "start"
        ty = y + pad + tsize * 0.86
        used = self.mtext(tx, ty, title, tsize, w - pad * 2, fill=tcolor or pal["title"], weight=600, anchor=anc)
        if desc:
            self.mtext(tx, ty + used + 1, desc, dsize, w - pad * 2, fill=dcolor, anchor=anc, maxlines=maxlines)

    def band(self, x, y, w, h, name, sub, pal, items, cols, labw=186, tsize=16.5, dsize=13, gap=10, pad=12, name_size=20, item_fill="#FFFFFF"):
        """一条带：左边是层名，右边是若干小卡片排成网格。items: [(标题, 说明), ...]"""
        self.rect(x, y, w, h, pal["fill"], pal["stroke"], 1.8, 14)
        used = self.mtext(x + 18, y + 22 + name_size, name, name_size, labw - 22, fill=pal["title"], weight=700)
        if sub:
            self.mtext(x + 18, y + 22 + name_size + used + 2, sub, 13.5, labw - 24, fill=SUB)
        gx, gy = x + labw, y + pad
        gw, gh = w - labw - pad, h - pad * 2
        rows = math.ceil(len(items) / cols)
        cw = (gw - gap * (cols - 1)) / cols
        chh = (gh - gap * (rows - 1)) / rows
        for i, it in enumerate(items):
            r, c = divmod(i, cols)
            self.card(gx + c * (cw + gap), gy + r * (chh + gap), cw, chh, it[0], it[1] if len(it) > 1 else "",
                      pal, tsize, dsize, fill=item_fill, pad=10)

    def label(self, cx, cy, s, size=14, color=SUB, bg="#FFFFFF", weight=500):
        """线上的小标签（带白底）。"""
        w = tw(s, size) + 10
        self.rect(cx - w / 2, cy - size * 0.75, w, size * 1.5, bg, None, 0, 4)
        self.text(cx, cy + size * 0.36, s, size, color, weight, "middle")

    def num(self, cx, cy, n, pal, r=13, size=15):
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{pal["stroke"]}"/>')
        self.text(cx, cy + size * 0.36, str(n), size, "#FFFFFF", 700, "middle")

    def curve(self, p0, c1, c2, p1, stroke=LINE, sw=2.5, dash=None, head=12):
        """三次贝塞尔曲线箭头。"""
        a = f' stroke-dasharray="{dash}"' if dash else ""
        ang = math.atan2(p1[1] - c2[1], p1[0] - c2[0])
        ex, ey = p1[0] - head * 0.6 * math.cos(ang), p1[1] - head * 0.6 * math.sin(ang)
        self.add(f'<path d="M{p0[0]:.1f} {p0[1]:.1f} C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {ex:.1f} {ey:.1f}" stroke="{stroke}" stroke-width="{sw}" fill="none"{a}/>')
        a1, a2 = ang + math.radians(155), ang - math.radians(155)
        x, y = p1
        self.add(f'<polygon points="{x:.1f},{y:.1f} {x + head * math.cos(a1):.1f},{y + head * math.sin(a1):.1f} {x + head * math.cos(a2):.1f},{y + head * math.sin(a2):.1f}" fill="{stroke}"/>')

    def hflow(self, x, y, w, h, items, pal, gap=34, tsize=17, dsize=13.5, arrow_color=None, numbered=False):
        """一排卡片，中间用箭头连起来。items: [(标题, 说明) 或 (标题, 说明, 配色)]"""
        n = len(items); cw = (w - gap * (n - 1)) / n
        for i, it in enumerate(items):
            pl = it[2] if len(it) > 2 else pal
            cx = x + i * (cw + gap)
            self.card(cx, y, cw, h, it[0], it[1], pl, tsize, dsize, fill="#FFFFFF" if pl is pal else pl["soft"], pad=12)
            if numbered: self.num(cx + cw - 16, y + 16, i + 1, pl, 11, 13)
            if i < n - 1:
                self.arrow([(cx + cw + 4, y + h / 2), (cx + cw + gap - 4, y + h / 2)], arrow_color or pl["stroke"], 2.5, head=10)
        return cw

    def title(self, s, sub=None, y=46, size=30):
        self.text(40, y, s, size, INK, 700)
        if sub: self.text(40, y + 30, sub, 16, SUB)

    def save(self, path, png=True, scale=2):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" '
                f'font-family="{FONT}">')
        body = "\n".join(self.el)
        with open(path, "w", encoding="utf-8") as f:
            f.write(head + "\n" + body + "\n</svg>\n")
        if png:
            tmp = path + ".x2.svg"
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(head.replace(f'width="{self.w}" height="{self.h}"', f'width="{self.w * scale}" height="{self.h * scale}"') + "\n" + body + "\n</svg>\n")
            out = path[:-4] + ".png"
            subprocess.run(["sips", "-s", "format", "png", tmp, "--out", out], capture_output=True)
            os.remove(tmp)
        print("已生成", os.path.basename(path), f"{self.w}x{self.h}")
