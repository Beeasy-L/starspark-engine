#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M18.1 长课生产线：一次函数 / 圆的切线，各 18 页。

只复用现有 motion / sim 语法，不新增第三方依赖。
运行：python tools/build_m18_long_courses.py
输出：
  samples/m18/m18_function_long.ir.json
  samples/m18/m18_tangent_long.ir.json
  studio/teaching/m18_function_long.teaching.json
  studio/teaching/m18_tangent_long.teaching.json
  studio/case-exports/function-long.html
  studio/case-exports/tangent-long.html
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "samples" / "m18"
TEACH = ROOT / "studio" / "teaching"
EXPORTS = ROOT / "studio" / "case-exports"
sys.path.insert(0, str(ROOT / "studio"))
from export_html import write_export_file  # noqa: E402


def scene(sid: str, act: str, title: str, skin: str, mold: str, layout: str, variant: dict, atoms=None) -> dict:
    return {
        "id": sid,
        "act": act,
        "title": title,
        "skin": skin,
        "mold": mold,
        "layout": layout,
        "variant": variant,
        "steps": [{"id": f"{sid}-open", "atoms": atoms or [], "interaction": {"type": "continue", "go": "done"}}],
        "onEnd": "done",
    }


def chain(scenes: list[dict]) -> list[dict]:
    for i, s in enumerate(scenes):
        nxt = f"{scenes[i + 1]['id']}:{scenes[i + 1]['id']}-open" if i + 1 < len(scenes) else "done"
        s["steps"][0]["interaction"]["go"] = nxt
        s["onEnd"] = nxt
    return scenes


def deck(case_id: str, title: str, audience: str, scenes: list[dict], teaching: dict) -> dict:
    return {
        "spec": "sp-1.0",
        "meta": {
            "title": title,
            "subject": "math",
            "audience": audience,
            "duration": "18 页 · 40 min",
            "theme": "starfire-marker",
            "mode": "interactive",
            "supportedModes": ["interactive", "static"],
            "lesson": "long-course",
            "pages": len(scenes),
            "acts": 6,
            "caseId": case_id,
            "teaching": teaching,
        },
        "deps": {"katex": True, "three": False, "chart": "builtin", "aiNetwork": False},
        "vars": {},
        "scenes": chain(scenes),
    }


def fx(x: float) -> float:
    return 150 + (x + 4) / 8 * 700


def fy(y: float) -> float:
    return 500 - (y + 4) / 8 * 400


def axes() -> list[dict]:
    return [
        {"id": "xAxis", "type": "line", "x1": 120, "y1": fy(0), "x2": 880, "y2": fy(0), "stroke": "rgba(255,255,255,.22)", "strokeWidth": 1.5},
        {"id": "yAxis", "type": "line", "x1": fx(0), "y1": 80, "x2": fx(0), "y2": 520, "stroke": "rgba(255,255,255,.22)", "strokeWidth": 1.5},
        {"id": "xLabel", "type": "text", "x": 884, "y": fy(0) + 6, "text": "x", "size": 18, "fill": "#9FB7E8", "opacity": 0},
        {"id": "yLabel", "type": "text", "x": fx(0) + 8, "y": 74, "text": "y", "size": 18, "fill": "#9FB7E8", "opacity": 0},
    ]


def line_actor(aid: str, a: float, b: float, x0: float, x1: float, color: str) -> dict:
    return {"id": aid, "type": "line", "x1": fx(x0), "y1": fy(a * x0 + b), "x2": fx(x1), "y2": fy(a * x1 + b), "stroke": color, "strokeWidth": 3.0, "opacity": 0}


def dot(aid: str, x: float, y: float, color: str) -> dict:
    return {"id": aid, "type": "circle", "cx": fx(x), "cy": fy(y), "r": 6, "fill": color, "stroke": color, "opacity": 0}


def txt(aid: str, x: float, y: float, text: str, color: str = "#E8ECFF", size: int = 18, anchor: str = "middle") -> dict:
    return {"id": aid, "type": "text", "x": fx(x), "y": fy(y), "text": text, "size": size, "fill": color, "opacity": 0, "anchor": anchor}


def fade(aid: str, at: int, dur: int = 420, to: float = 1) -> dict:
    return {"target": aid, "prop": "opacity", "at": at, "dur": dur, "from": 0, "to": to, "ease": "out"}


def motion_variant(heading: str, stage_title: str, lead: str, actors: list[dict], timeline: list[dict], duration: int, freeze: dict, beats: list[dict], caption: str) -> dict:
    return {
        "kind": "motion",
        "heading": heading,
        "stageTitle": stage_title,
        "lead": lead,
        "stage": {"w": 1000, "h": 560},
        "actors": actors,
        "timeline": timeline,
        "duration": duration,
        "freeze": freeze,
        "beats": beats,
        "caption": caption,
        "staticNote": "静态投影固定展示动画终帧；交互版可重播、暂停、快进。",
    }


def base_motion(actors: list[dict], timings: list[tuple[str, int]], duration: int = 4800) -> list[dict]:
    t = [fade("xAxis", 0, 420), fade("yAxis", 0, 420), fade("xLabel", 0, 420), fade("yLabel", 0, 420)]
    for aid, at in timings:
        t.extend([
            {"target": aid, "prop": "opacity", "at": at, "dur": 320, "from": 0, "to": 1, "ease": "out"},
            {"target": aid, "prop": "dash", "at": at, "dur": 700, "from": 0, "to": 1, "ease": "inOut"},
        ])
    return t


def case_motion(sid: str, title: str, heading: str, lead: str, variant: dict) -> dict:
    return scene(sid, "讲解", title, "blueprint", "teach-demo", "motion", variant,
                 atoms=[{"type": "anim.teach", "target": "motion-stage"}])


# ---------- 一次函数 ----------

def function_pages() -> list[dict]:
    scenes: list[dict] = []
    scenes.append(scene("s1", "导入", "一条直线，两个参数", "cinematic", "title-hero", "cover", {
        "align": "center", "deco": "edge", "visual": "none",
        "coverTags": ["18 页", "6 段", "3 个实验", "可离线"],
        "coverLead": "从 y=2x+1 出发：a 决定方向，b 决定起点；先看懂图像，再谈计算。",
    }, atoms=[{"type": "text.typein", "target": "s1-title", "text": "a 和 b，到底管什么？", "speed": 42}]))
    scenes.append(scene("s2", "导入", "先别急着画图", "cinematic", "teach-demo", "quote", {
        "heading": "先别急着画图",
        "quote": "a 和 b，谁决定直线往哪边倾斜？谁决定它从哪里出发？",
        "author": "星火课堂", "source": "一次函数 · 长课开场",
        "note": "先让学生猜，再看图；猜错的地方，就是这节课的入口。",
        "caption": "问题先立住，参数才有意义。",
    }))
    scenes.append(scene("s3", "导入", "先看三件事", "blueprint", "teach-demo", "bullets", {
        "heading": "先看三件事",
        "lead": "这一课不背 y=kx+b，而是把图像拆成三个可观察量。",
        "points": [
            {"title": "方向", "body": "a 的符号决定直线上升还是下降；|a| 越大，直线越陡。"},
            {"title": "起点", "body": "b 是 x=0 时的 y 值；b 变，直线上下平移，方向不变。"},
            {"title": "交点", "body": "令 y=0，解 ax+b=0，就得到直线与 x 轴的交点。"},
        ],
        "aside": "先看方向，再看起点，最后看交点；顺序不要反。",
        "caption": "三个问题，对应三次看图。",
    }))
    scenes.append(case_motion("s4", "先画一条最简单的直线", "先画一条最简单的直线", "从 y=x+1 开始；每向右 1，向上 1。", motion_variant(
        "先画一条最简单的直线", "y=x+1：每向右 1，向上 1", "先看两个点，再看整条线。",
        axes() + [
            line_actor("line", 1, 1, -4, 3, "#F2C66D"),
            dot("p1", 0, 1, "#6FD3C7"), dot("p2", 1, 2, "#6FD3C7"),
            txt("p1t", 0.2, 1.4, "(0, 1)", "#6FD3C7", 16, "start"),
            txt("p2t", 1.2, 2.4, "(1, 2)", "#6FD3C7", 16, "start"),
            {"id": "formula", "type": "text", "x": 690, "y": 120, "text": "y = 1·x + 1", "size": 24, "fill": "#F2C66D", "opacity": 0, "anchor": "start"},
            {"id": "note", "type": "text", "x": 690, "y": 160, "text": "a = 1 · b = 1", "size": 17, "fill": "#9FB7E8", "opacity": 0, "anchor": "start"},
        ], base_motion([], [("line", 300), ("p1", 1300), ("p2", 1600), ("p1t", 1450), ("p2t", 1750), ("formula", 2200), ("note", 2500)], 5100),
        5100,
        {"at": 4300, "kicker": "FREEZE · 看图", "formula": "y = 1·x + 1", "takeaway": "a 是每向右一步的上升量；b 是 x=0 时的起点。", "position": "right"},
        [{"at": 0, "kicker": "01 · 两个点", "text": "先取 x=0 与 x=1 两个点。"}, {"at": 1300, "kicker": "02 · 连线", "text": "两点确定一条直线。"}, {"at": 2600, "kicker": "03 · 读参数", "text": "a=1，b=1；方向和起点都能读出来。"}],
        "先看两个点，再看整条线；图像不是算出来的，是读出来的。")))
    scenes.append(case_motion("s5", "a 变号，直线往哪边走", "a 变号，直线往哪边走", "同一个起点附近，a>0 上升，a<0 下降。", motion_variant(
        "a 变号，直线往哪边走", "两条线，两种方向", "先只看 a 的符号，先不管 b。",
        axes() + [
            line_actor("up", 1, 1, -4, 3, "#F2C66D"),
            line_actor("down", -1, 2, -2, 4, "#8FA9E8"),
            {"id": "upT", "type": "text", "x": 690, "y": 120, "text": "a > 0 · 上升", "size": 20, "fill": "#F2C66D", "opacity": 0, "anchor": "start"},
            {"id": "downT", "type": "text", "x": 690, "y": 160, "text": "a < 0 · 下降", "size": 20, "fill": "#8FA9E8", "opacity": 0, "anchor": "start"},
            {"id": "note", "type": "text", "x": 690, "y": 210, "text": "|a| 越大，线越陡", "size": 16, "fill": "#9FB7E8", "opacity": 0, "anchor": "start"},
        ], base_motion([], [("up", 300), ("down", 1100), ("upT", 1800), ("downT", 2100), ("note", 2500)], 5000),
        5000,
        {"at": 4200, "kicker": "FREEZE · 方向", "formula": "a > 0 ↗   a < 0 ↘", "takeaway": "先看 a 的符号，方向就不会读反。", "position": "right"},
        [{"at": 0, "kicker": "01 · 上升线", "text": "a=1：向右走，线向上。"}, {"at": 1100, "kicker": "02 · 下降线", "text": "a=-1：向右走，线向下。"}, {"at": 2300, "kicker": "03 · 读符号", "text": "方向只由 a 的符号决定。"}],
        "两条线不是谁高谁低，是方向相反。")))
    scenes.append(case_motion("s6", "b 是起点，不是斜率", "b 是起点，不是斜率", "b 改变 x=0 时的 y 值；两条线平行。", motion_variant(
        "b 是起点，不是斜率", "同一个 a，不同的 b", "先看 x=0 时，两条线分别从哪里出发。",
        axes() + [
            line_actor("l1", 2, 1, -2.5, 1.5, "#F2C66D"),
            line_actor("l2", 2, -2, -1, 3, "#6FD3C7"),
            {"id": "b1", "type": "text", "x": 690, "y": 120, "text": "b = 1 · 起点 (0,1)", "size": 18, "fill": "#F2C66D", "opacity": 0, "anchor": "start"},
            {"id": "b2", "type": "text", "x": 690, "y": 160, "text": "b = -2 · 起点 (0,-2)", "size": 18, "fill": "#6FD3C7", "opacity": 0, "anchor": "start"},
            {"id": "note", "type": "text", "x": 690, "y": 215, "text": "b 变，直线只上下平移", "size": 16, "fill": "#9FB7E8", "opacity": 0, "anchor": "start"},
        ], base_motion([], [("l1", 300), ("l2", 1000), ("b1", 1700), ("b2", 2000), ("note", 2400)], 5000),
        5000,
        {"at": 4200, "kicker": "FREEZE · 截距", "formula": "b = y(0)", "takeaway": "b 是起点，不是斜率；它只负责上下平移。", "position": "right"},
        [{"at": 0, "kicker": "01 · 第一条", "text": "y=2x+1，起点在 (0,1)。"}, {"at": 1000, "kicker": "02 · 第二条", "text": "y=2x-2，起点在 (0,-2)。"}, {"at": 2200, "kicker": "03 · 平行", "text": "a 相同，所以两条线平行。"}],
        "b 让整条线搬家，但不改变它的方向。")))
    scenes.append(case_motion("s7", "斜率三角形：rise / run", "斜率三角形：rise / run", "从一点走到另一点，上升量除以水平量。", motion_variant(
        "斜率三角形：rise / run", "把 a 拆成一个直角三角形", "先看水平走了多少，再看竖直升了多少。",
        axes() + [
            line_actor("line", 2, -1, -1.5, 2.5, "#F2C66D"),
            dot("p1", 0, -1, "#6FD3C7"), dot("p2", 1, 1, "#6FD3C7"),
            {"id": "run", "type": "line", "x1": fx(0), "y1": fy(-1), "x2": fx(1), "y2": fy(-1), "stroke": "#8FA9E8", "strokeWidth": 2, "opacity": 0},
            {"id": "rise", "type": "line", "x1": fx(1), "y1": fy(-1), "x2": fx(1), "y2": fy(1), "stroke": "#8FA9E8", "strokeWidth": 2, "opacity": 0},
            txt("runT", 0.5, -0.75, "run = 1", "#8FA9E8", 16),
            txt("riseT", 1.2, 0.0, "rise = 2", "#8FA9E8", 16, "start"),
            {"id": "formula", "type": "text", "x": 690, "y": 120, "text": "a = rise / run = 2 / 1", "size": 20, "fill": "#F2C66D", "opacity": 0, "anchor": "start"},
        ], base_motion([], [("line", 300), ("p1", 900), ("p2", 1100), ("run", 1600), ("rise", 1900), ("runT", 2100), ("riseT", 2250), ("formula", 2600)], 5200),
        5200,
        {"at": 4400, "kicker": "FREEZE · 斜率", "formula": "a = rise / run", "takeaway": "斜率不是斜线长度，是竖直变化与水平变化的比。", "position": "right"},
        [{"at": 0, "kicker": "01 · 两点", "text": "从 (0,-1) 走到 (1,1)。"}, {"at": 1600, "kicker": "02 · 三角形", "text": "水平 1，竖直 2。"}, {"at": 2600, "kicker": "03 · 读 a", "text": "a=2/1=2。"}],
        "斜率是“每向右 1，向上多少”，不是线有多长。")))
    scenes.append(case_motion("s8", "与 x 轴的交点：令 y=0", "与 x 轴的交点：令 y=0", "把图像问题变成一元一次方程。", motion_variant(
        "与 x 轴的交点：令 y=0", "直线穿过 x 轴的那一点", "先找交点，再解方程。",
        axes() + [
            line_actor("line", 1, 1, -4, 3, "#F2C66D"),
            dot("root", -1, 0, "#6FD3C7"),
            txt("rootT", -1, -0.55, "(-1, 0)", "#6FD3C7", 16),
            {"id": "eq", "type": "text", "x": 690, "y": 120, "text": "0 = x + 1", "size": 22, "fill": "#F2C66D", "opacity": 0, "anchor": "start"},
            {"id": "ans", "type": "text", "x": 690, "y": 160, "text": "x = -1", "size": 22, "fill": "#6FD3C7", "opacity": 0, "anchor": "start"},
        ], base_motion([], [("line", 300), ("root", 1300), ("rootT", 1500), ("eq", 2100), ("ans", 2400)], 5000),
        5000,
        {"at": 4200, "kicker": "FREEZE · 交点", "formula": "令 y=0 → ax+b=0", "takeaway": "图像与 x 轴的交点，就是方程 ax+b=0 的解。", "position": "right"},
        [{"at": 0, "kicker": "01 · 看交点", "text": "直线与 x 轴交于 (-1,0)。"}, {"at": 1300, "kicker": "02 · 令 y=0", "text": "把图像问题写成方程。"}, {"at": 2300, "kicker": "03 · 解出 x", "text": "x=-1。"}],
        "交点不是读图读出来的，是方程解出来的。")))
    scenes.append(case_motion("s9", "例题：已知两点，求 a 和 b", "例题：已知两点，求 a 和 b", "先算斜率，再用一点求截距。", motion_variant(
        "例题：已知两点，求 a 和 b", "从 (0,-1) 到 (1,1)", "先算 rise/run，再代 x=0。",
        axes() + [
            line_actor("line", 2, -1, -1.5, 2.5, "#F2C66D"),
            dot("p1", 0, -1, "#6FD3C7"), dot("p2", 1, 1, "#6FD3C7"),
            txt("p1t", 0.1, -1.45, "(0,-1)", "#6FD3C7", 15, "start"),
            txt("p2t", 1.2, 1.4, "(1,1)", "#6FD3C7", 15, "start"),
            {"id": "s1", "type": "text", "x": 690, "y": 120, "text": "a = (1-(-1))/(1-0) = 2", "size": 19, "fill": "#F2C66D", "opacity": 0, "anchor": "start"},
            {"id": "s2", "type": "text", "x": 690, "y": 160, "text": "b = -1", "size": 19, "fill": "#6FD3C7", "opacity": 0, "anchor": "start"},
        ], base_motion([], [("line", 300), ("p1", 1000), ("p2", 1250), ("p1t", 1400), ("p2t", 1600), ("s1", 2200), ("s2", 2500)], 5000),
        5000,
        {"at": 4200, "kicker": "FREEZE · 待定系数", "formula": "y = 2x - 1", "takeaway": "两点定斜率，一点定截距；先 a 后 b。", "position": "right"},
        [{"at": 0, "kicker": "01 · 两点", "text": "先看 x 变了多少，y 变了多少。"}, {"at": 2200, "kicker": "02 · 斜率", "text": "a=(1-(-1))/(1-0)=2。"}, {"at": 2500, "kicker": "03 · 截距", "text": "x=0 时 y=-1，所以 b=-1。"}],
        "先算变化率，再读起点；不要把顺序倒过来。")))
    scenes.append(case_motion("s10", "例题：看图写式", "例题：看图写式", "先读 b，再读 a 的符号与陡峭程度。", motion_variant(
        "例题：看图写式", "从图像倒推 y=ax+b", "先找 x=0 的起点，再找另一个点。",
        axes() + [
            line_actor("line", -2, 1, -1.5, 2.5, "#8FA9E8"),
            dot("p1", 0, 1, "#6FD3C7"), dot("p2", 1, -1, "#6FD3C7"),
            txt("p1t", 0.1, 1.35, "(0,1)", "#6FD3C7", 15, "start"),
            txt("p2t", 1.2, -0.7, "(1,-1)", "#6FD3C7", 15, "start"),
            {"id": "eq", "type": "text", "x": 690, "y": 120, "text": "b = 1", "size": 18, "fill": "#6FD3C7", "opacity": 0, "anchor": "start"},
            {"id": "eq2", "type": "text", "x": 690, "y": 155, "text": "a = (-1-1)/(1-0) = -2", "size": 18, "fill": "#8FA9E8", "opacity": 0, "anchor": "start"},
            {"id": "eq3", "type": "text", "x": 690, "y": 195, "text": "y = -2x + 1", "size": 22, "fill": "#F2C66D", "opacity": 0, "anchor": "start"},
        ], base_motion([], [("line", 300), ("p1", 1000), ("p2", 1250), ("p1t", 1400), ("p2t", 1600), ("eq", 2100), ("eq2", 2400), ("eq3", 2700)], 5200),
        5200,
        {"at": 4400, "kicker": "FREEZE · 读图", "formula": "y = -2x + 1", "takeaway": "b 看起点，a 看方向与陡峭；先读后算。", "position": "right"},
        [{"at": 0, "kicker": "01 · 起点", "text": "x=0 时 y=1，所以 b=1。"}, {"at": 2400, "kicker": "02 · 斜率", "text": "从 (0,1) 到 (1,-1)，下降 2。"}, {"at": 2700, "kicker": "03 · 写式", "text": "y=-2x+1。"}],
        "先读图，再写式；图像本身就是答案。")))
    scenes.append(case_motion("s11", "错例：把 b 当斜率", "错例：把 b 当斜率", "b 是截距；把它当斜率，线的方向会完全错。", motion_variant(
        "错例：把 b 当斜率", "同一条线，两种读法", "左边错在把 b 当成斜率；右边先看 a。",
        axes() + [
            line_actor("right", 2, 1, -2.5, 1.5, "#6FD3C7"),
            line_actor("wrong", 1, 2, -4, 3, "#F18A8A"),
            {"id": "ok", "type": "text", "x": 690, "y": 120, "text": "✓ a=2 · b=1", "size": 18, "fill": "#6FD3C7", "opacity": 0, "anchor": "start"},
            {"id": "bad", "type": "text", "x": 690, "y": 160, "text": "✕ a=1 · b=2", "size": 18, "fill": "#F18A8A", "opacity": 0, "anchor": "start"},
            {"id": "note", "type": "text", "x": 690, "y": 210, "text": "b 是起点，不是方向", "size": 16, "fill": "#9FB7E8", "opacity": 0, "anchor": "start"},
        ], base_motion([], [("right", 300), ("wrong", 900), ("ok", 1600), ("bad", 1900), ("note", 2300)], 5000),
        5000,
        {"at": 4200, "kicker": "FREEZE · 纠错", "formula": "b ≠ a", "takeaway": "先读 a 的方向，再读 b 的起点；两个参数不能互换。", "position": "right"},
        [{"at": 0, "kicker": "01 · 正确线", "text": "y=2x+1。"}, {"at": 900, "kicker": "02 · 错线", "text": "把 b 当 a，画出 y=x+2。"}, {"at": 2300, "kicker": "03 · 对照", "text": "方向与起点都变了，说明参数读反了。"}],
        "错例不是算错，是把参数的角色读反了。")))
    sims = [
        ("s12", "实验一：只动 a，线怎么变", "a=1、b=0", "先固定 b，只拖 a；看方向与陡峭程度。", {"a": 1, "b": 0, "showGrid": True}, "拖动 a：方向、陡峭程度会同时变；b 仍是 0。"),
        ("s13", "实验二：a 变号", "a=-1、b=2", "只改 a 的符号，比较两条线。", {"a": -1, "b": 2, "showGrid": True}, "a 从正变负，直线从上升变下降；b 没动。"),
        ("s14", "实验三：只动 b", "a=0.5、b=-1", "固定 a，只拖 b；看整条线上下平移。", {"a": 0.5, "b": -1, "showGrid": True}, "b 只改变起点，不改变方向；两条线保持平行。"),
    ]
    for sid, title, params_note, lead, params, note in sims:
        scenes.append(scene(sid, "实验", title, "lab", "sim", "sim", {
            "kind": "sim", "kernel": "math.function-grapher",
            "heading": title, "stageTitle": params_note,
            "lead": lead, "params": params, "controls": ["a", "b", "showGrid"],
            "predict": "先预测，再拖动；每次只改一个量。",
            "staticNote": "静态投影固定展示三组 a、b 的图像；交互版可拖动 a、b。",
            "caption": note,
        }))
    scenes.append(scene("s15", "总结", "一张图带走一次函数", "paper", "teach-demo", "recap", {
        "heading": "一张图带走一次函数",
        "formulaKicker": "一条直线 + 两个参数",
        "formula": "y = ax + b",
        "formulaNote": "a 定方向与陡峭，b 定起点；交点令 y=0。",
        "points": [
            {"title": "看方向", "body": "a>0 上升，a<0 下降；|a| 越大越陡。"},
            {"title": "看起点", "body": "b 是 x=0 时的 y 值；b 变，线只上下平移。"},
            {"title": "看交点", "body": "令 y=0，解 ax+b=0；交点坐标就是方程的根。"},
        ],
        "closing": "先读图，再写式；先 a 后 b。",
        "workedLabel": "例题 · 两点定式",
        "worked": "(0,1)、(2,5) → a=2，b=1 → y=2x+1。",
        "caption": "公式只有一行，方向、起点、交点各一条。",
    }))
    scenes.append(case_motion("s16", "总结：三句话，一张墙", "总结：三句话，一张墙", "把方向、起点、交点钉在同一张图上。", motion_variant(
        "总结：三句话，一张墙", "最后一页，只看三条线", "三条线分别代表三种读法；不要背句子，读图。",
        axes() + [
            line_actor("l1", 1, 1, -4, 3, "#F2C66D"),
            line_actor("l2", -1, 2, -2, 4, "#8FA9E8"),
            line_actor("l3", 2, -2, -1, 3, "#6FD3C7"),
            {"id": "k1", "type": "text", "x": fx(-3.7), "y": fy(-3.25), "text": "a>0 · 上升", "size": 15, "fill": "#F2C66D", "opacity": 0, "anchor": "start"},
            {"id": "k2", "type": "text", "x": fx(-0.6), "y": fy(-3.25), "text": "a<0 · 下降", "size": 15, "fill": "#8FA9E8", "opacity": 0, "anchor": "start"},
            {"id": "k3", "type": "text", "x": fx(2.2), "y": fy(-3.25), "text": "b<0 · 起点下移", "size": 15, "fill": "#6FD3C7", "opacity": 0, "anchor": "start"},
        ], base_motion([], [("l1", 300), ("l2", 800), ("l3", 1300), ("k1", 1700), ("k2", 1900), ("k3", 2100)], 5000),
        5000,
        {"at": 4200, "kicker": "FREEZE · 收束", "formula": "y = ax + b", "takeaway": "方向看 a，起点看 b，交点令 y=0。", "position": "center", "compact": True},
        [{"at": 0, "kicker": "01 · 三条线", "text": "同一条公式，三种参数组合。"}, {"at": 1700, "kicker": "02 · 三个读法", "text": "方向、起点、交点。"}, {"at": 2500, "kicker": "03 · 带走", "text": "读图顺序：先 a，后 b，再交点。"}],
        "三句话不是口号，是三次看图动作。")))
    scenes.append(scene("s17", "发散", "先看 a，再看 b", "cinematic", "teach-demo", "quote", {
        "heading": "先看 a，再看 b",
        "quote": "看到一条直线，先问方向，再问起点；最后才问它与 x 轴交在哪里。",
        "author": "星火课堂", "source": "一次函数 · 收束",
        "note": "公式忘了一半，这套读图顺序还能把你拉回来。",
        "caption": "顺序比口诀可靠。",
    }))
    scenes.append(scene("s18", "发散", "今晚三次：读、画、判", "paper", "teach-demo", "bullets", {
        "heading": "今晚三次：读、画、判",
        "lead": "每次 5 分钟，做完在纸上留一个数。",
        "points": [
            {"title": "读一次", "body": "给一条 y=ax+b 的图像，读出 a 的符号、b 的值和与 x 轴的交点。"},
            {"title": "画一次", "body": "给定 a=-2、b=3，先画草图，再用两点验证。"},
            {"title": "判一次", "body": "判断 y=3x-1 与 y=3x+2 是否平行；说出理由。"},
        ],
        "aside": "下一课：一次函数与方程、不等式。",
        "caption": "三次动作，分别覆盖读图、画图、判断。",
    }))
    for s in scenes[8:11]:
        s["act"] = "例题"
    scenes[14]["act"] = "总结"
    scenes[15]["act"] = "总结"
    return scenes


# ---------- 圆的切线 ----------

def circle_actors(r: float = 150, d: float = 200, line_color: str = "#F2C66D") -> list[dict]:
    cx, cy = 500, 300
    line_y = cy + d
    return [
        {"id": "circle", "type": "circle", "cx": cx, "cy": cy, "r": r, "fill": "rgba(111,211,199,.04)", "stroke": "rgba(111,211,199,.55)", "strokeWidth": 2},
        {"id": "center", "type": "circle", "cx": cx, "cy": cy, "r": 4, "fill": "#6FD3C7", "stroke": "#6FD3C7", "opacity": 0},
        {"id": "line", "type": "line", "x1": 130, "y1": line_y, "x2": 870, "y2": line_y, "stroke": line_color, "strokeWidth": 3, "opacity": 0},
        {"id": "radius", "type": "line", "x1": cx, "y1": cy, "x2": cx, "y2": line_y, "stroke": "rgba(143,169,232,.8)", "strokeWidth": 2, "opacity": 0, "strokeDasharray": "7 6"},
        {"id": "dLabel", "type": "text", "x": cx + 12, "y": (cy + line_y) / 2, "text": f"d = {int(d)}", "size": 18, "fill": "#8FA9E8", "opacity": 0, "anchor": "start"},
        {"id": "rLabel", "type": "text", "x": cx - 58, "y": cy - 12, "text": f"r = {int(r)}", "size": 16, "fill": "#6FD3C7", "opacity": 0},
    ]


def tangent_page(sid: str, act: str, title: str, heading: str, lead: str, d: float, line_color: str, freeze: dict, beats: list[dict], caption: str) -> dict:
    variant = motion_variant(heading, f"d = {int(d)} · r = 150", lead, circle_actors(150, d, line_color), [
        fade("circle", 0, 500), fade("center", 0, 500), fade("line", 300), fade("radius", 1000),
        fade("dLabel", 1300), fade("rLabel", 1500),
    ], 4800, freeze, beats, caption)
    return scene(sid, act, title, "blueprint", "teach-demo", "motion", variant,
                 atoms=[{"type": "anim.teach", "target": "motion-stage"}])


def tangent_pages() -> list[dict]:
    scenes: list[dict] = []
    scenes.append(scene("s1", "导入", "一条直线，什么时候相切", "cinematic", "title-hero", "cover", {
        "align": "center", "deco": "edge", "visual": "none",
        "coverTags": ["18 页", "6 段", "3 个实验", "可离线"],
        "coverLead": "从 d 与 r 的关系出发：先看交点，再判相切，最后用垂直与等长收束。",
    }, atoms=[{"type": "text.typein", "target": "s1-title", "text": "经过圆上一点，一定相切吗？", "speed": 42}]))
    scenes.append(scene("s2", "导入", "先别急着说相切", "cinematic", "teach-demo", "quote", {
        "heading": "先别急着说相切",
        "quote": "直线经过圆上一点，它一定和圆相切吗？还可能是什么？",
        "author": "星火课堂", "source": "圆的切线 · 长课开场",
        "note": "先让学生画三种情况；不要一上来就给 d=r。",
        "caption": "先制造“过一点也不一定相切”的冲突。",
    }))
    scenes.append(scene("s3", "导入", "先看三件事", "blueprint", "teach-demo", "bullets", {
        "heading": "先看三件事",
        "lead": "这一课把“相切”拆成三个可验证的条件。",
        "points": [
            {"title": "看交点", "body": "d>r 相离，d=r 相切，d<r 相交；先数公共点。"},
            {"title": "看垂直", "body": "切线垂直于过切点的半径；这是判定，也是作图依据。"},
            {"title": "看等长", "body": "从圆外一点引两条切线，切线长相等；证明靠全等。"},
        ],
        "aside": "先数交点，再找垂直，最后用等长；三步各有各的题。",
        "caption": "三个问题，对应三次判定。",
    }))
    scenes.append(tangent_page("s4", "讲解", "d>r：直线在圆外", "d>r：直线在圆外", "先看没有公共点的情况。", 200, "#F18A8A", {
        "at": 3800, "kicker": "FREEZE · 相离", "formula": "d > r → 0 个公共点", "takeaway": "直线在圆外，永远碰不到圆。", "position": "right"}, [
        {"at": 0, "kicker": "01 · 圆", "text": "先画圆与圆心。"}, {"at": 900, "kicker": "02 · 量 d", "text": "圆心到直线的距离 d=200。"}, {"at": 2000, "kicker": "03 · 比 r", "text": "d>r，没有公共点。"}], "先看距离，再看交点；d 比 r 大，直线在圆外。"))
    scenes.append(tangent_page("s5", "讲解", "d=r：只有一个公共点", "d=r：只有一个公共点", "把直线慢慢推向圆，直到只碰一次。", 150, "#F2C66D", {
        "at": 3800, "kicker": "FREEZE · 相切", "formula": "d = r → 1 个公共点", "takeaway": "相切不是“看起来碰到”，是 d 恰好等于 r。", "position": "right"}, [
        {"at": 0, "kicker": "01 · 推近", "text": "直线从圆外向内推。"}, {"at": 1200, "kicker": "02 · 碰一次", "text": "d 缩短到 r=150。"}, {"at": 2400, "kicker": "03 · 切点", "text": "只有一个公共点，叫切点。"}], "相切的标志不是“碰到了”，是 d=r。"))
    scenes.append(tangent_page("s6", "讲解", "d<r：两个公共点", "d<r：两个公共点", "继续向内推，直线穿过圆。", 100, "#6FD3C7", {
        "at": 3800, "kicker": "FREEZE · 相交", "formula": "d < r → 2 个公共点", "takeaway": "穿过圆就是割线；两个交点，不是切线。", "position": "right"}, [
        {"at": 0, "kicker": "01 · 再推", "text": "d 继续变小。"}, {"at": 1000, "kicker": "02 · 穿入", "text": "d<r，出现两个交点。"}, {"at": 2300, "kicker": "03 · 割线", "text": "这条线叫割线，不叫切线。"}], "d<r 时有两个交点，切线不背这个锅。"))
    scenes.append(case_motion("s7", "切线垂直于过切点的半径", "切线垂直于过切点的半径", "切点处，半径与切线成 90°。", motion_variant(
        "切线垂直于过切点的半径", "把“相切”翻译成垂直", "先找切点，再连半径，最后看角。",
        [
            {"id": "circle", "type": "circle", "cx": 500, "cy": 300, "r": 150, "fill": "rgba(111,211,199,.04)", "stroke": "rgba(111,211,199,.55)", "strokeWidth": 2},
            {"id": "center", "type": "circle", "cx": 500, "cy": 300, "r": 4, "fill": "#6FD3C7", "stroke": "#6FD3C7", "opacity": 0},
            {"id": "line", "type": "line", "x1": 130, "y1": 450, "x2": 870, "y2": 450, "stroke": "#F2C66D", "strokeWidth": 3, "opacity": 0},
            {"id": "radius", "type": "line", "x1": 500, "y1": 300, "x2": 500, "y2": 450, "stroke": "#8FA9E8", "strokeWidth": 2, "opacity": 0},
            {"id": "right", "type": "path", "d": "M500,430 L520,430 L520,450", "fill": "none", "stroke": "#6FD3C7", "strokeWidth": 2, "opacity": 0},
            {"id": "pLabel", "type": "text", "x": 520, "y": 470, "text": "切点 P", "size": 18, "fill": "#F2C66D", "opacity": 0, "anchor": "start"},
            {"id": "oLabel", "type": "text", "x": 478, "y": 286, "text": "O", "size": 18, "fill": "#6FD3C7", "opacity": 0},
            {"id": "angle", "type": "text", "x": 540, "y": 405, "text": "90°", "size": 18, "fill": "#6FD3C7", "opacity": 0, "anchor": "start"},
        ], [fade("circle", 0, 500), fade("center", 0, 500), fade("line", 300), fade("radius", 900), fade("right", 1600), fade("pLabel", 1900), fade("oLabel", 2100), fade("angle", 2300)], 4800,
        {"at": 4000, "kicker": "FREEZE · 垂直", "formula": "OP ⟂ l", "takeaway": "切线垂直于过切点的半径；这是判定的核心。", "position": "right"},
        [{"at": 0, "kicker": "01 · 切点", "text": "直线与圆只有一个公共点 P。"}, {"at": 900, "kicker": "02 · 连半径", "text": "连接 OP。"}, {"at": 2100, "kicker": "03 · 看角", "text": "OP 与切线成 90°。"}], "相切的几何翻译：半径垂直于切线。")))
    scenes.append(case_motion("s8", "两条切线，长度相等", "两条切线，长度相等", "从圆外一点引两条切线，切线长相等。", motion_variant(
        "两条切线，长度相等", "圆外一点 P，引出两条切线", "先画两条切线，再证两个直角三角形全等。",
        [
            {"id": "circle", "type": "circle", "cx": 500, "cy": 300, "r": 150, "fill": "rgba(111,211,199,.04)", "stroke": "rgba(111,211,199,.55)", "strokeWidth": 2},
            {"id": "center", "type": "circle", "cx": 500, "cy": 300, "r": 4, "fill": "#6FD3C7", "stroke": "#6FD3C7", "opacity": 0},
            {"id": "P", "type": "circle", "cx": 800, "cy": 300, "r": 6, "fill": "#F2C66D", "stroke": "#F2C66D", "opacity": 0},
            {"id": "t1", "type": "line", "x1": 800, "y1": 300, "x2": 575, "y2": 170, "stroke": "#F2C66D", "strokeWidth": 2.5, "opacity": 0},
            {"id": "t2", "type": "line", "x1": 800, "y1": 300, "x2": 575, "y2": 430, "stroke": "#F2C66D", "strokeWidth": 2.5, "opacity": 0},
            {"id": "r1", "type": "line", "x1": 500, "y1": 300, "x2": 575, "y2": 170, "stroke": "#8FA9E8", "strokeWidth": 1.8, "opacity": 0, "strokeDasharray": "6 5"},
            {"id": "r2", "type": "line", "x1": 500, "y1": 300, "x2": 575, "y2": 430, "stroke": "#8FA9E8", "strokeWidth": 1.8, "opacity": 0, "strokeDasharray": "6 5"},
            {"id": "pLabel", "type": "text", "x": 808, "y": 286, "text": "P", "size": 18, "fill": "#F2C66D", "opacity": 0, "anchor": "start"},
            {"id": "aT", "type": "text", "x": 690, "y": 220, "text": "PA", "size": 16, "fill": "#F2C66D", "opacity": 0},
            {"id": "bT", "type": "text", "x": 690, "y": 380, "text": "PB", "size": 16, "fill": "#F2C66D", "opacity": 0},
            {"id": "eq", "type": "text", "x": 690, "y": 120, "text": "PA = PB", "size": 24, "fill": "#6FD3C7", "opacity": 0, "anchor": "start"},
        ], [fade("circle", 0, 500), fade("center", 0, 500), fade("P", 400), fade("t1", 900), fade("t2", 1200), fade("r1", 1600), fade("r2", 1800), fade("pLabel", 2100), fade("aT", 2300), fade("bT", 2500), fade("eq", 2800)], 5200,
        {"at": 4400, "kicker": "FREEZE · 等长", "formula": "PA = PB", "takeaway": "两条切线长相等；证明靠两个直角三角形全等。", "position": "right"},
        [{"at": 0, "kicker": "01 · 圆外一点", "text": "P 在圆外，能引两条切线。"}, {"at": 900, "kicker": "02 · 两条切线", "text": "PA、PB 分别切于 A、B。"}, {"at": 2800, "kicker": "03 · 等长", "text": "PA=PB，因为 △OAP ≌ △OBP。"}], "两条切线不是对称好看，是长度真的相等。")))
    scenes.append(case_motion("s9", "例题：d=5，r=3，相切吗", "例题：d=5，r=3，相切吗", "先比较 d 与 r，再数公共点。", motion_variant(
        "例题：d=5，r=3，相切吗", "先量距离，再下结论", "d 比 r 大还是小？先判断，再画图。",
        circle_actors(150, 230, "#F18A8A"),
        [fade("circle", 0, 500), fade("center", 0, 500), fade("line", 300), fade("radius", 900), fade("dLabel", 1200), fade("rLabel", 1400)], 4600,
        {"at": 3800, "kicker": "FREEZE · 判断", "formula": "d=5 > r=3 → 相离", "takeaway": "先比较 d 与 r，不要凭图猜。", "position": "right"},
        [{"at": 0, "kicker": "01 · 读题", "text": "d=5，r=3。"}, {"at": 1200, "kicker": "02 · 比较", "text": "5>3，d>r。"}, {"at": 2600, "kicker": "03 · 结论", "text": "没有公共点，不是相切。"}], "先比大小，再看图；结论不靠眼力。")))
    scenes.append(case_motion("s10", "例题：证明一条线是切线", "例题：证明一条线是切线", "已知半径与直线垂直，求证相切。", motion_variant(
        "例题：证明一条线是切线", "从垂直推出相切", "已知 OP ⟂ l，且 P 在圆上；求证 l 是切线。",
        [
            {"id": "circle", "type": "circle", "cx": 500, "cy": 300, "r": 150, "fill": "rgba(111,211,199,.04)", "stroke": "rgba(111,211,199,.55)", "strokeWidth": 2},
            {"id": "center", "type": "circle", "cx": 500, "cy": 300, "r": 4, "fill": "#6FD3C7", "stroke": "#6FD3C7", "opacity": 0},
            {"id": "line", "type": "line", "x1": 130, "y1": 450, "x2": 870, "y2": 450, "stroke": "#F2C66D", "strokeWidth": 3, "opacity": 0},
            {"id": "radius", "type": "line", "x1": 500, "y1": 300, "x2": 500, "y2": 450, "stroke": "#8FA9E8", "strokeWidth": 2, "opacity": 0},
            {"id": "right", "type": "path", "d": "M500,430 L520,430 L520,450", "fill": "none", "stroke": "#6FD3C7", "strokeWidth": 2, "opacity": 0},
            {"id": "pLabel", "type": "text", "x": 520, "y": 470, "text": "P", "size": 18, "fill": "#F2C66D", "opacity": 0, "anchor": "start"},
            {"id": "proof", "type": "text", "x": 690, "y": 120, "text": "OP ⟂ l，且 OP=r", "size": 18, "fill": "#6FD3C7", "opacity": 0, "anchor": "start"},
            {"id": "concl", "type": "text", "x": 690, "y": 160, "text": "所以 l 与圆相切", "size": 18, "fill": "#F2C66D", "opacity": 0, "anchor": "start"},
        ], [fade("circle", 0, 500), fade("center", 0, 500), fade("line", 300), fade("radius", 900), fade("right", 1500), fade("pLabel", 1800), fade("proof", 2200), fade("concl", 2500)], 5000,
        {"at": 4200, "kicker": "FREEZE · 判定", "formula": "OP ⟂ l 且 OP=r → 相切", "takeaway": "垂直 + 半径，就是切线的判定入口。", "position": "right"},
        [{"at": 0, "kicker": "01 · 已知", "text": "P 在圆上，OP 是半径。"}, {"at": 1500, "kicker": "02 · 垂直", "text": "OP 与 l 成 90°。"}, {"at": 2500, "kicker": "03 · 结论", "text": "l 与圆只有一个公共点 P，所以相切。"}], "证明不是算角度，是把“垂直 + 半径”翻译成“相切”。")))
    scenes.append(case_motion("s11", "例题：两条切线长", "例题：两条切线长", "OP=10，r=6，求切线长。", motion_variant(
        "例题：两条切线长", "先画直角三角形，再用勾股", "切线长 = √(OP² - r²)。",
        [
            {"id": "circle", "type": "circle", "cx": 500, "cy": 300, "r": 150, "fill": "rgba(111,211,199,.04)", "stroke": "rgba(111,211,199,.55)", "strokeWidth": 2},
            {"id": "center", "type": "circle", "cx": 500, "cy": 300, "r": 4, "fill": "#6FD3C7", "stroke": "#6FD3C7", "opacity": 0},
            {"id": "P", "type": "circle", "cx": 760, "cy": 300, "r": 6, "fill": "#F2C66D", "stroke": "#F2C66D", "opacity": 0},
            {"id": "t1", "type": "line", "x1": 760, "y1": 300, "x2": 575, "y2": 170, "stroke": "#F2C66D", "strokeWidth": 2.5, "opacity": 0},
            {"id": "t2", "type": "line", "x1": 760, "y1": 300, "x2": 575, "y2": 430, "stroke": "#F2C66D", "strokeWidth": 2.5, "opacity": 0},
            {"id": "op", "type": "line", "x1": 500, "y1": 300, "x2": 760, "y2": 300, "stroke": "#8FA9E8", "strokeWidth": 1.8, "opacity": 0, "strokeDasharray": "6 5"},
            {"id": "r1", "type": "line", "x1": 500, "y1": 300, "x2": 575, "y2": 170, "stroke": "#8FA9E8", "strokeWidth": 1.8, "opacity": 0, "strokeDasharray": "6 5"},
            {"id": "eq", "type": "text", "x": 690, "y": 120, "text": "PA = √(10² - 6²) = 8", "size": 18, "fill": "#6FD3C7", "opacity": 0, "anchor": "start"},
            {"id": "eq2", "type": "text", "x": 690, "y": 160, "text": "PB = PA = 8", "size": 18, "fill": "#F2C66D", "opacity": 0, "anchor": "start"},
        ], [fade("circle", 0, 500), fade("center", 0, 500), fade("P", 400), fade("t1", 900), fade("t2", 1200), fade("op", 1500), fade("r1", 1800), fade("eq", 2200), fade("eq2", 2500)], 5000,
        {"at": 4200, "kicker": "FREEZE · 计算", "formula": "PA = PB = √(OP²-r²)", "takeaway": "先构造直角三角形，再用勾股；两条切线长相等。", "position": "right"},
        [{"at": 0, "kicker": "01 · 已知", "text": "OP=10，r=6。"}, {"at": 1500, "kicker": "02 · 直角三角形", "text": "OA ⟂ PA，所以 △OAP 是直角三角形。"}, {"at": 2500, "kicker": "03 · 求长", "text": "PA=√(100-36)=8。"}], "切线长不是量出来的，是勾股算出来的。")))
    for sid, title, d, note in [
        ("s12", "实验一：d>r", 200, "d 比 r 大，直线在圆外，没有公共点。"),
        ("s13", "实验二：d=r", 150, "d 恰好等于 r，直线与圆只有一个公共点。"),
        ("s14", "实验三：d<r", 100, "d 比 r 小，直线穿过圆，有两个公共点。"),
    ]:
        scenes.append(scene(sid, "实验", title, "lab", "sim", "sim", {
            "kind": "sim", "kernel": "geometry.tangent",
            "heading": title, "stageTitle": f"r=150 · d={d}",
            "lead": "先预测公共点数量，再拖动 d 与 r。",
            "params": {"r": 150, "d": d}, "controls": ["d", "r"],
            "predict": "先预测，再拖动；每次只改一个量。",
            "staticNote": "静态投影固定展示三种位置关系；交互版可拖动 d 与 r。",
            "caption": note,
        }))
    scenes.append(scene("s15", "总结", "一张图带走切线判定", "paper", "teach-demo", "recap", {
        "heading": "一张图带走切线判定",
        "formulaKicker": "先比较，再判定",
        "formula": "d = r ⇔ 相切",
        "formulaNote": "d>r 相离，d<r 相交；相切时半径垂直于切线。",
        "points": [
            {"title": "看距离", "body": "先量圆心到直线的距离 d，再和半径 r 比较。"},
            {"title": "看垂直", "body": "切线垂直于过切点的半径；这是判定与作图的核心。"},
            {"title": "看等长", "body": "圆外一点引两条切线，切线长相等；用两个直角三角形全等证明。"},
        ],
        "closing": "先数交点，再找垂直，最后用等长。",
        "workedLabel": "例题 · 切线长",
        "worked": "OP=10，r=6 → PA=PB=8。",
        "caption": "公式只有一行，距离、垂直、等长各一条。",
    }))
    scenes.append(case_motion("s16", "总结：三种位置，一张墙", "总结：三种位置，一张墙", "把 d>r、d=r、d<r 钉在同一张图上。", motion_variant(
        "总结：三种位置，一张墙", "最后一页，只看三个 d", "三条水平线，三种位置关系；不要背句子，看交点。",
        [
            {"id": "c1", "type": "circle", "cx": 240, "cy": 300, "r": 80, "fill": "rgba(111,211,199,.04)", "stroke": "rgba(111,211,199,.5)", "strokeWidth": 1.8},
            {"id": "l1", "type": "line", "x1": 100, "y1": 520, "x2": 380, "y2": 520, "stroke": "#F18A8A", "strokeWidth": 2.5},
            {"id": "c2", "type": "circle", "cx": 500, "cy": 300, "r": 80, "fill": "rgba(111,211,199,.04)", "stroke": "rgba(111,211,199,.5)", "strokeWidth": 1.8},
            {"id": "l2", "type": "line", "x1": 360, "y1": 380, "x2": 640, "y2": 380, "stroke": "#F2C66D", "strokeWidth": 2.5},
            {"id": "c3", "type": "circle", "cx": 760, "cy": 300, "r": 80, "fill": "rgba(111,211,199,.04)", "stroke": "rgba(111,211,199,.5)", "strokeWidth": 1.8},
            {"id": "l3", "type": "line", "x1": 620, "y1": 340, "x2": 900, "y2": 340, "stroke": "#6FD3C7", "strokeWidth": 2.5},
            {"id": "k1", "type": "text", "x": 240, "y": 540, "text": "d>r · 相离", "size": 16, "fill": "#F18A8A", "opacity": 0},
            {"id": "k2", "type": "text", "x": 500, "y": 400, "text": "d=r · 相切", "size": 16, "fill": "#F2C66D", "opacity": 0},
            {"id": "k3", "type": "text", "x": 760, "y": 330, "text": "d<r · 相交", "size": 16, "fill": "#6FD3C7", "opacity": 0},
            {"id": "wall", "type": "text", "x": 500, "y": 120, "text": "d = r ⇔ 相切", "size": 26, "fill": "#F2C66D", "opacity": 0},
        ], [fade("c1", 0, 500), fade("l1", 500), fade("k1", 900), fade("c2", 1300, 500), fade("l2", 1600), fade("k2", 1900), fade("c3", 2300, 500), fade("l3", 2600), fade("k3", 2800), fade("wall", 3100)], 5200,
        {"at": 4400, "kicker": "FREEZE · 收束", "formula": "d = r ⇔ 相切", "takeaway": "先看 d 与 r，再看交点；等号才是切。", "position": "center", "compact": True},
        [{"at": 0, "kicker": "01 · 相离", "text": "d>r，没有公共点。"}, {"at": 1600, "kicker": "02 · 相切", "text": "d=r，只有一个公共点。"}, {"at": 2800, "kicker": "03 · 相交", "text": "d<r，有两个公共点。"}], "三种位置不是三种图，是同一个 d 的三档。")))
    scenes.append(scene("s17", "发散", "先量 d，再看 r", "cinematic", "teach-demo", "quote", {
        "heading": "先量 d，再看 r",
        "quote": "判定相切，先量圆心到直线的距离；再看它和半径是不是相等。",
        "author": "星火课堂", "source": "圆的切线 · 收束",
        "note": "公式忘了一半，这套判定顺序还能把你拉回来。",
        "caption": "顺序比口诀可靠。",
    }))
    scenes.append(scene("s18", "发散", "今晚三次：量、判、讲", "paper", "teach-demo", "bullets", {
        "heading": "今晚三次：量、判、讲",
        "lead": "每次 5 分钟，做完在纸上留一个数。",
        "points": [
            {"title": "量一次", "body": "画一个圆和一条直线，量出 d 与 r，判断位置关系。"},
            {"title": "判一次", "body": "给 d=4、r=3 和 d=3、r=3 两组数据，分别判断。"},
            {"title": "讲一次", "body": "用自己的话讲清“为什么 d=r 只有一个公共点”。"},
        ],
        "aside": "下一课：切线的性质与三角形内切圆。",
        "caption": "三次动作，分别覆盖量、判、讲。",
    }))
    for s in scenes[8:11]:
        s["act"] = "例题"
    scenes[14]["act"] = "总结"
    scenes[15]["act"] = "总结"
    return scenes


def teaching_block(pages: dict, minutes: dict, acts: list[tuple[str, str, int, list[str]]]) -> dict:
    return {
        "version": "M18.1",
        "totalMinutes": 40,
        "acts": [{"id": aid, "name": name, "minutes": m, "scenes": sids} for aid, name, m, sids in acts],
        "pages": pages,
    }


def build_teaching(kind: str, scenes: list[dict]) -> dict:
    if kind == "function":
        notes = {
            "s1": ("先不要报出 y=ax+b。让学生看 y=2x+1：这条线为什么向右上走？", "如果只看图，你能说出 a 和 b 分别是多少吗？", "把 b 当斜率，是本节最常见的读图错误。", "停在起点 (0,1)，让学生用手指向右走一步。"),
            "s2": ("先让学生猜 a、b 各管什么；猜错不急着纠正，留在图里验证。", "a 和 b，谁决定方向？谁决定起点？", "参数名称不等于作用；先看变化，再命名。", "停 10 秒，让同桌互相说一次猜测。"),
            "s3": ("把三个观察量亮出来：方向、起点、交点。后面每一页只回答其中一个。", "如果只能先看一个量，你选哪一个？", "不要一上来就代两点求式；先建立图像直觉。", "让学生把三个词写在纸上。"),
            "s4": ("从两个点画线：x=0 与 x=1；先看点，再看整条线。", "每向右 1，y 变了多少？", "把“线往上走”直接说成 a=1，跳过“变化量”的观察。", "停在两个点上，让学生读坐标。"),
            "s5": ("两条线只改 a 的符号；先看方向，不看高低。", "a 从 1 变成 -1，直线发生了什么？", "把下降说成“线变矮了”，而不是“方向反了”。", "让学生用手比划两条线的方向。"),
            "s6": ("固定 a，只改 b；先找 x=0 时的起点。", "b 改变时，直线的方向变了吗？", "把 b 当成斜率，或把“上下平移”说成“旋转”。", "停在两条线的起点，让学生读出 b。"),
            "s7": ("把斜率拆成 rise/run：水平 1，竖直 2。", "a=2 在图上对应哪两条边？", "把斜线长度当成斜率；斜率是比值，不是长度。", "让学生用手指沿三角形走一遍。"),
            "s8": ("令 y=0，把图像问题写成方程；交点是方程的解。", "为什么求 x 轴交点要令 y=0？", "把交点坐标写成 (0,-1)，横纵坐标颠倒。", "停在交点，让学生先读坐标再解方程。"),
            "s9": ("两点定 a，一点定 b；先算变化率，再代 x=0。", "先算 a 还是先算 b？为什么？", "用错点求 b，或把 (2,5) 直接当 b。", "让学生先写 a 的算式，再写 b。"),
            "s10": ("先读 b，再读 a 的符号和陡峭；从图像倒推式子。", "不看表格，你能从图直接读出 b 吗？", "只读一个点就写式，忽略方向。", "停在 y 轴截距，让学生读 b。"),
            "s11": ("把 b 当斜率的错线画出来，与正确线对照；错在角色，不在计算。", "两条线为什么方向不同？", "把参数角色读反，却以为是自己算错了。", "停在两条线的起点，让学生指出哪条是错线。"),
            "s12": ("固定 b=0，只拖 a；先预测方向，再动手。", "a 变大时，线变陡还是变平？", "把 |a| 变大说成“线变长”。", "拖到 a=2，停住，让学生读方向。"),
            "s13": ("只改 a 的符号，b 保持 2；观察方向翻转。", "a 变号后，线会经过哪些象限？", "把 a 变号当成 b 变号。", "停在 a=-1，让学生说方向。"),
            "s14": ("固定 a=0.5，只拖 b；观察整条线上下平移。", "b 变小，线往哪边移？", "把平移说成旋转。", "拖到 b=-1，停住，比较两条线。"),
            "s15": ("用一张图收三件事：方向、起点、交点；不要背长句。", "如果只记一个动作，你选看方向还是看起点？", "把公式背下来，却不会从图读参数。", "让学生用 30 秒复述三个读法。"),
            "s16": ("三条线三种参数组合；把方向、起点、交点钉在同一张图上。", "三条线里，哪一条能直接读出 b<0？", "把三条线当成三道互不相关的题。", "停在墙上，让学生指图说结论。"),
            "s17": ("收束成读图顺序：先 a，后 b，再交点。", "为什么不是先看交点？", "顺序反了，容易把截距当斜率。", "让学生闭眼复述顺序。"),
            "s18": ("三次作业分别覆盖读、画、判；每次只留一个数。", "三次里哪一次最难？为什么？", "把三次都做成重复计算，没有读图与判断。", "下课前收束：先读图，再写式。"),
        }
    else:
        notes = {
            "s1": ("先不要给 d=r。让学生看“经过圆上一点”的三种画法，制造冲突。", "经过圆上一点的直线，一定是切线吗？", "把“经过切点”当成“相切”的充分条件。", "停在圆与点，让学生先画一条线。"),
            "s2": ("先让学生画：经过圆上一点，可能相切，也可能穿过圆。", "除了相切，还可能是什么关系？", "只想到相切，忽略割线。", "停 10 秒，让同桌互画一种反例。"),
            "s3": ("把三个判定入口亮出来：d 与 r、半径垂直、两条切线等长。", "如果只能先量一个量，你量什么？", "一上来就背“垂直于半径”，不知道为什么。", "让学生把三个词写在纸上。"),
            "s4": ("d=200、r=150；先看距离，再看公共点。", "d 比 r 大，直线和圆有几个公共点？", "把“没有交点”说成“相切”。", "停在直线与圆外，让学生数交点。"),
            "s5": ("把直线推到 d=r；只碰一次，叫切点。", "d 缩小到多少时，正好只有一个公共点？", "把“看起来碰到”当成 d=r。", "停在切点，让学生指出公共点只有一个。"),
            "s6": ("继续推到 d<r；出现两个交点，叫割线。", "d 再变小，公共点数量怎么变？", "把割线也叫切线。", "停在两个交点，让学生数公共点。"),
            "s7": ("切点处连半径；半径与切线成 90°。", "为什么切线一定垂直于半径？", "只记“垂直”，不会把垂直翻译成相切。", "停在直角标记，让学生用手指比 90°。"),
            "s8": ("圆外一点引两条切线；先画，再证两个直角三角形全等。", "PA 和 PB 为什么相等？", "把两条切线画得不一样长，凭眼睛判断。", "停在两条切线，让学生找两个全等三角形。"),
            "s9": ("d=5、r=3；先比较，再下结论。", "5 和 3 哪个大？所以是什么关系？", "看图猜，不比较 d 与 r。", "停在 d 标注，让学生先读数字。"),
            "s10": ("已知 OP ⟂ l 且 P 在圆上；把“垂直 + 半径”翻译成“相切”。", "证明相切，需要哪两个条件？", "只写垂直，忘记 P 在圆上。", "停在直角标记，让学生说两个条件。"),
            "s11": ("OP=10、r=6；先构造直角三角形，再用勾股。", "切线长为什么等于 √(OP²-r²)？", "把 OP 当切线长，或忘记开方。", "停在直角三角形，让学生指斜边。"),
            "s12": ("r=150、d=200；先预测，再拖动。", "d 比 r 大，公共点有几个？", "把相离说成相切。", "拖到 d=200，停住，让学生数交点。"),
            "s13": ("只改 d 到 150；观察“只碰一次”。", "d 等于 r 时，公共点有几个？", "把“一个公共点”说成“没有公共点”。", "停在切点，让学生指出唯一公共点。"),
            "s14": ("继续改 d 到 100；观察两个交点。", "d 比 r 小，直线叫什么？", "把割线说成切线。", "停在两个交点，让学生数公共点。"),
            "s15": ("用一张图收三件事：d 与 r、半径垂直、两条切线等长。", "如果只记一个判定，你选哪一个？", "把三个判定混成一句话，条件和结论不清。", "让学生用 30 秒复述三个判定。"),
            "s16": ("三种位置钉在一张图上；先看 d，再看交点。", "哪一条线表示 d=r？为什么？", "把三种图当成三个孤立结论。", "停在墙上，让学生指图说位置关系。"),
            "s17": ("收束成判定顺序：先量 d，再看 r，最后看等号。", "为什么先量 d，而不是先看交点？", "顺序反了，容易把“经过一点”当相切。", "让学生闭眼复述顺序。"),
            "s18": ("三次作业分别覆盖量、判、讲；每次只留一个数。", "三次里哪一次最难？为什么？", "把三次都做成重复画图，没有判断与讲解。", "下课前收束：先量 d，再看 r。"),
        }
    pages = {}
    for sid, (note, ask, misconception, pause) in notes.items():
        pages[sid] = {"minutes": 0, "note": note, "ask": ask, "misconception": misconception, "pause": pause}
    # 18 页分钟：导入 5 / 讲解 13 / 例题 8 / 实验 8 / 总结 3 / 发散 3
    minute_map = [1.5, 2, 1.5] + [2.6, 2.6, 2.6, 2.6, 2.6] + [2.7, 2.7, 2.6] + [2.7, 2.7, 2.6] + [1.5, 1.5] + [1.5, 1.5]
    for sid, m in zip([f"s{i}" for i in range(1, 19)], minute_map):
        pages[sid]["minutes"] = m
    acts = [
        ("intro", "导入", 5, ["s1", "s2", "s3"]),
        ("explain", "讲解", 13, ["s4", "s5", "s6", "s7", "s8"]),
        ("example", "例题", 8, ["s9", "s10", "s11"]),
        ("lab", "实验", 8, ["s12", "s13", "s14"]),
        ("recap", "总结", 3, ["s15", "s16"]),
        ("stretch", "发散", 3, ["s17", "s18"]),
    ]
    return teaching_block(pages, {}, acts)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    TEACH.mkdir(parents=True, exist_ok=True)
    for kind, title, audience in [
        ("function", "一次函数：一条直线，两个参数", "八年级"),
        ("tangent", "圆的切线：一条直线什么时候相切", "九年级"),
    ]:
        scenes = function_pages() if kind == "function" else tangent_pages()
        teaching = build_teaching(kind, scenes)
        data = deck(f"{kind}-long", title, audience, scenes, teaching)
        (OUT / f"m18_{kind}_long.ir.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (TEACH / f"m18_{kind}_long.teaching.json").write_text(json.dumps(teaching, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        write_export_file(EXPORTS / f"{kind}-long.html", data, title)
        print(f"{kind}: {len(scenes)} pages, {sum(1 for s in scenes if s['layout'] in ('motion', 'sim'))} animation/sim pages")


if __name__ == "__main__":
    main()


