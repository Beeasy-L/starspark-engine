#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M12 案例导出：把 7 个短案例与 3 门 15–20 页长课统一导出为单文件 HTML。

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
    {"slug": "quadratic-ai", "lesson": "quadratic-demo", "kind": "AI 生成 · 二次函数", "runtime": "math.quadratic-grapher", "summary": "AI 写六幕内容，S2 仍由二次函数内核与本地参数契约驱动。"},
    {"slug": "tangent", "lesson": "tangent-demo", "kind": "几何实验 · 切线判定", "runtime": "geometry.tangent", "summary": "拖动 d 与 r，观察相离 / 相切 / 相交；S5 追问为什么 d=r 只交于一点。"},
    {"slug": "function", "lesson": "function-demo", "kind": "代数实验 · 一次函数", "runtime": "math.function-grapher", "summary": "只改 a 或 b，观察斜率与截距如何改变一次函数图像。"},
    {"slug": "pythagoras", "ir": SAMPLES / "math" / "m4_math_pythagoras.ir.json", "kind": "几何 · 勾股定理", "runtime": "static", "summary": "从方格面积到 a²+b²=c²，含 S2 实验与 S4 对照表。"},
    {"slug": "newton", "ir": SAMPLES / "m5" / "m5_newton_motion.ir.json", "kind": "教学动画 · 牛顿第三定律", "runtime": "anim.teach", "summary": "用双力矢量与反作用时间线讲清“同时、反向、同性质”。"},
    {"slug": "pythagoras-motion", "ir": SAMPLES / "m5" / "m5_pythagoras_motion.ir.json", "kind": "教学动画 · 勾股定理面积重排", "runtime": "anim.teach", "summary": "外框描边、四三角形 stagger 落位、focus 压暗只留 c²，再用 keyframes 脉冲收束到 a²+b²=c²。"},
    {"slug": "pythagoras-lesson", "ir": SAMPLES / "m5" / "m5_pythagoras_lesson.ir.json", "kind": "课堂六段 · 勾股定理", "runtime": "anim.teach + geometry.pythagoras-squares", "summary": "导入 → 讲解 → 例题 → 实验 → 总结 → 发散，六幕各配一套视觉皮肤；含面积重排动画与可拖拽平方和实验。"},
    {"slug": "pythagoras-long", "ir": SAMPLES / "m12" / "m12_pythagoras_long.ir.json", "kind": "长课标杆 · 18 页", "runtime": "anim.teach + geometry.pythagoras-squares", "summary": "从绳结、三个问题、面积重排、四条证明路径，到两组例题、平方和实验、历史时间线、常见误用与逆定理；18 页里三次换气，章节导航可跳段。"},
    {"slug": "quadratic-long", "ir": SAMPLES / "m12" / "m12_quadratic_long.ir.json", "kind": "长课标杆 · 17 页", "runtime": "anim.teach + math.quadratic-grapher", "summary": "从开口、顶点、交点三条主线出发，串联参数动画、三种解析式、配方与交点例题、判别式读数、可拖动实验与真实世界；17 页把“图像—式子—参数”互相翻译。"},
    {"slug": "newton-long", "ir": SAMPLES / "m12" / "m12_newton_long.ir.json", "kind": "长课标杆 · 16 页", "runtime": "anim.teach", "summary": "先拆“等大反向就能抵消”的误解，再用双力动画、受力分析表、苹果例题、碰撞时间轴与生活场景，把“谁对谁”练成固定句式；16 页收束到火箭真空飞行。"},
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
        meta = write_export_file(OUT / (case["slug"] + ".html"), ir, manifest.get("title"))
        index.append({
            "slug": case["slug"],
            "title": manifest.get("title"),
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

