#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
星火次世代交互课件生成器 · studio_server v0.9 / M9.2
纯 Python 标准库：静态服务 + 教学蓝图 + 课件包落盘 + 模型/风格目录 + sim 内核装配 + 单文件 HTML 导出。

设计边界：
- v0.5 / M7 接入真实 AI 编译器（走本机 ai_proxy.py），AI 只写六幕教学内容；
- v0.6 / M8 统一 1280×720 标准 PPT 16:9 画布，并把课件导出为单文件 HTML；
- v0.9 / M9 三组能力：字段级编辑与版本历史（M9.0）、真实 AI 质量门（M9.1）、
  课件库与 .xhlesson / PDF / PPTX 分发（M9.2）；
- 结构、场景 id、模具、S2 参数与校验仍由本地契约决定；
- 首轮失败一次修复，仍失败回退本地规则并显式告警，不静默假装成功；
- 已接入三个可执行 sim 内核：geometry.tangent / math.function-grapher / math.quadratic-grapher。
"""
from __future__ import annotations

import base64
import copy
import hashlib
import hmac
import json
import os
import re
import shutil
import tempfile
import time
import zipfile
from datetime import datetime
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, quote, parse_qs, unquote

import ai_compiler
import content_guard
import edit_patch
import export_html
import lesson_archive
import studio_export

ROOT = Path(__file__).resolve().parents[2]
STUDIO = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ["STUDIO_DATA_DIR"]).expanduser().resolve() if os.environ.get("STUDIO_DATA_DIR") else None
LESSONS = (DATA_DIR / "lessons") if DATA_DIR else (STUDIO / "lessons")
MODELS = STUDIO / "models"
STYLES = STUDIO / "styles"
BUNDLES = (DATA_DIR / "bundles") if DATA_DIR else (STUDIO / "bundles")
RECYCLE = (DATA_DIR / "recycle") if DATA_DIR else (ROOT / "_回收站")
ENGINE = ROOT / "03_引擎实现与数据" / "m2_engine.html"
SAMPLE_IR = ROOT / "03_引擎实现与数据" / "samples" / "m5" / "m5_tangent_motion.ir.json"
SIM_IR = ROOT / "03_引擎实现与数据" / "samples" / "m5" / "m5_tangent_sim.ir.json"
FUNCTION_IR = ROOT / "03_引擎实现与数据" / "samples" / "m5" / "m5_function_sim.ir.json"
QUADRATIC_IR = ROOT / "03_引擎实现与数据" / "samples" / "m5" / "m5_quadratic_sim.ir.json"
PORT = int(os.environ.get("STUDIO_PORT") or os.environ.get("PORT") or "8790")
HOST = os.environ.get("STUDIO_HOST") or "127.0.0.1"
CORS_ORIGINS = tuple(
    item.strip()
    for item in (os.environ.get("STUDIO_CORS_ORIGINS") or
                 "https://beeasy-l.github.io,http://127.0.0.1:8790,http://localhost:8790").split(",")
    if item.strip()
)
STUDIO_VERSION = "0.9"
ACCESS_TOKEN = (os.environ.get("STUDIO_ACCESS_TOKEN") or "").strip()
PROTECTED_PREFIXES = (
    "/03_引擎实现与数据/studio/lessons/",
    "/03_引擎实现与数据/studio/bundles/",
)
MODEL_IDS = ("geometry.tangent", "math.function-grapher", "math.quadratic-grapher")

SCENE_ROLES = ["opening", "concept", "judge", "data", "tutor", "closure", "extra"]


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def read_json(path: Path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def rel_or_abs(path: Path, base: Path = ROOT) -> str:
    try:
        return str(path.relative_to(base))
    except ValueError:
        return str(path)


def export_capabilities() -> dict:
    """按当前运行环境报告导出能力，避免云端假装能出 PDF / PPTX。"""
    edge = any(Path(p).exists() for p in (
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    )) or bool(shutil.which("msedge") or shutil.which("chromium") or shutil.which("chromium-browser") or shutil.which("google-chrome"))
    pdf = bool(edge)
    pptx = bool(os.name == "nt" and (shutil.which("pwsh") or shutil.which("powershell")))
    return {
        "html": True,
        "xhlesson": True,
        "pdf": pdf,
        "pptx": pptx,
        "slideScreenshots": edge,
    }


def seed_runtime() -> None:
    """云端首次启动时，把仓库内的示例课件复制到可写数据目录。"""
    LESSONS.mkdir(parents=True, exist_ok=True)
    BUNDLES.mkdir(parents=True, exist_ok=True)
    RECYCLE.mkdir(parents=True, exist_ok=True)
    if not DATA_DIR:
        return
    marker = DATA_DIR / ".seeded"
    if marker.exists():
        return
    seed_lessons = STUDIO / "lessons"
    seed_bundles = STUDIO / "bundles"
    if seed_lessons.exists() and not any(LESSONS.iterdir()):
        shutil.copytree(seed_lessons, LESSONS, dirs_exist_ok=True)
    if seed_bundles.exists() and not any(BUNDLES.iterdir()):
        shutil.copytree(seed_bundles, BUNDLES, dirs_exist_ok=True)
    marker.write_text(now_iso() + "\n", encoding="utf-8")


def slug(text: str, fallback: str = "lesson") -> str:
    raw = str(text or "").strip().lower()
    raw = re.sub(r"[^a-z0-9\u4e00-\u9fff-]+", "-", raw)
    raw = raw.strip("-")[:48]
    if not raw or not re.search(r"[a-z0-9\u4e00-\u9fff]", raw):
        raw = fallback
    # manifest 的 lessonId 只允许小写 ASCII；中文题目用拼音式 fallback + hash
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,63}", raw):
        h = hashlib.sha1(str(text).encode("utf-8")).hexdigest()[:8]
        raw = "lesson-" + h
    return raw


def normalise_objectives(value) -> list[str]:
    if isinstance(value, list):
        items = value
    else:
        items = re.split(r"[\n；;]+", str(value or ""))
    out = []
    for item in items:
        s = str(item).strip().lstrip("-• ").strip()
        if s:
            out.append(s[:120])
    return out[:6] or ["理解本课核心概念，并能用自己的话解释。"]


def load_model_card(model_id: str) -> dict:
    for card in load_catalog(MODELS):
        if str(card.get("id")) == model_id:
            return card
    return {}


def normalise_function_params(payload: dict, blueprint: dict | None = None) -> dict:
    raw = payload.get("modelParams") if isinstance(payload.get("modelParams"), dict) else {}
    if not raw and isinstance(payload.get("simParams"), dict):
        raw = payload["simParams"]
    if not raw and blueprint:
        for scene in blueprint.get("scenes") or []:
            if scene.get("model") == "math.function-grapher" and isinstance(scene.get("modelParams"), dict):
                raw = scene["modelParams"]
                break
    a = raw.get("a", payload.get("a", 1))
    b = raw.get("b", payload.get("b", 0))
    show_grid = raw.get("showGrid", payload.get("showGrid", True))
    try:
        a = max(-5.0, min(5.0, float(a)))
    except Exception:
        a = 1.0
    try:
        b = max(-5.0, min(5.0, float(b)))
    except Exception:
        b = 0.0
    return {"a": round(a, 1), "b": round(b, 1), "showGrid": bool(show_grid)}


def normalise_quadratic_params(payload: dict, blueprint: dict | None = None) -> dict:
    raw = payload.get("modelParams") if isinstance(payload.get("modelParams"), dict) else {}
    if not raw and isinstance(payload.get("simParams"), dict):
        raw = payload["simParams"]
    if not raw and blueprint:
        for scene in blueprint.get("scenes") or []:
            if scene.get("model") == "math.quadratic-grapher" and isinstance(scene.get("modelParams"), dict):
                raw = scene["modelParams"]
                break
    a = raw.get("a", payload.get("a", 1))
    b = raw.get("b", payload.get("b", 0))
    c = raw.get("c", payload.get("c", 0))
    show_grid = raw.get("showGrid", payload.get("showGrid", True))
    try:
        a = float(a)
    except Exception:
        a = 1.0
    if abs(a) < 0.1:
        a = 0.1 if a >= 0 else -0.1
    a = max(-2.0, min(2.0, a))
    try:
        b = max(-5.0, min(5.0, float(b)))
    except Exception:
        b = 0.0
    try:
        c = max(-5.0, min(5.0, float(c)))
    except Exception:
        c = 0.0
    return {"a": round(a, 1), "b": round(b, 1), "c": round(c, 1), "showGrid": bool(show_grid)}


def detect_model_id(payload: dict) -> str:
    requested = str(payload.get("modelId") or "").strip()
    if requested in MODEL_IDS:
        return requested
    text = " ".join([
        str(payload.get("title") or ""),
        str(payload.get("notes") or ""),
        str(payload.get("objectives") or ""),
    ])
    if re.search(r"二次函数|抛物线|顶点|判别式|ax²|ax\^2", text, re.I):
        return "math.quadratic-grapher"
    if re.search(r"一次函数|函数图像|斜率|截距|y\s*=\s*a\s*x|y=ax", text, re.I):
        return "math.function-grapher"
    return "geometry.tangent"


def normalise_tangent_params(payload: dict, blueprint: dict | None = None) -> dict:
    raw = payload.get("modelParams") if isinstance(payload.get("modelParams"), dict) else {}
    if not raw and isinstance(payload.get("simParams"), dict):
        raw = payload["simParams"]
    if not raw and blueprint:
        for scene in blueprint.get("scenes") or []:
            if scene.get("model") == "geometry.tangent" and isinstance(scene.get("modelParams"), dict):
                raw = scene["modelParams"]
                break
    r = raw.get("r", raw.get("radius", payload.get("r", 3)))
    d = raw.get("d", raw.get("distance", payload.get("d", 4)))
    try:
        r = max(1.0, min(8.0, float(r)))
    except Exception:
        r = 3.0
    try:
        d = max(0.0, min(10.0, float(d)))
    except Exception:
        d = 4.0
    return {"r": round(r, 1), "d": round(d, 1)}


def apply_tangent_sim_scene(ir: dict, blueprint: dict, payload: dict) -> dict:
    params = normalise_tangent_params(payload, blueprint)
    scenes = ir.setdefault("scenes", [])
    scene = next((sc for sc in scenes if str(sc.get("id")) == "s2"), None)
    if scene is None:
        scene = {"id": "s2", "title": "实验：拖动 d，观察交点数量"}
        scenes.insert(1, scene)
    blueprint_s2 = next((sc for sc in blueprint.get("scenes") or [] if str(sc.get("id")) == "s2"), {})
    scene["mold"] = "sim"
    scene["layout"] = "sim"
    scene["title"] = str(blueprint_s2.get("title") or "实验：拖动 d，观察交点数量")[:80]
    scene["variant"] = {
        "kind": "sim",
        "kernel": "geometry.tangent",
        "heading": scene["title"],
        "stageTitle": "先预测，再拖动 d",
        "lead": "d=%g、r=%g 时，直线与圆有几个公共点？先猜，再动。" % (params["d"], params["r"]),
        "caption": "拖动 d 和 r；公共点数量会告诉你位置关系。",
        "predict": "先预测，再拖动；每次只改一个量，观察公共点数量。",
        "params": {"r": params["r"], "d": params["d"]},
        "controls": ["d", "r"],
        "staticNote": "static 投影固定展示三种位置关系；交互版可拖动 d 与 r。",
    }
    scene["steps"] = [{
        "id": "s2-open",
        "atoms": [],
        "interaction": {"type": "continue", "go": "s3:s3-check"},
    }]
    scene["onEnd"] = "s3:s3-check"
    return params


def apply_function_sim_scene(ir: dict, blueprint: dict, payload: dict) -> dict:
    params = normalise_function_params(payload, blueprint)
    scenes = ir.setdefault("scenes", [])
    scene = next((sc for sc in scenes if str(sc.get("id")) == "s2"), None)
    if scene is None:
        scene = {"id": "s2", "title": "实验：拖动 a / b，观察图像变化"}
        scenes.insert(1, scene)
    blueprint_s2 = next((sc for sc in blueprint.get("scenes") or [] if str(sc.get("id")) == "s2"), {})
    scene["mold"] = "sim"
    scene["layout"] = "sim"
    scene["title"] = str(blueprint_s2.get("title") or "实验：拖动 a / b，观察图像变化")[:80]
    scene["variant"] = {
        "kind": "sim",
        "kernel": "math.function-grapher",
        "heading": scene["title"],
        "stageTitle": "先预测，再拖动 a / b",
        "lead": "a=%g、b=%g 时，直线会上升、下降还是水平？先猜，再动。" % (params["a"], params["b"]),
        "caption": "拖动 a 和 b；斜率、截距与图像位置会告诉你答案。",
        "predict": "先预测，再拖动；每次只改一个量，比较直线怎么变。",
        "params": {"a": params["a"], "b": params["b"], "showGrid": params["showGrid"]},
        "controls": ["a", "b", "showGrid"],
        "staticNote": "static 投影固定展示 a>0、a<0、b=2 三种图像；交互版可拖动 a、b。",
    }
    scene["steps"] = [{
        "id": "s2-open",
        "atoms": [],
        "interaction": {"type": "continue", "go": "s3:s3-check"},
    }]
    scene["onEnd"] = "s3:s3-check"
    return params


def apply_quadratic_sim_scene(ir: dict, blueprint: dict, payload: dict) -> dict:
    params = normalise_quadratic_params(payload, blueprint)
    scenes = ir.setdefault("scenes", [])
    scene = next((sc for sc in scenes if str(sc.get("id")) == "s2"), None)
    if scene is None:
        scene = {"id": "s2", "title": "实验：拖动 a / b / c，观察抛物线变化"}
        scenes.insert(1, scene)
    blueprint_s2 = next((sc for sc in blueprint.get("scenes") or [] if str(sc.get("id")) == "s2"), {})
    scene["mold"] = "sim"
    scene["layout"] = "sim"
    scene["title"] = str(blueprint_s2.get("title") or "实验：拖动 a / b / c，观察抛物线变化")[:80]
    scene["variant"] = {
        "kind": "sim",
        "kernel": "math.quadratic-grapher",
        "heading": scene["title"],
        "stageTitle": "先预测，再拖动 a / b / c",
        "lead": "a=%g、b=%g、c=%g 时，抛物线开口向哪边？顶点在哪？先猜，再动。" % (params["a"], params["b"], params["c"]),
        "caption": "拖动 a、b、c；开口方向、顶点和实根数量会告诉你答案。",
        "predict": "先预测，再拖动；每次只改一个量，比较开口、顶点和实根怎么变。",
        "params": {"a": params["a"], "b": params["b"], "c": params["c"], "showGrid": params["showGrid"]},
        "controls": ["a", "b", "c", "showGrid"],
        "staticNote": "static 投影固定展示 a>0、a<0、Δ<0 三种图像；交互版可拖动 a、b、c。",
    }
    scene["steps"] = [{
        "id": "s2-open",
        "atoms": [],
        "interaction": {"type": "continue", "go": "s3:s3-check"},
    }]
    scene["onEnd"] = "s3:s3-check"
    return params


def build_blueprint(payload: dict) -> dict:
    model_id = detect_model_id(payload)
    model_card = load_model_card(model_id)
    default_titles = {
        "geometry.tangent": "圆的切线判定：一条直线什么时候相切",
        "math.function-grapher": "一次函数 y=ax+b：a 与 b 怎么改变图像",
        "math.quadratic-grapher": "二次函数 y=ax²+bx+c：a、b、c 怎么改变抛物线",
    }
    default_title = default_titles.get(model_id, default_titles["geometry.tangent"])
    title = str(payload.get("title") or default_title).strip()[:80]
    default_grades = {
        "geometry.tangent": "九年级",
        "math.function-grapher": "八年级",
        "math.quadratic-grapher": "九年级",
    }
    grade = str(payload.get("grade") or default_grades.get(model_id, "九年级")).strip()[:32]
    try:
        duration = int(payload.get("durationMin") or 12)
    except Exception:
        duration = 12
    duration = max(5, min(120, duration))
    raw_objectives = payload.get("objectives")
    if raw_objectives:
        objectives = normalise_objectives(raw_objectives)
    elif model_id == "math.quadratic-grapher":
        objectives = [
            "能说出 a 的符号如何决定抛物线的开口方向",
            "能找出顶点与对称轴，并说出 b 如何改变它们的位置",
            "能用判别式判断图像与 x 轴的交点数量",
        ]
    elif model_id == "math.function-grapher":
        objectives = [
            "能说出 a 的符号如何决定图像的上升或下降",
            "能说出 b 是 y 轴截距，并解释图像的上下平移",
            "能根据 y=ax+b 读出斜率、截距和与 x 轴的交点",
        ]
    else:
        objectives = [
            "理解 d>r、d=r、d<r 与交点数量的关系",
            "能判断一条直线是不是圆的切线",
            "能用自己的话解释 d=r 的几何意义",
        ]
    notes = str(payload.get("notes") or "").strip()
    warnings = []
    if model_id == "math.quadratic-grapher":
        sim_params = normalise_quadratic_params(payload)
        if re.search(r"切线|相切|圆|一次函数|斜率", title):
            warnings.append("当前选择的是二次函数模型，但标题仍含“切线/一次函数”等词；建议把课题改成二次函数或参数实验。")
        scenes = [
            {
                "id": "s1", "role": "opening", "title": "开场：a、b、c 分别把抛物线变成了什么样？",
                "mold": "title-hero", "intent": "用三个参数制造认知冲突，不直接给结论。",
            },
            {
                "id": "s2", "role": "concept", "title": "实验：拖动 a / b / c，观察抛物线变化",
                "mold": "sim", "model": model_id, "modelParams": sim_params,
                "runtime": "m2_engine.html#sim",
                "intent": "先预测，再拖动 a/b/c；把开口、顶点、对称轴和实根变成可观察量。",
            },
            {
                "id": "s3", "role": "judge", "title": "判断：顶点和开口方向怎么看？",
                "mold": "bullets", "intent": "3 道判断，错误选项对应把 a 当截距、把 c 当开口的误概念；答错只给提示。",
            },
            {
                "id": "s4", "role": "data", "title": "对照：a、b、c 与抛物线的三种特征",
                "mold": "table", "intent": "把 a 的开口、b 的对称轴和 c 的截距整理成表，让学生自己归纳。",
            },
            {
                "id": "s5", "role": "tutor", "title": "答疑：为什么 b 改变时顶点会左右移动？",
                "mold": "chat", "intent": "AI 看得到当前 a、b、c 与作答；回答要引用刚才的抛物线状态。",
            },
            {
                "id": "s6", "role": "closure", "title": "收束：用自己的话解释 a、b、c",
                "mold": "bullets", "intent": "反思题 + 三句话总结；AI 按 rubric 反馈，教师复核。",
            },
        ]
        compiler = {"version": STUDIO_VERSION, "mode": "local-rules", "model": model_id, "modelVersion": model_card.get("version") or "0.2", "runtime": "sim"}
    elif model_id == "math.function-grapher":
        sim_params = normalise_function_params(payload)
        if re.search(r"切线|相切|圆", title):
            warnings.append("当前选择的是函数图像模型，但标题仍含“切线/圆”；建议把课题改成一次函数或参数实验。")
        scenes = [
            {
                "id": "s1", "role": "opening", "title": "开场：a 和 b 分别改变了图像的什么？",
                "mold": "title-hero", "intent": "用两个参数制造认知冲突，不直接给结论。",
            },
            {
                "id": "s2", "role": "concept", "title": "实验：拖动 a / b，观察图像变化",
                "mold": "sim", "model": model_id, "modelParams": sim_params,
                "runtime": "m2_engine.html#sim",
                "intent": "先预测，再拖动 a/b；把斜率和截距变成可观察量。",
            },
            {
                "id": "s3", "role": "judge", "title": "判断：截距和斜率怎么看？",
                "mold": "bullets", "intent": "3 道判断，错误选项对应把 b 当斜率、把 a 当截距的误概念；答错只给提示。",
            },
            {
                "id": "s4", "role": "data", "title": "对照：a、b 与图像",
                "mold": "table", "intent": "把 a 的符号和 b 的平移整理成表，让学生自己归纳。",
            },
            {
                "id": "s5", "role": "tutor", "title": "答疑：为什么 b 改变时图像上下平移？",
                "mold": "chat", "intent": "AI 看得到当前 a、b 与作答；回答要引用刚才的图像状态。",
            },
            {
                "id": "s6", "role": "closure", "title": "收束：用自己的话解释 a、b",
                "mold": "bullets", "intent": "反思题 + 一句话总结；AI 按 rubric 反馈，教师复核。",
            },
        ]
        compiler = {"version": STUDIO_VERSION, "mode": "local-rules", "model": model_id, "modelVersion": model_card.get("version") or "0.2", "runtime": "sim"}
    else:
        sim_params = normalise_tangent_params(payload)
        if re.search(r"一次函数|函数图像|斜率", title):
            warnings.append("当前选择的是切线模型，但标题仍含“一次函数/斜率”；建议换成函数图像模型，或改回切线课题。")
        scenes = [
            {
                "id": "s1", "role": "opening", "title": "开场：直线经过圆上一点，一定是切线吗？",
                "mold": "title-hero", "intent": "用一个反例问题制造认知冲突，不直接给定义。",
            },
            {
                "id": "s2", "role": "concept", "title": "实验：拖动 d，观察交点数量",
                "mold": "sim", "model": model_id, "modelParams": sim_params,
                "runtime": "m2_engine.html#sim",
                "intent": "先预测、再操作、再记录；把 d 与 r 的关系变成可观察量。",
            },
            {
                "id": "s3", "role": "judge", "title": "判断：哪些情况是切线？",
                "mold": "bullets", "intent": "3 道判断/填空，错误选项对应 d<r 误概念；答错只给提示。",
            },
            {
                "id": "s4", "role": "data", "title": "对照：d、r 与交点数量",
                "mold": "table", "intent": "把三组观察整理成表，让学生自己归纳相切条件。",
            },
            {
                "id": "s5", "role": "tutor", "title": "答疑：为什么 d=r 只交于一点？",
                "mold": "chat", "intent": "AI 看得到当前 d、预测与作答；回答要引用刚才的实验状态。",
            },
            {
                "id": "s6", "role": "closure", "title": "收束：用自己的话解释相切",
                "mold": "bullets", "intent": "反思题 + 一句话总结；AI 按 rubric 反馈，教师复核。",
            },
        ]
        compiler = {"version": STUDIO_VERSION, "mode": "local-rules", "model": model_id, "modelVersion": model_card.get("version") or "0.2", "runtime": "sim"}
    return {
        "title": title,
        "subject": "math",
        "grade": grade,
        "durationMin": duration,
        "objectives": objectives,
        "notes": notes,
        "modelId": model_id,
        "scenes": scenes,
        "warnings": warnings,
        "compiler": compiler,
    }


def load_catalog(folder: Path) -> list[dict]:
    items = []
    if not folder.exists():
        return items
    for path in sorted(folder.glob("*.json")):
        data = read_json(path, {})
        if isinstance(data, dict):
            data["_file"] = path.name
            items.append(data)
    return items


def template_ir_for(model_id: str) -> Path:
    return (
        QUADRATIC_IR if model_id == "math.quadratic-grapher"
        else FUNCTION_IR if model_id == "math.function-grapher"
        else SIM_IR
    )


def s6_blank_count(template_ir: Path) -> int:
    ir = read_json(template_ir, {}) or {}
    for scene in ir.get("scenes") or []:
        if str(scene.get("id")) != "s6":
            continue
        for step in scene.get("steps") or []:
            interaction = step.get("interaction") or {}
            blanks = interaction.get("blanks")
            if isinstance(blanks, list) and blanks:
                return len(blanks)
    return 2


def _set_atom_text(scene: dict, target: str, text: str) -> bool:
    if not text:
        return False
    for step in scene.get("steps") or []:
        for atom in step.get("atoms") or []:
            if atom.get("target") == target:
                atom["text"] = text
                return True
    return False


def apply_blueprint_copy(ir: dict, blueprint: dict) -> int:
    """把 AI 的六幕教学内容写进经过契约校验的 IR；只碰展示文案，不碰结构。"""
    scene_map = {str(sc.get("id")): sc for sc in ir.get("scenes") or []}
    applied = 0
    for plan in blueprint.get("scenes") or []:
        sid = str(plan.get("id") or "")
        content = plan.get("content")
        if not sid or not isinstance(content, dict):
            continue
        scene = scene_map.get(sid)
        if not isinstance(scene, dict):
            continue
        changed = False
        plan_title = str(plan.get("title") or "").strip()
        if plan_title:
            scene["title"] = plan_title[:46]
            changed = True
        if sid == "s1":
            changed |= _set_atom_text(scene, "s1-title", str(content.get("question") or "")[:90])
            tags = content.get("coverTags")
            if isinstance(tags, list) and len(tags) == 3:
                scene.setdefault("variant", {})["coverTags"] = [str(x)[:12] for x in tags]
                changed = True
        elif sid == "s2":
            variant = scene.setdefault("variant", {})
            for key, limit in (("stageTitle", 60), ("lead", 120), ("caption", 100), ("predict", 100)):
                value = str(content.get(key) or "").strip()
                if value:
                    variant[key] = value[:limit]
                    changed = True
            if plan_title:
                variant["heading"] = plan_title[:60]
        elif sid == "s3":
            question = str(content.get("question") or "").strip()
            changed |= _set_atom_text(scene, "s3-question", question[:90])
            for step in scene.get("steps") or []:
                interaction = step.get("interaction") or {}
                if interaction.get("type") != "choice":
                    continue
                if question:
                    interaction["prompt"] = question[:90]
                options = interaction.get("options")
                if isinstance(options, list) and len(options) >= 3:
                    labels = [content.get("correct"), content.get("wrong1"), content.get("wrong2")]
                    for idx, label in enumerate(labels):
                        if label:
                            options[idx]["text"] = str(label)[:70]
                            changed = True
                    retry = str(content.get("retryNote") or "").strip()
                    if retry:
                        for idx in (1, 2):
                            options[idx]["retryNote"] = retry[:90]
                        changed = True
            changed |= _set_atom_text(scene, "s3-feedback", str(content.get("feedback") or "")[:130])
        elif sid == "s4":
            variant = scene.setdefault("variant", {})
            for key, limit in (("heading", 50), ("lead", 100), ("note", 90)):
                value = str(content.get(key) or "").strip()
                if value:
                    variant[key] = value[:limit]
                    changed = True
            columns = content.get("columns")
            rows = content.get("rows")
            if isinstance(columns, list) and len(columns) == 3:
                variant["columns"] = [str(x)[:30] for x in columns]
                changed = True
            if isinstance(rows, list) and len(rows) == 4 and all(isinstance(r, list) and len(r) == 3 for r in rows):
                variant["rows"] = [[str(c)[:48] for c in row] for row in rows]
                changed = True
        elif sid == "s5":
            variant = scene.setdefault("variant", {})
            for key, limit in (("opener", 110), ("boardTitle", 50), ("boardNote", 90), ("inputHint", 90)):
                value = str(content.get(key) or "").strip()
                if value:
                    variant[key] = value[:limit]
                    changed = True
            tags = content.get("boardTags")
            if isinstance(tags, list) and len(tags) == 3:
                variant["boardTags"] = [str(x)[:12] for x in tags]
                changed = True
        elif sid == "s6":
            variant = scene.setdefault("variant", {})
            for key, limit in (("staticSummary", 140), ("staticVerdict", 90)):
                value = str(content.get(key) or "").strip()
                if value:
                    variant[key] = value[:limit]
                    changed = True
            prompts = content.get("prompts")
            if isinstance(prompts, list):
                atoms = []
                for step in scene.get("steps") or []:
                    if step.get("id") == "s6-summary":
                        atoms = step.get("atoms") or []
                        break
                if len(prompts) == len(atoms):
                    for atom, prompt in zip(atoms, prompts):
                        atom["text"] = str(prompt)[:80]
                    changed = True
            answers = content.get("answers")
            feedback = content.get("feedback")
            for step in scene.get("steps") or []:
                interaction = step.get("interaction") or {}
                if interaction.get("type") != "quiz":
                    continue
                blanks = interaction.get("blanks") or []
                if isinstance(answers, list) and len(answers) == len(blanks):
                    for blank, accepted in zip(blanks, answers):
                        if isinstance(accepted, list) and accepted:
                            blank["acceptedAnswers"] = [str(x)[:30] for x in accepted[:4]]
                            changed = True
                if isinstance(feedback, list) and len(feedback) == len(blanks):
                    for blank, note in zip(blanks, feedback):
                        if str(note).strip():
                            blank["feedback"] = str(note)[:90]
                            changed = True
                fail_hint = str(content.get("failHint") or "").strip()
                if fail_hint:
                    interaction["failHint"] = fail_hint[:100]
                    changed = True
        if changed:
            applied += 1
    return applied


def _auth_query(url: str) -> str:
    """云端模式给静态课件/下载链接带上口令；未设置口令时原样返回。"""
    if not ACCESS_TOKEN:
        return url
    sep = "&" if "?" in url else "?"
    return url + sep + "token=" + quote(ACCESS_TOKEN, safe="")


def lesson_export_url(lesson_id: str) -> str:
    return _auth_query("/" + quote("03_引擎实现与数据/studio/lessons/%s/export.html" % lesson_id, safe="/"))


def lesson_preview_url(lesson_id: str, scene: str = "s2", flow: bool = False) -> str:
    base = "/" + quote("03_引擎实现与数据/m2_engine.html", safe="/")
    ir = "studio/lessons/%s/lesson.ir.json" % lesson_id
    query = "?ir=" + quote(ir, safe="/") + "&ppt=1"
    if flow:
        query += "&flow=1"
    else:
        query += "&at=%s" % scene
    query += "&cb=%d" % int(time.time())
    return _auth_query(base + query)


def lesson_asset_url(lesson_id: str, filename: str) -> str:
    return _auth_query("/" + quote("03_引擎实现与数据/studio/lessons/%s/%s" % (lesson_id, filename), safe="/"))


def bundle_url(lesson_id: str) -> str:
    return _auth_query("/" + quote("03_引擎实现与数据/studio/bundles/%s.xhlesson" % lesson_id, safe="/"))


def canonical_warning(text: str) -> str:
    text = str(text or "").strip()
    if "教师复核" in text or ("AI" in text and "复核" in text):
        return "AI 生成六幕教学内容；结构、模具、S2 参数由本地契约校验，内容仍需教师复核。"
    return re.sub(r"\s+", " ", text)


def dedupe_warnings(items) -> list[str]:
    out = []
    seen = set()
    for item in items or []:
        text = canonical_warning(item)
        if not text:
            continue
        key = text.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(text)
    return out


def scene_params_from_ir(ir: dict) -> dict:
    s2 = next((x for x in (ir.get("scenes") or []) if isinstance(x, dict) and x.get("id") == "s2"), {})
    variant = s2.get("variant") if isinstance(s2.get("variant"), dict) else {}
    params = variant.get("params") if isinstance(variant.get("params"), dict) else {}
    return {str(k): v for k, v in params.items() if isinstance(v, (int, float, bool))}


def params_in_range(model_id: str, params: dict) -> bool:
    try:
        if model_id == "math.quadratic-grapher":
            return -2 <= float(params["a"]) <= 2 and -5 <= float(params["b"]) <= 5 and -5 <= float(params["c"]) <= 5
        if model_id == "math.function-grapher":
            return -5 <= float(params["a"]) <= 5 and -5 <= float(params["b"]) <= 5
        return 1 <= float(params["r"]) <= 8 and 0 <= float(params["d"]) <= 10
    except Exception:
        return False


def refresh_report(lesson_dir: Path, manifest: dict, ir: dict, quality: dict | None = None) -> dict:
    """字段编辑/回滚后刷新报告，不重跑 AI。"""
    report = read_json(lesson_dir / "report.json", {}) or {}
    model_id = str((manifest.get("runtime") or {}).get("kernel") or (manifest.get("models") or ["geometry.tangent"])[0])
    params = scene_params_from_ir(ir)
    quality = quality or content_guard.check_ir(ir, model_id, manifest)
    warnings = dedupe_warnings(list(report.get("warnings") or []) + list(quality.get("warnings") or []))
    checks = []
    for check in report.get("checks") or []:
        if not isinstance(check, dict):
            continue
        if check.get("id") == "scene-count":
            scenes = [x for x in (ir.get("scenes") or []) if isinstance(x, dict)]
            check["label"] = "场景数 = 6"
            check["ok"] = len(scenes) == 6
        if check.get("id") == "sim-params":
            check["detail"] = params
            check["ok"] = params_in_range(model_id, params)
        if check.get("id") == "export-html":
            export = manifest.get("export") or {}
            check["ok"] = (lesson_dir / "export.html").exists() and export.get("bytes", 0) >= 150000
            check["detail"] = {"canvas": export.get("canvas"), "bytes": export.get("bytes")}
        checks.append(check)
    if not any(c.get("id") == "quality-gate" for c in checks):
        checks.append({
            "id": "quality-gate",
            "label": "内容质量门（结构/选项/表格/填空）",
            "ok": bool(quality.get("ok")),
            "detail": {"blocking": len(quality.get("blocking") or []), "warnings": len(quality.get("warnings") or [])},
        })
    for check in checks:
        if check.get("id") == "quality-gate":
            check["ok"] = bool(quality.get("ok"))
            check["detail"] = {"blocking": len(quality.get("blocking") or []), "warnings": len(quality.get("warnings") or [])}
    passed = all(c.get("ok") for c in checks if not c.get("warning"))
    report.update({
        "schemaVersion": "1.0",
        "lessonId": manifest.get("lessonId"),
        "revision": manifest.get("revision"),
        "revisedAt": now_iso(),
        "passed": passed,
        "checks": checks,
        "warnings": warnings,
        "quality": quality,
        "modelRuntime": {"modelId": model_id, "kernel": model_id, "mold": "sim", "params": params},
        "notes": "M9：字段编辑 / 回滚走本地补丁引擎；每次写盘前过内容质量门，刷新报告但不重跑 AI。",
    })
    write_json(lesson_dir / "report.json", report)
    return report


def read_lesson(lesson_id: str) -> tuple[Path, dict, dict, dict] | None:
    lesson_id = str(lesson_id or "").strip()
    if not lesson_id or "/" in lesson_id or "\\" in lesson_id or ".." in lesson_id:
        return None
    lesson_dir = LESSONS / lesson_id
    manifest = read_json(lesson_dir / "manifest.json")
    ir = read_json(lesson_dir / "lesson.ir.json")
    report = read_json(lesson_dir / "report.json", {}) or {}
    if not manifest or not ir:
        return None
    return lesson_dir, manifest, ir, report


def sync_export_check(lesson_dir: Path, meta: dict) -> None:
    report = read_json(lesson_dir / "report.json", {}) or {}
    if not report:
        return
    for check in report.get("checks") or []:
        if check.get("id") == "export-html":
            check["detail"] = {"canvas": meta.get("canvas"), "bytes": meta.get("bytes"), "sha256": meta.get("sha256")}
            check["ok"] = True
    write_json(lesson_dir / "report.json", report)


def build_package(blueprint: dict, payload: dict) -> dict:
    compiler = blueprint.get("compiler") if isinstance(blueprint.get("compiler"), dict) else {}
    model_id = str(compiler.get("model") or detect_model_id(payload))
    if model_id not in MODEL_IDS:
        model_id = "geometry.tangent"
    template_ir = template_ir_for(model_id)
    if not template_ir.exists():
        raise FileNotFoundError("缺少 sim 样张：%s" % template_ir)
    default_lessons = {
        "geometry.tangent": "tangent-demo",
        "math.function-grapher": "function-demo",
        "math.quadratic-grapher": "quadratic-demo",
    }
    default_lesson = default_lessons.get(model_id, "tangent-demo")
    lesson_id = slug(payload.get("lessonId") or blueprint.get("title") or default_lesson, default_lesson)
    # 当前两个垂直切片固定 id，方便反复生成与覆盖；后续版本改为唯一 id
    if not payload.get("lessonId"):
        lesson_id = default_lesson
    lesson_dir = LESSONS / lesson_id
    lesson_dir.mkdir(parents=True, exist_ok=True)
    (lesson_dir / "sources").mkdir(exist_ok=True)
    (lesson_dir / "assets").mkdir(exist_ok=True)

    old_manifest = read_json(lesson_dir / "manifest.json", {}) or {}
    old_ir = read_json(lesson_dir / "lesson.ir.json", {}) or {}
    old_report = read_json(lesson_dir / "report.json", {}) or {}
    revision = int(old_manifest.get("revision") or 0) + 1
    created_at = old_manifest.get("createdAt") or now_iso()
    if revision > 1 and old_manifest and old_ir:
        edit_patch.snapshot_lesson(lesson_dir, old_manifest, old_ir, old_report, "生成 revision %d 前自动快照" % revision)

    ir = read_json(template_ir, {})
    if not isinstance(ir, dict):
        raise ValueError("sim IR 读取失败：%s" % template_ir)
    ir.setdefault("meta", {})
    ir["meta"]["title"] = blueprint["title"]
    ir["meta"]["audience"] = blueprint["grade"]
    ir["meta"]["duration"] = "%dmin" % blueprint["durationMin"]
    ir["meta"]["mode"] = "interactive"
    if model_id == "math.quadratic-grapher":
        model_params = apply_quadratic_sim_scene(ir, blueprint, payload)
    elif model_id == "math.function-grapher":
        model_params = apply_function_sim_scene(ir, blueprint, payload)
    else:
        model_params = apply_tangent_sim_scene(ir, blueprint, payload)
    content_scenes = apply_blueprint_copy(ir, blueprint)
    write_json(lesson_dir / "lesson.ir.json", ir)
    export_meta = export_html.write_export_html(lesson_dir, ir, blueprint["title"])

    sources = []
    raw_sources = payload.get("sources") or []
    for idx, item in enumerate(raw_sources, 1):
        if not isinstance(item, dict):
            continue
        text = str(item.get("text") or "").strip()
        if not text:
            continue
        name = str(item.get("name") or ("资料%d" % idx))[:80]
        kind = str(item.get("kind") or "paste")
        if kind not in {"txt", "md", "paste"}:
            kind = "paste"
        fname = "%02d-%s.txt" % (idx, slug(name, "source"))
        path = lesson_dir / "sources" / fname
        path.write_text(text, encoding="utf-8")
        sources.append({
            "id": "src-%02d" % idx,
            "kind": kind,
            "title": name,
            "path": "sources/" + fname,
            "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "chars": len(text),
        })

    scenes = []
    for i, sc in enumerate(blueprint.get("scenes") or []):
        sid = str(sc.get("id") or ("s%d" % (i + 1)))
        scenes.append({
            "id": sid,
            "role": str(sc.get("role") or (SCENE_ROLES[i] if i < len(SCENE_ROLES) else "extra")),
            "title": str(sc.get("title") or sid),
            "mold": str(sc.get("mold") or "bullets"),
            "interactions": [str(sc.get("model"))] if sc.get("model") else [],
        })

    manifest = {
        "schemaVersion": "1.0",
        "lessonId": lesson_id,
        "title": blueprint["title"],
        "subject": blueprint.get("subject") or "math",
        "grade": blueprint.get("grade") or {"math.function-grapher": "八年级", "math.quadratic-grapher": "九年级"}.get(model_id, "九年级"),
        "durationMin": int(blueprint.get("durationMin") or 12),
        "objectives": blueprint.get("objectives") or ["理解本课核心概念。"],
        "irFile": "lesson.ir.json",
        "reportFile": "report.json",
        "exportFile": export_html.EXPORT_NAME,
        "export": export_meta,
        "designProfile": payload.get("designProfile") or "starfire-marker-course",
        "models": sorted(set([str(sc.get("model")) for sc in (blueprint.get("scenes") or []) if sc.get("model")])) or [model_id],
        "modelParams": model_params,
        "runtime": {"engine": "03_引擎实现与数据/m2_engine.html", "mold": "sim", "kernel": model_id},
        "sources": sources,
        "version": "1.0",
        "createdAt": created_at,
        "updatedAt": now_iso(),
        "revision": revision,
        "parentRevision": revision - 1 if revision > 1 else None,
        "scenes": scenes,
        "status": "review",
        "tags": [STUDIO_VERSION, "compiler", model_id.split(".", 1)[-1], "sim"],
    }
    quality = content_guard.check_ir(ir, model_id, manifest)
    manifest["quality"] = {
        "ok": bool(quality.get("ok")),
        "blocking": len(quality.get("blocking") or []),
        "warnings": len(quality.get("warnings") or []),
        "checkedAt": quality.get("checkedAt"),
    }
    write_json(lesson_dir / "manifest.json", manifest)

    model_ids = {str(x.get("id")) for x in load_catalog(MODELS)}
    profile_ids = {str(x.get("id")) for x in load_catalog(STYLES)}
    card = load_model_card(model_id)
    tests = card.get("tests") if isinstance(card.get("tests"), list) else []
    runtime = card.get("runtime") if isinstance(card.get("runtime"), dict) else {}
    ir_s2 = next((sc for sc in (ir.get("scenes") or []) if str(sc.get("id")) == "s2"), {})
    sim_variant = ir_s2.get("variant") if isinstance(ir_s2.get("variant"), dict) else {}
    if model_id == "math.quadratic-grapher":
        in_range = -2 <= float(model_params["a"]) <= 2 and -5 <= float(model_params["b"]) <= 5 and -5 <= float(model_params["c"]) <= 5
        param_label = "a/b/c 参数在模型卡范围内"
    elif model_id == "math.function-grapher":
        in_range = -5 <= float(model_params["a"]) <= 5 and -5 <= float(model_params["b"]) <= 5
        param_label = "a/b 参数在模型卡范围内"
    else:
        in_range = 1 <= float(model_params["r"]) <= 8 and 0 <= float(model_params["d"]) <= 10
        param_label = "d/r 参数在模型卡范围内"
    checks = [
        {"id": "ir-file", "label": "lesson.ir.json 存在", "ok": (lesson_dir / "lesson.ir.json").exists()},
        {"id": "scene-count", "label": "场景数 = 6", "ok": len(scenes) == 6},
        {"id": "model-registered", "label": "模型已在目录登记", "ok": all(m in model_ids for m in manifest["models"])},
        {"id": "profile-registered", "label": "风格 profile 已登记", "ok": manifest["designProfile"] in profile_ids},
        {"id": "engine-runtime", "label": "运行时 m2_engine.html 存在", "ok": ENGINE.exists()},
        {"id": "model-runtime", "label": "模型卡已接入运行时", "ok": bool(runtime.get("engine")) and card.get("status") in {"experimental", "stable"}},
        {"id": "sim-scene", "label": "S2 使用 sim 内核", "ok": str(ir_s2.get("mold")) == "sim" and (sim_variant.get("kernel") == model_id or model_id in (ir_s2.get("interactions") or []))},
        {"id": "sim-kernel", "label": "sim variant 内核名正确", "ok": sim_variant.get("kernel") == model_id},
        {"id": "sim-params", "label": param_label, "ok": in_range, "detail": model_params},
        {"id": "sim-tests", "label": "模型卡至少 3 条测试", "ok": len(tests) >= 3},
        {"id": "ai-content", "label": "AI 六幕内容已注入", "ok": (str(compiler.get("mode")) == "ai-proxy" and content_scenes >= 4), "warning": str(compiler.get("mode")) not in {"ai-proxy"}},
        {"id": "quality-gate", "label": "内容质量门（结构/选项/表格/填空）", "ok": bool(quality.get("ok")), "detail": {"blocking": len(quality.get("blocking") or []), "warnings": len(quality.get("warnings") or [])}},
        {"id": "sources", "label": "已绑定资料来源", "ok": bool(sources), "warning": not bool(sources)},
        {"id": "export-html", "label": "单文件 HTML 已导出", "ok": (lesson_dir / "export.html").exists() and export_meta.get("bytes", 0) >= 150000 and bool(export_meta.get("sha256")), "detail": {"canvas": export_meta.get("canvas"), "bytes": export_meta.get("bytes")}},
    ]
    passed = all(c["ok"] for c in checks if not c.get("warning"))
    ai_review_warning = []
    if str(compiler.get("mode")) == "ai-proxy":
        existing_warnings = list(blueprint.get("warnings") or [])
        if not any("教师复核" in str(w) for w in existing_warnings):
            ai_review_warning = ["AI 生成六幕教学内容；结构、模具、S2 参数由本地契约校验，内容仍需教师复核。"]
    ai_meta = dict(compiler.get("ai") or {}) if isinstance(compiler.get("ai"), dict) else {}
    ai_health = ai_compiler.health()
    ai_meta.setdefault("provider", ai_health.get("provider") or "")
    ai_meta.setdefault("model", ai_health.get("model") or "")
    ai_meta["keyConfigured"] = bool(ai_health.get("keyConfigured"))
    ai_meta["anonymous"] = bool(ai_health.get("anonymous"))
    warnings = dedupe_warnings(list(blueprint.get("warnings") or []) + ai_review_warning + ([] if sources else ["当前课件未绑定资料，实验内容来自 %s 模型卡。" % model_id]))
    for issue in quality.get("warnings") or []:
        warnings.append(issue.get("message") or "")
    warnings = dedupe_warnings(warnings)
    report = {
        "schemaVersion": "1.0",
        "lessonId": lesson_id,
        "generatedAt": now_iso(),
        "revision": revision,
        "compiler": compiler or {"version": STUDIO_VERSION, "mode": "local-rules", "model": model_id},
        "passed": passed and bool(quality.get("ok")),
        "checks": checks,
        "warnings": warnings,
        "quality": quality,
        "modelRuntime": {"modelId": model_id, "kernel": model_id, "mold": "sim", "params": model_params},
        "aiCompiler": ai_meta,
        "notes": "M9.2：AI 只写六幕内容；S2 由 %s 模型卡驱动；1280×720 标准画布；字段编辑 / 质量门 / HTML / .xhlesson / PDF / PPTX 分发链路已接入。" % model_id,
    }
    write_json(lesson_dir / "report.json", report)

    preview_url = lesson_preview_url(lesson_id, "s2")
    export_url = lesson_export_url(lesson_id)
    return {"ok": True, "lessonId": lesson_id, "manifest": manifest, "report": report, "quality": quality, "previewUrl": preview_url, "exportUrl": export_url, "export": export_meta}


def commit_edit(lesson_id: str, ops: list[dict], summary: str, source: str = "editor") -> dict:
    """字段补丁落盘：快照旧版 -> 新 revision -> 重导出 -> 质量门 -> 刷新报告。"""
    data = read_lesson(lesson_id)
    if not data:
        return {"ok": False, "error": "课件包不存在，请先生成。", "status": 404}
    lesson_dir, manifest, ir, report = data
    model_id = str((manifest.get("runtime") or {}).get("kernel") or "geometry.tangent")
    applied = edit_patch.apply_ops(ir, ops, dry_run=True, model_id=model_id)
    if not applied.get("ok"):
        return {"ok": False, "error": applied.get("error") or "字段补丁未通过校验", "errors": applied.get("errors") or [], "status": applied.get("status") or 422}
    if not applied.get("changes"):
        return {"ok": True, "lessonId": lesson_id, "applied": False, "changes": [], "quality": applied.get("quality"), "manifest": manifest, "message": "没有字段发生变化"}
    quality = applied.get("quality") or {}
    if not quality.get("ok"):
        blocking = "；".join(x.get("message", "") for x in (quality.get("blocking") or [])[:4])
        return {"ok": False, "error": "内容质量门未通过：%s" % (blocking or "存在阻断项"), "quality": quality, "status": 422}
    old_revision = int(manifest.get("revision") or 1)
    edit_patch.snapshot_lesson(lesson_dir, manifest, ir, report, "%s：%s" % (source, summary or "字段编辑"))
    new_ir = applied["ir"]
    manifest["title"] = str((new_ir.get("meta") or {}).get("title") or manifest.get("title") or "")
    manifest["modelParams"] = scene_params_from_ir(new_ir)
    manifest["revision"] = old_revision + 1
    manifest["parentRevision"] = old_revision
    manifest["updatedAt"] = now_iso()
    manifest["status"] = "review"
    tags = [x for x in (manifest.get("tags") or []) if not re.fullmatch(r"v?0\.\d+(?:\.\d+)?", str(x).strip())]
    if STUDIO_VERSION not in tags:
        tags.insert(0, STUDIO_VERSION)
    manifest["tags"] = tags
    write_json(lesson_dir / "lesson.ir.json", new_ir)
    export_meta = export_html.write_export_html(lesson_dir, new_ir, manifest.get("title"))
    manifest["exportFile"] = export_html.EXPORT_NAME
    manifest["export"] = export_meta
    manifest["quality"] = {
        "ok": bool(quality.get("ok")),
        "blocking": len(quality.get("blocking") or []),
        "warnings": len(quality.get("warnings") or []),
        "checkedAt": quality.get("checkedAt"),
    }
    write_json(lesson_dir / "manifest.json", manifest)
    report = refresh_report(lesson_dir, manifest, new_ir, quality)
    return {
        "ok": True,
        "lessonId": lesson_id,
        "applied": True,
        "source": source,
        "summary": summary,
        "revision": manifest.get("revision"),
        "parentRevision": manifest.get("parentRevision"),
        "changes": applied.get("changes") or [],
        "quality": quality,
        "manifest": manifest,
        "report": report,
        "previewUrl": lesson_preview_url(lesson_id, "s2"),
        "exportUrl": lesson_export_url(lesson_id),
        "export": export_meta,
    }


def revise_package(payload: dict) -> dict:
    lesson_id = str(payload.get("lessonId") or "tangent-demo")
    instruction = str(payload.get("instruction") or "").strip()
    data = read_lesson(lesson_id)
    if not data:
        return {"ok": False, "error": "课件包不存在，请先生成。", "status": 404}
    lesson_dir, manifest, ir, report = data
    local_ops, local_label = edit_patch.parse_local_instruction(instruction)
    if local_ops:
        result = commit_edit(lesson_id, local_ops, local_label, "revise")
        result["patch"] = {"type": "content", "target": local_ops[0].get("path"), "summary": local_label}
        return result
    scene_match = re.search(r"\bS([1-6])\b|第([一二三四五六])幕", instruction, re.I)
    if scene_match:
        sid = "s" + (scene_match.group(1) or str("一二三四五六".index(scene_match.group(2)) + 1))
        model_id = str((manifest.get("runtime") or {}).get("kernel") or "geometry.tangent")
        ai_result = edit_patch.ai_or_local_patch(ir, sid, instruction, model_id)
        if ai_result.get("ok") and ai_result.get("ops"):
            result = commit_edit(lesson_id, ai_result["ops"], ai_result.get("summary") or instruction[:40], "revise-ai")
            result["patch"] = {"type": "content", "target": sid, "summary": ai_result.get("summary") or instruction[:40]}
            result["ai"] = {"source": ai_result.get("source"), "latencyMs": ai_result.get("latencyMs"), "provider": ai_result.get("provider"), "model": ai_result.get("model")}
            return result
        return {"ok": False, "error": ai_result.get("error") or "局部改写失败", "status": ai_result.get("status") or 422, "lessonId": lesson_id}
    return {
        "ok": True,
        "lessonId": lesson_id,
        "applied": False,
        "patch": {"type": "pending", "summary": "v0.9 已支持字段表单与“改标题：…”“S3 B 选项改成…”“S4 第2行第3列改成…”等真实补丁；这条指令暂未识别，请到编辑器逐字段修改或写清场景/字段。"},
        "manifest": manifest,
        "exportUrl": lesson_export_url(lesson_id),
        "export": manifest.get("export") or {},
    }


def restore_revision(lesson_id: str, target_revision: int) -> dict:
    data = read_lesson(lesson_id)
    if not data:
        return {"ok": False, "error": "课件包不存在", "status": 404}
    lesson_dir, manifest, ir, report = data
    target = edit_patch.read_snapshot(lesson_dir, int(target_revision))
    if not target:
        return {"ok": False, "error": "历史版本 rev-%04d 不存在" % int(target_revision), "status": 404}
    old_revision = int(manifest.get("revision") or 1)
    if old_revision == int(target_revision):
        return {"ok": True, "applied": False, "message": "已经是当前版本"}
    snap_manifest, snap_ir, snap_report = target
    new_manifest = copy.deepcopy(snap_manifest)
    model_id = str((new_manifest.get("runtime") or {}).get("kernel") or "geometry.tangent")
    new_ir = copy.deepcopy(snap_ir)
    new_manifest["lessonId"] = lesson_id
    new_manifest["title"] = str((new_ir.get("meta") or {}).get("title") or new_manifest.get("title") or "")
    new_manifest["revision"] = old_revision + 1
    new_manifest["parentRevision"] = old_revision
    new_manifest["restoredFrom"] = int(target_revision)
    new_manifest["updatedAt"] = now_iso()
    new_manifest["status"] = "review"
    new_manifest["modelParams"] = scene_params_from_ir(new_ir)
    quality = content_guard.check_ir(new_ir, model_id, new_manifest)
    if not quality.get("ok"):
        blocking = "；".join(x.get("message", "") for x in (quality.get("blocking") or [])[:4])
        return {"ok": False, "error": "历史版本未通过质量门，拒绝回滚：%s" % (blocking or "存在阻断项"), "quality": quality, "status": 422}
    edit_patch.snapshot_lesson(lesson_dir, manifest, ir, report, "回滚到 rev-%04d 前自动快照" % int(target_revision))
    write_json(lesson_dir / "lesson.ir.json", new_ir)
    export_meta = export_html.write_export_html(lesson_dir, new_ir, new_manifest["title"])
    new_manifest["exportFile"] = export_html.EXPORT_NAME
    new_manifest["export"] = export_meta
    quality = content_guard.check_ir(new_ir, model_id, new_manifest)
    new_manifest["quality"] = {
        "ok": bool(quality.get("ok")),
        "blocking": len(quality.get("blocking") or []),
        "warnings": len(quality.get("warnings") or []),
        "checkedAt": quality.get("checkedAt"),
    }
    write_json(lesson_dir / "manifest.json", new_manifest)
    new_report = refresh_report(lesson_dir, new_manifest, new_ir, quality)
    return {
        "ok": True,
        "lessonId": lesson_id,
        "applied": True,
        "restoredFrom": int(target_revision),
        "revision": new_manifest["revision"],
        "manifest": new_manifest,
        "report": new_report,
        "quality": quality,
        "exportUrl": lesson_export_url(lesson_id),
        "previewUrl": lesson_preview_url(lesson_id, "s2"),
    }


def plan_blueprint(payload: dict) -> dict:
    """按 compilerMode 生成蓝图：local 走规则；auto / ai 走真实 AI，失败显式回退。"""
    local = build_blueprint(payload)
    mode = str(payload.get("compilerMode") or "auto").strip().lower()
    if mode not in {"auto", "ai", "local"}:
        mode = "auto"
    if mode == "local":
        return local
    model_id = str((local.get("compiler") or {}).get("model") or detect_model_id(payload))
    card = load_model_card(model_id)
    return ai_compiler.compile_plan(payload, local, card, s6_blank_count(template_ir_for(model_id)))


class StudioHandler(SimpleHTTPRequestHandler):
    server_version = "XinghuoStudio/0.9"

    def translate_path(self, path):
        decoded = unquote(urlparse(path).path)
        mappings = (
            ("/03_引擎实现与数据/studio/lessons/", LESSONS),
            ("/03_引擎实现与数据/studio/bundles/", BUNDLES),
        )
        for prefix, base in mappings:
            if decoded.startswith(prefix):
                rel = decoded[len(prefix):].lstrip("/")
                target = (base / rel).resolve()
                base_res = base.resolve()
                if target == base_res or base_res in target.parents:
                    return str(target)
        return super().translate_path(path)

    def _authorized(self) -> bool:
        if not ACCESS_TOKEN:
            return True
        token = self.headers.get("X-Studio-Token", "")
        if not token:
            token = (parse_qs(urlparse(self.path).query).get("token") or [""])[0]
        return bool(token) and hmac.compare_digest(token, ACCESS_TOKEN)

    def end_headers(self):
        origin = self.headers.get("Origin", "")
        if origin and ("*" in CORS_ORIGINS or origin in CORS_ORIGINS):
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Studio-Token")
            self.send_header("Access-Control-Max-Age", "86400")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def log_message(self, fmt, *args):
        print("[studio] " + (fmt % args), flush=True)

    def _send_json(self, data, code=200):
        body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        try:
            return json.loads(raw.decode("utf-8"))
        except Exception:
            return {}

    def do_GET(self):
        path = unquote(urlparse(self.path).path)
        if path.startswith("/api/") and path != "/api/health" and not self._authorized():
            return self._send_json({"ok": False, "error": "需要访问口令", "authRequired": True}, 401)
        if path.startswith(PROTECTED_PREFIXES) and not self._authorized():
            return self._send_json({"ok": False, "error": "需要访问口令", "authRequired": True}, 401)
        if path == "/api/health":
            ai = ai_compiler.health()
            caps = export_capabilities()
            formats = [name for name in ("html", "xhlesson", "pdf", "pptx") if caps.get(name)]
            return self._send_json({
                "ok": True,
                "version": STUDIO_VERSION,
                "mode": "ai-compiler" if ai.get("ready") else "local-rules",
                "runtime": "cloud" if DATA_DIR else "local",
                "persistentData": bool(DATA_DIR),
                "authRequired": bool(ACCESS_TOKEN),
                "engine": str(ENGINE.relative_to(ROOT)),
                "renderer": "sim",
                "kernels": list(MODEL_IDS),
                "models": len(load_catalog(MODELS)),
                "styles": len(load_catalog(STYLES)),
                "canvas": "1280x720",
                "export": {"singleFile": True, "format": formats, "canvas": "1280x720", "endpoint": "/api/export", "capabilities": caps},
                "m9": {
                    "editor": True,
                    "history": True,
                    "qualityGate": True,
                    "library": True,
                    "bundle": ".xhlesson",
                    "pdf": caps["pdf"],
                    "pptx": "static-screening" if caps["pptx"] else False,
                    "recycle": rel_or_abs(RECYCLE),
                },
                "ai": ai,
                "aiCompiler": {
                    "version": STUDIO_VERSION,
                    "promptVersion": ai_compiler.PROMPT_VERSION,
                    "modes": ["auto", "ai", "local"],
                    "retryPolicy": {"retries": ai_compiler.CHAT_RETRIES, "backoffMaxSec": ai_compiler.CHAT_BACKOFF_MAX},
                    "policy": "AI writes six-scene copy; local contract owns structure, molds, S2 params, checks.",
                },
            })
        if path == "/api/models":
            return self._send_json({"ok": True, "items": load_catalog(MODELS)})
        if path == "/api/styles":
            return self._send_json({"ok": True, "items": load_catalog(STYLES)})
        if path == "/api/lessons":
            qs = parse_qs(urlparse(self.path).query)
            q = (qs.get("q") or [""])[0]
            return self._send_json({"ok": True, "items": lesson_archive.list_lessons(q), "query": q})
        if path in {"/api/lesson", "/api/editor"}:
            qs = parse_qs(urlparse(self.path).query)
            lesson_id = (qs.get("lessonId") or ["quadratic-demo"])[0]
            data = read_lesson(lesson_id)
            if not data:
                return self._send_json({"ok": False, "error": "课件包不存在"}, 404)
            lesson_dir, manifest, ir, report = data
            editor = edit_patch.field_descriptors(ir)
            history = edit_patch.list_history(lesson_dir)
            current = {
                "revision": int(manifest.get("revision") or 1),
                "title": manifest.get("title") or "",
                "createdAt": manifest.get("updatedAt") or "",
                "parentRevision": manifest.get("parentRevision"),
                "summary": "当前版本",
                "current": True,
            }
            history = [current] + [dict(x, current=False) for x in history]
            return self._send_json({
                "ok": True,
                "lessonId": lesson_id,
                "manifest": manifest,
                "report": report,
                "ir": ir,
                "editor": editor,
                "history": history,
                "previewUrl": lesson_preview_url(lesson_id, "s2"),
                "exportUrl": lesson_export_url(lesson_id),
                "bundleUrl": bundle_url(lesson_id),
                "pdfUrl": lesson_asset_url(lesson_id, "teaching.pdf"),
                "pptxUrl": lesson_asset_url(lesson_id, "slides.pptx"),
            })
        if path == "/api/history":
            qs = parse_qs(urlparse(self.path).query)
            lesson_id = (qs.get("lessonId") or ["quadratic-demo"])[0]
            data = read_lesson(lesson_id)
            if not data:
                return self._send_json({"ok": False, "error": "课件包不存在"}, 404)
            lesson_dir, manifest, ir, report = data
            history = edit_patch.list_history(lesson_dir)
            current = {
                "revision": int(manifest.get("revision") or 1),
                "title": manifest.get("title") or "",
                "createdAt": manifest.get("updatedAt") or "",
                "parentRevision": manifest.get("parentRevision"),
                "summary": "当前版本",
                "current": True,
            }
            return self._send_json({"ok": True, "lessonId": lesson_id, "items": [current] + [dict(x, current=False) for x in history]})
        return super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        if path.startswith("/api/") and not self._authorized():
            return self._send_json({"ok": False, "error": "需要访问口令", "authRequired": True}, 401)
        payload = self._read_json_body()
        try:
            if path == "/api/plan":
                return self._send_json({"ok": True, "blueprint": plan_blueprint(payload)})
            if path == "/api/generate":
                blueprint = payload.get("blueprint") or plan_blueprint(payload)
                return self._send_json(build_package(blueprint, payload))
            if path == "/api/export":
                lesson_id = str(payload.get("lessonId") or "").strip()
                lesson_dir = LESSONS / lesson_id
                manifest = read_json(lesson_dir / "manifest.json")
                ir = read_json(lesson_dir / "lesson.ir.json")
                if not lesson_id or not manifest or not ir:
                    return self._send_json({"ok": False, "error": "课件包不存在，请先生成。"}, 404)
                meta = export_html.export_lesson(lesson_dir, manifest, ir)
                sync_export_check(lesson_dir, meta)
                return self._send_json({"ok": True, "lessonId": lesson_id, "url": lesson_export_url(lesson_id), "downloadUrl": lesson_export_url(lesson_id), "filename": "%s.html" % lesson_id, "export": meta})
            if path == "/api/revise":
                return self._send_json(revise_package(payload))
            if path == "/api/edit":
                lesson_id = str(payload.get("lessonId") or "").strip()
                if payload.get("dryRun"):
                    data = read_lesson(lesson_id)
                    if not data:
                        return self._send_json({"ok": False, "error": "课件包不存在"}, 404)
                    _, manifest, ir, _ = data
                    model_id = str((manifest.get("runtime") or {}).get("kernel") or "geometry.tangent")
                    result = edit_patch.apply_ops(ir, payload.get("ops") or [], dry_run=True, model_id=model_id)
                    return self._send_json(result, 200 if result.get("ok") else int(result.get("status") or 422))
                result = commit_edit(lesson_id, payload.get("ops") or [], str(payload.get("summary") or "字段编辑")[:80], "editor")
                return self._send_json(result, 200 if result.get("ok") else int(result.get("status") or 422))
            if path == "/api/patch-ai":
                lesson_id = str(payload.get("lessonId") or "").strip()
                data = read_lesson(lesson_id)
                if not data:
                    return self._send_json({"ok": False, "error": "课件包不存在"}, 404)
                _, manifest, ir, _ = data
                model_id = str((manifest.get("runtime") or {}).get("kernel") or "geometry.tangent")
                result = edit_patch.ai_or_local_patch(ir, str(payload.get("sceneId") or "s3"), str(payload.get("instruction") or ""), model_id)
                if result.get("ok") and payload.get("apply") and result.get("ops"):
                    applied = commit_edit(lesson_id, result["ops"], result.get("summary") or "AI 局部改写", "patch-ai")
                    applied["ai"] = {"source": result.get("source"), "latencyMs": result.get("latencyMs"), "provider": result.get("provider"), "model": result.get("model")}
                    return self._send_json(applied, 200 if applied.get("ok") else int(applied.get("status") or 422))
                return self._send_json(result, 200 if result.get("ok") else int(result.get("status") or 500))
            if path == "/api/restore":
                result = restore_revision(str(payload.get("lessonId") or ""), int(payload.get("revision") or 0))
                return self._send_json(result, 200 if result.get("ok") else int(result.get("status") or 422))
            if path == "/api/duplicate":
                result = lesson_archive.duplicate_lesson(str(payload.get("lessonId") or ""))
                return self._send_json(result, 200 if result.get("ok") else int(result.get("status") or 500))
            if path == "/api/delete":
                result = lesson_archive.delete_lesson(str(payload.get("lessonId") or ""))
                return self._send_json(result, 200 if result.get("ok") else int(result.get("status") or 500))
            if path == "/api/import":
                result = lesson_archive.import_bundle(str(payload.get("data") or ""), str(payload.get("filename") or "lesson.xhlesson"))
                return self._send_json(result, 200 if result.get("ok") else int(result.get("status") or 422))
            if path == "/api/export-bundle":
                lesson_id = str(payload.get("lessonId") or "").strip()
                result = lesson_archive.bundle_lesson(lesson_id)
                if result.get("ok"):
                    data = read_lesson(lesson_id)
                    if data:
                        _, manifest, _, _ = data
                        exports = dict(manifest.get("exports") or {})
                        exports["xhlesson"] = {"file": result.get("file"), "bytes": result.get("bytes"), "sha256": result.get("sha256"), "at": now_iso()}
                        manifest["exports"] = exports
                        write_json(data[0] / "manifest.json", manifest)
                    result["url"] = bundle_url(lesson_id)
                return self._send_json(result, 200 if result.get("ok") else int(result.get("status") or 500))
            if path == "/api/export-pdf":
                lesson_id = str(payload.get("lessonId") or "").strip()
                data = read_lesson(lesson_id)
                if not data:
                    return self._send_json({"ok": False, "error": "课件包不存在"}, 404)
                lesson_dir, manifest, ir, report = data
                result = studio_export.export_pdf(lesson_dir, manifest, ir, force=bool(payload.get("force")))
                if result.get("ok"):
                    exports = dict(manifest.get("exports") or {})
                    exports["pdf"] = {k: result.get(k) for k in ("file", "bytes", "sha256", "pages")}
                    exports["pdf"]["at"] = now_iso()
                    manifest["exports"] = exports
                    write_json(lesson_dir / "manifest.json", manifest)
                    result["url"] = lesson_asset_url(lesson_id, "teaching.pdf")
                return self._send_json(result, 200 if result.get("ok") else int(result.get("status") or 500))
            if path == "/api/export-pptx":
                lesson_id = str(payload.get("lessonId") or "").strip()
                data = read_lesson(lesson_id)
                if not data:
                    return self._send_json({"ok": False, "error": "课件包不存在"}, 404)
                lesson_dir, manifest, ir, report = data
                result = studio_export.export_pptx(lesson_dir, manifest, ir, force=bool(payload.get("force")))
                if result.get("ok"):
                    exports = dict(manifest.get("exports") or {})
                    exports["pptx"] = {k: result.get(k) for k in ("file", "bytes", "sha256", "slides", "mode")}
                    exports["pptx"]["at"] = now_iso()
                    manifest["exports"] = exports
                    write_json(lesson_dir / "manifest.json", manifest)
                    result["url"] = lesson_asset_url(lesson_id, "slides.pptx")
                return self._send_json(result, 200 if result.get("ok") else int(result.get("status") or 500))
            if path == "/api/ingest":
                text = str(payload.get("text") or "")
                name = str(payload.get("name") or "粘贴资料")[:80]
                return self._send_json({
                    "ok": True,
                    "source": {"name": name, "kind": "paste", "text": text, "chars": len(text)},
                    "warning": None if text else "资料为空",
                })
            return self._send_json({"ok": False, "error": "未知 API"}, 404)
        except FileNotFoundError as exc:
            return self._send_json({"ok": False, "error": str(exc)}, 500)
        except Exception as exc:
            return self._send_json({"ok": False, "error": "服务器错误：%s" % exc}, 500)


def main():
    seed_runtime()
    print("星火次世代交互课件生成器 · studio v0.9 / M9.2 编辑 + 质量门 + 课件库 + 分发", flush=True)
    print("http://%s:%d/03_%s/studio/index.html" % (HOST, PORT, quote("引擎实现与数据", safe="")), flush=True)
    handler = partial(StudioHandler, directory=str(ROOT))
    httpd = ThreadingHTTPServer((HOST, PORT), handler)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
