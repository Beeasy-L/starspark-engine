#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M19 案例导出：把 10 个短案例与 5 门 18–20 页长课统一导出为单文件 HTML。

运行：python studio/export_cases.py
输出：studio/case-exports/*.html + index.json
"""
from __future__ import annotations

import json
from pathlib import Path

from export_html import write_export_file

STUDIO = Path(__file__).resolve().parent
ROOT = STUDIO.parents[1]
LESSONS = STUDIO / "lessons"
SAMPLES = ROOT / "03_引擎实现与数据" / "samples"
OUT = STUDIO / "case-exports"

CASES = [
    {"slug": "derivative", "ir": SAMPLES / "m14" / "m14_math_motion.ir.json", "kind": "数学动画 · 割线变切线", "runtime": "math.motion + anim.teach", "summary": "让割线的第二个点滑向切点：坡度的读数逼近一个数，导数从画面里长出来。"},
    {"slug": "unit-circle", "lesson": "unit-circle-demo", "kind": "交互实验 · 单位圆", "runtime": "math.unit-circle", "summary": "绕一圈，同时读出 cos 与 sin；四个象限的符号不再靠背，而是靠坐标位置。"},
    {"slug": "vector-sum", "lesson": "vector-sum-demo", "kind": "交互实验 · 向量合成", "runtime": "math.vector-sum", "summary": "a 不动，只改 b 的两个分量；看和向量怎样沿平行四边形的对角线走。"},
    {"slug": "series", "ir": SAMPLES / "cases" / "series.ir.json", "kind": "数列 · 等差数列", "runtime": "static + quiz", "summary": "把 1 到 100 倒过来再相加，配对成 101；等差数列的求和公式从这一次“倒序”里长出来。"},
    {"slug": "probability", "ir": SAMPLES / "cases" / "probability.ir.json", "kind": "概率 · 古典概型", "runtime": "static + AI 预设", "summary": "先写全样本空间，再数有利结果；两枚硬币的“一正一反”为什么是 1/2，而不是 1/3。"},
    {"slug": "similar", "ir": SAMPLES / "cases" / "similar.ir.json", "kind": "几何 · 相似三角形", "runtime": "static + table", "summary": "同一时刻的太阳光平行，竿与树都垂直地面；用影子成比例，把树高量出来。"},
    {"slug": "circle-angle", "ir": SAMPLES / "cases" / "circle-angle.ir.json", "kind": "几何 · 圆周角", "runtime": "static + table", "summary": "同一条弧，换一个圆上的观察点，圆周角不变；圆心角是它的 2 倍。"},
    {"slug": "exponential", "ir": SAMPLES / "cases" / "exponential.ir.json", "kind": "代数 · 指数增长", "runtime": "static + table", "summary": "复利每期都乘同一个增长率；1000 元、10% 年利率，第 5 年不是 1500，而是约 1611。"},
    {"slug": "logarithm", "ir": SAMPLES / "cases" / "logarithm.ir.json", "kind": "代数 · 对数", "runtime": "static + table", "summary": "震级每加 1，能量约乘 31.6；对数把乘法翻成加法，数量级一眼能读。"},
    {"slug": "statistics", "ir": SAMPLES / "cases" / "statistics.ir.json", "kind": "统计 · 平均数与方差", "runtime": "static + table", "summary": "两个班平均分都是 80，不代表水平一样；方差把“稳不稳”说出来。"},
    {"slug": "pythagoras-long", "ir": SAMPLES / "m12" / "m12_pythagoras_long.ir.json", "kind": "长课 01 · 20 页", "runtime": "anim.teach + geometry.pythagoras-squares", "summary": "从绳结、面积重排到逆定理：20 页跟着一根绳子走，每一页都落回同一个 c²。"},
    {"slug": "quadratic-long", "ir": SAMPLES / "m12" / "m12_quadratic_long.ir.json", "kind": "长课 02 · 19 页", "runtime": "anim.teach + math.quadratic-grapher", "summary": "一条抛物线被 a、b、c 三只手拉着；19 页把开口、顶点、交点逐个拆开，再合回一张图。"},
    {"slug": "newton-long", "ir": SAMPLES / "m12" / "m12_newton_long.ir.json", "kind": "长课 03 · 18 页", "runtime": "anim.teach", "summary": "从“等大反向就能抵消”的误会开始，穿过墙、水、燃气、苹果与碰撞，最后落到真空里的火箭。"},
    {"slug": "function-long", "ir": SAMPLES / "m18" / "m18_function_long.ir.json", "kind": "长课 04 · 18 页", "runtime": "anim.teach + math.function-grapher", "summary": "a 管方向，b 管起点；从读图、画图到交点，一条直线被拆成三个可观察的动作。"},
    {"slug": "tangent-long", "ir": SAMPLES / "m18" / "m18_tangent_long.ir.json", "kind": "长课 05 · 18 页", "runtime": "geometry.tangent + anim.teach", "summary": "太阳与地平线开场；d 从 5.2 推到 3，一页看相离、相切、相交；再用切点、垂直、两条切线长三把尺子回答凭什么信它。"},
]

def load_case(case: dict) -> tuple[dict, dict]:
    if case.get("lesson"):
        lesson_dir = LESSONS / case["lesson"]
        manifest = json.loads((lesson_dir / "manifest.json").read_text(encoding="utf-8"))
        ir = json.loads((lesson_dir / "lesson.ir.json").read_text(encoding="utf-8"))
        return manifest, ir
    ir = json.loads(Path(case["ir"]).read_text(encoding="utf-8"))
    manifest = {"title": (ir.get("meta") or {}).get("title") or case["slug"]}
    return manifest, ir


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    index = []
    for case in CASES:
        manifest, ir = load_case(case)
        meta = write_export_file(OUT / (case["slug"] + ".html"), ir, (ir.get("meta") or {}).get("title") or manifest.get("title"))
        index.append({
            "slug": case["slug"],
            "title": (ir.get("meta") or {}).get("title") or manifest.get("title"),
            "kind": case["kind"],
            "summary": case["summary"],
            "runtime": case["runtime"],
            "file": "case-exports/" + case["slug"] + ".html",
            "bytes": meta["bytes"],
            "sha256": meta["sha256"],
            "canvas": "1280x720",
        })
    (OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(index, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

