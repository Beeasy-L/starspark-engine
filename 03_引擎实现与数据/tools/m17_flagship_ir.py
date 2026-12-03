#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M17.0 旗舰样张 IR：牛顿 s2/s5、勾股 s7、二次 s7。

只替换指定页的 layout/variant/steps，不动页序、meta、deps、vars、onEnd。
"""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "samples" / "m12"
GOLD = "#F2C66D"
TEAL = "#6FD3C7"
INK = "#E8ECFF"
MUTED = "#B7BDDA"
BLUE = "#8FA9E8"


def T(id, x, y, text, size=18, fill=INK, opacity=0, anchor="middle", font="serif", weight=None):
    a = {"id": id, "type": "text", "x": x, "y": y, "text": text, "size": size, "fill": fill, "opacity": opacity, "font": font}
    if anchor != "middle":
        a["anchor"] = anchor
    if weight:
        a["weight"] = weight
    return a


def L(id, x1, y1, x2, y2, stroke=MUTED, width=2, opacity=0, dash=None):
    a = {"id": id, "type": "line", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "stroke": stroke, "strokeWidth": width, "opacity": opacity}
    if dash:
        a["strokeDasharray"] = dash
    return a


def P(id, points, fill, stroke, opacity=0, width=1.4, origin=None):
    a = {"id": id, "type": "polygon", "points": points, "fill": fill, "stroke": stroke, "strokeWidth": width, "opacity": opacity}
    if origin:
        a["origin"] = origin
    return a


def A(id, x1, y1, x2, y2, stroke=GOLD, width=4, opacity=1):
    return {"id": id, "type": "arrow", "x1": x1, "y1": y1, "x2": x2, "y2": y2,
            "stroke": stroke, "fill": stroke, "strokeWidth": width, "opacity": opacity}


def C(id, cx, cy, r, fill="none", stroke=TEAL, width=2, opacity=0):
    return {"id": id, "type": "circle", "cx": cx, "cy": cy, "r": r,
            "fill": fill, "stroke": stroke, "strokeWidth": width, "opacity": opacity}


def R(id, x, y, w, h, fill, stroke, opacity=0, rx=8, width=1.6):
    return {"id": id, "type": "rect", "x": x, "y": y, "w": w, "h": h, "rx": rx,
            "fill": fill, "stroke": stroke, "strokeWidth": width, "opacity": opacity}


def E(target, prop, at, dur, frm, to, ease="out"):
    return {"target": target, "prop": prop, "at": at, "dur": dur, "from": frm, "to": to, "ease": ease}


def ES(targets, prop, at, dur, frm, to, stagger=100, ease="out"):
    return {"targets": targets, "prop": prop, "at": at, "dur": dur, "from": frm, "to": to,
            "stagger": stagger, "ease": ease}


def B(at, kicker, text):
    return {"at": at, "kicker": kicker, "text": text}


def mode(id, tag, title, body, lead, actors, timeline, beats, duration, freeze, kicker, caption):
    freeze = dict(freeze)
    freeze.setdefault("position", "right")
    return {
        "id": id, "tag": tag, "title": title, "body": body, "lead": lead,
        "kicker": kicker, "caption": caption,
        "stage": {"w": 1000, "h": 560},
        "duration": duration,
        "actors": actors,
        "timeline": timeline,
        "beats": beats,
        "freeze": freeze,
    }


def newton_s2():
    actors = [
        L("divider", 500, 72, 500, 520, "rgba(255,255,255,.18)", 2, 0, "7 9"),
        T("labelLeft", 250, 92, "同一物体", 24, GOLD, 0),
        T("labelRight", 750, 92, "不同物体", 24, TEAL, 0),
        L("tableL", 90, 430, 440, 430, "rgba(255,255,255,.24)", 3, 0),
        R("book", 185, 320, 130, 90, "rgba(242,198,109,.08)", "rgba(242,198,109,.65)", 0, 8, 1.8),
        T("bookLabel", 250, 366, "书", 28, GOLD, 0),
        A("gravity", 250, 366, 250, 476, GOLD, 5, 1),
        A("normal", 250, 366, 250, 256, TEAL, 5, 1),
        T("gLabel", 272, 478, "重力", 17, GOLD, 0, "start", "mono"),
        T("nLabel", 272, 256, "支持力", 17, TEAL, 0, "start", "mono"),
        T("net", 250, 505, "合力 = 0 · 书不动", 18, GOLD, 0),
        L("tableR", 560, 430, 910, 430, "rgba(255,255,255,.24)", 3, 0),
        C("apple", 735, 366, 38, "rgba(111,211,199,.10)", TEAL, 2, 0),
        T("appleLabel", 735, 366, "苹果", 18, TEAL, 0),
        A("action", 735, 404, 735, 484, GOLD, 4, 1),
        A("reaction", 735, 404, 735, 324, TEAL, 4, 1),
        T("aLabel", 758, 482, "苹果压桌", 16, GOLD, 0, "start", "mono"),
        T("rLabel", 758, 326, "桌撑苹果", 16, TEAL, 0, "start", "mono"),
        T("different", 735, 512, "作用在不同物体 · 不能抵消", 17, TEAL, 0),
    ]
    timeline = [
        E("divider", "opacity", 0, 600, 0, 1),
        ES(["labelLeft", "labelRight"], "opacity", 350, 500, 0, 1, 100),
        E("tableL", "opacity", 700, 500, 0, 1),
        E("book", "opacity", 900, 500, 0, 1),
        E("gravity", "dash", 1100, 700, 0, 1),
        E("normal", "dash", 1100, 700, 0, 1),
        ES(["gLabel", "nLabel"], "opacity", 1400, 450, 0, 1, 100),
        E("net", "opacity", 1950, 450, 0, 1),
        E("tableR", "opacity", 2350, 500, 0, 1),
        E("apple", "opacity", 2550, 550, 0, 1),
        E("action", "dash", 2900, 650, 0, 1),
        E("reaction", "dash", 2900, 650, 0, 1),
        ES(["aLabel", "rLabel"], "opacity", 3150, 450, 0, 1, 100),
        E("different", "opacity", 3900, 500, 0, 1),
    ]
    beats = [
        B(0, "01 · 先问", "两个力等大反向，就一定能抵消吗？"),
        B(1100, "02 · 同一物体", "书受重力和支持力；它们都落在书上，合力为零。"),
        B(2400, "03 · 不同物体", "苹果压桌，桌撑苹果；两个力分别落在两个物体上。"),
        B(3600, "04 · 不能抵消", "异体的一对力，不能谈“抵消”。"),
        B(4550, "05 · 定格", "先看力落在谁身上，再谈大小方向。"),
    ]
    return {
        "id": "s2", "act": "导入", "title": "等大反向，就完了吗",
        "mold": "teach-demo", "layout": "motion",
        "variant": {
            "kind": "motion-split", "split": True,
            "heading": "等大反向，就完了吗",
            "stageTitle": "同体，谈平衡；异体，谈作用与反作用",
            "lead": "左边两个力落在书上；右边两个力分别落在苹果和桌面上。",
            "stage": {"w": 1000, "h": 560},
            "duration": 5800,
            "actors": actors, "timeline": timeline, "beats": beats,
            "freeze": {"at": 4700, "kicker": "FREEZE · 同体 / 异体",
                       "formula": "同体：合力为零；异体：不能抵消",
                       "position": "center", "compact": True,
                       "takeaway": "先问这两个力落在哪个物体上，再谈等大反向。"},
            "staticNote": "静态投影固定展示同体平衡与异体作用反作用两帧。",
            "caption": "同一物体上的力，才谈平衡；不同物体之间，才叫作用与反作用。",
        },
        "steps": [{"id": "s2-open", "atoms": [{"type": "anim.teach", "target": "motion-stage"}],
                   "interaction": {"type": "continue", "go": "s3:s3-open"}}],
        "onEnd": "s3:s3-open",
    }


def newton_s5(scene):
    actors = [
        L("track", 170, 432, 830, 432, "rgba(255,255,255,.14)", 2),
        R("blockA", 240, 240, 180, 150, "rgba(242,198,109,.10)", "rgba(242,198,109,.65)", 1, 12, 2),
        R("blockB", 580, 240, 180, 150, "rgba(111,211,199,.09)", "rgba(111,211,199,.65)", 1, 12, 2),
        T("labelA", 330, 315, "A", 46, GOLD, 1, weight=600),
        T("labelB", 670, 315, "B", 46, TEAL, 1, weight=600),
        A("forceAB", 430, 292, 555, 292, GOLD, 5, 1),
        A("forceBA", 570, 360, 445, 360, TEAL, 5, 1),
        T("labelAB", 492, 258, "A 对 B", 18, GOLD, 0, font="mono"),
        T("labelBA", 508, 398, "B 对 A", 18, TEAL, 0, font="mono"),
        T("equal", 500, 326, "等大 · 反向", 20, MUTED, 0, font="mono"),
        T("massA", 330, 222, "A · 质量小", 15, GOLD, 0, font="mono"),
        T("massB", 670, 222, "B · 质量大", 15, TEAL, 0, font="mono"),
        R("sensorPanel", 395, 150, 210, 68, "rgba(255,255,255,.04)", "rgba(255,255,255,.18)", 0, 8, 1.2),
        T("sensorKicker", 500, 172, "FORCE SENSOR", 10, GOLD, 0, font="mono"),
        T("sensorValue", 500, 200, "F = 12 N  ·  F = 12 N", 18, INK, 0, font="mono"),
        A("accA", 420, 430, 300, 430, GOLD, 4, 1),
        A("accB", 600, 430, 720, 430, TEAL, 2.4, 1),
        T("accLabelA", 300, 408, "a_A 大", 15, GOLD, 0, font="mono"),
        T("accLabelB", 716, 408, "a_B 小", 15, TEAL, 0, font="mono"),
        T("badge", 500, 492, "等大、反向、同时、异体", 24, GOLD, 0),
        T("subBadge", 500, 524, "效果看质量：a = F / m", 17, MUTED, 0),
    ]
    timeline = [
        E("labelA", "opacity", 0, 500, 0, 1),
        E("labelB", "opacity", 120, 500, 0, 1),
        E("forceAB", "dash", 0, 800, 0, 1),
        E("labelAB", "opacity", 350, 400, 0, 1),
        ES(["massA", "massB"], "opacity", 200, 500, 0, 1, 100),
        E("forceBA", "dash", 850, 800, 0, 1),
        E("labelBA", "opacity", 1150, 400, 0, 1),
        E("equal", "opacity", 1650, 400, 0, 1),
        E("sensorPanel", "opacity", 1750, 450, 0, 1),
        E("sensorKicker", "opacity", 1850, 400, 0, 1),
        E("sensorValue", "opacity", 1950, 450, 0, 1),
        E("accA", "dash", 2750, 600, 0, 1),
        E("accB", "dash", 2750, 600, 0, 1),
        ES(["accLabelA", "accLabelB"], "opacity", 3000, 450, 0, 1, 100),
        E("badge", "opacity", 3300, 450, 0, 1),
        E("subBadge", "opacity", 3550, 450, 0, 1),
    ]
    beats = [
        B(0, "01 · A 撞 B", "A 车撞上 B 车，A 对 B 的力向右。"),
        B(900, "02 · B 回撞", "同一瞬间，B 对 A 的力向左。"),
        B(1650, "03 · 一样大", "两个力等大、反向，但分别落在两辆车上。"),
        B(2500, "04 · 各归各", "各在各的车上，不能相加抵消。"),
        B(3150, "05 · 效果不同", "力仍然等大；质量小的 A，加速度更大。"),
        B(4300, "06 · 定格", "等大、反向、同时、异体；效果看质量。"),
    ]
    scene["variant"] = {
        "kind": "motion",
        "heading": "两辆车一撞，力到底落在谁身上",
        "stageTitle": "两车相撞：把两个力画在各自的车身上",
        "lead": "盯住受力物体：A 推 B，B 同时推 A。",
        "beats": beats,
        "stage": {"w": 1000, "h": 560},
        "actors": actors,
        "timeline": timeline,
        "duration": 5400,
        "freeze": {"at": 4500, "kicker": "FREEZE · 碰撞之后",
                   "formula": "F_A对B = F_B对A；a = F / m",
                   "position": "center",
                   "takeaway": "等大不等于效果相同；质量不同，加速度不同。"},
        "staticNote": "静态投影固定展示动画终帧；交互版可重播、暂停、快进，不依赖外部动画库。",
        "caption": "等大、反向、同时、异体；效果由质量决定。",
    }
    return scene


def pyth_s7():
    # 1) 面积重排
    area_actors = [
        {"id": "frame", "type": "path", "d": "M80,60 L500,60 L500,480 L80,480 Z",
         "fill": "none", "stroke": "rgba(242,198,109,.75)", "strokeWidth": 2, "opacity": 0},
        P("t1", "80,60 250,60 80,230", "rgba(35,64,111,.72)", BLUE, 0, 1.3, [165, 145]),
        P("t2", "250,60 500,60 500,270", "rgba(13,26,51,.8)", BLUE, 0, 1.3, [375, 165]),
        P("t3", "500,270 500,480 310,480", "rgba(35,64,111,.72)", BLUE, 0, 1.3, [405, 375]),
        P("t4", "80,230 310,480 80,480", "rgba(13,26,51,.8)", BLUE, 0, 1.3, [195, 355]),
        P("inner", "250,60 500,270 310,480 80,230", "rgba(242,198,109,.10)", GOLD, 0, 2),
        T("aTop", 165, 44, "a", 18, MUTED, 0),
        T("bTop", 375, 44, "b", 18, MUTED, 0),
        T("aLeft", 62, 380, "a", 18, MUTED, 0),
        T("bLeft", 62, 160, "b", 18, MUTED, 0),
        T("cLabel", 390, 135, "c", 22, GOLD, 0),
        T("cSq", 280, 270, "c²", 26, GOLD, 0),
        T("f1", 585, 130, "S = (a+b)²", 22, INK, 0, "start", "mono"),
        T("f2", 585, 182, "− 4 × ½ab", 22, INK, 0, "start", "mono"),
        T("f3", 585, 258, "= c²", 24, INK, 0, "start", "mono"),
        T("f4", 585, 350, "a² + b² = c²", 30, GOLD, 0, "start", "mono", 600),
    ]
    area_timeline = [
        E("frame", "opacity", 0, 650, 0, 1),
        ES(["t1", "t2", "t3", "t4"], "opacity", 450, 500, 0, 1, 110),
        ES(["t1", "t2", "t3", "t4"], "scale", 450, 500, 0.95, 1, 110),
        ES(["aTop", "bTop", "aLeft", "bLeft"], "opacity", 1050, 400, 0, 1, 100),
        E("cLabel", "opacity", 1300, 400, 0, 1),
        E("inner", "opacity", 1750, 650, 0, 1),
        E("cSq", "opacity", 2000, 450, 0, 1),
        # 四个三角形向外搬走，中间剩下 c²
        E("t1", "tx", 2500, 650, 0, -100), E("t1", "ty", 2500, 650, 0, -80),
        E("t2", "tx", 2500, 650, 0, 100), E("t2", "ty", 2500, 650, 0, -80),
        E("t3", "tx", 2500, 650, 0, 100), E("t3", "ty", 2500, 650, 0, 80),
        E("t4", "tx", 2500, 650, 0, -100), E("t4", "ty", 2500, 650, 0, 80),
        ES(["t1", "t2", "t3", "t4"], "opacity", 3000, 450, 1, 0.10, 80),
        E("f1", "opacity", 2850, 400, 0, 1),
        E("f2", "opacity", 3000, 400, 0, 1),
        E("f3", "opacity", 3150, 400, 0, 1),
        E("f4", "opacity", 3500, 450, 0, 1),
    ]
    area_beats = [
        B(0, "01 · 大正方形", "外框边长是 a+b。"),
        B(1150, "02 · 四个三角形", "四个全等直角三角形落进四角。"),
        B(2500, "03 · 搬走", "四个三角形向外搬走，中间露出 c²。"),
        B(3600, "04 · 定格", "外框面积减四块三角形，等于 c²。"),
    ]
    area = mode("area", "面积", "面积重排", "四个三角形搬走，剩下 c²。",
                "把 4 个全等直角三角形塞进边长 a+b 的大正方形。",
                area_actors, area_timeline, area_beats, 4700,
                {"at": 4200, "kicker": "FREEZE · 面积", "formula": "c² = (a+b)² − 4×½ab = a² + b²",
                 "takeaway": "同一块面积，换一种数法，就得到勾股定理。"},
                "面积不是背出来的", "四个三角形搬走，中间剩下 c²。")

    # 2) 相似
    A0 = (90, 450); B0 = (560, 450); C0 = (90, 120); H0 = (245.5, 229.1)
    similar_actors = [
        {"id": "tri", "type": "path", "d": "M90,390 L560,390 L90,60 Z", "fill": "none",
         "stroke": "rgba(236,248,246,.82)", "strokeWidth": 2, "opacity": 0},
        P("sub1", "90,390 560,390 245.5,169.1", "rgba(111,211,199,.13)", TEAL, 0, 1.4, [298, 316]),
        P("sub2", "90,390 90,60 245.5,169.1", "rgba(242,198,109,.13)", GOLD, 0, 1.4, [141, 206]),
        L("alt", 90, 390, 245.5, 169.1, "rgba(242,198,109,.8)", 2, 0, "5 5"),
        T("A", 76, 410, "A", 16, MUTED, 0), T("B", 574, 410, "B", 16, MUTED, 0),
        T("C", 76, 40, "C", 16, MUTED, 0), T("H", 250, 154, "H", 16, GOLD, 0),
        T("aL", 325, 410, "a", 18, MUTED, 0), T("bL", 66, 225, "b", 18, MUTED, 0),
        T("cL", 345, 240, "c", 20, GOLD, 0), T("hL", 172, 296, "h", 16, GOLD, 0),
        T("r1", 585, 150, "b² = c · AH", 20, GOLD, 0, "start", "mono"),
        T("r2", 585, 205, "a² = c · BH", 20, TEAL, 0, "start", "mono"),
        T("r3", 585, 300, "a² + b² = c²", 30, GOLD, 0, "start", "mono", 600),
    ]
    similar_timeline = [
        E("tri", "dash", 0, 1000, 0, 1),
        ES(["A", "B", "C"], "opacity", 500, 400, 0, 1, 80),
        E("alt", "dash", 1100, 700, 0, 1),
        E("H", "opacity", 1600, 400, 0, 1),
        ES(["sub1", "sub2"], "opacity", 1900, 600, 0, 1, 150),
        ES(["aL", "bL", "cL", "hL"], "opacity", 2100, 400, 0, 1, 90),
        E("sub1", "tx", 2800, 600, 0, 28), E("sub1", "ty", 2800, 600, 0, 12),
        E("sub2", "tx", 2800, 600, 0, -28), E("sub2", "ty", 2800, 600, 0, -12),
        E("r1", "opacity", 3300, 400, 0, 1),
        E("r2", "opacity", 3450, 400, 0, 1),
        E("r3", "opacity", 3900, 450, 0, 1),
    ]
    similar_beats = [
        B(0, "01 · 画三角形", "先画一个直角三角形，c 是斜边。"),
        B(1150, "02 · 作高", "从直角顶点向斜边作高 h。"),
        B(2000, "03 · 两个小三角形", "两个小三角形都与原三角形相似。"),
        B(3400, "04 · 定格", "把两条比例式相加，得到 a²+b²=c²。"),
    ]
    similar = mode("similar", "相似", "相似三角形", "作高，分成两个相似小三角形。",
                   "先找直角，再找公共角；对应边成比例。",
                   similar_actors, similar_timeline, similar_beats, 4600,
                   {"at": 4150, "kicker": "FREEZE · 相似", "formula": "b² = c·AH，a² = c·BH",
                    "takeaway": "两个小三角形都与原三角形相似；两式相加就是 c²。"},
                   "同一个直角，拆成两个相似", "高把斜边分成两段，比例式相加。")

    # 3) 梯形
    trap_actors = [
        {"id": "trap", "type": "path", "d": "M100,340 L620,340 L380,120 L100,120 Z", "fill": "none",
         "stroke": "rgba(236,248,246,.82)", "strokeWidth": 2, "opacity": 0},
        P("tr1", "100,340 620,340 100,120", "rgba(242,198,109,.12)", GOLD, 0, 1.5, [300, 230]),
        P("tr2", "100,120 380,120 620,340", "rgba(111,211,199,.12)", TEAL, 0, 1.5, [366, 226]),
        L("diag", 100, 120, 620, 340, "rgba(242,198,109,.65)", 1.5, 0, "5 5"),
        T("ta", 310, 364, "a + b", 18, MUTED, 0),
        T("tb", 74, 230, "b", 18, MUTED, 0),
        T("tc", 330, 230, "c", 20, GOLD, 0),
        T("t1", 585, 145, "½(a+b)²", 22, GOLD, 0, "start", "mono"),
        T("t2", 585, 200, "= 2×½ab + ½c²", 20, INK, 0, "start", "mono"),
        T("t3", 585, 295, "a² + b² = c²", 30, GOLD, 0, "start", "mono", 600),
    ]
    trap_timeline = [
        E("trap", "dash", 0, 1000, 0, 1),
        ES(["tr1", "tr2"], "opacity", 700, 600, 0, 1, 150),
        E("diag", "dash", 1500, 700, 0, 1),
        ES(["ta", "tb", "tc"], "opacity", 1700, 400, 0, 1, 100),
        E("tr2", "rotate", 2500, 800, 0, 0),
        E("t1", "opacity", 2600, 450, 0, 1),
        E("t2", "opacity", 2900, 450, 0, 1),
        E("t3", "opacity", 3600, 450, 0, 1),
    ]
    trap_beats = [
        B(0, "01 · 拼梯形", "两个全等直角三角形，拼成一个直角梯形。"),
        B(1500, "02 · 两种面积", "梯形面积可以按 ½(a+b)² 算，也可以拆成两个三角形加一个 c² 三角形。"),
        B(2800, "03 · 相等", "两次算的是同一块面积，所以两式相等。"),
        B(3700, "04 · 定格", "化简就得到 a²+b²=c²。"),
    ]
    trapezoid = mode("trapezoid", "梯形", "总统证法", "两个三角形拼梯形，算两次面积。",
                     "两次算的是同一块梯形；平行边是 a 和 b，高是 a+b。",
                     trap_actors, trap_timeline, trap_beats, 4300,
                     {"at": 3900, "kicker": "FREEZE · 梯形", "formula": "½(a+b)² = 2×½ab + ½c²",
                      "takeaway": "同一块梯形，两种面积算法；化简得 a²+b²=c²。"},
                     "同一块面积，算两次", "梯形面积 = 两个三角形 + 中间 c²。")

    # 4) 拼图
    diss_actors = [
        {"id": "outer", "type": "path", "d": "M100,60 L460,60 L460,420 L100,420 Z", "fill": "none",
         "stroke": "rgba(242,198,109,.7)", "strokeWidth": 2, "opacity": 0},
        P("d1", "100,60 460,60 280,200", "rgba(242,198,109,.12)", GOLD, 0, 1.4, [280, 107]),
        P("d2", "460,60 460,420 320,260", "rgba(111,211,199,.12)", TEAL, 0, 1.4, [413, 247]),
        P("d3", "460,420 100,420 240,280", "rgba(242,198,109,.12)", GOLD, 0, 1.4, [267, 373]),
        P("d4", "100,420 100,60 200,220", "rgba(111,211,199,.12)", TEAL, 0, 1.4, [133, 233]),
        P("din", "280,200 320,260 240,280 200,220", "rgba(242,198,109,.09)", GOLD, 0, 1.8),
        T("dc", 280, 250, "c²", 24, GOLD, 0),
        T("da", 280, 48, "a + b", 17, MUTED, 0),
        T("dr1", 585, 145, "c² = 4×½ab + (b−a)²", 19, GOLD, 0, "start", "mono"),
        T("dr2", 585, 245, "a² + b² = c²", 30, GOLD, 0, "start", "mono", 600),
    ]
    diss_timeline = [
        E("outer", "dash", 0, 700, 0, 1),
        ES(["d1", "d2", "d3", "d4"], "opacity", 500, 500, 0, 1, 110),
        ES(["d1", "d2", "d3", "d4"], "scale", 500, 500, 0.94, 1, 110),
        E("din", "opacity", 1700, 600, 0, 1),
        E("dc", "opacity", 2000, 400, 0, 1),
        E("da", "opacity", 2200, 400, 0, 1),
        E("dr1", "opacity", 3000, 400, 0, 1),
        E("dr2", "opacity", 3600, 450, 0, 1),
    ]
    diss_beats = [
        B(0, "01 · 两个正方形", "a² 和 b² 两个小正方形，拆成四块三角形和一块小正方形。"),
        B(1700, "02 · 中间小正方形", "中间小正方形的边长是 b−a。"),
        B(2600, "03 · 重排", "四块三角形和小正方形重新拼成 c²。"),
        B(3700, "04 · 定格", "剪拼前后面积不变，所以 a²+b²=c²。"),
    ]
    dissection = mode("dissection", "拼图", "拼图法", "剪开两个正方形，重排成 c²。",
                      "剪拼前后只换位置，面积不变；中间小正方形边长是 b−a。",
                      diss_actors, diss_timeline, diss_beats, 4400,
                      {"at": 3950, "kicker": "FREEZE · 拼图", "formula": "c² = 4×½ab + (b−a)²",
                       "takeaway": "剪拼只换位置，面积不变；化简得 a²+b²=c²。"},
                      "剪开，重排，面积不变", "四块三角形加中间小正方形，拼成 c²。")

    return {
        "id": "s7", "act": "讲解", "title": "同一块面积，四条路都能走到",
        "mold": "teach-demo", "layout": "motion",
        "variant": {
            "kind": "proof", "heading": "同一块面积，四条路都能走到",
            "stageTitle": "四段证明，一张公式",
            "lead": "点一张卡，换一条证明路；每段停下来，都落到 a²+b²=c²。",
            "modes": [area, similar, trapezoid, dissection],
            "staticNote": "静态投影固定展示“面积重排”的终帧；交互版可切换四段证明。",
            "caption": "四条路，不是四个结论；它们最后都走到同一张公式。",
        },
        "steps": [{"id": "s7-open", "atoms": [{"type": "anim.teach", "target": "motion-stage"}],
                   "interaction": {"type": "continue", "go": "s8:s8-open"}}],
        "onEnd": "s8:s8-open",
    }


def quad_s7():
    return {
        "id": "s7", "act": "讲解", "title": "a、b、c，三只手各管什么",
        "mold": "sim", "layout": "sim",
        "variant": {
            "kind": "sim", "kernel": "math.quadratic-grapher", "lab": "one-at-a-time",
            "heading": "a、b、c，三只手各管什么",
            "stageTitle": "锁住两个字母，只放一只手",
            "lead": "先只动 a，再只动 b，再只动 c；每换一只手，先猜图像会怎么变。",
            "params": {"a": 1, "b": 0, "c": 0, "showGrid": True},
            "predict": "一次只动一个字母；另外两个锁住，才知道是谁在改变图像。",
            "staticNote": "静态投影固定展示 a>0、a<0、Δ<0 三种图像；交互版一次只解锁一个字母。",
            "caption": "a 管开口，b 管对称轴，c 管 y 轴截距；一次只动一个。",
        },
        "steps": [{"id": "s7-open", "atoms": [],
                   "interaction": {"type": "continue", "go": "s8:s8-open"}}],
        "onEnd": "s8:s8-open",
    }


def main():
    newton_path = S / "m12_newton_long.ir.json"
    pyth_path = S / "m12_pythagoras_long.ir.json"
    quad_path = S / "m12_quadratic_long.ir.json"

    nd = json.loads(newton_path.read_text(encoding="utf-8"))
    for i, sc in enumerate(nd["scenes"]):
        if sc["id"] == "s2":
            nd["scenes"][i] = newton_s2()
        elif sc["id"] == "s5":
            nd["scenes"][i] = newton_s5(sc)
    newton_path.write_text(json.dumps(nd, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    pd = json.loads(pyth_path.read_text(encoding="utf-8"))
    for i, sc in enumerate(pd["scenes"]):
        if sc["id"] == "s7":
            pd["scenes"][i] = pyth_s7()
    pyth_path.write_text(json.dumps(pd, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    qd = json.loads(quad_path.read_text(encoding="utf-8"))
    for i, sc in enumerate(qd["scenes"]):
        if sc["id"] == "s7":
            qd["scenes"][i] = quad_s7()
    quad_path.write_text(json.dumps(qd, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("patched: newton s2/s5, pythagoras s7, quadratic s7")


if __name__ == "__main__":
    main()
