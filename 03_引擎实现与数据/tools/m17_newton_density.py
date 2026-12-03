#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M17.0 牛顿长课动画密度：s4/s7/s8/s9/s10/s11/s13/s15/s17。

原则：一页只做一件事；动画先发生，freeze 后命名。
"""
from __future__ import annotations
import json
from pathlib import Path

from m17_density_ir import freeze, set_motion as _set_motion
from m17_flagship_ir import T, L, P, A, C, R, E, ES, B, GOLD, TEAL, INK, MUTED, BLUE

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "samples" / "m12"
RED = "#F18A8A"


def PATH(id, d, stroke=TEAL, width=2, opacity=0, dash=None, fill="none"):
    a = {"id": id, "type": "path", "d": d, "fill": fill, "stroke": stroke,
         "strokeWidth": width, "opacity": opacity}
    if dash:
        a["strokeDasharray"] = dash
    return a


def ensure_dash_opacity(actors, timeline):
    """dash 只改 strokeDashoffset，不改组透明度；base=0 的 actor 必须补一次 opacity。"""
    byid = {a["id"]: a for a in actors if a.get("id")}
    extra = []
    seen = set()
    for ev in list(timeline):
        if ev.get("prop") != "dash":
            continue
        targets = ev.get("targets") or [ev.get("target")]
        for tid in targets:
            a = byid.get(tid)
            if not a or a.get("opacity", 1) != 0 or tid in seen:
                continue
            seen.add(tid)
            extra.append(E(tid, "opacity", ev.get("at", 0), min(320, ev.get("dur", 400)), 0, 1))
    timeline.extend(extra)


def set_motion(sc, heading, stage_title, lead, actors, timeline, beats,
               duration, fz, caption, static_note=None):
    ensure_dash_opacity(actors, timeline)
    return _set_motion(sc, heading, stage_title, lead, actors, timeline, beats,
                       duration, fz, caption, static_note)


def set_split(sc, heading, stage_title, lead, actors, timeline, beats, duration, fz, caption, static_note=None):
    ensure_dash_opacity(actors, timeline)
    sid = sc["id"]
    sc["layout"] = "motion"
    sc["mold"] = "teach-demo"
    sc["variant"] = {
        "kind": "motion-split", "split": True,
        "heading": heading, "stageTitle": stage_title, "lead": lead,
        "beats": beats, "stage": {"w": 1000, "h": 560},
        "actors": actors, "timeline": timeline, "duration": duration,
        "freeze": fz,
        "staticNote": static_note or "静态投影固定展示左右对照终帧；交互版可重播。",
        "caption": caption,
    }
    sc["steps"] = [{"id": sid + "-open", "atoms": [{"type": "anim.teach", "target": "motion-stage"}],
                    "interaction": {"type": "continue", "go": (sc.get("steps") or [{}])[0].get("interaction", {}).get("go", "done")}}]
    return sc


def newton_s4(sc):
    actors = [
        # ① 同力，不同效果
        T("h1", 220, 128, "① 同力，不同效果", 19, GOLD, 0, "middle", "serif", 600),
        R("light", 120, 235, 72, 48, "rgba(242,198,109,.08)", GOLD, 1, 8, 1.6),
        T("ml", 156, 264, "2 kg", 16, GOLD, 0, "middle", "mono"),
        R("heavy", 232, 225, 116, 68, "rgba(255,255,255,.05)", MUTED, 1, 8, 1.4),
        T("mh", 290, 264, "20 kg", 16, MUTED, 0, "middle", "mono"),
        A("f1", 120, 200, 190, 200, GOLD, 3.4, 0),
        A("f2", 232, 200, 302, 200, MUTED, 3.4, 0),
        T("f1l", 155, 182, "1 N", 14, GOLD, 0, "middle", "mono"),
        T("f2l", 267, 182, "1 N", 14, MUTED, 0, "middle", "mono"),
        T("a1", 210, 306, "a 大", 15, GOLD, 0, "middle", "mono"),
        T("a2", 312, 306, "a 小", 15, MUTED, 0, "middle", "mono"),
        # ② 同时，不分先后
        T("h2", 500, 128, "② 同时，不分先后", 19, TEAL, 0, "middle", "serif", 600),
        C("ca", 438, 258, 24, "rgba(111,211,199,.10)", TEAL, 1.8, 0),
        C("cb", 562, 258, 24, "rgba(242,198,109,.08)", GOLD, 1.8, 0),
        T("la", 438, 264, "A", 18, TEAL, 0, "middle", "mono"),
        T("lb", 562, 264, "B", 18, GOLD, 0, "middle", "mono"),
        A("ab", 466, 258, 534, 258, GOLD, 3.2, 0),
        A("ba", 534, 290, 466, 290, TEAL, 3.2, 0),
        T("t0", 500, 205, "t = 0.00 s", 18, INK, 0, "middle", "mono"),
        T("same", 500, 330, "同时出现", 16, TEAL, 0, "middle"),
        # ③ 异体，不能抵消
        T("h3", 790, 128, "③ 异体，不能抵消", 19, RED, 0, "middle", "serif", 600),
        C("xa", 720, 258, 24, "rgba(242,198,109,.08)", GOLD, 1.8, 0),
        C("xb", 860, 258, 24, "rgba(111,211,199,.08)", TEAL, 1.8, 0),
        T("xa_l", 720, 264, "A", 18, GOLD, 0, "middle", "mono"),
        T("xb_l", 860, 264, "B", 18, TEAL, 0, "middle", "mono"),
        A("xab", 748, 258, 828, 258, GOLD, 3.2, 0),
        A("xba", 828, 290, 748, 290, TEAL, 3.2, 0),
        T("sum", 790, 340, "ΣF = 0 ？", 17, RED, 0, "middle", "mono"),
        L("sumline", 730, 356, 850, 356, RED, 3, 0),
        T("no", 790, 388, "✕ 不在同一物体，不能相加", 16, RED, 0, "middle"),
    ]
    timeline = [
        ES(["h1", "light", "heavy"], "opacity", 0, 500, 0, 1, 80),
        ES(["ml", "mh"], "opacity", 300, 350, 0, 1, 60),
        ES(["f1", "f2"], "dash", 500, 500, 0, 1, 40),
        ES(["f1l", "f2l"], "opacity", 700, 350, 0, 1, 60),
        E("light", "tx", 1100, 500, 0, 48, "out"),
        E("heavy", "tx", 1100, 500, 0, 8, "out"),
        ES(["a1", "a2"], "opacity", 1350, 350, 0, 1, 80),
        # ②
        ES(["h2", "ca", "cb"], "opacity", 1750, 450, 0, 1, 80),
        ES(["la", "lb"], "opacity", 1900, 350, 0, 1, 60),
        ES(["ab", "ba"], "dash", 2050, 450, 0, 1, 30),
        E("t0", "opacity", 2200, 350, 0, 1),
        E("same", "opacity", 2500, 350, 0, 1),
        # ③
        ES(["h3", "xa", "xb"], "opacity", 2850, 450, 0, 1, 80),
        ES(["xa_l", "xb_l"], "opacity", 3000, 350, 0, 1, 60),
        ES(["xab", "xba"], "dash", 3150, 450, 0, 1, 30),
        ES(["sum", "sumline"], "opacity", 3520, 350, 0, 1, 60),
        E("no", "opacity", 3900, 400, 0, 1),
    ]
    beats = [
        B(0, "01 · 同力，不同效果", "两个 1 N 的力，分别推 2 kg 与 20 kg；加速度不同。"),
        B(1750, "02 · 同时，不分先后", "A 对 B、B 对 A 在同一时刻出现，没有先后。"),
        B(2850, "03 · 异体，不能抵消", "两个力不在同一物体上，不能相加为零。"),
        B(4300, "04 · 定格", "三个坑：效果、时间、物体；先分物体再判断。"),
    ]
    set_motion(sc, "三个容易信的误会", "同力不同效果；同时不分先后；异体不能抵消",
               "三个词各有一个坑；每个坑先用一眼动画拆开，再把结论钉住。",
               actors, timeline, beats, 5200,
               freeze("同力≠同效果；同时≠先后；异体≠可抵消",
                      "判断一对力，先问“几个物体”，再看大小、方向、时间。", 4600),
               "三个误会，其实都栽在同一句话：没有先分物体。")
    return sc


def newton_s7(sc):
    actors = [
        T("hw", 235, 128, "人推墙 / 墙推人", 18, GOLD, 0, "middle"),
        R("wall", 340, 205, 18, 180, "rgba(255,255,255,.06)", MUTED, 1, 1.5, 1.4),
        C("person", 235, 292, 24, "rgba(242,198,109,.08)", GOLD, 1.8, 1),
        L("personBody", 235, 316, 235, 390, GOLD, 4, 1),
        A("pushWall", 260, 286, 334, 286, GOLD, 3.4, 0),
        A("wallPush", 334, 330, 260, 330, TEAL, 3.4, 0),
        T("wallL", 297, 268, "人推墙 →", 13, GOLD, 0, "middle", "mono"),
        T("wallR", 297, 356, "← 墙推人", 13, TEAL, 0, "middle", "mono"),
        T("hw2", 505, 128, "桨划水 / 水推桨", 18, TEAL, 0, "middle"),
        P("boat", "430,360 545,360 520,392 455,392", "rgba(111,211,199,.08)", TEAL, 1, 1.6),
        L("water", 415, 405, 600, 405, "rgba(143,169,232,.45)", 2, 1, "6 7"),
        L("paddle", 505, 320, 470, 380, GOLD, 4, 1),
        A("pushWater", 500, 378, 435, 378, GOLD, 3.2, 0),
        A("waterPush", 470, 410, 535, 410, TEAL, 3.2, 0),
        T("waterL", 420, 315, "桨推水 ←", 13, GOLD, 0, "middle", "mono"),
        T("waterR", 505, 430, "→ 水推桨", 13, TEAL, 0, "middle", "mono"),
        T("hw3", 790, 128, "火箭喷气 / 燃气推箭", 18, BLUE, 0, "middle"),
        P("rocket", "770,190 810,190 818,230 782,230", "rgba(143,169,232,.10)", BLUE, 1, 1.6),
        P("nose", "770,190 810,190 790,160", "rgba(143,169,232,.14)", BLUE, 1, 1.4),
        P("flame", "778,230 802,230 790,300", "rgba(242,198,109,.18)", GOLD, 1, 1.2),
        A("gasDown", 790, 300, 790, 370, GOLD, 3.2, 0),
        A("rocketUp", 835, 250, 835, 175, TEAL, 3.2, 0),
        T("gasL", 760, 382, "燃气向下", 13, GOLD, 0, "middle", "mono"),
        T("rocketL", 890, 180, "火箭向上", 13, TEAL, 0, "middle", "mono"),
        T("vac", 790, 420, "不需要空气", 14, MUTED, 0, "middle"),
    ]
    timeline = [
        ES(["hw", "wall", "person", "personBody"], "opacity", 0, 450, 0, 1, 60),
        ES(["pushWall", "wallPush"], "dash", 450, 500, 0, 1, 120),
        ES(["wallL", "wallR"], "opacity", 800, 400, 0, 1, 80),
        E("wall", "tx", 1100, 400, 0, 6, "out"),
        # water
        ES(["hw2", "boat", "water", "paddle"], "opacity", 1650, 450, 0, 1, 60),
        ES(["pushWater", "waterPush"], "dash", 2050, 500, 0, 1, 80),
        ES(["waterL", "waterR"], "opacity", 2400, 400, 0, 1, 80),
        E("boat", "tx", 2700, 500, 0, 22, "out"),
        # rocket
        ES(["hw3", "rocket", "nose", "flame"], "opacity", 3200, 450, 0, 1, 60),
        ES(["gasDown", "rocketUp"], "dash", 3550, 500, 0, 1, 80),
        ES(["gasL", "rocketL", "vac"], "opacity", 3850, 400, 0, 1, 80),
        E("rocket", "ty", 4150, 500, 0, -26, "out"),
        E("nose", "ty", 4150, 500, 0, -26, "out"),
        E("flame", "ty", 4150, 500, 0, -26, "out"),
    ]
    beats = [
        B(0, "01 · 人推墙", "人给墙一个向右的力；墙同时给人一个向左的力。"),
        B(1650, "02 · 桨划水", "桨把水向后推；水把桨向前推，船才前进。"),
        B(3200, "03 · 火箭喷气", "火箭把燃气向下喷；燃气把火箭向上推。"),
        B(4400, "04 · 定格", "三个现场，三对力；都作用在不同物体上。"),
    ]
    set_motion(sc, "墙、水、燃气：三对力，三种现场", "每一处，都先发生一对“你推我、我推你”",
               "不背场景，只盯“谁对谁”；墙、水、燃气都只是介质。",
               actors, timeline, beats, 5400,
               freeze("F人墙=−F墙人；F桨水=−F水桨\nF箭气=−F气箭",
                      "三对力都成对出现，作用在不同物体，不能抵消。", 4700),
               "现场换了，句式没换：A 对 B，B 对 A。")
    return sc


def newton_s8(sc):
    ellBook = "M370,350 A130,92 0 0 1 630,350 A130,92 0 0 1 370,350"
    ellTable = "M250,420 A250,135 0 0 1 750,420 A250,135 0 0 1 250,420"
    actors = [
        L("tableTop", 300, 392, 700, 392, MUTED, 3, 1),
        L("leg1", 340, 392, 340, 470, MUTED, 2, 1),
        L("leg2", 660, 392, 660, 470, MUTED, 2, 1),
        R("book", 430, 310, 160, 82, "rgba(242,198,109,.08)", GOLD, 1, 8, 1.8),
        T("bookT", 510, 356, "书", 24, GOLD, 0, "middle", "serif"),
        PATH("circleBook", ellBook, GOLD, 2, 0, "8 7"),
        A("grav", 510, 310, 510, 455, GOLD, 3.4, 0),
        A("support", 510, 392, 510, 300, TEAL, 3.4, 0),
        T("gl", 548, 388, "G", 16, GOLD, 0, "start", "mono"),
        T("nl", 548, 326, "N", 16, TEAL, 0, "start", "mono"),
        T("bookBal", 510, 510, "书：G 与 N 同体、等大反向 → 平衡", 16, GOLD, 0, "middle"),
        PATH("circleTable", ellTable, TEAL, 2, 0, "8 7"),
        A("press", 560, 392, 560, 470, RED, 3.4, 0),
        T("fl", 590, 430, "F", 16, RED, 0, "start", "mono"),
        T("tableL", 510, 535, "桌面：只受书给的压力 F", 15, TEAL, 0, "middle"),
        T("pair", 820, 260, "N 与 F", 18, RED, 0, "middle", "mono"),
        T("pairN", 820, 288, "异体 · 成对", 15, RED, 0, "middle"),
    ]
    timeline = [
        ES(["tableTop", "leg1", "leg2", "book"], "opacity", 0, 450, 0, 1, 60),
        E("bookT", "opacity", 350, 350, 0, 1),
        E("circleBook", "dash", 600, 700, 0, 1),
        ES(["grav", "support"], "dash", 1000, 500, 0, 1, 80),
        ES(["gl", "nl"], "opacity", 1250, 350, 0, 1, 80),
        E("bookBal", "opacity", 1600, 450, 0, 1),
        E("circleTable", "dash", 2100, 800, 0, 1),
        E("press", "dash", 2450, 500, 0, 1),
        E("fl", "opacity", 2600, 350, 0, 1),
        E("tableL", "opacity", 2900, 450, 0, 1),
        ES(["pair", "pairN"], "opacity", 3400, 400, 0, 1, 100),
    ]
    beats = [
        B(0, "01 · 先圈书", "把书单独圈出来；G 与 N 都作用在书上。"),
        B(1000, "02 · 同体才谈平衡", "同一物体上的两个力，才可以比较是否平衡。"),
        B(2100, "03 · 再圈桌面", "桌面只受书给的压力 F；N 与 F 分属两个物体。"),
        B(3400, "04 · 定格", "同体谈平衡，异体谈成对；两套账不能混。"),
    ]
    set_motion(sc, "受力分析，先把物体圈出来", "圈书，再圈桌面；两套账分开算",
               "先把研究对象圈出来；不然“平衡”和“反作用”一定会混。",
               actors, timeline, beats, 4400,
               freeze("同体：G 与 N 平衡；异体：N 与 F 成对",
                      "先圈物体，再写“谁对谁”；不要把所有箭头塞进一张图。", 3900),
               "受力分析的第一步不是画箭头，是圈物体。")
    return sc


def newton_s9(sc):
    actors = [
        R("table", 300, 338, 400, 16, "rgba(255,255,255,.05)", MUTED, 1, 3, 1.4),
        L("leg1", 345, 354, 345, 440, MUTED, 2, 1),
        L("leg2", 655, 354, 655, 440, MUTED, 2, 1),
        C("apple", 500, 306, 32, "rgba(241,138,138,.16)", RED, 2.4, 0),
        L("stem", 500, 274, 510, 254, GOLD, 2.4, 0),
        P("leaf", "510,254 530,240 518,264", "rgba(111,211,199,.18)", TEAL, 0, 1.2),
        T("appleT", 500, 314, "苹果", 17, INK, 0, "middle"),
        A("grav", 470, 324, 470, 400, GOLD, 3.2, 0),
        A("normal", 530, 338, 530, 292, TEAL, 3.2, 0),
        T("gl", 440, 348, "G", 16, GOLD, 0, "middle", "mono"),
        T("nl", 560, 300, "N", 16, TEAL, 0, "middle", "mono"),
        L("bracket1", 420, 220, 420, 420, GOLD, 3, 0, "none"),
        T("b1", 392, 320, "同体·平衡", 14, GOLD, 0, "middle"),
        A("press", 500, 354, 500, 432, RED, 3.2, 0),
        T("fl", 525, 400, "F", 16, RED, 0, "start", "mono"),
        L("bracket2", 600, 260, 600, 445, TEAL, 3, 0, "none"),
        T("b2", 628, 350, "异体·成对", 14, TEAL, 0, "middle"),
        T("verdict", 500, 515, "G/N：平衡；F/N：作用与反作用", 17, INK, 0, "middle"),
    ]
    timeline = [
        ES(["table", "leg1", "leg2"], "opacity", 0, 400, 0, 1, 80),
        E("apple", "opacity", 250, 400, 0, 1),
        ES(["stem", "leaf"], "opacity", 400, 350, 0, 1, 60),
        E("appleT", "opacity", 500, 300, 0, 1),
        ES(["grav", "normal"], "dash", 700, 600, 0, 1, 80),
        ES(["gl", "nl"], "opacity", 1100, 400, 0, 1, 80),
        ES(["bracket1", "b1"], "opacity", 1500, 450, 0, 1, 100),
        E("press", "dash", 2100, 550, 0, 1),
        E("fl", "opacity", 2300, 350, 0, 1),
        ES(["bracket2", "b2"], "opacity", 2600, 450, 0, 1, 100),
        E("verdict", "opacity", 3300, 450, 0, 1),
    ]
    beats = [
        B(0, "01 · 苹果静止", "苹果在桌上静止；先把苹果作为研究对象。"),
        B(700, "02 · 一对平衡", "G 与 N 都作用在苹果上，等大反向——平衡力。"),
        B(2100, "03 · 一对成对", "苹果压桌面的 F 与桌面对苹果的 N，分属两个物体。"),
        B(3300, "04 · 定格", "两对力，两套账；不要把它们凑成一对。"),
    ]
    set_motion(sc, "苹果躺在桌上，哪两对力", "先看苹果，再看苹果与桌面",
               "同一张图里有两对力；先把研究对象分开，再判断。",
               actors, timeline, beats, 4000,
               freeze("G 与 N：同体平衡；F 与 N：异体成对",
                      "G 的施力者是地球，F 的受力者是桌面；先看谁施谁受。", 3500),
               "不是所有等大反向的力都成对；先看它们落在几个物体上。")
    return sc


def newton_s10(sc):
    actors = [
        C("A", 340, 330, 28, "rgba(242,198,109,.10)", GOLD, 2, 0),
        C("B", 660, 330, 28, "rgba(111,211,199,.10)", TEAL, 2, 0),
        T("At", 340, 337, "A", 19, GOLD, 0, "middle", "mono"),
        T("Bt", 660, 337, "B", 19, TEAL, 0, "middle", "mono"),
        A("ab", 374, 330, 626, 330, GOLD, 3.4, 0),
        A("ba", 626, 370, 374, 370, TEAL, 3.4, 0),
        T("lab1", 500, 310, "1 N", 16, GOLD, 0, "middle", "mono"),
        T("lab2", 500, 395, "1 N", 16, TEAL, 0, "middle", "mono"),
        # 四条件卡片
        R("c1", 70, 110, 190, 120, "rgba(242,198,109,.05)", GOLD, 0, 10, 1.2),
        T("k1", 165, 142, "① 等大", 17, GOLD, 0),
        L("b1", 110, 190, 220, 190, GOLD, 3, 0),
        T("s1", 165, 215, "1 N = 1 N", 14, MUTED, 0, "middle", "mono"),
        R("c2", 280, 110, 190, 120, "rgba(111,211,199,.04)", TEAL, 0, 10, 1.2),
        T("k2", 375, 142, "② 同时", 17, TEAL, 0),
        C("cl1", 345, 190, 18, "none", TEAL, 1.5, 0),
        C("cl2", 405, 190, 18, "none", TEAL, 1.5, 0),
        L("hand1", 345, 190, 345, 176, TEAL, 1.5, 0),
        L("hand2", 405, 190, 405, 176, TEAL, 1.5, 0),
        T("s2", 375, 215, "t = 0.00 s", 14, MUTED, 0, "middle", "mono"),
        R("c3", 490, 110, 190, 120, "rgba(143,169,232,.05)", BLUE, 0, 10, 1.2),
        T("k3", 585, 142, "③ 两个物体", 17, BLUE, 0),
        C("o1", 550, 192, 16, "none", GOLD, 1.5, 0),
        C("o2", 620, 192, 16, "none", TEAL, 1.5, 0),
        T("s3", 585, 215, "A 与 B 各受一个", 14, MUTED, 0, "middle"),
        R("c4", 700, 110, 220, 120, "rgba(241,138,138,.04)", RED, 0, 10, 1.2),
        T("k4", 810, 142, "④ 方向相反", 17, RED, 0),
        A("arr1", 750, 190, 820, 190, GOLD, 2.6, 0),
        A("arr2", 870, 190, 800, 190, TEAL, 2.6, 0),
        T("s4", 810, 215, "箭头对撞，但不抵消", 14, MUTED, 0, "middle"),
        T("score", 500, 480, "4 / 4", 22, TEAL, 0, "middle", "mono"),
        T("verdict", 500, 520, "缺一条，就不是一对作用力与反作用力。", 16, MUTED, 0, "middle"),
    ]
    timeline = [
        ES(["A", "B", "At", "Bt"], "opacity", 0, 400, 0, 1, 60),
        ES(["ab", "ba"], "dash", 350, 500, 0, 1, 60),
        ES(["lab1", "lab2"], "opacity", 600, 350, 0, 1, 80),
        ES(["c1", "k1", "b1", "s1"], "opacity", 900, 400, 0, 1, 80),
        ES(["c2", "k2", "cl1", "cl2", "hand1", "hand2", "s2"], "opacity", 1400, 400, 0, 1, 60),
        ES(["c3", "k3", "o1", "o2", "s3"], "opacity", 1850, 400, 0, 1, 60),
        ES(["c4", "k4", "arr1", "arr2", "s4"], "opacity", 2300, 400, 0, 1, 60),
        E("verdict", "opacity", 2800, 450, 0, 1),
        E("score", "opacity", 2900, 350, 0, 1),
    ]
    # 计数器文字更新不支持，改用四枚勾选点
    actors += [
        C("tick1", 150, 260, 8, "none", TEAL, 2, 0),
        C("tick2", 360, 260, 8, "none", TEAL, 2, 0),
        C("tick3", 570, 260, 8, "none", TEAL, 2, 0),
        C("tick4", 780, 260, 8, "none", TEAL, 2, 0),
        T("ck1", 150, 266, "✓", 16, TEAL, 0),
        T("ck2", 360, 266, "✓", 16, TEAL, 0),
        T("ck3", 570, 266, "✓", 16, TEAL, 0),
        T("ck4", 780, 266, "✓", 16, TEAL, 0),
    ]
    timeline += [
        E("ck1", "opacity", 1150, 250, 0, 1),
        E("ck2", "opacity", 1650, 250, 0, 1),
        E("ck3", "opacity", 2100, 250, 0, 1),
        E("ck4", "opacity", 2550, 250, 0, 1),
    ]
    beats = [
        B(0, "01 · 一对力", "A 对 B、B 对 A；先把这一对放上桌。"),
        B(900, "02 · 等大", "两力大小相等；1 N 对 1 N，差值为 0。"),
        B(1400, "03 · 同时", "两个力同时出现、同时变化；没有先后。"),
        B(1850, "04 · 两个物体", "两个力分别落在 A、B 上，不能塞进同一物体。"),
        B(2300, "05 · 反向", "方向相反；但异体，不能相加抵消。"),
    ]
    set_motion(sc, "一对力的四个硬条件", "四个条件，一条一条过关",
               "等大、同时、两个物体、方向相反；缺一条都不算。",
               actors, timeline, beats, 4200,
               freeze("等大 + 同时 + 异体 + 反向 = 一对作用力与反作用力",
                      "四个条件不是四个形容词，是四条检查线。", 3800),
               "判断成对，逐条打勾；少一条就退回重找。")
    return sc


def newton_s11(sc):
    actors = [
        L("ground", 100, 430, 900, 430, "rgba(255,255,255,.12)", 2, 1),
        C("ballA", 250, 360, 42, "rgba(242,198,109,.10)", GOLD, 2.2, 1),
        C("ballB", 750, 360, 42, "rgba(111,211,199,.10)", TEAL, 2.2, 1),
        T("ba", 250, 367, "A", 22, GOLD, 1, "middle", "mono"),
        T("bb", 750, 367, "B", 22, TEAL, 1, "middle", "mono"),
        A("fAB", 500, 320, 560, 320, GOLD, 3.2, 0),
        A("fBA", 560, 390, 500, 390, TEAL, 3.2, 0),
        T("fab_l", 530, 300, "A 对 B", 13, GOLD, 0, "middle"),
        T("fba_l", 530, 415, "B 对 A", 13, TEAL, 0, "middle"),
        # 时间轴
        L("axis", 120, 505, 880, 505, "rgba(255,255,255,.22)", 2, 1),
        *[C(f"dot{i}", x, 505, 6, "none", TEAL, 1.6, 1) for i, x in enumerate([150, 320, 490, 660, 830])],
        T("t1", 150, 535, "0.00", 12, MUTED, 1, "middle", "mono"),
        T("t2", 320, 535, "0.01", 12, MUTED, 1, "middle", "mono"),
        T("t3", 490, 535, "0.02", 12, MUTED, 1, "middle", "mono"),
        T("t4", 660, 535, "0.03", 12, MUTED, 1, "middle", "mono"),
        T("t5", 830, 535, "0.04", 12, MUTED, 1, "middle", "mono"),
        C("impact", 500, 360, 8, "rgba(255,255,255,.10)", MUTED, 1.4, 0),
        T("impactT", 500, 338, "接触点", 12, MUTED, 0, "middle"),
        T("zeroA", 400, 286, "0 N", 15, GOLD, 0, "middle", "mono"),
        T("zeroB", 600, 286, "0 N", 15, TEAL, 0, "middle", "mono"),
        T("finalCaption", 500, 145, "0.04 s：两力同时消失", 17, INK, 0, "middle"),
    ]
    timeline = [
        E("ballA", "cx", 0, 900, 250, 440, "inout"),
        E("ballB", "cx", 0, 900, 750, 560, "inout"),
        E("ba", "x", 0, 900, 250, 440, "inout"),
        E("bb", "x", 0, 900, 750, 560, "inout"),
        E("impact", "opacity", 950, 300, 0, 0.7),
        E("impactT", "opacity", 1100, 300, 0, 1),
    ]
    timeline += [
        ES(["fAB", "fBA"], "dash", 950, 400, 0, 1, 40),
        ES(["fab_l", "fba_l"], "opacity", 1100, 300, 0, 1, 80),
        E("dot1", "r", 1050, 200, 6, 10),
        E("dot2", "r", 1800, 200, 6, 10),
        E("dot3", "r", 2700, 200, 6, 10),
        E("dot4", "r", 3600, 200, 6, 10),
        E("finalCaption", "opacity", 3600, 350, 0, 1),
        ES(["zeroA", "zeroB"], "opacity", 3600, 300, 0, 1, 40),
        ES(["fAB", "fBA"], "opacity", 2300, 400, 1, 0.45, 40),
        ES(["fab_l", "fba_l"], "opacity", 2300, 300, 1, 0.45, 80),
        ES(["fAB", "fBA"], "opacity", 3600, 400, 0.45, 0, 40),
        ES(["fab_l", "fba_l"], "opacity", 3600, 300, 0.45, 0, 80),
        E("ballA", "cx", 3600, 600, 440, 400, "inout"),
        E("ballB", "cx", 3600, 600, 560, 600, "inout"),
        E("ba", "x", 3600, 600, 440, 400, "inout"),
        E("bb", "x", 3600, 600, 560, 600, "inout"),
    ]
    beats = [
        B(0, "01 · 接触前", "两球各自运动，还没有相互作用。"),
        B(1000, "02 · 开始接触", "A 对 B、B 对 A 同时出现。"),
        B(1800, "03 · 形变最大", "两个力同时达到最大。"),
        B(2700, "04 · 开始分离", "两个力同时减小。"),
        B(3600, "05 · 完全分离", "两个力同时消失，没有谁先谁后。"),
    ]
    set_motion(sc, "碰撞的五个瞬间", "五个瞬间，两个力同生同灭",
               "盯住时间轴：两个力什么时候一起出现、一起变化、一起消失。",
               actors, timeline, beats, 5200,
               freeze("A 对 B 与 B 对 A：同时出现、同时消失",
                      "碰撞只有 0.04 秒，但两个力没有一帧是单独的。", 4700),
               "时间轴上的五个点，证明的是“同时”，不是“先后”。")
    return sc


def newton_s13(sc):
    actors = [
        T("h1", 230, 185, "走路", 18, GOLD, 0),
        L("ground", 110, 390, 350, 390, MUTED, 2, 1),
        C("walker", 220, 310, 22, "rgba(242,198,109,.08)", GOLD, 1.8, 0),
        L("body1", 220, 332, 220, 375, GOLD, 4, 0),
        L("leg1", 220, 375, 188, 390, GOLD, 3, 0),
        L("leg2", 220, 375, 248, 390, GOLD, 3, 0),
        A("footBack", 188, 390, 135, 390, GOLD, 3, 0),
        A("bodyFwd", 240, 320, 315, 320, TEAL, 3, 0),
        T("l1", 190, 430, "脚向后蹬地 → 地向前推人", 13, MUTED, 0, "middle"),
        T("h2", 500, 185, "游泳", 18, TEAL, 0),
        L("water", 380, 395, 620, 395, "rgba(143,169,232,.38)", 2, 1, "6 7"),
        C("swimmer", 480, 310, 22, "rgba(111,211,199,.08)", TEAL, 1.8, 0),
        L("body2", 480, 332, 535, 360, TEAL, 4, 0),
        A("handBack", 470, 360, 410, 360, GOLD, 3, 0),
        A("bodyFwd2", 520, 300, 595, 300, TEAL, 3, 0),
        T("l2", 500, 430, "手向后划水 → 水向前推人", 13, MUTED, 0, "middle"),
        T("h3", 700, 185, "火箭点火", 18, BLUE, 0, "middle"),
        P("rocket", "770,210 810,210 818,250 782,250", "rgba(143,169,232,.10)", BLUE, 1, 1.6),
        P("nose", "770,210 810,210 790,180", "rgba(143,169,232,.14)", BLUE, 1, 1.4),
        P("flame", "778,250 802,250 790,315", "rgba(242,198,109,.18)", GOLD, 1, 1.2),
        A("gasDown", 790, 315, 790, 380, GOLD, 3, 0),
        A("rocketUp", 835, 260, 835, 190, TEAL, 3, 0),
        T("l3", 790, 430, "燃气向下 → 燃气向上推火箭", 13, MUTED, 0, "middle"),
    ]
    timeline = [
        ES(["h1", "ground", "walker", "body1", "leg1", "leg2"], "opacity", 0, 450, 0, 1, 60),
        ES(["footBack", "bodyFwd"], "dash", 500, 450, 0, 1, 60),
        E("l1", "opacity", 850, 400, 0, 1),
        E("walker", "tx", 950, 500, 0, 32, "out"),
        E("body1", "tx", 950, 500, 0, 32, "out"),
        E("leg1", "tx", 950, 500, 0, 32, "out"),
        E("leg2", "tx", 950, 500, 0, 32, "out"),
        # 游泳
        ES(["h2", "water", "swimmer", "body2"], "opacity", 1500, 450, 0, 1, 60),
        ES(["handBack", "bodyFwd2"], "dash", 1950, 450, 0, 1, 60),
        E("l2", "opacity", 2300, 400, 0, 1),
        E("swimmer", "tx", 2500, 500, 0, 26, "out"),
        E("body2", "tx", 2500, 500, 0, 26, "out"),
        # 火箭
        ES(["h3", "rocket", "nose", "flame"], "opacity", 3000, 450, 0, 1, 60),
        ES(["gasDown", "rocketUp"], "dash", 3400, 450, 0, 1, 60),
        E("l3", "opacity", 3700, 400, 0, 1),
        E("rocket", "ty", 4000, 500, 0, -34, "out"),
        E("nose", "ty", 4000, 500, 0, -34, "out"),
        E("flame", "ty", 4000, 500, 0, -34, "out"),
        E("gasDown", "ty", 4000, 500, 0, -34, "out"),
    ]
    beats = [
        B(0, "01 · 走路", "脚对地往后蹬；地对脚往前推，人前进。"),
        B(1500, "02 · 游泳", "手对水往后划；水对手往前推，人前进。"),
        B(3000, "03 · 点火", "火箭对燃气往下喷；燃气对火箭往上推。"),
        B(4200, "04 · 定格", "三个动作，三个反作用力；都不是“自己推自己”。"),
    ]
    set_motion(sc, "走路、游泳、点火：反作用力在哪", "脚蹬地、手划水、气喷出；反作用力推人/船/箭",
               "先找“谁被推出去”，再找“谁被反推回来”。",
               actors, timeline, beats, 5200,
               freeze("脚→地，地→人；手→水，水→人；箭→气，气→箭",
                      "反作用力不是空气的专利；喷出的燃气同样能推火箭。", 4600),
               "人往前走，靠的是地面/水/燃气给的反作用力。")
    return sc


def newton_s15(sc):
    actors = [
        L("divider", 500, 70, 500, 500, "rgba(255,255,255,.16)", 2, 0, "7 9"),
        T("lh", 250, 185, "错：两个力塞进同一物体", 18, RED, 0),
        R("oneBox", 170, 250, 160, 90, "rgba(255,255,255,.05)", MUTED, 1, 8, 1.4),
        T("oneLabel", 250, 300, "一个物体", 16, MUTED, 0, "middle"),
        A("wrong1", 150, 270, 245, 270, GOLD, 3.2, 0),
        A("wrong2", 350, 320, 255, 320, TEAL, 3.2, 0),
        T("sum0", 250, 390, "ΣF = 0？", 18, RED, 0, "middle", "mono"),
        L("strike", 195, 405, 305, 405, RED, 3, 0),
        T("xnote", 250, 445, "✕ 异体，不能相加", 15, RED, 0, "middle"),
        T("rh", 750, 185, "对：两个力分属两个物体", 18, TEAL, 0),
        R("boxA", 620, 250, 120, 90, "rgba(242,198,109,.06)", GOLD, 1, 8, 1.6),
        R("boxB", 820, 250, 120, 90, "rgba(111,211,199,.06)", TEAL, 1, 8, 1.6),
        T("labA", 680, 300, "A", 20, GOLD, 0, "middle", "mono"),
        T("labB", 880, 300, "B", 20, TEAL, 0, "middle", "mono"),
        A("rightAB", 740, 275, 820, 275, GOLD, 3.2, 0),
        A("rightBA", 820, 325, 740, 325, TEAL, 3.2, 0),
        T("noteA", 680, 380, "A 受 B 的力", 14, GOLD, 0, "middle"),
        T("noteB", 880, 380, "B 受 A 的力", 14, TEAL, 0, "middle"),
        T("verdict", 750, 445, "分开画，两个物体各自加速", 15, TEAL, 0, "middle"),
    ]
    timeline = [
        ES(["lh", "oneBox", "oneLabel"], "opacity", 0, 450, 0, 1, 60),
        ES(["wrong1", "wrong2"], "dash", 450, 500, 0, 1, 60),
        ES(["sum0", "strike"], "opacity", 900, 400, 0, 1, 80),
        E("xnote", "opacity", 1250, 400, 0, 1),
        # 右
        ES(["rh", "boxA", "boxB"], "opacity", 1700, 450, 0, 1, 60),
        ES(["labA", "labB"], "opacity", 1850, 350, 0, 1, 60),
        ES(["rightAB", "rightBA"], "dash", 2000, 500, 0, 1, 60),
        ES(["noteA", "noteB"], "opacity", 2350, 400, 0, 1, 80),
        E("boxA", "tx", 2750, 500, 0, -34, "out"),
        E("boxB", "tx", 2750, 500, 0, 34, "out"),
        E("labA", "tx", 2750, 500, 0, -34, "out"),
        E("labB", "tx", 2750, 500, 0, 34, "out"),
        E("verdict", "opacity", 3200, 450, 0, 1),
    ]
    beats = [
        B(0, "01 · 错法", "把 A 对 B、B 对 A 都画在同一个物体上，再求合力。"),
        B(900, "02 · 结果", "两个力被强行相加为零；但这不是平衡，是偷换物体。"),
        B(1700, "03 · 正法", "A 受 B 的力，B 受 A 的力；分属两个物体，各自加速。"),
        B(3000, "04 · 定格", "先分物体，再谈抵消；同体才求合力。"),
    ]
    set_split(sc, "背对了，为什么还是用错", "错在把两个物体，算成一个物体",
              "定义背得再熟，一对力塞进同一个物体，就全错。",
              actors, timeline, beats, 4200,
              freeze("同一物体：才求合力；不同物体：只谈成对",
                     "先把 A、B 分开画；再谈谁加速、谁不动。", 3600),
              "错不在公式，在研究对象。")
    return sc


def newton_s17(sc):
    actors = [
        R("chamber", 240, 120, 520, 360, "rgba(255,255,255,.02)", "rgba(255,255,255,.16)", 1, 14, 1.2),
        T("vac", 500, 100, "真空舱 · 没有空气", 16, MUTED, 0, "middle"),
        C("star1", 300, 175, 2, "none", MUTED, 1, 0.8),
        C("star2", 720, 190, 2, "none", MUTED, 1, 0.8),
        C("star3", 340, 410, 2, "none", MUTED, 1, 0.8),
        P("rocket", "470,215 530,215 542,280 458,280", "rgba(143,169,232,.12)", BLUE, 1, 1.8),
        P("nose", "470,215 530,215 500,175", "rgba(143,169,232,.16)", BLUE, 1, 1.4),
        T("rocketT", 500, 255, "火箭", 15, INK, 0, "middle"),
        P("flame", "478,280 522,280 500,370", "rgba(242,198,109,.20)", GOLD, 1, 1.4),
        A("gasDown", 500, 370, 500, 445, GOLD, 3.4, 0),
        A("rocketUp", 560, 290, 560, 200, TEAL, 3.4, 0),
        T("gasL", 420, 432, "燃气向下", 14, GOLD, 0, "middle"),
        T("upL", 610, 215, "火箭向上", 14, TEAL, 0, "middle"),
        T("airX", 690, 330, "✕ 没有空气可推", 14, RED, 0, "middle"),
        T("formula", 500, 500, "F箭气 = −F气箭", 16, INK, 0, "middle", "mono"),
    ]
    timeline = [
        ES(["chamber", "vac", "star1", "star2", "star3"], "opacity", 0, 450, 0, 1, 60),
        ES(["rocket", "nose", "rocketT"], "opacity", 500, 450, 0, 1, 60),
        E("flame", "opacity", 1100, 400, 0, 1),
        ES(["gasDown", "rocketUp"], "dash", 1400, 500, 0, 1, 60),
        ES(["gasL", "upL"], "opacity", 1800, 350, 0, 1, 80),
        E("airX", "opacity", 2200, 400, 0, 1),
        E("rocket", "ty", 2600, 600, 0, -42, "out"),
        E("nose", "ty", 2600, 600, 0, -42, "out"),
        E("flame", "ty", 2600, 600, 0, -42, "out"),
        E("rocketT", "ty", 2600, 600, 0, -42, "out"),
        E("gasDown", "ty", 2600, 600, 0, -42, "out"),
        E("formula", "opacity", 3300, 450, 0, 1),
    ]
    beats = [
        B(0, "01 · 真空舱", "抽走空气；没有空气可推。"),
        B(1400, "02 · 喷气", "火箭对燃气施加向下的力；燃气对火箭施加向上的力。"),
        B(2200, "03 · 不靠空气", "火箭推的是自己喷出的燃气，不是外面的空气。"),
        B(3300, "04 · 定格", "真空里也能飞：动量守恒，反作用力仍然成立。"),
    ]
    set_motion(sc, "真空里没有空气，火箭推什么", "抽走空气，火箭仍然向上",
               "没有空气可推，不等于没有东西可推；喷出的燃气就是那个“东西”。",
               actors, timeline, beats, 4200,
               freeze("F箭气 = −F气箭：火箭推燃气，燃气推火箭",
                      "不需要空气；需要的是把燃气喷出去。", 3800),
               "真空不是“没有力”，只是“没有空气”。")
    return sc


def main():
    p = S / "m12_newton_long.ir.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    sc = {s["id"]: s for s in d["scenes"]}
    for fn in (newton_s4, newton_s7, newton_s8, newton_s9, newton_s10,
               newton_s11, newton_s13, newton_s15, newton_s17):
        fn(sc[fn.__name__.split("_")[-1]])
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("patched newton:", ", ".join(fn.__name__ for fn in (newton_s4, newton_s7, newton_s8, newton_s9, newton_s10, newton_s11, newton_s13, newton_s15, newton_s17)))


if __name__ == "__main__":
    main()
