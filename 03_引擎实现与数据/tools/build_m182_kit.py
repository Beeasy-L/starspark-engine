#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 M18.2 真实课堂试讲工具包（A4 HTML，可用 print_pdf.mjs 打印）。"""
from __future__ import annotations

import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "04_验收与证据" / "M18.2-试讲工具包.html"


def esc(text: object) -> str:
    return html.escape(str(text), quote=True)


def load_pair(name: str):
    ir = json.loads((ROOT / "03_引擎实现与数据" / "samples" / "m18" / f"m18_{name}_long.ir.json").read_text(encoding="utf-8"))
    teaching = json.loads((ROOT / "03_引擎实现与数据" / "studio" / "teaching" / f"m18_{name}_long.teaching.json").read_text(encoding="utf-8"))
    return ir, teaching


def rows(name: str):
    ir, teaching = load_pair(name)
    pages = teaching["pages"]
    out = []
    for i, scene in enumerate(ir["scenes"], 1):
        sid = scene["id"]
        out.append(
            "<tr>"
            f"<td class=\"sid\">{esc(sid)}</td>"
            f"<td>{esc(scene['title'])}</td>"
            f"<td class=\"num\">{pages[sid]['minutes']:g}</td>"
            "<td></td><td></td><td></td><td></td>"
            "</tr>"
        )
    return "\n".join(out)


CSS = """
@page { size: A4 landscape; margin: 12mm; }
* { box-sizing: border-box; }
body { margin: 0; background: #F4F0E6; color: #2E2822; font-family: "Microsoft YaHei", "PingFang SC", sans-serif; }
.page { width: 273mm; min-height: 186mm; padding: 0; margin: 0 auto; page-break-after: always; position: relative; }
.page:last-child { page-break-after: auto; }
.kick { font: 9pt "Consolas", monospace; letter-spacing: .12em; color: #9A5A32; }
h1 { font-family: "Songti SC", "Noto Serif SC", serif; font-size: 20pt; margin: 2mm 0 1mm; color: #2A211B; }
h2 { font-family: "Songti SC", "Noto Serif SC", serif; font-size: 14pt; margin: 0 0 2mm; color: #2A211B; }
h3 { font-size: 10pt; margin: 2mm 0 1mm; color: #8C451F; }
p, li { font-size: 8.8pt; line-height: 1.55; margin: 0 0 1mm; }
.meta { font-size: 8pt; color: #6A6258; }
.rule { height: 1.2pt; background: #B03A12; margin: 1.5mm 0 2mm; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 2.5mm; }
.box { border: .7pt solid #D2C4B0; background: #FBF8F1; padding: 2.2mm; }
.line { border-bottom: .7pt solid #B9AB97; height: 5mm; }
.field { display: flex; gap: 2mm; font-size: 8.5pt; margin: 1.2mm 0; }
.field b { white-space: nowrap; color: #4A3F35; }
.table { width: 100%; border-collapse: collapse; table-layout: fixed; }
.table th, .table td { border-bottom: .5pt solid #D8CCBC; padding: 2.2mm 1.2mm; font-size: 8pt; line-height: 1.25; vertical-align: middle; }
.table th { background: #EFE3D0; color: #5A4030; font-weight: 700; }
.table td.sid { width: 10mm; font-family: "Consolas", monospace; color: #8C451F; }
.table td.num { width: 11mm; text-align: right; font-family: "Consolas", monospace; }
.table td.tall { height: 16mm; }
.check li { list-style: none; margin-left: -5mm; }
.check li::before { content: "□"; color: #9A5A32; margin-right: 2mm; }
.q { border-left: 2.2pt solid #B03A12; padding-left: 3mm; margin: 2.5mm 0; }
.q b { color: #8C451F; }
.small { font-size: 8pt; color: #6A6258; }
.foot { position: absolute; left: 0; right: 0; bottom: 0; display: flex; justify-content: space-between; font-size: 7pt; color: #8A8175; border-top: .5pt solid #D8CCBC; padding-top: 1.5mm; }
.tag { display: inline-block; border: .7pt solid #B03A12; color: #8C451F; padding: .5mm 2mm; font-size: 7.5pt; margin-right: 1.5mm; }
"""


def page_one():
    return f"""
<section class="page">
  <div class="kick">STARFIRE CLASSROOM / M18.2 · 真实课堂试讲工具包</div>
  <h1>40 分钟长课：试讲记录与出口题</h1>
  <div class="meta">一次函数 / 圆的切线 · 18 页 · 六段 5/13/8/8/3/3 · A4 横版 4 页</div>
  <div class="rule"></div>
  <div class="grid">
    <div class="box">
      <h3>试讲信息</h3>
      <div class="field"><b>日期</b><span class="line" style="flex:1"></span></div>
      <div class="field"><b>班级</b><span class="line" style="flex:1"></span></div>
      <div class="field"><b>教师</b><span class="line" style="flex:1"></span></div>
      <div class="field"><b>观察员</b><span class="line" style="flex:1"></span></div>
      <div class="field"><b>课程包</b><span>□ 一次函数　□ 圆的切线</span></div>
    </div>
    <div class="box">
      <h3>课前 5 分钟检查</h3>
      <ul class="check">
        <li>双击 <b>打开课堂.bat</b>，课堂包能进入封面</li>
        <li>投影分辨率与教室一致，舞台不裁切</li>
        <li>计时显示 00:00 / 40:00，六段预算可见</li>
        <li>备注抽屉能打开，投影模式能隐藏</li>
        <li>翻页、上一页、继续按钮可用</li>
        <li>学生讲义每人一份，出口题卡每人一份</li>
        <li>准备一个计时器，记录每页实际起止</li>
      </ul>
    </div>
  </div>
  <h2>试讲规则</h2>
  <div class="grid">
    <div>
      <h3>教师</h3>
      <p>按页面顺序走，不跳页；每页先让学生看，再提问，最后给结论。不要为了赶时间跳过实验。</p>
      <h3>观察员</h3>
      <p>只记录，不提醒。记三件事：学生在哪一页走神、哪一页追问、哪一页卡住超过 1 分钟。</p>
    </div>
    <div>
      <h3>计时</h3>
      <p>每页开始和结束各记一次；课后再算实际用时。总时长目标 38–42 分钟，单页不超过 3 分钟。</p>
      <h3>出口题</h3>
      <p>下课前 3 分钟发出口题卡，学生独立完成；课后按题批改，记录会 / 不会，不记总分排名。</p>
    </div>
  </div>
  <h2>试讲后 24 小时</h2>
  <ul class="check">
    <li>把两页记录表录入《M18.2-试讲记录表》电子版</li>
    <li>算出总时长、每段偏差、单页最长</li>
    <li>统计出口题三题的正确率，标出“会 / 不会”的分界</li>
    <li>写 1 页报告：时间偏差、内容问题、交互问题、版式问题</li>
    <li>只选 Top 5 问题修，不趁机大改</li>
  </ul>
  <h3>本课三问（试讲后当场写）</h3>
  <p>1. 哪一页学生最安静？为什么？<br>2. 哪一页追问最多？追问了什么？<br>3. 哪一页你不得不补讲？补了什么？</p>
  <div class="foot"><span>星火次时代 · M18.2 真实课堂验证</span><span>试讲工具包 · 1 / 4</span></div>
</section>
"""


def table_page(name: str, label: str, page_no: int):
    ir, teaching = load_pair(name)
    total = teaching["totalMinutes"]
    return f"""
<section class="page">
  <div class="kick">STARFIRE CLASSROOM / M18.2 · 逐页记录</div>
  <h2>{esc(label)}：逐页实际用时</h2>
  <p class="small">计划总时长 {total:g} 分钟；每页计划分钟来自教学层。实际起止由观察员记录，课后算差值。</p>
  <table class="table">
    <thead><tr><th>页</th><th>标题</th><th>计划<br>min</th><th>实际起</th><th>实际止</th><th>实际<br>min</th><th>观察：走神 / 追问 / 卡点</th></tr></thead>
    <tbody>{rows(name)}</tbody>
  </table>
  <div class="foot"><span>星火次时代 · M18.2 真实课堂验证</span><span>试讲工具包 · {page_no} / 4</span></div>
</section>
"""


def exit_page():
    return """
<section class="page">
  <div class="kick">STARFIRE CLASSROOM / M18.2 · 出口题卡</div>
  <h2>出口题：只看三件事</h2>
  <p class="small">下课前 3 分钟独立完成；不用写长过程，把条件、判断、结论写清楚。每题 1 分，答对打 ✓，答错打 ✗。</p>
  <div class="q"><b>一次函数 · 第 1 题</b><br>已知一次函数经过 (0,-1) 与 (1,1)，求 a、b，并写出解析式。<br><span class="small">答：________________________________________________</span></div>
  <div class="q"><b>一次函数 · 第 2 题</b><br>一条直线经过 (0,1)，向右走 1 格时下降 2 格，写出它的解析式。<br><span class="small">答：________________________________________________</span></div>
  <div class="q"><b>一次函数 · 第 3 题</b><br>判断“y=2x+1 与 y=2x-2 平行”是否正确，并说明理由。<br><span class="small">答：________________________________________________</span></div>
  <div class="rule"></div>
  <div class="q"><b>圆的切线 · 第 1 题</b><br>已知 d=5、r=3，判断直线与圆的位置关系；再说明 d=r 时是什么关系。<br><span class="small">答：________________________________________________</span></div>
  <div class="q"><b>圆的切线 · 第 2 题</b><br>圆 O 的半径 r=3，圆外一点 P 到 O 的距离为 5，过 P 作两条切线，切线长是多少？<br><span class="small">答：________________________________________________</span></div>
  <div class="q"><b>圆的切线 · 第 3 题</b><br>判断“切线垂直于过切点的半径”是否正确，并说明理由。<br><span class="small">答：________________________________________________</span></div>
  <div class="grid" style="margin-top:4mm">
    <div class="box"><h3>统计</h3><p>一次函数：1 ___ / 2 ___ / 3 ___<br>圆的切线：1 ___ / 2 ___ / 3 ___</p></div>
    <div class="box"><h3>观察员一句话</h3><div class="line"></div><div class="line"></div></div>
  </div>
  <div class="foot"><span>星火次时代 · M18.2 真实课堂验证</span><span>试讲工具包 · 4 / 4</span></div>
</section>
"""


def write_csv_records():
    """输出空白电子记录表，试讲时由观察员填写，不预填任何试讲数据。"""
    base = ROOT / "04_验收与证据"
    rows_path = base / "M18.2-逐页记录表.csv"
    with rows_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["课程", "页", "段落", "标题", "计划min", "实际起", "实际止", "实际min", "偏差min", "观察：走神/追问/卡点"])
        for name, label in (("function", "一次函数"), ("tangent", "圆的切线")):
            ir, teaching = load_pair(name)
            act_of = {}
            for act in teaching["acts"]:
                for sid in act["scenes"]:
                    act_of[sid] = act["name"]
            for scene in ir["scenes"]:
                sid = scene["id"]
                w.writerow([label, sid, act_of.get(sid, ""), scene["title"], f"{teaching['pages'][sid]['minutes']:g}", "", "", "", "", ""])
    exit_path = base / "M18.2-出口题统计.csv"
    with exit_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["课程", "班级", "日期", "教师", "观察员", "第1题", "第2题", "第3题", "三题全对人数", "备注"])
        w.writerow(["一次函数", "", "", "", "", "", "", "", "", ""])
        w.writerow(["圆的切线", "", "", "", "", "", "", "", "", ""])
    print(f"WROTE {rows_path} / {exit_path}")


def main():
    doc = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>M18.2 真实课堂试讲工具包</title><style>{CSS}</style></head>
<body>
{page_one()}
{table_page('function', '一次函数：一条直线，两个参数', 2)}
{table_page('tangent', '圆的切线：一条直线什么时候相切', 3)}
{exit_page()}
</body></html>"""
    OUT.write_text(doc, encoding="utf-8")
    print(f"WROTE {OUT} {len(doc)} bytes")
    write_csv_records()
    write_csv_records()
    write_csv_records()


if __name__ == "__main__":
    main()
