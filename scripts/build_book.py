# -*- coding: utf-8 -*-
"""《润泽说 道可道之增广贤文》合册构建：
   读 scripts/data_*.py 的全 58 课数据，出
   book/润泽说 道可道之增广贤文·通释.md（母本）
   book/增广贤文·阅读版.html（单文件自包含，零外链、零脚本）
"""
import glob, html, io, os, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, "/home/user/Doubao/chats/38450693190946306/润泽说-系列书管线")
import daokedao_book as kit
from outline import OUTLINE

def load():
    ns = {}
    for f in sorted(glob.glob(str(ROOT / "scripts" / "data_*.py"))):
        ns.clear()
        exec(open(f, encoding="utf-8").read(), ns)
        for L in ns["LESSONS"]:
            yield L

LESSONS = {L["no"]: L for L in load()}
assert len(LESSONS) == 58, len(LESSONS)

def img_b64(no, width=700, q=72):
    from PIL import Image
    p = ROOT / "配图" / ("lesson%03d.png" % no)
    im = Image.open(p).convert("RGB")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "WEBP", quality=q, method=6)
    import base64
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()

E = html.escape

def lesson_html(no):
    L = LESSONS[no]
    o = [x for x in OUTLINE if x["no"] == no][0]
    cn = ["〇","一","二","三","四","五","六","七","八","九"]
    def num(n):
        if n < 10: return cn[n]
        t, u = divmod(n, 10)
        return ("" if t == 1 else cn[t]) + "十" + ("" if u == 0 else cn[u])
    kid, par = L["kid"], L["par"]
    out = []
    out.append('<section class="lesson" id="k%03d">' % no)
    out.append('<div class="kicker">第%s课 · %s · 则 %d–%d</div>' % (num(no), o["vol"], o["rng"][0], o["rng"][1]))
    out.append("<h2 class=\"ch\">%s</h2>" % E(L["title"]))
    out.append('<figure class="fig"><img alt="第%s课 六格句图" src="%s"><figcaption>六格句图：左为句，右为接住它的下句，中缝朱点即「接」。</figcaption></figure>' % (num(no), img_b64(no)))
    out.append('<div class="sutra">%s</div>' % "".join("<p>%s</p>" % E(x) for x in L["lines"]))
    # 儿童版
    out.append('<div class="kid"><div class="kk">儿童版 · 这句话在说什么</div>')
    for w in kid["what"]:
        out.append("<p>%s</p>" % E(w))
    out.append("<h3>三步</h3><ul class=\"steps\">")
    for k, v in kid["steps"]:
        out.append("<li><b>%s</b><span>%s</span></li>" % (E(k), E(v)))
    out.append("</ul><h3>三个词</h3><div class=\"zirow\">")
    for z, s in kid["zi"]:
        out.append('<div class="zibox"><span class="z">%s</span><span class="s">%s</span></div>' % (E(z), E(s)))
    out.append("</div></div>")
    # 家长版
    out.append('<div class="par"><div class="pp">家长版 · 逐则读解</div>')
    out.append("<h3>为什么这样排</h3>")
    for w in par["why"]:
        out.append("<p>%s</p>" % E(w))
    out.append("<h3>六则结构</h3><table class=\"t\"><thead><tr><th>上句</th><th>下句</th><th>一句评</th></tr></thead><tbody>")
    for a, b, c in par["struct"]:
        out.append("<tr><td>%s</td><td>%s</td><td class=\"k\">%s</td></tr>" % (E(a), E(b), E(c)))
    out.append("</tbody></table><h3>音与韵</h3>")
    for y in par["yun"]:
        out.append("<p>%s</p>" % E(y))
    out.append("<h3>三个词解</h3><table class=\"t\"><tbody>")
    for k, v in par["dian"]:
        out.append('<tr><td class="k">%s</td><td>%s</td></tr>' % (E(k), E(v)))
    out.append("</tbody></table><h3>四问四答</h3><ol>")
    for q, a in par["questions"]:
        out.append("<li>%s<span class=\"ans\">%s</span></li>" % (E(q), E(a)))
    out.append("</ol>")
    if par.get("note"):
        out.append('<p class="note">注：%s</p>' % E(par["note"]))
    out.append("</div></section>")
    return "\n".join(out)

def md_lesson(no):
    L = LESSONS[no]; o = [x for x in OUTLINE if x["no"] == no][0]
    s = ["## 第%d课 · %s" % (no, L["title"]), "", "> %s · 则 %d–%d" % (o["vol"], o["rng"][0], o["rng"][1]), "", "**原文**", ""]
    s += ["- %s" % x for x in L["lines"]]
    s += ["", "**儿童版**", ""] + L["kid"]["what"] + [""]
    s += ["**家长版**", ""] + L["par"]["why"] + [""]
    s += ["| 上句 | 下句 | 一句评 |", "| --- | --- | --- |"]
    s += ["| %s | %s | %s |" % t for t in L["par"]["struct"]]
    s += [""] + L["par"]["yun"] + [""]
    s += ["| 词 | 解 |", "| --- | --- |"] + ["| %s | %s |" % t for t in L["par"]["dian"]]
    s += ["", "**四问四答**", ""]
    for q, a in L["par"]["questions"]:
        s += ["- **%s** %s" % (q, a)]
    if L["par"].get("note"):
        s += ["", "> 注：%s" % L["par"]["note"]]
    s += [""]
    return "\n".join(s)

CSS = """
:root{--paper:#F7F4EE;--paper2:#FCFAF6;--ink:#25211D;--ink2:#3B352F;--line:#DCD5C8;--brown:#7C6D5C;--ochre:#994433}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);
 font:17px/1.95 "Noto Serif SC","Songti SC","Source Han Serif SC",STSong,SimSun,serif;}
.page{max-width:820px;margin:0 auto;padding:34px 24px 96px}
a{color:var(--ochre);text-decoration:none;border-bottom:1px solid #d8b9ae}
.top{display:flex;justify-content:space-between;gap:14px;color:var(--brown);font-size:12px;letter-spacing:.16em;
 border-bottom:1px solid var(--line);padding-bottom:10px}
.hero{text-align:center;padding:26px 0 10px}
.hero h1{font-size:34px;letter-spacing:.3em;margin:0 0 10px;font-weight:600}
.hero .by{font-size:13px;color:var(--brown);letter-spacing:.14em}
.pref{margin:34px 0 10px;}
.pref h2{font-size:19px;letter-spacing:.16em;margin:34px 0 12px;padding-left:10px;border-left:4px solid var(--ochre)}
.pref p{margin:12px 0;text-indent:2em}
.rule{font-size:14px;color:var(--ink2)}
.rule ol{padding-left:1.5em}
.toc{margin:16px 0 30px;border:1px solid var(--line);background:var(--paper2);padding:20px 22px}
.toc h2{font-size:16px;letter-spacing:.2em;margin:0 0 12px;color:var(--ochre)}
.toc .vol{margin:14px 0 6px;font-size:12.5px;letter-spacing:.2em;color:var(--brown)}
.toc ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:2px 18px}
.toc li{font-size:14px;line-height:2}
.toc li a{border:0;color:var(--ink)}
.toc li span{color:var(--brown);font-size:12px;margin-left:6px}
h2.ch{font-size:27px;letter-spacing:.18em;font-weight:600;margin:0 0 4px;text-align:center}
.lesson{margin:52px 0 0;padding-top:26px;border-top:1px solid var(--line)}
.lesson:first-of-type{border-top:0}
.kicker{text-align:center;font-size:12.5px;letter-spacing:.16em;color:var(--brown);margin-bottom:10px}
.sutra{margin:20px 0 8px;padding:18px 20px;background:var(--paper2);border:1px solid var(--line);border-left:3px solid var(--ochre)}
.sutra p{margin:6px 0;font-size:19px;line-height:2.1;letter-spacing:.06em;text-align:center}
.figure,.fig{margin:22px 0 10px}
.fig img{display:block;width:100%;height:auto;border:1px solid var(--line);background:var(--paper2)}
.fig figcaption{margin-top:9px;font-size:12.5px;line-height:1.9;color:var(--brown);text-align:center;letter-spacing:.06em}
.kid,.par{margin:26px 0 0;padding:22px 22px 26px;background:var(--paper2);border:1px solid var(--line)}
.kid{border-left:3px solid #2f6b57}
.par{border-left:3px solid var(--ochre)}
.kk,.pp{font-size:12px;letter-spacing:.2em;margin-bottom:8px}
.kk{color:#2f6b57}.pp{color:var(--ochre)}
.kid p,.par p{margin:10px 0;font-size:15.5px}
.kid h3,.par h3{font-size:14px;letter-spacing:.14em;margin:24px 0 8px;font-weight:600;color:var(--brown)}
.steps{list-style:none;padding:0;margin:0}
.steps li{display:flex;gap:12px;align-items:flex-start;padding:9px 12px;margin:7px 0;background:#F4F1E6;border-left:3px solid #2f6b57;font-size:14.5px}
.steps li b{flex:0 0 3.6em;white-space:nowrap;color:#2f6b57}
.zirow{display:flex;gap:10px;flex-wrap:wrap}
.zibox{flex:1 1 0;min-width:0;text-align:center;background:#F4F1E6;padding:10px 6px}
.zibox .z{font-size:34px;line-height:1.3;display:block}
.zibox .s{font-size:12px;color:var(--brown)}
table.t{width:100%;table-layout:fixed;border-collapse:collapse;font-size:14px;margin:8px 0;background:#fff;word-break:break-word}
table.t th,table.t td{border:1px solid var(--line);padding:7px 9px;vertical-align:top}
table.t th{background:#EFE9DA;text-align:left;letter-spacing:.06em;font-weight:600}
table.t td.k{color:var(--ochre)}
.par ol{padding-left:1.3em}
.par ol li{margin:10px 0;font-size:15.5px}
.ans{display:block;color:var(--ink2);font-size:13.8px;margin-top:3px}
.note{font-size:13px;color:var(--brown);background:#F4F1E6;border-left:3px solid var(--line);padding:8px 12px}
.colophon{margin-top:64px;padding-top:22px;border-top:1px solid var(--line);text-align:center;font-size:12.5px;color:var(--brown);line-height:2.2;letter-spacing:.08em}
@media(max-width:640px){
 body{font-size:16px}
 .page{padding:22px 16px 72px}
 h2.ch{font-size:22px;letter-spacing:.12em}
 .sutra p{font-size:16.5px;line-height:1.95}
 .toc ul{grid-template-columns:1fr}
 .kid,.par{padding:16px 14px 20px}
 .zibox .z{font-size:28px}
 table.t{font-size:12.8px}
}
"""

def build_html():
    cover = kit.cover(
        title="增广贤文",
        sub="蒙学 · 六则一课 · 三百四十八则",
        tag="五 十 八 课 · 全 卷",
        seal="蒙",
        gatha_first=("但行好事", "莫问前程"),
        gatha_second=("根深不怕风摇", "树正无愁月影斜"),
        meta=["清·佚名《增广贤文》", "中国孔子网《古训增广贤文》底本", "五十八课", "二〇二六年十二月"],
    )
    frontis = kit.frontis(
        title="增广贤文",
        sub="蒙学 · 六则一课 · 三 百 四 十 八 则",
        author="润泽",
        lines=[("底本", "中国孔子网《古训增广贤文》全本，三百四十八则"),
               ("体例", "五十八课，六则一课；一句一格，左句右接"),
               ("参证", "句式归「接」· 异文存底本并注 · 儿童版／家长版双读"),
               ("版本", "v0.3.0 · 二〇二六年十二月")],
        seal="蒙",
    )
    parts = []
    parts.append('<div class="top"><span>润泽说 道可道之增广贤文</span><span>合册 · 全卷五十八课</span></div>')
    parts.append(cover)
    parts.append(frontis)

    # 前言 + 凡例
    parts.append('<div class="pref">')
    parts.append("<h2>前言 · 一句一句，讲的是世情</h2>")
    parts.append("<p>《增广贤文》旧题佚名，是明清间流传最广的一种蒙书。它不立体系，不设章第，只把一句一句的世情话排在一起：有的雅，有的俗，有的近于格言，有的只是旧时一句牢骚。正因为杂，它才像一面镜子——读书人看它嫌浅，贩夫走卒读它却句句扎心。</p>")
    parts.append("<p>本书把底本三百四十八则按六则一课编成五十八课。分课的准则是「接」：一句抛出，下一句接住它。所以每一课都不是六条并列的格言，而是三次接话、三处转折。六格句图照这个道理画：左格是一句，右格是接住它的那一句，中缝的朱点就是那个「接」。</p>")
    parts.append("<p>读法分两路。儿童版只问两件事：这句话在说什么，什么时候用得上；不求背，先求认。家长版逐则读解，点三个词、答四问，把旧时口气与今日分寸分开说清——凡旧时之偏见、旧时之吏治、旧时之妇德，一律在页内注明「此是旧话」，不径改底本，也不替它遮掩。</p>")
    parts.append("<p>本书不作训诫，只作对读。三百年的话放到今天，有些仍然利落，有些已经生锈；锈在哪里，页内都说了。能读到此，便是与它对面坐了一回。</p>")
    parts.append('<h2>凡例</h2><div class="rule"><ol>')
    for x in [
        "底本用中国孔子网《古训增广贤文》全文，按「。」切则，得三百四十八则；六则一课，全卷五十八课。",
        "异文一律存底本字，页内注明通行写法，音轨按通行读法；凡底本讹字（如「风爷」作「风摇」、「程式」作「呈示」），不改字，只注。",
        "每课配六格句图一幅：左格上句，右格接句，中缝朱点表「接」；格下原句照录，不加标点删改。",
        "每课另有拼音声调线谱与男女对读音轨各一份，随课页发布；本合册只收文与图，不收谱与音。",
        "儿童版不释义理，只解句意与用处；家长版逐则读解，凡旧时口气，页内标出，不代为辩解。",
        "全书不立新名相，不作吉凶断语；引书随文注出来源，不能定者写「旧说」。",
    ]:
        parts.append("<li>%s</li>" % E(x))
    parts.append("</ol></div></div>")

    # 目录
    parts.append('<div class="toc"><h2>全卷课次</h2>')
    for vol in ("卷上", "卷下"):
        parts.append('<div class="vol">%s</div><ul>' % vol)
        for o in OUTLINE:
            if o["vol"] != vol: continue
            L = LESSONS[o["no"]]
            parts.append('<li><a href="#k%03d">%03d %s</a><span>则 %d–%d</span></li>' % (o["no"], o["no"], E(L["title"]), o["rng"][0], o["rng"][1]))
        parts.append("</ul>")
    parts.append("</div>")

    # 正文
    for vol in ("卷上", "卷下"):
        parts.append('<h2 class="ch" style="margin-top:56px">%s</h2>' % vol)
        for o in OUTLINE:
            if o["vol"] == vol:
                parts.append(lesson_html(o["no"]))

    parts.append('<div class="colophon">润泽说 道可道之增广贤文 · 合册<br>五十八课 · 三百四十八则 · v0.3.0 · 二〇二六年十二月<br>正文 CC BY-NC-SA 4.0 ｜ 脚本 MIT</div>')

    doc = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>润泽说 道可道之增广贤文 · 合册</title>
<meta name="description" content="《增广贤文》三百四十八则，六则一课，全卷五十八课；六格句图、儿童版与家长版双读，单文件离线可读。">
<style>%s
%s
@media(max-width:640px){%s}</style>
</head>
<body><div class="page">
%s
</div></body></html>""" % (CSS, kit.COVER_CSS, kit.COVER_MQ, "\n".join(parts))
    return doc

def build_md():
    head = """---
title: 润泽说 道可道之增广贤文
subtitle: 蒙学 · 六则一课 · 三百四十八则
author: 润泽
version: 0.3.0
date: 2026-12
basis: 中国孔子网《古训增广贤文》全本（三百四十八则）
license: CC BY-NC-SA 4.0
---

# 润泽说 道可道之增广贤文 · 通释

底本三百四十八则，六则一课，全卷五十八课。一句一格，左句右接；儿童版问其用，家长版解其义，异文存底并注。

"""
    body = "\n".join(md_lesson(o["no"]) for o in OUTLINE)
    return head + body

if __name__ == "__main__":
    bk = ROOT / "book"; bk.mkdir(exist_ok=True)
    h = build_html()
    (bk / "增广贤文·阅读版.html").write_text(h, encoding="utf-8")
    (bk / "润泽说 道可道之增广贤文·通释.md").write_text(build_md(), encoding="utf-8")
    print("html %.2f MB / md %.0f KB" % (len(h.encode()) / 1e6, len(build_md().encode()) / 1024))
