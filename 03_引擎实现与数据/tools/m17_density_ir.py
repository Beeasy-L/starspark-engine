#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M17.0 动画密度：把三门长课的讲解页改成“动画先行、定格后置”。

只替换明确列出的页；页序、meta、steps 的 go 链不动。
几何与物理口径先按各页现有文案，不新增依赖。
"""
from __future__ import annotations
import json
from pathlib import Path

from m17_flagship_ir import T, L, P, A, C, R, E, ES, B, GOLD, TEAL, INK, MUTED, BLUE

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "samples" / "m12"


def freeze(formula, takeaway, at=3900, position="center"):
    return {"at": at, "kicker": "FREEZE · 定格", "formula": formula,
            "takeaway": takeaway, "position": position, "compact": True}


def set_motion(scene, heading, stage_title, lead, actors, timeline, beats,
               duration, fz, caption, static_note=None):
    sid = scene["id"]
    scene["layout"] = "motion"
    scene["mold"] = "teach-demo"
    scene["variant"] = {
        "kind": "motion",
        "heading": heading,
        "stageTitle": stage_title,
        "lead": lead,
        "beats": beats,
        "stage": {"w": 1000, "h": 560},
        "actors": actors,
        "timeline": timeline,
        "duration": duration,
        "freeze": fz,
        "staticNote": static_note or "静态投影固定展示动画终帧；交互版可重播、暂停、快进。",
        "caption": caption,
    }
    scene["steps"] = [{"id": sid + "-open", "atoms": [{"type": "anim.teach", "target": "motion-stage"}],
                       "interaction": {"type": "continue", "go": (scene.get("steps") or [{}])[0].get("interaction", {}).get("go", "done")}}]
    return scene


def pyth_s2(sc):
    knots = []
    n = 0
    for i in range(4):  # AB, 4 units
        knots.append(C(f"k{n}", 200 + i * 90, 460, 5, "rgba(242,198,109,.18)", GOLD, 1.4, 0)); n += 1
    for i in range(1, 4):  # AC, 3 units
        knots.append(C(f"k{n}", 200, 460 - i * 90, 5, "rgba(242,198,109,.18)", GOLD, 1.4, 0)); n += 1
    for i in range(1, 6):  # BC, 5 units
        knots.append(C(f"k{n}", 560 - i * 72, 460 - i * 54, 5, "rgba(242,198,109,.18)", GOLD, 1.4, 0)); n += 1
    actors = [
        P("tri", "200,460 560,460 200,190", "rgba(242,198,109,.06)", "rgba(242,198,109,.22)", 0, 1.4),
        L("ropeAB", 200, 460, 560, 460, GOLD, 7, 1),
        L("ropeAC", 200, 460, 200, 190, GOLD, 7, 1),
        L("ropeBC", 560, 460, 200, 190, TEAL, 7, 1),
        *knots,
        R("rightMark", 200, 438, 22, 22, "rgba(111,211,199,.08)", TEAL, 0, 2, 1.4),
        T("rightLabel", 244, 444, "直角", 16, TEAL, 0, "start", "mono"),
        T("lenA", 380, 490, "4", 26, GOLD, 0, weight=600),
        T("lenB", 172, 326, "3", 26, GOLD, 0, weight=600),
        T("lenC", 438, 285, "5", 26, TEAL, 0, weight=600),
        T("nameA", 130, 470, "A", 18, MUTED, 0, "start", "mono"),
        T("nameB", 572, 470, "B", 18, MUTED, 0, "start", "mono"),
        T("nameC", 184, 172, "C", 18, MUTED, 0, "start", "mono"),
        T("wrongLabel", 760, 205, "3-4-6：折不出直角", 16, "#F18A8A", 0),
        L("wrongA", 700, 460, 900, 460, "#F18A8A", 4, 1),
        L("wrongB", 700, 460, 630, 330, "#F18A8A", 4, 1),
        L("wrongC", 900, 460, 630, 330, "#F18A8A", 4, 1),
        T("wrongMark", 760, 500, "✕ 不是直角三角形", 15, "#F18A8A", 0),
    ]
    timeline = [
        E("tri", "opacity", 0, 700, 0, .8),
        E("ropeAB", "dash", 100, 900, 0, 1),
        E("ropeAC", "dash", 1000, 800, 0, 1),
        E("ropeBC", "dash", 1800, 1100, 0, 1),
        ES([k["id"] for k in knots], "opacity", 300, 500, 0, 1, 60),
        E("rightMark", "opacity", 2600, 500, 0, 1),
        E("rightLabel", "opacity", 2750, 450, 0, 1),
        ES(["lenA", "lenB", "lenC"], "opacity", 3000, 450, 0, 1, 120),
        ES(["nameA", "nameB", "nameC"], "opacity", 3000, 450, 0, 1, 80),
        E("wrongLabel", "opacity", 3400, 450, 0, 1),
        ES(["wrongA", "wrongB", "wrongC"], "dash", 3550, 700, 0, 1, 80),
        E("wrongMark", "opacity", 4200, 450, 0, 1),
    ]
    beats = [
        B(0, "01 · 12 个结", "一根绳，等距打 12 个结。"),
        B(1000, "02 · 折 3-4-5", "按 3、4、5 拉紧，最长边对面出现直角。"),
        B(3400, "03 · 换成 3-4-6", "同样 12 个结，三角形变扁，直角消失。"),
        B(4600, "04 · 定格", "不是 3-4-5 神奇，是边长关系决定直角。"),
    ]
    set_motion(sc, "没有直角尺，古人怎么盖房子", "12 个结，先折出一个直角",
               "先看绳子怎么把 3、4、5 变成直角；再看 3-4-6 为什么不行。",
               actors, timeline, beats, 5400,
               freeze("3² + 4² = 5²", "直角在最长边对面；边长关系决定角。"),
               "12 个结不是口诀，是一把可以折的直角尺。")
    return sc


def pyth_s8(sc):
    actors = [
        P("t1", "160,470 360,470 160,320", "rgba(242,198,109,.07)", GOLD, 0, 1.6),
        T("l1a", 260, 494, "3", 18, GOLD, 0, "middle", "mono"),
        T("l1b", 138, 396, "4", 18, GOLD, 0, "middle", "mono"),
        T("l1c", 276, 382, "5", 18, TEAL, 0, "middle", "mono"),
        T("s1", 260, 530, "9 + 16 = 25", 20, INK, 0, "middle", "mono"),
        T("cap1", 260, 180, "3-4-5", 22, GOLD, 0),
        P("t2", "560,470 960,470 560,170", "rgba(111,211,199,.07)", TEAL, 0, 1.6, [560, 470]),
        T("l2a", 760, 494, "6", 18, GOLD, 0, "middle", "mono"),
        T("l2b", 538, 326, "8", 18, GOLD, 0, "middle", "mono"),
        T("l2c", 780, 300, "10", 18, TEAL, 0, "middle", "mono"),
        T("s2", 760, 530, "36 + 64 = 100", 20, INK, 0, "middle", "mono"),
        T("cap2", 760, 140, "6-8-10", 22, TEAL, 0),
        T("note", 760, 205, "每条边 ×2", 16, MUTED, 0, "middle", "mono"),
    ]
    timeline = [
        E("t1", "opacity", 0, 650, 0, 1),
        ES(["l1a", "l1b", "l1c"], "opacity", 500, 450, 0, 1, 100),
        E("s1", "opacity", 900, 450, 0, 1),
        E("cap1", "opacity", 1050, 400, 0, 1),
        E("t2", "opacity", 1500, 500, 0, 1),
        E("t2", "scale", 1500, 900, .45, 1, "out"),
        ES(["l2a", "l2b", "l2c"], "opacity", 1800, 450, 0, 1, 100),
        E("s2", "opacity", 2200, 450, 0, 1),
        E("cap2", "opacity", 2300, 400, 0, 1),
        E("note", "opacity", 2600, 400, 0, 1),
    ]
    beats = [
        B(0, "01 · 最小整数组", "3、4、5，面积 9、16、25。"),
        B(1400, "02 · 整体放大", "每条边乘 2，得到 6、8、10。"),
        B(2200, "03 · 面积乘 4", "36 + 64 = 100；平方和关系不变。"),
    ]
    set_motion(sc, "3、4、5 之外，还有哪些整数组", "整体放大，关系不变",
               "先看 3-4-5，再把每条边乘 2；面积会跟着变成 4 倍。",
               actors, timeline, beats, 4200,
               freeze("边长 ×2  →  面积 ×4", "勾股数可以整体放大；关系不变，数据不是证明。"),
               "3-4-5 是一条种子，6-8-10 是它按比例长出来的。")
    return sc


def pyth_s9(sc):
    actors = [
        P("tri", "200,470 500,470 200,70", "rgba(242,198,109,.06)", GOLD, 0, 1.6),
        T("a", 350, 496, "6", 24, GOLD, 0, "middle", "mono"),
        T("b", 168, 270, "8", 24, GOLD, 0, "middle", "mono"),
        T("c", 390, 260, "10", 24, TEAL, 0, "middle", "mono"),
        R("sqA", 85, 470, 115, 70, "rgba(242,198,109,.08)", GOLD, 0, 7, 1.2),
        T("sqAt", 142, 505, "6² = 36", 16, GOLD, 0, "middle", "mono"),
        R("sqB", 318, 120, 160, 80, "rgba(242,198,109,.08)", GOLD, 0, 7, 1.2),
        T("sqBt", 398, 160, "8² = 64", 16, GOLD, 0, "middle", "mono"),
        T("sum", 350, 545, "36 + 64 = 100", 22, INK, 0, "middle", "mono"),
        T("root", 700, 300, "c = √100 = 10", 26, TEAL, 0, "middle", "mono"),
        T("why", 700, 345, "先平方，再相加，最后开方", 15, MUTED, 0, "middle", "mono"),
    ]
    timeline = [
        E("tri", "opacity", 0, 700, 0, 1),
        ES(["a", "b", "c"], "opacity", 400, 500, 0, 1, 120),
        E("sqA", "opacity", 900, 500, 0, 1), E("sqAt", "opacity", 1000, 450, 0, 1),
        E("sqB", "opacity", 1500, 500, 0, 1), E("sqBt", "opacity", 1600, 450, 0, 1),
        E("sum", "opacity", 2200, 500, 0, 1),
        E("root", "opacity", 2800, 500, 0, 1),
        E("why", "opacity", 3000, 450, 0, 1),
    ]
    beats = [
        B(0, "01 · 认边", "两条直角边 6 和 8，斜边是 c。"),
        B(900, "02 · 平方", "两条直角边各自长成一块面积：36 和 64。"),
        B(2200, "03 · 相加", "两块面积相加，得到斜边正方形 100。"),
        B(2800, "04 · 开方", "面积 100，边长就是 10。"),
    ]
    set_motion(sc, "已知两条直角边，斜边怎么求", "平方、相加、开方",
               "不是背公式，是看两块面积怎么拼成第三块。",
               actors, timeline, beats, 4800,
               freeze("c = √(6² + 8²) = 10", "先平方，再相加，最后开方；长度取正根。"),
               "6-8-10 的答案，是面积拼出来的，不是猜出来的。")
    return sc


def pyth_s10(sc):
    actors = [
        P("tri", "200,470 500,470 200,70", "rgba(111,211,199,.06)", TEAL, 0, 1.6),
        T("c", 390, 250, "c = 15", 22, TEAL, 0, "middle", "mono"),
        T("a", 350, 496, "a = 9", 20, GOLD, 0, "middle", "mono"),
        T("b", 160, 270, "b = ?", 22, GOLD, 0, "middle", "mono"),
        R("sqC", 480, 100, 150, 72, "rgba(111,211,199,.08)", TEAL, 0, 7, 1.2),
        T("sqCt", 555, 136, "c² = 225", 16, TEAL, 0, "middle", "mono"),
        R("sqA", 80, 470, 110, 64, "rgba(242,198,109,.08)", GOLD, 0, 7, 1.2),
        T("sqAt", 135, 502, "a² = 81", 15, GOLD, 0, "middle", "mono"),
        T("minus", 300, 330, "225 − 81 = 144", 20, INK, 0, "middle", "mono"),
        T("ans", 300, 390, "b = √144 = 12", 26, GOLD, 0, "middle", "mono"),
    ]
    timeline = [
        E("tri", "opacity", 0, 650, 0, 1),
        ES(["c", "a"], "opacity", 400, 500, 0, 1, 100),
        E("sqC", "opacity", 900, 500, 0, 1), E("sqCt", "opacity", 1000, 450, 0, 1),
        E("sqA", "opacity", 1500, 500, 0, 1), E("sqAt", "opacity", 1600, 450, 0, 1),
        E("minus", "opacity", 2100, 500, 0, 1),
        E("b", "opacity", 2600, 450, 0, 1),
        E("ans", "opacity", 3000, 500, 0, 1),
    ]
    beats = [
        B(0, "01 · 已知斜边", "斜边 15，一条直角边 9，另一条未知。"),
        B(900, "02 · 先减", "从斜边正方形 225 里，减去已知的 81。"),
        B(2100, "03 · 剩下", "剩下 144，正好是未知边的正方形。"),
        B(3000, "04 · 开方", "144 的边长是 12。"),
    ]
    set_motion(sc, "数字翻倍，方法还灵吗", "已知斜边，先减再开方",
               "这次不是相加，是从大正方形里减掉已知的一块。",
               actors, timeline, beats, 4700,
               freeze("b = √(15² − 9²) = 12", "已知斜边求直角边，用减；先认已知、未知。"),
               "9-12-15 是 3-4-5 放大 3 倍；方法仍然是面积。")
    return sc


def pyth_s11(sc):
    actors = [
        P("tri", "200,460 560,460 200,180", "rgba(255,255,255,.03)", MUTED, 0, 1.4),
        L("legA", 200, 460, 560, 460, GOLD, 6, 1),
        L("legB", 200, 460, 200, 180, GOLD, 6, 1),
        L("hyp", 560, 460, 200, 180, TEAL, 8, 1),
        R("ra", 200, 438, 22, 22, "transparent", TEAL, 0, 2, 1.4),
        T("raT", 246, 444, "直角在这里", 16, TEAL, 0, "start", "mono"),
        T("hypT", 440, 280, "斜边", 18, TEAL, 0, "start", "mono"),
        T("wrong", 430, 348, "✕ 把斜边当直角边", 16, "#F18A8A", 0, "start", "mono"),
        T("right", 430, 392, "✓ 直角对面才是斜边", 16, TEAL, 0, "start", "mono"),
        T("rule", 500, 520, "先找直角，再认斜边。", 20, GOLD, 0, "middle", "mono"),
    ]
    timeline = [
        E("tri", "opacity", 0, 650, 0, 1),
        E("legA", "dash", 200, 700, 0, 1), E("legB", "dash", 200, 700, 0, 1),
        E("ra", "opacity", 900, 500, 0, 1), E("raT", "opacity", 1000, 400, 0, 1),
        E("hyp", "dash", 1500, 800, 0, 1), E("hypT", "opacity", 2100, 400, 0, 1),
        E("wrong", "opacity", 2400, 400, 0, 1),
        E("right", "opacity", 2800, 450, 0, 1),
        E("rule", "opacity", 3300, 450, 0, 1),
    ]
    beats = [
        B(0, "01 · 先找角", "三条边里，先找那个直角。"),
        B(900, "02 · 直角对面", "直角的对面，才是斜边。"),
        B(2300, "03 · 错法", "把斜边当直角边，公式第一步就错。"),
        B(3000, "04 · 定格", "先找直角，再认斜边，最后才动笔。"),
    ]
    set_motion(sc, "找直角、认斜边、再动笔", "直角对面，才是斜边",
               "先不写公式，先用眼睛找出直角和它对面的那条边。",
               actors, timeline, beats, 4100,
               freeze("直角对面 = 斜边 c", "斜边最长；认错边，后面全错。"),
               "勾股题的第一步不是算，是认边。")
    return sc


def pyth_s13(sc):
    actors = [
        T("g1", 200, 160, "3-4-5", 20, GOLD, 0),
        P("t1", "120,430 260,430 120,325", "rgba(242,198,109,.06)", GOLD, 0, 1.4),
        T("n1", 190, 465, "9 + 16 = 25", 18, INK, 0, "middle", "mono"),
        T("g2", 500, 160, "6-8-10", 20, TEAL, 0),
        P("t2", "420,430 620,430 420,295", "rgba(111,211,199,.06)", TEAL, 0, 1.4),
        T("n2", 520, 465, "36 + 64 = 100", 18, INK, 0, "middle", "mono"),
        T("g3", 800, 160, "5-12-13", 20, BLUE, 0),
        P("t3", "720,430 860,430 720,290", "rgba(143,169,232,.08)", BLUE, 0, 1.4),
        T("n3", 790, 465, "25 + 144 = 169", 18, INK, 0, "middle", "mono"),
        T("verdict", 500, 520, "三组都成立；但数据只能支持，不能代替证明。", 19, GOLD, 0, "middle", "mono"),
    ]
    timeline = [
        E("g1", "opacity", 0, 450, 0, 1), E("t1", "opacity", 100, 500, 0, 1), E("n1", "opacity", 500, 450, 0, 1),
        E("g2", "opacity", 900, 450, 0, 1), E("t2", "opacity", 1000, 500, 0, 1), E("n2", "opacity", 1400, 450, 0, 1),
        E("g3", "opacity", 1800, 450, 0, 1), E("t3", "opacity", 1900, 500, 0, 1), E("n3", "opacity", 2300, 450, 0, 1),
        E("verdict", "opacity", 3000, 500, 0, 1),
    ]
    beats = [
        B(0, "01 · 最小组", "3-4-5：9 + 16 = 25。"),
        B(900, "02 · 放大 2 倍", "6-8-10：36 + 64 = 100。"),
        B(1800, "03 · 换一组", "5-12-13：25 + 144 = 169。"),
        B(3000, "04 · 定格", "三组都成立；数据支持关系，但证明要靠面积。"),
    ]
    set_motion(sc, "三组数据，摆在同一张桌上", "三组数，同一个关系",
               "逐组点亮三块面积；先看数，再回到面积证明。",
               actors, timeline, beats, 3900,
               freeze("a² + b² = c²", "三组数据都落回同一个平方和；数据不是证明。"),
               "数据给你信心，面积给你理由。")
    return sc


def pyth_s17(sc):
    actors = [
        T("badT", 250, 155, "任意三角形硬套", 18, "#F18A8A", 0),
        P("badTri", "100,430 340,430 170,250", "rgba(241,138,138,.06)", "#F18A8A", 0, 1.4),
        T("badEq", 220, 485, "a² + b² = c²  ✕", 18, "#F18A8A", 0, "middle", "mono"),
        T("goodT", 750, 155, "先确认直角", 18, TEAL, 0),
        P("goodTri", "620,430 880,430 620,260", "rgba(111,211,199,.06)", TEAL, 0, 1.4),
        R("goodRa", 620, 410, 20, 20, "transparent", TEAL, 0, 2, 1.2),
        T("goodEq", 750, 485, "只有直角三角形能用 ✓", 18, TEAL, 0, "middle", "mono"),
        T("verdict", 500, 530, "先看角，再认边；加减自然定。", 20, GOLD, 0, "middle", "mono"),
    ]
    timeline = [
        E("badT", "opacity", 0, 450, 0, 1), E("badTri", "opacity", 100, 550, 0, 1),
        E("badEq", "opacity", 700, 450, 0, 1),
        E("goodT", "opacity", 1400, 450, 0, 1), E("goodTri", "opacity", 1500, 550, 0, 1),
        E("goodRa", "opacity", 2100, 450, 0, 1), E("goodEq", "opacity", 2400, 450, 0, 1),
        E("verdict", "opacity", 3000, 450, 0, 1),
    ]
    beats = [
        B(0, "01 · 错法一", "不是直角三角形，也硬写平方和。"),
        B(1400, "02 · 先看角", "先确认直角，公式才有资格出场。"),
        B(2400, "03 · 再认边", "直角的对面才是 c；认错边，加减就反。"),
        B(3000, "04 · 定格", "先看角，再认边，加减自然定。"),
    ]
    set_motion(sc, "三个看起来对的错法", "错在条件，不在计算",
               "左边错在没看角；右边先确认直角，再动笔。",
               actors, timeline, beats, 3900,
               freeze("只有直角三角形：a² + b² = c²", "先看角，再认边；已知斜边求直角边要用减。"),
               "公式不是万能钥匙；它先问你有没有直角。")
    return sc


def pyth_s18(sc):
    actors = [
        P("tri", "200,460 560,460 200,180", "rgba(111,211,199,.06)", TEAL, 0, 1.5),
        T("a", 380, 486, "a", 20, GOLD, 0, "middle", "mono"),
        T("b", 170, 320, "b", 20, GOLD, 0, "middle", "mono"),
        T("c", 440, 280, "c", 20, TEAL, 0, "middle", "mono"),
        R("ra", 200, 438, 22, 22, "transparent", TEAL, 0, 2, 1.4),
        T("given", 700, 230, "a² + b² = c²", 24, GOLD, 0, "middle", "mono"),
        T("ask", 700, 275, "最长边所对的角，是多少度？", 16, MUTED, 0, "middle", "mono"),
        T("stamp", 700, 360, "90°", 64, TEAL, 0, "middle", "sans"),
        T("conclusion", 700, 430, "逆定理成立", 22, TEAL, 0, "middle", "mono"),
    ]
    timeline = [
        E("tri", "opacity", 0, 700, 0, 1),
        ES(["a", "b", "c"], "opacity", 400, 500, 0, 1, 100),
        E("given", "opacity", 1200, 500, 0, 1),
        E("ask", "opacity", 1600, 450, 0, 1),
        E("ra", "opacity", 2400, 500, 0, 1),
        E("stamp", "opacity", 2900, 500, 0, 1),
        E("conclusion", "opacity", 3300, 450, 0, 1),
    ]
    beats = [
        B(0, "01 · 先给三边", "三边满足 a² + b² = c²。"),
        B(1200, "02 · 只看最长边", "先盯住最长边 c，和它对面的角。"),
        B(2400, "03 · 直角出现", "最长边对面的角，正好是 90°。"),
        B(3300, "04 · 定格", "原命题成立，逆命题也成立。"),
    ]
    set_motion(sc, "反过来，还成立吗", "平方和成立，直角就回来",
               "这次从三边关系出发，看能不能反推出直角。",
               actors, timeline, beats, 3900,
               freeze("若 a² + b² = c²，则 c 所对的角 = 90°", "勾股定理的逆定理也成立；先认最长边。"),
               "公式不仅能算长度，也能判定直角。")
    return sc


def main():
    p = S / "m12_pythagoras_long.ir.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    repl = {"s2": pyth_s2, "s8": pyth_s8, "s9": pyth_s9, "s10": pyth_s10,
            "s11": pyth_s11, "s13": pyth_s13, "s17": pyth_s17, "s18": pyth_s18}
    for i, sc in enumerate(d["scenes"]):
        fn = repl.get(sc["id"])
        if fn:
            d["scenes"][i] = fn(sc)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("patched pyth:", ", ".join(repl))


if __name__ == "__main__":
    main()
