#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M17.0 二次函数长课动画密度。"""
from __future__ import annotations
import json
from pathlib import Path

from m17_density_ir import set_motion, freeze
from m17_flagship_ir import T, L, P, A, C, R, E, ES, B, GOLD, TEAL, INK, MUTED, BLUE


def PATH(id, d, fill, stroke, opacity=0, width=3, origin=None):
    a = {"id": id, "type": "path", "d": d, "fill": fill, "stroke": stroke,
         "strokeWidth": width, "opacity": opacity}
    if origin:
        a["origin"] = origin
    return a

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "samples" / "m12"


def qpath(a, b, c, x0=-2.2, x1=2.2, cx=500, cy=410, sx=60, sy=32):
    pts = []
    n = 40
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        y = a * x * x + b * x + c
        pts.append(f"{cx + x * sx:.1f},{cy - y * sy:.1f}")
    return "M" + " L".join(pts)


def axes(x0=160, x1=840, y0=120, y1=470, cx=500, cy=410):
    return [
        L("axisX", x0, cy, x1, cy, "rgba(255,255,255,.18)", 2, 1),
        L("axisY", cx, y0, cx, y1, "rgba(255,255,255,.18)", 2, 1),
        T("ox", x1 - 16, cy + 22, "x", 14, MUTED, 1, "middle", "mono"),
        T("oy", cx + 18, y0 + 4, "y", 14, MUTED, 1, "start", "mono"),
    ]


def quad_s3(sc):
    curve = qpath(1, -4, 3, -1, 5, 500, 410, 60, 32)
    actors = [
        *axes(), PATH("curve", curve, "none", TEAL, 1, 4),
        C("vertex", 620, 442, 7, TEAL, TEAL, 2, 0),
        C("r1", 560, 410, 6, GOLD, GOLD, 2, 0), C("r2", 680, 410, 6, GOLD, GOLD, 2, 0),
        C("yc", 500, 314, 6, BLUE, BLUE, 2, 0),
        T("vT", 660, 444, "顶点 (2,−1)", 17, TEAL, 0, "start", "mono"),
        T("rT", 500, 478, "与 x 轴：(1,0)、(3,0)", 17, GOLD, 0, "middle", "mono"),
        T("yT", 470, 288, "(0,3)", 15, BLUE, 0, "end", "mono"),
        T("entry", 780, 210, "① 开口  ② 顶点  ③ 交点", 16, MUTED, 0, "middle", "mono"),
    ]
    timeline = [
        E("axisX", "opacity", 0, 450, 0, 1), E("axisY", "opacity", 150, 450, 0, 1),
        E("curve", "dash", 400, 1400, 0, 1),
        E("vertex", "opacity", 1800, 450, 0, 1), E("vT", "opacity", 1900, 400, 0, 1),
        E("r1", "opacity", 2300, 400, 0, 1), E("r2", "opacity", 2400, 400, 0, 1),
        E("rT", "opacity", 2500, 450, 0, 1),
        E("yc", "opacity", 2800, 400, 0, 1), E("yT", "opacity", 2900, 400, 0, 1),
        E("entry", "opacity", 3300, 450, 0, 1),
    ]
    beats = [
        B(0, "01 · 先看开口", "曲线先长出来；a>0，开口向上。"),
        B(1800, "02 · 找顶点", "最低点 (2,−1)，在对称轴 x=2 上。"),
        B(2300, "03 · 找交点", "令 y=0，得到 (1,0)、(3,0)。"),
        B(2800, "04 · 看截距", "x=0 时 y=3，图像从 (0,3) 穿过。"),
    ]
    set_motion(sc, "三个入口：开口、顶点、交点", "一条曲线，三个入口",
               "先看开口，再找顶点，最后看与 x 轴的交点。",
               actors, timeline, beats, 3900,
               freeze("开口 / 顶点 / 交点", "同一张图，三种读法；入口不同，信息不同。"),
               "先看形，再命名；三个入口都指向同一条曲线。")
    return sc


def quad_s4(sc):
    actors = [
        *axes(),
        PATH("base", qpath(1, 0, 0, -2.2, 2.2), "none", MUTED, .55, 2.4),
        PATH("ca", qpath(-1, 0, 0, -2.2, 2.2), "none", "#F18A8A", 0, 3.2),
        PATH("cb", qpath(1, -2, -1, -.6, 3.8), "none", TEAL, 0, 3.2),
        PATH("cc", qpath(1, 0, 2, -2, 2), "none", BLUE, 0, 3.2),
        T("ta", 790, 220, "a 管开口", 18, "#F18A8A", 0, "end", "mono"),
        T("tb", 790, 270, "b 管对称轴", 18, TEAL, 0, "end", "mono"),
        T("tc", 790, 320, "c 管截距", 18, BLUE, 0, "end", "mono"),
        T("aNote", 790, 245, "a 变号：开口翻面", 13, MUTED, 0, "end", "mono"),
        T("bNote", 790, 295, "b 变：顶点横移", 13, MUTED, 0, "end", "mono"),
        T("cNote", 790, 345, "c 变：整体上下", 13, MUTED, 0, "end", "mono"),
    ]
    timeline = [
        E("axisX", "opacity", 0, 400, 0, 1), E("axisY", "opacity", 100, 400, 0, 1),
        E("base", "dash", 300, 900, 0, 1),
        E("ca", "dash", 1300, 1000, 0, 1), E("ta", "opacity", 1700, 400, 0, 1), E("aNote", "opacity", 1800, 400, 0, 1),
        E("ca", "opacity", 2300, 400, 1, .3),
        E("cb", "dash", 2300, 1000, 0, 1), E("tb", "opacity", 2700, 400, 0, 1), E("bNote", "opacity", 2800, 400, 0, 1),
        E("cb", "opacity", 3300, 400, 1, .3),
        E("cc", "dash", 3300, 1000, 0, 1), E("cc", "opacity", 3300, 400, 0, 1), E("tc", "opacity", 3700, 400, 0, 1), E("cNote", "opacity", 3800, 400, 0, 1),
    ]
    beats = [
        B(0, "01 · 原图", "先记住 y=x² 的样子。"),
        B(1300, "02 · 只动 a", "a 变号，曲线翻面。"),
        B(2300, "03 · 只动 b", "b 改对称轴，顶点横着走。"),
        B(3300, "04 · 只动 c", "c 改截距，整条曲线上下移。"),
    ]
    set_motion(sc, "三个字母，各管一件事", "一次只动一个字母",
               "a、b、c 各推一次；其他两个先锁住。",
               actors, timeline, beats, 4600,
               freeze("a 管开口；b 管对称轴；c 管截距", "一次只动一个，图像变化才归因清楚。"),
               "三个字母不是三个装饰，是三只手。")
    return sc


def quad_s5(sc):
    up = qpath(1, -4, 3, -.2, 4.2)
    down = qpath(-1, 4, -3, -.2, 4.2)
    actors = [
        *axes(),
        PATH("up", up, "none", GOLD, 1, 4),
        PATH("down", down, "none", TEAL, 1, 4),
        C("vUp", 620, 442, 7, GOLD, GOLD, 2, 0),
        C("vDown", 620, 378, 7, TEAL, TEAL, 2, 0),
        T("labUp", 690, 444, "a>0：最低点", 17, GOLD, 0, "start", "mono"),
        T("labDown", 690, 378, "a<0：最高点", 17, TEAL, 0, "start", "mono"),
        T("flip", 500, 520, "只改一个符号，开口就翻面。", 18, MUTED, 0, "middle", "mono"),
    ]
    timeline = [
        E("axisX", "opacity", 0, 400, 0, 1), E("axisY", "opacity", 100, 400, 0, 1),
        E("up", "dash", 300, 1200, 0, 1), E("vUp", "opacity", 1400, 450, 0, 1), E("labUp", "opacity", 1500, 400, 0, 1),
        E("down", "dash", 2300, 1200, 0, 1), E("vDown", "opacity", 3400, 450, 0, 1), E("labDown", "opacity", 3500, 400, 0, 1),
        E("flip", "opacity", 3800, 450, 0, 1),
    ]
    beats = [
        B(0, "01 · a>0", "曲线开口向上，顶点是最低点。"),
        B(2300, "02 · 只改符号", "a 变成负数，曲线翻到 x 轴下方。"),
        B(3400, "03 · 顶点互换", "最低点变最高点，值域也跟着翻。"),
        B(3800, "04 · 定格", "先看 a 的符号，再找顶点；顺序别反。"),
    ]
    set_motion(sc, "a 的符号一翻，曲线就掉头", "一个符号，开口翻面",
               "同一条曲线，只把 a 的符号翻过来；盯住顶点。",
               actors, timeline, beats, 4200,
               freeze("a>0 向上；a<0 向下", "a 的符号决定开口方向；顶点从最低变最高。"),
               "开口方向不是背的，是符号翻出来的。")
    return sc


def quad_s8(sc):
    actors = [
        *axes(), PATH("curve", qpath(1, -4, 3, -.2, 4.2), "none", TEAL, 1, 3.6),
        C("v", 620, 442, 6, TEAL, TEAL, 2, .8),
        T("f1", 500, 210, "一般式：y = ax² + bx + c", 18, GOLD, 0, "middle", "mono"),
        T("f2", 500, 250, "顶点式：y = a(x−h)² + k", 18, TEAL, 0, "middle", "mono"),
        T("f3", 500, 290, "交点式：y = a(x−x₁)(x−x₂)", 18, BLUE, 0, "middle", "mono"),
        T("c", 455, 308, "c", 15, GOLD, 0, "end", "mono"),
        T("h", 660, 446, "(2,−1)", 15, TEAL, 0, "start", "mono"),
        T("r", 500, 475, "(1,0)  (3,0)", 15, BLUE, 0, "middle", "mono"),
    ]
    timeline = [
        E("axisX", "opacity", 0, 400, 0, 1), E("axisY", "opacity", 100, 400, 0, 1),
        E("curve", "dash", 200, 1200, 0, 1),
        E("f1", "opacity", 1400, 450, 0, 1), E("c", "opacity", 1700, 400, 0, 1),
        E("f2", "opacity", 2000, 450, 0, 1), E("v", "opacity", 2200, 400, 0, 1), E("h", "opacity", 2300, 400, 0, 1),
        E("f3", "opacity", 2600, 450, 0, 1), E("r", "opacity", 2800, 400, 0, 1),
    ]
    beats = [
        B(0, "01 · 一般式", "看常数项 c，先抓与 y 轴的交点。"),
        B(2000, "02 · 顶点式", "看 (h,k)，顶点直接露出来。"),
        B(2600, "03 · 交点式", "看 x₁、x₂，与 x 轴的交点直接露出来。"),
        B(2800, "04 · 定格", "同一个函数，三种写法，各露一个特征。"),
    ]
    set_motion(sc, "三种写法，三副眼镜", "同一条曲线，三种写法",
               "不是换公式，是换一副眼镜；想看什么，就选哪种形式。",
               actors, timeline, beats, 3500,
               freeze("一般式看 c；顶点式看 (h,k)；交点式看 x₁,x₂", "形式服务于信息；同一个函数，三种脸。"),
               "三种写法不是三个答案，是三种读图入口。")
    return sc


def quad_s9(sc):
    actors = [
        *axes(),
        PATH("ghost", qpath(1, 0, 0, -2.2, 2.2), "none", MUTED, .3, 2.2),
        PATH("curve", qpath(1, 0, 0, -2.2, 2.2), "none", TEAL, 1, 4, [500, 410]),
        C("v", 500, 410, 7, TEAL, TEAL, 2, 1),
        T("vLabel", 540, 380, "(0,0)", 15, MUTED, 0, "start", "mono"),
        T("step1", 790, 210, "x²", 20, MUTED, 0, "end", "mono"),
        T("step2", 790, 250, "(x−2)² − 1", 20, TEAL, 0, "end", "mono"),
        T("vertex", 790, 300, "顶点 (2,−1)", 18, GOLD, 0, "end", "mono"),
    ]
    timeline = [
        E("axisX", "opacity", 0, 400, 0, 1), E("axisY", "opacity", 100, 400, 0, 1),
        E("ghost", "dash", 200, 900, 0, 1),
        E("curve", "dash", 200, 900, 0, 1),
        E("curve", "tx", 1600, 900, 0, 120), E("curve", "ty", 1600, 900, 0, 32),
        E("v", "tx", 1600, 900, 0, 120), E("v", "ty", 1600, 900, 0, 32),
        E("step1", "opacity", 1200, 400, 0, 1),
        E("step2", "opacity", 2200, 450, 0, 1),
        E("vertex", "opacity", 2800, 450, 0, 1),
        E("vLabel", "opacity", 2800, 400, 0, 1),
    ]
    beats = [
        B(0, "01 · 原式", "先看 y=x²，顶点在原点。"),
        B(1600, "02 · 右移 2", "把整条曲线向右推 2 格。"),
        B(2200, "03 · 下移 1", "再向下推 1 格；顶点跟着走。"),
        B(2800, "04 · 定格", "配方的结果，就是这一次平移。"),
    ]
    set_motion(sc, "把一般式拧成顶点式", "配方，就是一次平移",
               "公式的每一步，对应图上的一次移动；不是背出来的。",
               actors, timeline, beats, 3600,
               freeze("y = (x−2)² − 1；顶点 (2,−1)", "配方先把二次项配成完全平方，再把顶点露出来。"),
               "顶点式不是另一个公式，是同一张图换了说法。")
    return sc


def quad_s10(sc):
    good = qpath(1, -4, 3, -.2, 4.2)
    bad = qpath(1, -4, 5, .2, 3.8)
    actors = [
        *axes(), PATH("good", good, "none", TEAL, 1, 3.6), PATH("bad", bad, "none", "#F18A8A", 1, 2.2),
        L("y0", 170, 410, 830, 410, GOLD, 3, 0),
        C("r1", 560, 410, 6, GOLD, GOLD, 2, 0), C("r2", 680, 410, 6, GOLD, GOLD, 2, 0),
        T("d1", 500, 475, "Δ = 16 − 12 = 4 > 0：两个交点", 18, TEAL, 0, "middle", "mono"),
        T("d2", 500, 510, "若 Δ<0：曲线还在，只是不碰 x 轴", 15, "#F18A8A", 0, "middle", "mono"),
    ]
    timeline = [
        E("axisX", "opacity", 0, 400, 0, 1), E("axisY", "opacity", 100, 400, 0, 1),
        E("good", "dash", 200, 1200, 0, 1),
        E("y0", "opacity", 1400, 400, 0, 1),
        E("r1", "opacity", 1800, 400, 0, 1), E("r2", "opacity", 1900, 400, 0, 1),
        E("d1", "opacity", 2100, 450, 0, 1),
        E("bad", "dash", 2600, 1000, 0, 1), E("d2", "opacity", 3300, 450, 0, 1),
    ]
    beats = [
        B(0, "01 · 令 y=0", "与 x 轴相交，就是让函数值为 0。"),
        B(1800, "02 · 两个交点", "Δ=4>0，两个实根，两个交点。"),
        B(2600, "03 · 换 Δ", "把曲线抬高，Δ<0；图像还在，只是不碰 x 轴。"),
        B(3300, "04 · 定格", "Δ 只决定交点个数，不决定图像有没有。"),
    ]
    set_motion(sc, "让 y=0，交点自己走出来", "Δ 决定交点个数，不决定图像",
               "先画曲线，再让 y=0 扫过去；交点自己出现。",
               actors, timeline, beats, 3900,
               freeze("Δ>0 两个；Δ=0 一个；Δ<0 零个", "Δ<0 不是没有图像，只是没有实根。"),
               "交点不是算出来的装饰，是曲线与 x 轴真正碰到的位置。")
    return sc


def quad_s11(sc):
    actors = [
        *axes(), PATH("curve", qpath(1, -4, 3, -.4, 4.4), "none", TEAL, 1, 3.6),
        L("axis", 620, 160, 620, 470, "rgba(242,198,109,.5)", 2, 0, "6 6"),
        C("v", 620, 442, 7, TEAL, TEAL, 2, 0),
        C("r1", 560, 410, 6, GOLD, GOLD, 2, 0), C("r2", 680, 410, 6, GOLD, GOLD, 2, 0),
        T("m1", 770, 210, "对称轴 x=2", 17, GOLD, 0, "end", "mono"),
        T("m2", 770, 250, "顶点 (2,−1)", 17, TEAL, 0, "end", "mono"),
        T("m3", 770, 290, "Δ=4 · 两个根", 17, GOLD, 0, "end", "mono"),
        T("m4", 770, 330, "最小值 −1", 17, BLUE, 0, "end", "mono"),
    ]
    timeline = [
        E("axisX", "opacity", 0, 400, 0, 1), E("axisY", "opacity", 100, 400, 0, 1),
        E("curve", "dash", 200, 1200, 0, 1),
        E("axis", "opacity", 1500, 450, 0, 1), E("v", "opacity", 1600, 400, 0, 1),
        E("m1", "opacity", 1700, 400, 0, 1), E("m2", "opacity", 1900, 400, 0, 1),
        E("r1", "opacity", 2200, 400, 0, 1), E("r2", "opacity", 2300, 400, 0, 1),
        E("m3", "opacity", 2450, 400, 0, 1), E("m4", "opacity", 2700, 400, 0, 1),
    ]
    beats = [
        B(0, "01 · 先画图", "一条抛物线，四个读数都长在它身上。"),
        B(1500, "02 · 对称轴", "x=2；顶点就在这条线上。"),
        B(2200, "03 · 根与 Δ", "Δ=4>0，两个根，两个交点。"),
        B(2700, "04 · 最小值", "a>0，顶点纵坐标就是最小值。"),
    ]
    set_motion(sc, "一条抛物线，四个读数", "四个读数，互相咬合",
               "对称轴、顶点、根、Δ；不是四个孤立数字。",
               actors, timeline, beats, 3300,
               freeze("对称轴 x=2；顶点 (2,−1)；Δ=4；最小值 −1", "四个读数互相验证，少一个都可能画错。"),
               "读数不是标签，是同一张图的四个坐标。")
    return sc


def quad_s13(sc):
    def mini(cx, col, title, note):
        return [
            T("t" + title, cx, 190, title, 18, col, 0),
            L("x" + title, cx - 110, 420, cx + 110, 420, "rgba(255,255,255,.14)", 1.4, 0),
            L("y" + title, cx, 230, cx, 430, "rgba(255,255,255,.14)", 1.4, 0),
            PATH("p" + title, qpath(1, -0.8, 0, -2, 2, cx, 420, 26, 20), "none", col, 1, 2.6),
            T("n" + title, cx, 465, note, 14, MUTED, 0, "middle", "mono"),
        ]
    actors = [
        T("head", 500, 150, "只改一个，其他两个锁住", 18, GOLD, 1, "middle", "mono"),
        *mini(220, GOLD, "a", "a：开口翻面"),
        *mini(500, TEAL, "b", "b：对称轴移动"),
        *mini(780, BLUE, "c", "c：整体上下"),
    ]
    timeline = [
        E("head", "opacity", 0, 450, 0, 1),
        ES(["xa", "ya", "pa", "ta"], "opacity", 500, 500, 0, 1, 80),
        E("na", "opacity", 1000, 450, 0, 1),
        ES(["xb", "yb", "pb", "tb"], "opacity", 1400, 500, 0, 1, 80),
        E("nb", "opacity", 1900, 450, 0, 1),
        ES(["xc", "yc", "pc", "tc"], "opacity", 2300, 500, 0, 1, 80),
        E("nc", "opacity", 2800, 450, 0, 1),
    ]
    beats = [
        B(0, "01 · 只改 a", "开口方向变了，对称轴不动。"),
        B(1400, "02 · 只改 b", "对称轴移动，开口大小不变。"),
        B(2300, "03 · 只改 c", "整条曲线上下，形状不变。"),
        B(2800, "04 · 定格", "一次只改一个，才能说清是谁在动。"),
    ]
    set_motion(sc, "控制变量：一次只改一个字母", "三张 mini 图，各改一个",
               "把“感觉”变成证据：其他两个字母先锁住。",
               actors, timeline, beats, 3400,
               freeze("只改 a / 只改 b / 只改 c", "控制变量不是实验技巧，是看懂图像的顺序。"),
               "三张图并排，变化才归因清楚。")
    return sc


def quad_s14(sc):
    path = []
    for i in range(41):
        x = 8 * i / 40
        y = -0.18 * (x - 4) ** 2 + 3
        path.append(f"{150 + x * 85:.1f},{430 - y * 50:.1f}")
    curve = "M" + " L".join(path)
    actors = [
        L("ground", 120, 430, 900, 430, "rgba(255,255,255,.16)", 2, 1),
        P("catapult", "120,430 190,430 155,395", "rgba(242,198,109,.10)", GOLD, 0, 1.5),
        L("catArm", 155, 395, 198, 372, GOLD, 4, 0),
        C("wheel1", 138, 430, 7, "none", GOLD, 1.4, 0),
        C("wheel2", 172, 430, 7, "none", GOLD, 1.4, 0),
        PATH("dish", "M780,430 Q830,376 880,430", "rgba(111,211,199,.08)", TEAL, 0, 3.2),
        L("dishPost", 830, 412, 830, 430, TEAL, 2.2, 0),
        L("dishFeed", 830, 412, 860, 392, TEAL, 1.8, 0),
        PATH("flight", curve, "none", GOLD, 1, 3.4),
        {**C("ball", 150, 424, 7, GOLD, GOLD, 2, 1), "path": "flight"},
        T("s1", 170, 470, "投石机", 17, MUTED, 0, "middle", "mono"),
        T("s2", 820, 470, "卫星锅", 17, MUTED, 0, "middle", "mono"),
        T("same", 500, 200, "同一条抛物线，换一个场景", 20, GOLD, 0, "middle", "mono"),
    ]
    timeline = [
        E("ground", "opacity", 0, 400, 0, 1),
        E("catapult", "opacity", 200, 400, 0, 1),
        E("catArm", "opacity", 350, 350, 0, 1),
        ES(["wheel1", "wheel2"], "opacity", 300, 350, 0, 1, 40),
        E("dish", "opacity", 900, 400, 0, 1),
        ES(["dishPost", "dishFeed"], "opacity", 1000, 350, 0, 1, 40),
        E("flight", "dash", 300, 1200, 0, 1),
        E("ball", "pathT", 300, 2400, 0, 1),
        E("s1", "opacity", 500, 400, 0, 1), E("s2", "opacity", 1200, 400, 0, 1),
        E("same", "opacity", 2900, 450, 0, 1),
    ]
    beats = [
        B(0, "01 · 抛出", "一颗石子沿着抛物线飞出去。"),
        B(1200, "02 · 同一条线", "换到卫星锅，焦点和轨迹还是同一条曲线。"),
        B(2900, "03 · 定格", "场景在变，抛物线的形状不变。"),
    ]
    set_motion(sc, "从投石机到卫星锅", "同一条曲线，换一个场景",
               "让一颗石子沿着抛物线飞一次，再看卫星锅。",
               actors, timeline, beats, 3400,
               freeze("同一条抛物线：y = ax² + bx + c", "场景换名字，曲线不换；抛物线是同一件事。"),
               "物理、工程、几何，共用同一条曲线。")
    return sc


def quad_s17(sc):
    curve = qpath(1, -4, 3, -.2, 4.2)
    actors = [
        *axes(), PATH("curve", curve, "none", TEAL, 1, 3.4),
        L("wrongAxis", 540, 160, 540, 470, "#F18A8A", 2, 0, "7 7"),
        L("rightAxis", 620, 160, 620, 470, GOLD, 2, 0, "7 7"),
        T("wrong", 380, 210, "x = b/(2a)  ✕", 18, "#F18A8A", 0, "middle", "mono"),
        T("right", 760, 210, "x = −b/(2a)  ✓", 18, GOLD, 0, "middle", "mono"),
        T("note", 500, 520, "顶点公式不看 a 的符号，坐标就会画反。", 18, MUTED, 0, "middle", "mono"),
    ]
    timeline = [
        E("axisX", "opacity", 0, 400, 0, 1), E("axisY", "opacity", 100, 400, 0, 1),
        E("curve", "dash", 200, 1100, 0, 1),
        E("wrongAxis", "opacity", 1300, 450, 0, 1), E("wrong", "opacity", 1500, 400, 0, 1),
        E("rightAxis", "opacity", 2100, 450, 0, 1), E("right", "opacity", 2300, 400, 0, 1),
        E("note", "opacity", 2800, 450, 0, 1),
    ]
    beats = [
        B(0, "01 · 式子写对", "先画一条正确的抛物线。"),
        B(1300, "02 · 错在符号", "x=b/(2a) 把对称轴画到了另一边。"),
        B(2100, "03 · 修正", "x=−b/(2a)，对称轴回到顶点下面。"),
        B(2800, "04 · 定格", "式子、图像、符号，要能互相翻译。"),
    ]
    set_motion(sc, "式子写对了，图却画错", "错在符号，不在计算",
               "左边是错的对称轴，右边是修正后的位置。",
               actors, timeline, beats, 3300,
               freeze("对称轴 x = −b/(2a)", "负号不是装饰；它决定对称轴在左还是右。"),
               "公式里的每一个符号，都在图上有一个位置。")
    return sc


def quad_s18(sc):
    actors = [
        *axes(x0=150, x1=900, y0=170, y1=520, cx=220, cy=430),
        PATH("curve", qpath(1, -4, 3, .3, 3.7, 220, 430, 140, 60), "none", TEAL, 1, 3.6),
        C("p1", 360, 430, 8, GOLD, GOLD, 2, 0),
        C("p2", 640, 430, 8, GOLD, GOLD, 2, 0),
        C("p3", 500, 482, 8, TEAL, TEAL, 2, 0),
        T("p1t", 330, 400, "(1,0)", 15, GOLD, 0, "end", "mono"),
        T("p2t", 670, 400, "(3,0)", 15, GOLD, 0, "start", "mono"),
        T("p3t", 525, 500, "(2,−1)", 15, TEAL, 0, "start", "mono"),
        T("q", 500, 220, "三个点，真的能定一条抛物线吗？", 17, MUTED, 0, "middle", "mono"),
    ]
    timeline = [
        E("axisX", "opacity", 0, 400, 0, 1), E("axisY", "opacity", 100, 400, 0, 1),
        E("p1", "opacity", 300, 400, 0, 1), E("p2", "opacity", 400, 400, 0, 1), E("p3", "opacity", 500, 400, 0, 1),
        E("p1t", "opacity", 600, 400, 0, 1), E("p2t", "opacity", 700, 400, 0, 1), E("p3t", "opacity", 800, 400, 0, 1),
        E("q", "opacity", 900, 450, 0, 1),
        E("curve", "dash", 1400, 1200, 0, 1),
        E("q", "opacity", 2900, 450, 1, 0),
    ]
    beats = [
        B(0, "01 · 三个点", "两个在 x 轴上，一个在顶点。"),
        B(1400, "02 · 曲线穿过", "一条抛物线同时穿过三个点。"),
        B(2900, "03 · 定格", "三点不共线，二次项系数非零，曲线唯一。"),
    ]
    set_motion(sc, "三个点，真的能定一条抛物线吗", "三点定一条抛物线",
               "先落三个点，再看曲线是不是只能这样穿。",
               actors, timeline, beats, 3400,
               freeze("三点不共线 → 一条抛物线", "三个点给三个方程，解出 a、b、c；曲线唯一。"),
               "不是“看起来像”，是三个条件把曲线锁住。")
    return sc


def main():
    p = S / "m12_quadratic_long.ir.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    repl = {k: f for k, f in {
        "s3": quad_s3, "s4": quad_s4, "s5": quad_s5, "s8": quad_s8,
        "s9": quad_s9, "s10": quad_s10, "s11": quad_s11, "s13": quad_s13,
        "s14": quad_s14, "s17": quad_s17, "s18": quad_s18,
    }.items()}
    for i, sc in enumerate(d["scenes"]):
        fn = repl.get(sc["id"])
        if fn:
            d["scenes"][i] = fn(sc)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("patched quad:", ", ".join(repl))


if __name__ == "__main__":
    main()
