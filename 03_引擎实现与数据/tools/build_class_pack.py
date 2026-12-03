#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建一套 40 分钟课堂包：lesson.html + classroom.html + 教师手册 + 学生讲义 + zip。

用法：
  python tools/build_class_pack.py \
    --ir samples/m12/m12_pythagoras_long.ir.json \
    --teaching studio/teaching/m12_pythagoras_long.teaching.json \
    --lesson studio/case-exports/pythagoras-long.html \
    --slug pythagoras \
    --title "勾股定理：从绳结到 c²" \
    --grade "八年级"

输出：studio/class-packs/<slug>/ 与同名 zip。
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parent
STUDIO = BASE / "studio"
TOOLS = BASE
PLAYER = ROOT / "player.html"
PRINT = TOOLS / "tools" / "print_pdf.mjs"
ASSETS = ROOT / "04_验收与证据" / "截图-当前" / "项目介绍-V3.1"
BASE_URL = "http://127.0.0.1:8767"


def esc(s: str) -> str:
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_teacher(ir: dict, teaching: dict, title: str, grade: str) -> str:
    scenes = ir["scenes"]
    acts = teaching["acts"]
    pages = teaching["pages"]
    act_names = {s["id"]: next(a["name"] for a in acts if s["id"] in a["scenes"]) for s in scenes}
    rows1 = []
    rows2 = []
    for i, scene in enumerate(scenes, 1):
        p = pages[scene["id"]]
        row = f"""<tr><td class="t">{p['minutes']:g}m</td><td class="n">S{i:02d}</td><td class="ti">{esc(scene.get('title',''))}<div class="note">{esc(p['note'])}</div></td><td class="ask">{esc(p.get('ask',''))}</td></tr>"""
        (rows1 if i <= 10 else rows2).append(row)
    budget = "".join(
        f'<div class="bud"><b>{a["name"]}</b><span>{a["minutes"]:g} min</span><small>{len(a["scenes"])} 页</small></div>'
        for a in acts
    )
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>{esc(title)} · 教师手册</title>
<style>
@page{{size:A4;margin:11mm 10mm}}
*{{box-sizing:border-box}} body{{margin:0;font-family:"PingFang SC","Microsoft YaHei",sans-serif;color:#211E1A;font-size:8.6pt;line-height:1.45}}
.page{{page-break-after:always}} .page:last-child{{page-break-after:auto}}
.kick{{font-family:Consolas,monospace;font-size:6.5pt;letter-spacing:.18em;color:#9A5A32;text-transform:uppercase}}
h1{{font-family:"Songti SC","Noto Serif SC",serif;font-size:21pt;line-height:1.2;font-weight:600;margin:2mm 0 1mm}}
.sub{{color:#6A6258;font-size:8.6pt;margin:0 0 3mm}}
.kpis{{display:flex;gap:3mm;margin:3mm 0}}
.kpi{{flex:1;border:1px solid #D8CBB8;background:#FAF6EE;padding:2.2mm 2.5mm}}
.kpi b{{display:block;font-family:Consolas,monospace;font-size:15pt;color:#8A4A2A;line-height:1.2}}
.kpi span{{font-size:7.2pt;color:#6A6258}}
.lead{{border-left:2.5mm solid #9A5A32;background:#F7F0E4;padding:2.2mm 3mm;margin:2.5mm 0}}
.lead b{{color:#7A3E22}}
h2{{font-family:"Songti SC",serif;font-size:12pt;font-weight:600;margin:4mm 0 1.5mm;color:#2B241D}}
.budgetbox{{display:flex;gap:2mm;margin:1.5mm 0 3mm}}
.bud{{flex:1;border:1px solid #DED1BF;padding:1.6mm 2mm;background:#FCF8F0}}
.bud b{{display:block;font-size:7.8pt}} .bud span{{display:block;font-family:Consolas;font-size:9pt;color:#8A4A2A}} .bud small{{font-size:6.5pt;color:#7A7268}}
table{{width:100%;border-collapse:collapse;table-layout:fixed}}
th{{text-align:left;font-size:6.8pt;letter-spacing:.04em;color:#7A3E22;border-bottom:1.2pt solid #9A5A32;padding:1.2mm .8mm;background:#F4EBDD}}
td{{border-bottom:.4pt solid #DDD2C2;padding:1.15mm .8mm;vertical-align:top}}
td.t{{width:9mm;font-family:Consolas;color:#8A4A2A;font-size:7.2pt;white-space:nowrap}}
td.n{{width:10mm;font-family:Consolas;color:#6A6258;font-size:7pt}}
td.ti{{width:88mm}} td.ask{{width:68mm;color:#3E352C}}
.note{{font-size:7.1pt;color:#6A6258;margin-top:.5mm;line-height:1.38}}
.two{{display:flex;gap:5mm;margin-top:4mm}} .two>div{{flex:1;border:1px solid #DED1BF;background:#FCF8F0;padding:2.5mm 3mm}}
.two h3{{font-family:"Songti SC",serif;font-size:10.5pt;margin:0 0 1.5mm;color:#7A3E22}}
ul{{margin:0 0 0 4mm;padding:0}} li{{margin:0 0 1mm}}
.foot{{margin-top:4mm;padding-top:1.5mm;border-top:.4pt solid #D8CBB8;display:flex;justify-content:space-between;font-size:6.5pt;color:#8A8178;font-family:Consolas}}
</style></head><body>
<div class="page">
  <div class="kick">STARFIRE CLASSROOM / 教师手册</div>
  <h1>{esc(title)}</h1>
  <p class="sub">{esc(grade)} · {len(scenes)} 页 · {teaching['totalMinutes']:g} 分钟 · 六段课堂</p>
  <div class="kpis">
    <div class="kpi"><b>{teaching['totalMinutes']:g}</b><span>分钟总预算</span></div>
    <div class="kpi"><b>{len(scenes)}</b><span>页课件</span></div>
    <div class="kpi"><b>{len(acts)}</b><span>个课堂段</span></div>
    <div class="kpi"><b>3</b><span>道出口题</span></div>
  </div>
  <div class="lead"><b>这节课只做三件事：</b>折出直角 → 拼出 c² → 判断反例。每页都落回这三个动作，不额外加内容。</div>
  <h2>40 分钟预算</h2>
  <div class="budgetbox">{budget}</div>
  <h2>前 10 页：讲什么、问什么</h2>
  <table><thead><tr><th>时间</th><th>页</th><th>讲什么 / 教师动作</th><th>问什么 / 学生动作</th></tr></thead><tbody>{''.join(rows1)}</tbody></table>
</div>
<div class="page">
  <div class="kick">STARFIRE CLASSROOM / 教师手册 · 2</div>
  <h2 style="margin-top:1mm">后 10 页：讲什么、问什么</h2>
  <table><thead><tr><th>时间</th><th>页</th><th>讲什么 / 教师动作</th><th>问什么 / 学生动作</th></tr></thead><tbody>{''.join(rows2)}</tbody></table>
  <div class="two">
    <div><h3>如果只有 35 分钟</h3><ul>
      <li>砍 S8（勾股数组扩展）与 S14（历史时间线）：各 2 分钟。</li>
      <li>S13 三组数据改为口头报数，不逐组板书：省 1 分钟。</li>
      <li>S19 只留一句话，不让学生闭眼复述：省 1 分钟。</li>
      <li>保留 S5、S7、S12、S17：这四个是证明、实验、反例的骨架。</li>
    </ul></div>
    <div><h3>三条追问</h3><ul>
      <li>“搬走四个三角形，为什么中间一定是 c²？”</li>
      <li>“3-4-6 看起来也接近直角，为什么不是？”</li>
      <li>“如果只记得一个动作，你希望是折、拼，还是判？”</li>
    </ul></div>
  </div>
  <div class="two">
    <div><h3>易错点 Top 3</h3><ul>
      <li>把“斜边”当成“最长的那条”，不先找直角。</li>
      <li>6²+8² 写成 14²；先分别算平方，再相加。</li>
      <li>把逆定理和原定理说成同一句话；条件和结论要分开。</li>
    </ul></div>
    <div><h3>下课收束</h3><ul>
      <li>把 c² 留在黑板中央，旁边写“外框 − 四个三角形”。</li>
      <li>出口题收上来，只看三题：3-4-5 判断、15/9 求边、3-4-6 反例。</li>
      <li>今晚三次：量一次、讲一次、判一次。</li>
    </ul></div>
  </div>
  <div class="foot"><span>星火次时代 · 勾股定理课堂包</span><span>{esc(grade)} · {teaching['totalMinutes']:g} min · {len(scenes)} pages</span></div>
</div>
</body></html>"""


def build_student(ir: dict, teaching: dict, title: str, grade: str) -> str:
    scenes = ir["scenes"]
    pages = teaching["pages"]
    frames = [
        ("s5", "四个三角形搬走，中间剩下 c²。"),
        ("s7", "同一块面积，四条路都能走到。"),
        ("s16", "把证明讲给同桌听。"),
    ]
    frame_html = "".join(
        f'<figure><div class="crop"><img src="frames/{sid}.png" alt=""></div><figcaption><b>S{next(i for i,s in enumerate(scenes,1) if s["id"]==sid):02d}</b> {cap}</figcaption></figure>'
        for sid, cap in frames
    )
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>{esc(title)} · 学生讲义</title>
<style>
@page{{size:A4;margin:10mm}}
*{{box-sizing:border-box}} body{{margin:0;font-family:"PingFang SC","Microsoft YaHei",sans-serif;color:#211E1A;font-size:9.2pt;line-height:1.55}}
.page{{page-break-after:always}} .page:last-child{{page-break-after:auto}}
.kick{{font-family:Consolas,monospace;font-size:6.8pt;letter-spacing:.16em;color:#9A5A32}}
h1{{font-family:"Songti SC","Noto Serif SC",serif;font-size:22pt;line-height:1.2;margin:2mm 0 1mm}}
.sub{{color:#6A6258;font-size:8.6pt;margin:0 0 3mm}}
.name{{display:flex;gap:7mm;border-bottom:.6pt solid #9A5A32;padding-bottom:2mm;margin-bottom:3mm;font-size:8.4pt;color:#6A6258}}
.name div{{flex:1;border-bottom:.4pt solid #D8CBB8;padding-bottom:.5mm}}
.three{{display:flex;gap:3mm;margin:3mm 0}}
.three div{{flex:1;border:1px solid #D8CBB8;background:#FAF6EE;padding:2.2mm 2.5mm;text-align:center}}
.three b{{display:block;font-family:"Songti SC",serif;font-size:13pt;color:#7A3E22}} .three span{{font-size:7.4pt;color:#6A6258}}
h2{{font-family:"Songti SC",serif;font-size:12pt;margin:4mm 0 2mm;color:#2B241D;border-bottom:.6pt solid #D8CBB8;padding-bottom:1mm}}
.frames{{display:flex;gap:3mm;margin:2mm 0}}
figure{{flex:1;margin:0;border:1px solid #D8CBB8;background:#0B0F18;overflow:hidden}}
.crop{{height:31mm;overflow:hidden}} .crop img{{display:block;width:100%;object-fit:cover;object-position:top}}
figcaption{{background:#FCF8F0;padding:1.3mm 1.6mm;font-size:7.2pt;line-height:1.45;color:#3E352C}} figcaption b{{font-family:Consolas;color:#8A4A2A}}
.proof{{border:1px solid #D8CBB8;background:#FCF8F0;padding:3mm 4mm;margin:2mm 0}}
.proof p{{margin:0 0 2.6mm;line-height:2.1}} .blank{{display:inline-block;border-bottom:.6pt solid #9A5A32;min-width:22mm;height:4mm;vertical-align:-1mm}}
.calc{{display:flex;gap:3mm;margin:2mm 0}} .calc div{{flex:1;border:1px dashed #B9A894;padding:2.5mm 3mm;min-height:19mm}}
.calc b{{font-family:Consolas;color:#8A4A2A;font-size:8pt}}
.notespace{{border:1px solid #D8CBB8;background:#FCF8F0;padding:2mm 3mm;margin:2mm 0}} .notespace div{{height:8mm;border-bottom:.4pt solid #D8CBB8}}
.clinic{{border:1px solid #D8CBB8;background:#FCF8F0;padding:2mm 3mm;margin:2mm 0}} .clinic p{{margin:0 0 2.2mm;line-height:1.65;font-size:8.4pt}} .fix{{color:#8A4A2A;border-bottom:.4pt solid #C9BCAA;display:inline-block;min-width:38mm}}
.questions p{{margin:0 0 3mm;line-height:1.6}} .lines{{border-bottom:.4pt solid #C9BCAA;height:7mm;margin:0 0 2mm}}
.task{{border-left:2.5mm solid #9A5A32;background:#F7F0E4;padding:2.5mm 3mm;margin:2.5mm 0;font-size:8.6pt}}
.checks{{display:flex;flex-wrap:wrap;gap:2mm 6mm;margin:2mm 0}} .checks span{{font-size:8.4pt}} .box{{display:inline-block;width:3.5mm;height:3.5mm;border:.6pt solid #7A3E22;margin-right:1.5mm;vertical-align:-.5mm}}
.foot{{margin-top:4mm;padding-top:1.5mm;border-top:.4pt solid #D8CBB8;display:flex;justify-content:space-between;font-size:6.6pt;color:#8A8178;font-family:Consolas}}
</style></head><body>
<div class="page">
  <div class="kick">STARFIRE CLASSROOM / 学生讲义</div>
  <h1>{esc(title)}</h1>
  <p class="sub">{esc(grade)} · 40 分钟 · 一张纸带走勾股定理</p>
  <div class="name"><div>姓名</div><div>班级</div><div>日期</div></div>
  <div class="three"><div><b>折</b><span>用绳结折出直角</span></div><div><b>拼</b><span>四个三角形拼出 c²</span></div><div><b>判</b><span>用反例判断真假</span></div></div>
  <h2>三张关键图</h2>
  <div class="frames">{frame_html}</div>
  <h2>把证明补完整</h2>
  <div class="proof">
    <p>1. 大正方形的边长是 <span class="blank"></span>，面积是 <span class="blank"></span>。</p>
    <p>2. 四个直角三角形的面积是 4 × <span class="blank"></span> = <span class="blank"></span>。</p>
    <p>3. 中间正方形的面积是 <span class="blank"></span>。</p>
    <p>4. 所以 <span class="blank"></span> = c²，即 a² + b² = c²。</p>
  </div>
  <h2>算一算</h2>
  <div class="calc"><div><b>① 6 和 8</b><br>斜边 = ______</div><div><b>② 9 和 15</b><br>另一直角边 = ______</div><div><b>③ 3、4、6</b><br>是直角三角形吗？______</div></div>
  <h2>课堂笔记：画下老师停住的那一帧</h2>
  <div class="notespace"><div></div><div></div><div></div><div></div><div></div><div></div></div>
  <div class="foot"><span>星火次时代 · 勾股定理课堂包</span><span>{esc(grade)} · 学生讲义 1/2</span></div>
</div>
<div class="page">
  <div class="kick">STARFIRE CLASSROOM / 学生讲义 · 2</div>
  <h1 style="font-size:18pt">出口题：只看三件事</h1>
  <p class="sub">不用写长过程；把“直角、斜边、平方和”写清楚就够。</p>
  <h2>1. 判断</h2>
  <div class="questions"><p>三边为 3、4、5，它是直角三角形吗？为什么？</p><div class="lines"></div><div class="lines"></div></div>
  <h2>2. 求边</h2>
  <div class="questions"><p>斜边 15，一条直角边 9，另一条直角边是多少？</p><div class="lines"></div><div class="lines"></div></div>
  <h2>3. 反例</h2>
  <div class="questions"><p>三边为 3、4、6，它是直角三角形吗？请用一个等式说明。</p><div class="lines"></div><div class="lines"></div></div>
  <h2>错例诊所：判断对错，并改错</h2>
  <div class="clinic">
    <p><span class="box"></span> 6² + 8² = 14²，所以斜边是 14。 <span class="fix">改：</span></p>
    <p><span class="box"></span> 3² + 4² = 5²，所以 3、4、5 是直角三角形。 <span class="fix">改：</span></p>
    <p><span class="box"></span> a² + b² = c²，所以 c 一定是斜边。 <span class="fix">改：</span></p>
  </div>
  <div class="task"><b>迁移任务：</b>拿一张 A4 纸，量出长和宽，算一算对角线。再想想：这张纸的对角线，和勾股定理有什么关系？</div>
  <h2>自查</h2>
  <div class="checks">
    <span><i class="box"></i>我能指出直角和斜边</span>
    <span><i class="box"></i>我能写出 a²+b²=c²</span>
    <span><i class="box"></i>我能用 3-4-6 举反例</span>
    <span><i class="box"></i>我能把证明讲给同桌听</span>
  </div>
  <div class="task"><b>今晚三次：</b>量一次（找家里的直角）· 讲一次（把证明讲给一个人）· 判一次（判断一组三边）。</div>
  <div class="foot"><span>星火次时代 · 勾股定理课堂包</span><span>{esc(grade)} · 学生讲义 2/2</span></div>
</div>
</body></html>"""


def build_classroom(title: str) -> str:
    src = PLAYER.read_text(encoding="utf-8")
    src = src.replace('src="05_共用资产/品牌/starfire-icon-64.png"', 'src="starfire-icon-64.png"')
    src = src.replace('href="./index.html"', 'href="#"')
    src = re.sub(r'\s*<a class="ctl wide gen-link".*?</a>', '', src, flags=re.S)
    src = re.sub(r'\s*<a class="ctl wide home-link".*?</a>', '', src, flags=re.S)
    src = re.sub(r'\s*<a class="btn" href="#" onclick=".*?</a>', '', src, flags=re.S)
    src = src.replace('<a class="btn" href="./index.html">← 回到首页</a>', '')
    src = re.sub(
        r"const DEFAULT_DECK = .*?;\n  const DEFAULT_IR = .*?;\n  const DEFAULT_TITLE = .*?;\n  const DEFAULT_AT = .*?;",
        "const DEFAULT_DECK = 'lesson.html';\n  const DEFAULT_IR = '';\n  const DEFAULT_TITLE = " + json.dumps(title, ensure_ascii=False) + ";\n  const DEFAULT_AT = '';",
        src,
        flags=re.S,
    )
    src = re.sub(r"const deckPath = safePath\(.*?\);\n  const irPath = safePath\(.*?\);", "const deckPath = DEFAULT_DECK;\n  const irPath = '';", src, flags=re.S)
    src = src.replace('课件没有响应。请确认通过本地 <b>8790</b> 或 GitHub Pages 打开，而不是直接双击 HTML。', '课件没有响应。请双击「打开课堂.bat」启动本地课堂服务；本机 Chromium 已支持直接打开，若浏览器拦截 iframe 再用 bat。')
    return src


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ir", required=True)
    ap.add_argument("--teaching", required=True)
    ap.add_argument("--lesson", required=True)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--grade", default="八年级")
    args = ap.parse_args()

    ir = json.loads((BASE / args.ir).read_text(encoding="utf-8"))
    teaching = json.loads((BASE / args.teaching).read_text(encoding="utf-8"))
    lesson = BASE / args.lesson
    out = STUDIO / "class-packs" / args.slug
    out.mkdir(parents=True, exist_ok=True)
    frames = out / "frames"
    frames.mkdir(exist_ok=True)

    shutil.copy2(lesson, out / "lesson.html")
    lesson_text = (out / "lesson.html").read_text(encoding="utf-8")
    lesson_text = lesson_text.replace('content="width=1280,initial-scale=1"', 'content="width=device-width,initial-scale=1"')
    lesson_text = lesson_text.replace('window.XH_PPT_DEFAULT=true;', 'window.XH_PPT_DEFAULT=false;')
    (out / "lesson.html").write_text(lesson_text, encoding="utf-8")
    shutil.copy2(ROOT / "05_共用资产" / "品牌" / "starfire-icon-64.png", out / "starfire-icon-64.png")
    shutil.copy2(BASE / args.teaching, out / "teaching.json")
    for sid, _ in [("s5", ""), ("s7", ""), ("s16", "")]:
        src = ASSETS / f"pythv31-{sid}.png"
        if not src.exists():
            raise SystemExit(f"缺少讲义截图: {src}")
        shutil.copy2(src, frames / f"{sid}.png")

    (out / "teacher-guide.html").write_text(build_teacher(ir, teaching, args.title, args.grade), encoding="utf-8")
    (out / "student-handout.html").write_text(build_student(ir, teaching, args.title, args.grade), encoding="utf-8")
    (out / "classroom.html").write_text(build_classroom(args.title), encoding="utf-8")

    readme = f"""星火次时代 · 勾股定理 40 分钟课堂包

打开方式
1. 双击「打开课堂.bat」。
2. 浏览器会打开 http://127.0.0.1:8791/classroom.html
3. 教师看到「备课」模式：计时、段落预算、教师备注。
4. 点「投影」，备注抽屉隐藏，只留舞台与右下角小计时。
5. 空格 = 暂停/继续；N = 备注；T = 计时归零；H = 舞台角标；F = 全屏。

文件
- classroom.html：课堂播放器（本包专用）
- lesson.html：20 页交互式长课（含教学层）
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

    # 用 Edge CDP 打印两份 A4 双面 PDF
    for html, pdf in [("teacher-guide.html", "teacher-guide.pdf"), ("student-handout.html", "student-handout.pdf")]:
        url = f"{BASE_URL}/03_引擎实现与数据/studio/class-packs/{args.slug}/{html}"
        subprocess.run(["node", str(PRINT), url, str(out / pdf), "--width", "8.27", "--height", "11.69"], check=True)

    # 打包
    zip_path = STUDIO / "class-packs" / f"{args.slug}-class-pack.zip"
    if zip_path.exists():
        zip_path.unlink()
    subprocess.run(["tar.exe", "-a", "-c", "-f", str(zip_path), "--exclude", "*.zip", str(out)], check=True)

    print(f"PASS class pack {out}")
    print(f"ZIP {zip_path} {zip_path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
