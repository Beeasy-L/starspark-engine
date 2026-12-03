#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M18.1 通用课堂包构建：一次函数 / 圆的切线，各 18 页 40 分钟。

用法：
  python tools/build_m18_class_pack.py --profile function
  python tools/build_m18_class_pack.py --profile tangent

输入：
  samples/m18/m18_<profile>_long.ir.json
  studio/teaching/m18_<profile>_long.teaching.json
  studio/case-exports/<profile>-long.html
  ../../04_验收与证据/截图-当前/M18.1/frames/<profile>-s*.png
输出：
  studio/class-packs/m18-<profile>/ 与 m18-<profile>-class-pack.zip
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parent
STUDIO = BASE / "studio"
PLAYER = ROOT / "player.html"
PRINT = BASE / "tools" / "print_pdf.mjs"
FRAMES = ROOT / "04_验收与证据" / "截图-当前" / "M18.1" / "frames"
BASE_URL = "http://127.0.0.1:8767"
sys.path.insert(0, str(BASE / "tools"))
from build_class_pack import build_classroom, esc  # noqa: E402

PROFILES = {
    "function": {
        "slug": "m18-function",
        "title": "一次函数：一条直线，两个参数",
        "grade": "八年级",
        "intro": "看方向 → 找起点 → 解交点。每一页都落回这三个动作，不额外加内容。",
        "open5": [
            "S1 只亮 y=2x+1，不急着报 y=ax+b。",
            "S2 让学生先猜 a、b 各管什么，猜错不纠正。",
            "S3 把“方向、起点、交点”三个词写在黑板左侧。",
        ],
        "timeline": [
            "00:00 S1 开场，先不报公式",
            "05:00 S4 画第一条线，进入讲解",
            "18:00 S9 两点求式，进入例题",
            "26:00 S12 只动 a，进入实验",
            "34:00 S16 三句话墙，进入总结",
            "40:00 出口题 + 今晚三次",
        ],
        "one_line": "看到 y=ax+b，先读 a 的方向，再读 b 的起点；交点令 y=0。",
        "three": [
            ("看", "先看 a 的符号，决定直线上升还是下降"),
            ("找", "再找 x=0 时的 b，决定直线从哪里出发"),
            ("解", "最后令 y=0，解出直线与 x 轴的交点"),
        ],
        "frames": [
            ("s5", "a 变号：两条线方向相反。"),
            ("s7", "rise / run 把斜率拆成直角三角形。"),
            ("s16", "三句话墙：方向、起点、交点。"),
        ],
        "cuts": [
            "S8 与 S11 只留结论，不逐句推导：省 2 分钟。",
            "S13 两组数据改为口头报数，不逐组板书：省 1 分钟。",
            "S18 只留一句话，不让学生当堂写完整反思：省 1 分钟。",
            "保留 S5、S7、S12、S16：方向、斜率、实验、总结是骨架。",
        ],
        "questions": [
            "“a 从 1 变成 -1，直线的方向为什么反了？”",
            "“b 变小，整条线为什么只上下搬家，不旋转？”",
            "“如果只记得一个动作，你希望是先看 a，还是先找 b？”",
        ],
        "misconceptions": [
            "把 b 当斜率，或把 a 当截距；先读方向，再读起点。",
            "把“线往上走”直接说成 a=1，跳过“每向右 1、向上多少”的变化量。",
            "求 x 轴交点时令 x=0，或把交点坐标写成 (0,-1)。",
        ],
        "closing": [
            "把 y=ax+b 留在黑板中央，旁边写“a 方向、b 起点、交点令 y=0”。",
            "出口题收上来，只看三题：两点求式、读图写式、错例改错。",
            "今晚三次：读一次、画一次、判一次。",
        ],
        "scaffold": [
            ("a 的符号是 ______，所以直线 ______（上升 / 下降）。", "a 的绝对值越大，直线越 ______。"),
            ("b 是 x=0 时的 ______，所以起点坐标是 (0, ______)。", "b 改变时，直线只 ______，不改变方向。"),
            ("令 y=0，解方程 ______，得到与 x 轴的交点 ______。", "交点坐标的横坐标是 ______，纵坐标一定是 0。"),
        ],
        "exit": [
            "已知一次函数经过 (0,-1) 与 (1,1)，求 a、b，并写出解析式。",
            "一条直线经过 (0,1)，向右走 1 格时下降 2 格；写出它的解析式。",
            "判断“y=2x+1 与 y=2x-2 平行”是否正确，并说明理由。",
        ],
        "clinic": [
            ("6² + 8² = 14²，所以斜边是 14。", "改：先分别算平方，再相加；6²+8²=100，斜边是 10。"),
            ("y=2x+1 里，b=2，所以斜率是 2。", "改：a=2 是斜率，b=1 是截距；两个参数不能互换。"),
            ("求与 x 轴交点，令 x=0。", "改：与 x 轴交点令 y=0；与 y 轴交点才令 x=0。"),
        ],
        "task": "拿一张 A4 纸，量出长和宽，算对角线；再用一次函数解释：为什么对角线长度不是长加宽？",
        "checks": [
            "我能从图像读出 a 的符号与 b 的值",
            "我能用两点求一次函数解析式",
            "我能令 y=0 求与 x 轴的交点",
            "我能指出“把 b 当斜率”的错例",
        ],
    },
    "tangent": {
        "slug": "m18-tangent",
        "title": "圆的切线：一条直线什么时候相切",
        "grade": "九年级",
        "intro": "量距离 → 判交点 → 用垂直与等长收束。每一页都落回这三个动作，不额外加内容。",
        "open5": [
            "S1 先问“经过圆上一点，一定相切吗”，不急着给 d=r。",
            "S2 让学生画出“经过圆上一点但穿过圆”的反例。",
            "S3 把“交点数量、半径垂直、两条切线等长”写在黑板左侧。",
        ],
        "timeline": [
            "00:00 S1 开场，先画反例",
            "05:00 S4 进入 d>r / d=r / d<r",
            "18:00 S9 判断 d=5、r=3",
            "26:00 S12 拖动 d 与 r",
            "34:00 S16 三种位置墙，进入总结",
            "40:00 出口题 + 今晚三次",
        ],
        "one_line": "看到直线与圆，先量 d 再比 r；d=r 才相切，切线垂直于过切点的半径。",
        "three": [
            ("量", "先量圆心到直线的距离 d，再和半径 r 比较"),
            ("判", "d>r 相离、d=r 相切、d<r 相交；先数公共点"),
            ("用", "相切时半径垂直于切线；圆外两条切线长相等"),
        ],
        "frames": [
            ("s5", "d=r：直线与圆只有一个公共点。"),
            ("s7", "切点处，半径与切线成 90°。"),
            ("s8", "圆外一点引两条切线，切线长相等。"),
        ],
        "cuts": [
            "S6 只留“两个交点”的结论，不逐条画割线：省 1 分钟。",
            "S10 证明只板书“垂直 + 半径”两步：省 1 分钟。",
            "S18 只留一句话，不让学生当堂写完整反思：省 1 分钟。",
            "保留 S4、S5、S7、S12：三种位置、垂直、实验是骨架。",
        ],
        "questions": [
            "“直线经过圆上一点，为什么不一定相切？”",
            "“d=r 时，为什么只有一个公共点？”",
            "“两条切线长相等，靠的是哪两个三角形全等？”",
        ],
        "misconceptions": [
            "把“经过圆上一点”当成“相切”的充分条件，忽略割线。",
            "把 d<r 的割线也叫切线；先数公共点，再看名字。",
            "只记“垂直于半径”，忘记“切点在圆上”这个条件。",
        ],
        "closing": [
            "把 d=r ⇔ 相切 留在黑板中央，旁边写“d>r 相离、d<r 相交”。",
            "出口题收上来，只看三题：d=5/r=3 判断、d=4/r=3 判断、切线长计算。",
            "今晚三次：量一次、判一次、讲一次。",
        ],
        "scaffold": [
            ("圆心到直线的距离 d = ______，半径 r = ______。", "比较：d ______ r，所以公共点有 ______ 个。"),
            ("位置关系是 ______（相离 / 相切 / 相交）。", "相切时，半径与切线 ______。"),
            ("圆外一点引两条切线，切线长 ______。", "证明靠两个 ______ 三角形全等。"),
        ],
        "exit": [
            "d=5，r=3，判断直线与圆的位置关系，并说明理由。",
            "d=4，r=3，判断直线与圆的位置关系，并数公共点。",
            "OP=10，r=6，求从 P 引出的切线长。",
        ],
        "clinic": [
            ("直线经过圆上一点，所以它一定是切线。", "改：经过圆上一点也可能是割线；还要看是否 d=r。"),
            ("d<r 时，直线叫切线。", "改：d<r 有两个公共点，叫割线；d=r 才叫切线。"),
            ("切线垂直于半径，所以任意半径都垂直于切线。", "改：必须是过切点的那条半径垂直于切线。"),
        ],
        "task": "用一枚硬币和一把直尺，画出三种位置关系：相离、相切、相交；各标出 d 与 r，并写一句判断依据。",
        "checks": [
            "我能比较 d 与 r 并判断位置关系",
            "我能说出“d=r ⇔ 相切”",
            "我能用“半径垂直于切线”证明相切",
            "我能用勾股求圆外一点的切线长",
        ],
    },
}


def rows_for(scenes: list[dict], pages: dict, start: int, end: int) -> str:
    rows = []
    for i, scene in enumerate(scenes[start:end], start + 1):
        p = pages[scene["id"]]
        rows.append(
            f'<tr><td class="t">{p["minutes"]:g}m</td><td class="n">S{i:02d}</td>'
            f'<td class="ti">{esc(scene.get("title", ""))}<div class="note">{esc(p.get("note", ""))}</div></td>'
            f'<td class="ask">{esc(p.get("ask", ""))}</td></tr>'
        )
    return "".join(rows)


def build_teacher(ir: dict, teaching: dict, cfg: dict) -> str:
    scenes = ir["scenes"]
    acts = teaching["acts"]
    pages = teaching["pages"]
    budget = "".join(
        f'<div class="bud"><b>{a["name"]}</b><span>{a["minutes"]:g} min</span><small>{len(a["scenes"])} 页</small></div>'
        for a in acts
    )
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>{esc(cfg['title'])} · 教师手册</title>
<style>
@page{{size:A4;margin:11mm 10mm}}
*{{box-sizing:border-box}} body{{margin:0;font-family:"PingFang SC","Microsoft YaHei",sans-serif;color:#211E1A;font-size:8.5pt;line-height:1.42}}
.page{{page-break-after:always}} .page:last-child{{page-break-after:auto}}
.kick{{font-family:Consolas,monospace;font-size:6.5pt;letter-spacing:.18em;color:#9A5A32;text-transform:uppercase}}
h1{{font-family:"Songti SC","Noto Serif SC",serif;font-size:20pt;line-height:1.2;font-weight:600;margin:2mm 0 1mm}}
.sub{{color:#6A6258;font-size:8.4pt;margin:0 0 3mm}}
.kpis{{display:flex;gap:3mm;margin:3mm 0}}
.kpi{{flex:1;border:1px solid #D8CBB8;background:#FAF6EE;padding:2.2mm 2.5mm}}
.kpi b{{display:block;font-family:Consolas,monospace;font-size:15pt;color:#8A4A2A;line-height:1.2}}
.kpi span{{font-size:7.1pt;color:#6A6258}}
.lead{{border-left:2.5mm solid #9A5A32;background:#F7F0E4;padding:2.2mm 3mm;margin:2.5mm 0}}
.lead b{{color:#7A3E22}}
h2{{font-family:"Songti SC",serif;font-size:11.5pt;font-weight:600;margin:4mm 0 1.5mm;color:#2B241D}}
.budgetbox{{display:flex;gap:2mm;margin:1.5mm 0 3mm}}
.bud{{flex:1;border:1px solid #DED1BF;padding:1.5mm 2mm;background:#FCF8F0}}
.bud b{{display:block;font-size:7.6pt}} .bud span{{display:block;font-family:Consolas;font-size:8.6pt;color:#8A4A2A}} .bud small{{font-size:6.4pt;color:#7A7268}}
table{{width:100%;border-collapse:collapse;table-layout:fixed}}
th{{text-align:left;font-size:6.7pt;letter-spacing:.04em;color:#7A3E22;border-bottom:1.2pt solid #9A5A32;padding:1.2mm .8mm;background:#F4EBDD}}
td{{border-bottom:.4pt solid #DDD2C2;padding:1.05mm .8mm;vertical-align:top}}
td.t{{width:9mm;font-family:Consolas;color:#8A4A2A;font-size:7.1pt;white-space:nowrap}}
td.n{{width:10mm;font-family:Consolas;color:#6A6258;font-size:6.9pt}}
td.ti{{width:88mm}} td.ask{{width:68mm;color:#3E352C}}
.note{{font-size:7pt;color:#6A6258;margin-top:.4mm;line-height:1.35}}
.two{{display:flex;gap:5mm;margin-top:3mm}} .two>div{{flex:1;border:1px solid #DED1BF;background:#FCF8F0;padding:2.5mm 3mm}}
.two h3{{font-family:"Songti SC",serif;font-size:10.5pt;margin:0 0 1.5mm;color:#7A3E22}}
ul{{margin:0 0 0 4mm;padding:0}} li{{margin:0 0 1mm}}
.foot{{margin-top:3mm;padding-top:1.5mm;border-top:.4pt solid #D8CBB8;display:flex;justify-content:space-between;font-size:6.5pt;color:#8A8178;font-family:Consolas}}
</style></head><body>
<div class="page">
  <div class="kick">STARFIRE CLASSROOM / 教师手册</div>
  <h1>{esc(cfg['title'])}</h1>
  <p class="sub">{esc(cfg['grade'])} · {len(scenes)} 页 · {teaching['totalMinutes']:g} 分钟 · 六段课堂</p>
  <div class="kpis">
    <div class="kpi"><b>{teaching['totalMinutes']:g}</b><span>分钟总预算</span></div>
    <div class="kpi"><b>{len(scenes)}</b><span>页课件</span></div>
    <div class="kpi"><b>{len(acts)}</b><span>个课堂段</span></div>
    <div class="kpi"><b>3</b><span>道出口题</span></div>
  </div>
  <div class="lead"><b>课堂主线：</b>{esc(cfg['intro'])}</div>
  <h2>40 分钟预算</h2>
  <div class="budgetbox">{budget}</div>
  <h2>前 9 页：讲什么、问什么</h2>
  <table><thead><tr><th>时间</th><th>页</th><th>讲什么 / 教师动作</th><th>问什么 / 学生动作</th></tr></thead><tbody>{rows_for(scenes, pages, 0, 9)}</tbody></table>
  <div class="two">
    <div><h3>开场 5 分钟怎么走</h3><ul>{''.join(f'<li>{esc(x)}</li>' for x in cfg['open5'])}</ul></div>
    <div><h3>本课三个动作</h3><ul>{''.join(f'<li><b>{esc(a)}</b>：{esc(b)}</li>' for a, b in cfg['three'])}</ul></div>
  </div>
</div>
<div class="page">
  <div class="kick">STARFIRE CLASSROOM / 教师手册 · 2</div>
  <h2 style="margin-top:1mm">后 9 页：讲什么、问什么</h2>
  <table><thead><tr><th>时间</th><th>页</th><th>讲什么 / 教师动作</th><th>问什么 / 学生动作</th></tr></thead><tbody>{rows_for(scenes, pages, 9, 18)}</tbody></table>
  <div class="two">
    <div><h3>如果只有 35 分钟</h3><ul>{''.join(f'<li>{esc(x)}</li>' for x in cfg['cuts'])}</ul></div>
    <div><h3>三条追问</h3><ul>{''.join(f'<li>{esc(x)}</li>' for x in cfg['questions'])}</ul></div>
  </div>
  <div class="two">
    <div><h3>易错点 Top 3</h3><ul>{''.join(f'<li>{esc(x)}</li>' for x in cfg['misconceptions'])}</ul></div>
    <div><h3>下课收束</h3><ul>{''.join(f'<li>{esc(x)}</li>' for x in cfg['closing'])}</ul></div>
  </div>
  <div class="two">
    <div><h3>40 分钟时间轴</h3><ul>{''.join(f'<li>{esc(x)}</li>' for x in cfg['timeline'])}</ul></div>
    <div><h3>一句话带走</h3><p style="margin:0;line-height:1.7">{esc(cfg['one_line'])}</p></div>
  </div>
  <div class="foot"><span>星火次时代 · {esc(cfg['title'])}课堂包</span><span>{esc(cfg['grade'])} · {teaching['totalMinutes']:g} min · {len(scenes)} pages</span></div>
</div>
</body></html>"""


def build_student(ir: dict, teaching: dict, cfg: dict) -> str:
    scenes = ir["scenes"]
    frame_html = "".join(
        f'<figure><div class="crop"><img src="frames/{sid}.png" alt=""></div>'
        f'<figcaption><b>S{next(i for i, s in enumerate(scenes, 1) if s["id"] == sid):02d}</b> {esc(cap)}</figcaption></figure>'
        for sid, cap in cfg["frames"]
    )
    scaffold = "".join(f'<p>{i}. {esc(a)}</p><p class="sub">{esc(b)}</p>' for i, (a, b) in enumerate(cfg["scaffold"], 1))
    clinic = "".join(
        f'<p><span class="box"></span> {esc(q)} <span class="fix">改：</span>{esc(a[2:] if a.startswith("改：") else a)}</p>'
        for q, a in cfg["clinic"]
    )
    checks = "".join(f'<span><i class="box"></i>{esc(x)}</span>' for x in cfg["checks"])
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>{esc(cfg['title'])} · 学生讲义</title>
<style>
@page{{size:A4;margin:10mm}}
*{{box-sizing:border-box}} body{{margin:0;font-family:"PingFang SC","Microsoft YaHei",sans-serif;color:#211E1A;font-size:9.1pt;line-height:1.5}}
.page{{page-break-after:always}} .page:last-child{{page-break-after:auto}}
.kick{{font-family:Consolas,monospace;font-size:6.8pt;letter-spacing:.16em;color:#9A5A32}}
h1{{font-family:"Songti SC","Noto Serif SC",serif;font-size:21pt;line-height:1.2;margin:2mm 0 1mm}}
.sub{{color:#6A6258;font-size:8.4pt;margin:0 0 3mm}}
.name{{display:flex;gap:7mm;border-bottom:.6pt solid #9A5A32;padding-bottom:2mm;margin-bottom:3mm;font-size:8.3pt;color:#6A6258}}
.name div{{flex:1;border-bottom:.4pt solid #D8CBB8;padding-bottom:.5mm}}
.three{{display:flex;gap:3mm;margin:3mm 0}}
.three div{{flex:1;border:1px solid #D8CBB8;background:#FAF6EE;padding:2.2mm 2.5mm;text-align:center}}
.three b{{display:block;font-family:"Songti SC",serif;font-size:13pt;color:#7A3E22}} .three span{{font-size:7.4pt;color:#6A6258}}
h2{{font-family:"Songti SC",serif;font-size:11.8pt;margin:3.5mm 0 1.8mm;color:#2B241D;border-bottom:.6pt solid #D8CBB8;padding-bottom:1mm}}
.frames{{display:flex;gap:3mm;margin:2mm 0}}
figure{{flex:1;margin:0;border:1px solid #D8CBB8;background:#0B0F18;overflow:hidden}}
.crop{{height:30mm;overflow:hidden}} .crop img{{display:block;width:100%;object-fit:cover;object-position:top}}
figcaption{{background:#FCF8F0;padding:1.3mm 1.6mm;font-size:7.1pt;line-height:1.4;color:#3E352C}} figcaption b{{font-family:Consolas;color:#8A4A2A}}
.proof{{border:1px solid #D8CBB8;background:#FCF8F0;padding:3mm 4mm;margin:2mm 0}}
.proof p{{margin:0 0 2.5mm;line-height:2.0}} .proof p.sub{{margin:-1.8mm 0 2.5mm 5mm;color:#6A6258;font-size:8.2pt;line-height:1.7}} .blank{{display:inline-block;border-bottom:.6pt solid #9A5A32;min-width:24mm;height:4mm;vertical-align:-1mm}}
.notespace{{border:1px solid #D8CBB8;background:#FCF8F0;padding:2mm 3mm;margin:2mm 0}} .notespace div{{height:8mm;border-bottom:.4pt solid #D8CBB8}}
.clinic{{border:1px solid #D8CBB8;background:#FCF8F0;padding:2mm 3mm;margin:2mm 0}} .clinic p{{margin:0 0 2mm;line-height:1.55;font-size:8.2pt}} .fix{{color:#8A4A2A;border-bottom:.4pt solid #C9BCAA;display:inline-block;min-width:30mm}}
.questions p{{margin:0 0 2.5mm;line-height:1.55}} .lines{{border-bottom:.4pt solid #C9BCAA;height:7mm;margin:0 0 2mm}}
.task{{border-left:2.5mm solid #9A5A32;background:#F7F0E4;padding:2.5mm 3mm;margin:2.5mm 0;font-size:8.5pt}}
.checks{{display:flex;flex-wrap:wrap;gap:2mm 6mm;margin:2mm 0}} .checks span{{font-size:8.2pt}} .box{{display:inline-block;width:3.4mm;height:3.4mm;border:.6pt solid #7A3E22;margin-right:1.5mm;vertical-align:-.5mm}}
.foot{{margin-top:3mm;padding-top:1.5mm;border-top:.4pt solid #D8CBB8;display:flex;justify-content:space-between;font-size:6.6pt;color:#8A8178;font-family:Consolas}}
</style></head><body>
<div class="page">
  <div class="kick">STARFIRE CLASSROOM / 学生讲义</div>
  <h1>{esc(cfg['title'])}</h1>
  <p class="sub">{esc(cfg['grade'])} · 40 分钟 · 一张纸带走本课</p>
  <div class="name"><div>姓名</div><div>班级</div><div>日期</div></div>
  <div class="three">{''.join(f'<div><b>{esc(a)}</b><span>{esc(b)}</span></div>' for a, b in cfg['three'])}</div>
  <h2>三张关键图</h2>
  <div class="frames">{frame_html}</div>
  <h2>把这条思路补完整</h2>
  <div class="proof">{scaffold}</div>
  <h2>算一算 / 判一判</h2>
  <div class="proof">{''.join(f'<p>{i}. {esc(q)} <span class="blank" style="min-width:34mm"></span></p>' for i, q in enumerate(cfg['exit'], 1))}</div>
  <h2>课堂笔记：画下老师停住的那一帧</h2>
  <div class="notespace"><div></div><div></div><div></div><div></div><div></div></div>
  <div class="foot"><span>星火次时代 · {esc(cfg['title'])}课堂包</span><span>{esc(cfg['grade'])} · 学生讲义 1/2</span></div>
</div>
<div class="page">
  <div class="kick">STARFIRE CLASSROOM / 学生讲义 · 2</div>
  <h1 style="font-size:17pt">出口题：只看三件事</h1>
  <p class="sub">不用写长过程；把条件、判断、结论写清楚就够。</p>
  <h2>1. 第一题</h2>
  <div class="questions"><p>{esc(cfg['exit'][0])}</p><div class="lines"></div><div class="lines"></div></div>
  <h2>2. 第二题</h2>
  <div class="questions"><p>{esc(cfg['exit'][1])}</p><div class="lines"></div><div class="lines"></div></div>
  <h2>3. 第三题</h2>
  <div class="questions"><p>{esc(cfg['exit'][2])}</p><div class="lines"></div><div class="lines"></div></div>
  <h2>错例诊所：判断对错，并改错</h2>
  <div class="clinic">{clinic}</div>
  <div class="task"><b>迁移任务：</b>{esc(cfg['task'])}</div>
  <h2>自查</h2>
  <div class="checks">{checks}</div>
  <div class="task"><b>本课一句话：</b>{esc(cfg['one_line'])}</div>
  <div class="task"><b>今晚三次：</b>读一次（读图或读条件）· 画一次（画图或画三种位置）· 判一次（判断一个命题）。</div>
  <div class="foot"><span>星火次时代 · {esc(cfg['title'])}课堂包</span><span>{esc(cfg['grade'])} · 学生讲义 2/2</span></div>
</div>
</body></html>"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", required=True, choices=sorted(PROFILES))
    args = ap.parse_args()
    cfg = PROFILES[args.profile]
    slug = cfg["slug"]
    ir = json.loads((BASE / f"samples/m18/m18_{args.profile}_long.ir.json").read_text(encoding="utf-8"))
    teaching = json.loads((BASE / f"studio/teaching/m18_{args.profile}_long.teaching.json").read_text(encoding="utf-8"))
    lesson = BASE / f"studio/case-exports/{args.profile}-long.html"
    out = STUDIO / "class-packs" / slug
    out.mkdir(parents=True, exist_ok=True)
    frames_dir = out / "frames"
    frames_dir.mkdir(exist_ok=True)

    shutil.copy2(lesson, out / "lesson.html")
    lesson_text = (out / "lesson.html").read_text(encoding="utf-8")
    lesson_text = lesson_text.replace('content="width=1280,initial-scale=1"', 'content="width=device-width,initial-scale=1"')
    lesson_text = lesson_text.replace('window.XH_PPT_DEFAULT=true;', 'window.XH_PPT_DEFAULT=false;')
    (out / "lesson.html").write_text(lesson_text, encoding="utf-8")
    shutil.copy2(ROOT / "05_共用资产" / "品牌" / "starfire-icon-64.png", out / "starfire-icon-64.png")
    shutil.copy2(BASE / f"studio/teaching/m18_{args.profile}_long.teaching.json", out / "teaching.json")
    for sid, _ in cfg["frames"]:
        src = FRAMES / f"{args.profile}-{sid}.png"
        if not src.exists():
            raise SystemExit(f"缺少讲义截图: {src}")
        shutil.copy2(src, frames_dir / f"{sid}.png")

    (out / "teacher-guide.html").write_text(build_teacher(ir, teaching, cfg), encoding="utf-8")
    (out / "student-handout.html").write_text(build_student(ir, teaching, cfg), encoding="utf-8")
    (out / "classroom.html").write_text(build_classroom(cfg["title"]), encoding="utf-8")

    readme = f"""星火次时代 · {cfg['title']} 40 分钟课堂包

打开方式
1. 双击「打开课堂.bat」。
2. 浏览器会打开 http://127.0.0.1:8791/classroom.html
3. 教师看到「备课」模式：计时、段落预算、教师备注。
4. 点「投影」，备注抽屉隐藏，只留舞台与右下角小计时。
5. 空格 = 暂停/继续；N = 备注；T = 计时归零；H = 舞台角标；F = 全屏。

文件
- classroom.html：课堂播放器（本包专用）
- lesson.html：18 页交互式长课（含教学层）
- teaching.json：40 分钟教学层源数据
- teacher-guide.pdf：A4 双面教师手册
- student-handout.pdf：A4 双面学生讲义
- frames/：学生讲义里的三张关键图

注意
- 推荐用「打开课堂.bat」启动本地服务（避免浏览器拦截本地 iframe）。
- 本机 Edge 已验证直接双击 classroom.html 也能加载；若被拦截，改用 bat。
- 本包不依赖外网；只需要本机 Python 启动 8791 静态服务。
- data/ 与登录态不在课堂包里；这是纯课件包。
"""
    (out / "README.txt").write_text(readme, encoding="utf-8")

    bat = """@echo off
cd /d "%~dp0"
start "星火课堂服务" cmd /k python -m http.server 8791 --bind 127.0.0.1
timeout /t 2 >nul
start "" "http://127.0.0.1:8791/classroom.html"
"""
    (out / "打开课堂.bat").write_text(bat, encoding="gbk")

    for html, pdf in [("teacher-guide.html", "teacher-guide.pdf"), ("student-handout.html", "student-handout.pdf")]:
        url = f"{BASE_URL}/03_引擎实现与数据/studio/class-packs/{slug}/{html}"
        subprocess.run(["node", str(PRINT), url, str(out / pdf), "--width", "8.27", "--height", "11.69"], check=True)

    zip_path = STUDIO / "class-packs" / f"{slug}-class-pack.zip"
    if zip_path.exists():
        zip_path.unlink()
    subprocess.run(["tar.exe", "-a", "-c", "-f", str(zip_path), "--exclude", "*.zip", str(out)], check=True)
    print(f"PASS class pack {out}")
    print(f"ZIP {zip_path} {zip_path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
