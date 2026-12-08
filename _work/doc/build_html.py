# -*- coding: utf-8 -*-
"""把 产出/ 下的三份 Markdown 和 14 张 SVG 合成一个离线网页（不依赖任何外部资源）。
用法：python3 _work/doc/build_html.py
"""
import re, html, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_DIR = os.path.join(ROOT, "产出")
DOCS = [
    ("架构设计（主文档）", "03-工业互联网本体智能体平台-产品架构设计.md"),
    ("Palantir 本体论知识体系", "02-Palantir本体论知识体系.md"),
    ("三段视频的知识点", "01-视频知识点解析.md"),
]
OUT = os.path.join(OUT_DIR, "00-网页阅读版.html")


def esc(s):
    return html.escape(s, quote=False)


def inline(s):
    codes = []

    def code_sub(m):
        codes.append(m.group(1))
        return "\x00%d\x00" % (len(codes) - 1)

    s = re.sub(r"`([^`]+)`", code_sub, s)
    s = esc(s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", lambda m: '<a href="%s" target="_blank" rel="noopener">%s</a>' % (m.group(2), m.group(1)), s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = s.replace("★", '<span class="star">★</span>')
    s = re.sub(r"\x00(\d+)\x00", lambda m: "<code>" + esc(codes[int(m.group(1))]) + "</code>", s)
    return s


def indent_of(line):
    return len(line) - len(line.lstrip(" "))


ITEM_RE = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
SEP_RE = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    cells, cur, in_code = [], "", False
    i = 0
    while i < len(line):
        ch = line[i]
        if ch == "`":
            in_code = not in_code
            cur += ch
        elif ch == "\\" and i + 1 < len(line) and line[i + 1] == "|":
            cur += "|"
            i += 1
        elif ch == "|" and not in_code:
            cells.append(cur.strip())
            cur = ""
        else:
            cur += ch
        i += 1
    cells.append(cur.strip())
    return cells


class Ctx:
    def __init__(self, prefix):
        self.prefix = prefix
        self.toc = []
        self.n = 0


def figure(alt, path):
    svg_path = os.path.join(OUT_DIR, re.sub(r"\.png$", ".svg", path))
    if not os.path.exists(svg_path):
        return '<p><em>（缺图：%s）</em></p>' % esc(path)
    svg = open(svg_path, encoding="utf-8").read()
    svg = re.sub(r"<\?xml[^>]*\?>", "", svg).strip()
    svg = re.sub(r'(<svg[^>]*?)\swidth="[\d.]+"\sheight="[\d.]+"', r"\1", svg, count=1)
    return '<figure class="fig" title="点击放大">%s<figcaption>%s <span class="hint">点击放大</span></figcaption></figure>' % (svg, esc(alt))


def is_block_start(line, nxt):
    st = line.lstrip()
    if st.startswith("```") or st.startswith(">") or st.startswith("#") and re.match(r"^#{1,6}\s", st):
        return True
    if re.match(r"^-{3,}\s*$", st):
        return True
    if ITEM_RE.match(line):
        return True
    if st.startswith("|") and SEP_RE.match(nxt or ""):
        return True
    if re.match(r"^!\[[^\]]*\]\([^)]+\)\s*$", st):
        return True
    return False


def parse_list(lines, i, ctx):
    base = indent_of(lines[i])
    first = ITEM_RE.match(lines[i])
    ordered = first.group(2)[0].isdigit()
    items, n = [], len(lines)
    offset = base + 2
    while i < n:
        line = lines[i]
        if not line.strip():
            j = i
            while j < n and not lines[j].strip():
                j += 1
            if j < n:
                mj = ITEM_RE.match(lines[j])
                same_item = mj and len(mj.group(1)) == base and (mj.group(2)[0].isdigit() == ordered)
                if indent_of(lines[j]) > base or same_item:
                    if items and indent_of(lines[j]) > base:
                        items[-1].append("")
                    i = j
                    continue
            break
        m = ITEM_RE.match(line)
        if m and len(m.group(1)) == base:
            if m.group(2)[0].isdigit() != ordered:
                break
            offset = base + len(m.group(2)) + 1
            items.append([m.group(3)])
            i += 1
            continue
        if indent_of(line) > base and items:
            items[-1].append(line[min(indent_of(line), offset):])
            i += 1
            continue
        break
    tag = "ol" if ordered else "ul"
    out = ["<%s>" % tag]
    for it in items:
        head = inline(it[0])
        rest = it[1:]
        body = parse_blocks(rest, ctx) if any(x.strip() for x in rest) else ""
        out.append("<li>%s%s</li>" % (head, body))
    out.append("</%s>" % tag)
    return "\n".join(out), i


def parse_blocks(lines, ctx):
    out, i, n = [], 0, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        st = line.lstrip()
        ind = indent_of(line)
        nxt = lines[i + 1] if i + 1 < n else ""
        if st.startswith("```"):
            j, buf = i + 1, []
            while j < n and not lines[j].lstrip().startswith("```"):
                buf.append(lines[j][ind:] if lines[j][:ind].strip() == "" else lines[j])
                j += 1
            out.append("<pre><code>%s</code></pre>" % esc("\n".join(buf)))
            i = j + 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", st)
        if m and ind == 0:
            lv = len(m.group(1))
            ctx.n += 1
            hid = "%s-%d" % (ctx.prefix, ctx.n)
            text = m.group(2).strip()
            if lv in (2, 3, 4):
                ctx.toc.append((lv, hid, re.sub(r"[*`]", "", text)))
            out.append('<h%d id="%s">%s</h%d>' % (lv, hid, inline(text), lv))
            i += 1
            continue
        if re.match(r"^-{3,}\s*$", st) and ind == 0:
            out.append("<hr>")
            i += 1
            continue
        if st.startswith(">"):
            j, buf = i, []
            while j < n and lines[j].lstrip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[j]))
                j += 1
            out.append("<blockquote>%s</blockquote>" % parse_blocks(buf, ctx))
            i = j
            continue
        if st.startswith("|") and SEP_RE.match(nxt):
            head = split_row(line)
            j, rows = i + 2, []
            while j < n and lines[j].lstrip().startswith("|"):
                rows.append(split_row(lines[j]))
                j += 1
            ncol = len(head)
            t = ['<div class="tw"><table><thead><tr>%s</tr></thead><tbody>' % "".join("<th>%s</th>" % inline(c) for c in head)]
            for r in rows:
                r = (r + [""] * ncol)[:max(ncol, len(r))]
                t.append("<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in r))
            t.append("</tbody></table></div>")
            out.append("\n".join(t))
            i = j
            continue
        if ITEM_RE.match(line):
            h, i = parse_list(lines, i, ctx)
            out.append(h)
            continue
        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", st)
        if m:
            out.append(figure(m.group(1), m.group(2)))
            i += 1
            continue
        buf, j = [st.rstrip()], i + 1
        while j < n and lines[j].strip() and not is_block_start(lines[j], lines[j + 1] if j + 1 < n else ""):
            buf.append(lines[j].strip())
            j += 1
        out.append("<p>%s</p>" % "<br>".join(inline(b) for b in buf))
        i = j
    return "\n".join(out)


CSS = r"""
:root{--ink:#1B2533;--sub:#566275;--line:#DDE2EA;--blue:#2F6FED;--bg:#F6F7F9;--card:#fff}
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:70px}
body{margin:0;font-family:-apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC",Helvetica,Arial,sans-serif;color:var(--ink);background:var(--bg);line-height:1.75;font-size:16px}
header.top{position:sticky;top:0;z-index:20;background:#fff;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:18px;padding:0 22px;height:56px}
header.top .brand{font-weight:700;font-size:16px;white-space:nowrap}
header.top nav{display:flex;gap:6px;overflow-x:auto}
header.top button{font:inherit;font-size:14.5px;border:1px solid transparent;background:none;color:var(--sub);padding:6px 14px;border-radius:18px;cursor:pointer;white-space:nowrap}
header.top button:hover{background:#F0F3F8}
header.top button.on{background:#EAF1FF;color:#1D4FC4;border-color:#C9DAFB;font-weight:600}
.wrap{display:flex;align-items:flex-start;max-width:1560px;margin:0 auto}
aside{position:sticky;top:56px;width:280px;flex:none;height:calc(100vh - 56px);overflow:auto;padding:18px 8px 40px 18px;font-size:14px}
aside a{display:block;color:var(--sub);text-decoration:none;padding:4px 10px;border-radius:6px;border-left:2px solid transparent;line-height:1.5}
aside a.l3{padding-left:24px;font-size:13.2px}
aside a.l4{padding-left:38px;font-size:12.8px}
aside a:hover{background:#ECEFF4;color:var(--ink)}
aside a.cur{color:#1D4FC4;border-left-color:var(--blue);background:#EAF1FF;font-weight:600}
main{flex:1;min-width:0;padding:26px 30px 120px}
article{display:none;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:34px 44px 60px;max-width:1220px}
article.on{display:block}
h1{font-size:30px;line-height:1.35;margin:0 0 18px}
h2{font-size:23px;margin:52px 0 14px;padding-top:14px;border-top:1px solid var(--line)}
h3{font-size:18.5px;margin:34px 0 10px}
h4{font-size:16.5px;margin:26px 0 8px;color:#243B63}
p{margin:10px 0}
ul,ol{margin:8px 0;padding-left:26px}
li{margin:4px 0}
li>ul,li>ol{margin:4px 0}
strong{font-weight:650}
.star{color:#E08A00}
code{font-family:"SF Mono",Menlo,Consolas,monospace;font-size:.88em;background:#F1F3F7;border-radius:4px;padding:1px 5px}
pre{background:#F7F8FA;border:1px solid var(--line);border-radius:10px;padding:16px 18px;overflow:auto;line-height:1.6;font-size:13.6px}
pre code{background:none;padding:0;font-size:inherit}
blockquote{margin:14px 0;padding:10px 18px;border-left:4px solid var(--blue);background:#F5F8FF;border-radius:0 10px 10px 0;color:#2A3547}
blockquote p{margin:6px 0}
hr{border:0;border-top:1px dashed var(--line);margin:34px 0}
.tw{overflow-x:auto;margin:14px 0}
table{border-collapse:collapse;width:100%;font-size:14.6px;line-height:1.6}
th,td{border:1px solid var(--line);padding:8px 11px;text-align:left;vertical-align:top}
th{background:#F3F5F9;font-weight:650;white-space:nowrap}
tbody tr:nth-child(even) td{background:#FBFCFD}
td:first-child{font-weight:560}
figure.fig{margin:22px 0;border:1px solid var(--line);border-radius:12px;padding:10px;background:#fff;cursor:zoom-in}
figure.fig svg{display:block;width:100%;height:auto}
figure.fig figcaption{font-size:13.5px;color:var(--sub);text-align:center;padding-top:6px}
figure.fig .hint{margin-left:8px;color:#9AA4B2}
#lb{position:fixed;inset:0;background:rgba(15,22,36,.82);z-index:50;display:none;overflow:auto;padding:24px;cursor:zoom-out}
#lb.on{display:block}
#lb svg{display:block;margin:0 auto;background:#fff;border-radius:8px;height:auto}
#lb .tip{position:fixed;top:10px;right:18px;color:#fff;font-size:13px;opacity:.8}
@media (max-width:1000px){aside{display:none}main{padding:14px}article{padding:20px 18px 40px}}
@media print{header.top,aside,#lb{display:none!important}body{background:#fff}main{padding:0}article{border:0;max-width:none;padding:0}figure.fig{break-inside:avoid}h2{break-after:avoid}}
"""

JS = r"""
(function(){
  var tabs=[].slice.call(document.querySelectorAll('header.top button'));
  var arts=[].slice.call(document.querySelectorAll('article'));
  var side=document.querySelector('aside');
  var heads=[], links={}, ticking=false;
  function mark(){
    ticking=false; var cur=null;
    for(var i=0;i<heads.length;i++){ if(heads[i].getBoundingClientRect().top<=90){cur=heads[i]} else break }
    var old=side.querySelector('a.cur'); var a=cur?links[cur.id]:null;
    if(old===a) return;
    if(old) old.classList.remove('cur');
    if(a){ a.classList.add('cur'); var r=a.getBoundingClientRect(), sr=side.getBoundingClientRect();
      if(r.top<sr.top+10||r.bottom>sr.bottom-10){ side.scrollTop+= r.top-sr.top-sr.height/3 } }
  }
  function show(k,keepHash){
    tabs.forEach(function(b,i){b.classList.toggle('on',i===k)});
    arts.forEach(function(a,i){a.classList.toggle('on',i===k)});
    side.innerHTML=document.getElementById('toc-'+k).innerHTML;
    if(!keepHash){history.replaceState(null,'','#d'+k);window.scrollTo(0,0)}
    links={};[].slice.call(side.querySelectorAll('a')).forEach(function(a){links[a.getAttribute('href').slice(1)]=a});
    heads=[].slice.call(arts[k].querySelectorAll('h2,h3,h4'));
    mark();
  }
  window.addEventListener('scroll',function(){ if(!ticking){ticking=true;requestAnimationFrame(mark)} },{passive:true});
  tabs.forEach(function(b,i){b.addEventListener('click',function(){show(i)})});
  var h=location.hash, k=0, m=/^#d(\d)$/.exec(h), target=null;
  if(m){k=+m[1]}else if(h.length>1){target=document.getElementById(h.slice(1));if(target){k=arts.indexOf(target.closest('article'))}}
  show(k<0?0:k,true); if(target)target.scrollIntoView();
  var lb=document.getElementById('lb');
  document.addEventListener('click',function(e){
    var f=e.target.closest('figure.fig');
    if(f&&!lb.classList.contains('on')){var s=f.querySelector('svg').cloneNode(true);var vb=s.viewBox.baseVal;
      s.style.width=Math.max(window.innerWidth-60,Math.min(vb.width*1.15,2200))+'px';
      lb.querySelector('.box').innerHTML='';lb.querySelector('.box').appendChild(s);lb.classList.add('on');return}
    if(lb.classList.contains('on')){lb.classList.remove('on')}
  });
  document.addEventListener('keydown',function(e){if(e.key==='Escape')lb.classList.remove('on')});
})();
"""


def main():
    arts, tocs, tabs = [], [], []
    for k, (name, fn) in enumerate(DOCS):
        lines = open(os.path.join(OUT_DIR, fn), encoding="utf-8").read().split("\n")
        ctx = Ctx("d%ds" % k)
        body = parse_blocks(lines, ctx)
        arts.append('<article id="art-%d">%s</article>' % (k, body))
        toc = "".join('<a class="l%d" href="#%s">%s</a>' % (lv, hid, esc(t)) for lv, hid, t in ctx.toc)
        tocs.append('<template id="toc-%d">%s</template>' % (k, toc))
        tabs.append("<button>%s</button>" % esc(name))
    page = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>基于本体的工业互联网智能体平台 · 架构设计</title>
<style>%s</style></head><body>
<header class="top"><div class="brand">本体 × 智能体 · 工业互联网架构设计</div><nav>%s</nav></header>
<div class="wrap"><aside></aside><main>%s</main></div>
%s
<div id="lb"><div class="tip">点任意处或按 Esc 关闭</div><div class="box"></div></div>
<script>%s</script>
</body></html>
""" % (CSS, "".join(tabs), "\n".join(arts), "\n".join(tocs), JS)
    open(OUT, "w", encoding="utf-8").write(page)
    print("已生成", OUT, "%.0f KB" % (len(page.encode("utf-8")) / 1024))


if __name__ == "__main__":
    main()
