#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
星火次世代交互课件 · 内容质量门（M9.1 / studio v0.9）

只做“可判定”的静态检查：结构、选项、表格、填空、参数范围、AI 答疑配置。
不假装理解事实；事实仍需教师复核，这里把能机器判定的错误挡在写盘之前。
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

import re


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _text(value: Any) -> str:
    return str(value or "").strip()


def _issue(level: str, code: str, path: str, message: str) -> dict:
    return {"level": level, "code": code, "path": path, "message": message}


def _scenes(ir: dict) -> list[dict]:
    value = ir.get("scenes") if isinstance(ir, dict) else None
    return [x for x in value if isinstance(x, dict)] if isinstance(value, list) else []


def _scene(ir: dict, sid: str) -> dict:
    return next((x for x in _scenes(ir) if _text(x.get("id")) == sid), {})


def _interaction(scene: dict, kind: str | None = None) -> dict:
    for step in scene.get("steps") or []:
        if not isinstance(step, dict):
            continue
        hit = step.get("interaction")
        if isinstance(hit, dict) and (kind is None or hit.get("type") == kind):
            return hit
    return {}


def _atoms(scene: dict, step_id: str | None = None) -> list[dict]:
    out = []
    for step in scene.get("steps") or []:
        if not isinstance(step, dict):
            continue
        if step_id and step.get("id") != step_id:
            continue
        for atom in step.get("atoms") or []:
            if isinstance(atom, dict):
                out.append(atom)
    return out


def _duplicate_texts(values: list[str]) -> bool:
    norm = [" ".join(x.split()).lower() for x in values if x]
    return len(norm) != len(set(norm))


def _fact_checks(ir: dict, model_id: str) -> tuple[list[dict], list[dict]]:
    """只做能由题干/模型卡判定的显性事实；不做语义理解。"""
    blocking: list[dict] = []
    warnings: list[dict] = []
    s3 = _scene(ir, "s3")
    choice = _interaction(s3, "choice")
    options = choice.get("options") if isinstance(choice.get("options"), list) else []
    prompt = _text(choice.get("prompt"))
    correct = _text(options[0].get("text")) if options and isinstance(options[0], dict) else ""
    if model_id == "math.quadratic-grapher":
        if re.search(r"a\s*<\s*0", prompt):
            if correct and "开口向下" not in correct:
                blocking.append(_issue("blocking", "fact-s3-quadratic", "scenes[s3].steps[0].interaction.options[0].text", "题干写 a<0，正确项必须说明开口向下"))
            if correct and "开口向上" in correct:
                blocking.append(_issue("blocking", "fact-s3-quadratic", "scenes[s3].steps[0].interaction.options[0].text", "题干写 a<0，正确项不能写开口向上"))
            if correct and "始终是x=0" in correct.replace(" ", ""):
                blocking.append(_issue("blocking", "fact-s3-axis", "scenes[s3].steps[0].interaction.options[0].text", "对称轴不是始终 x=0，不能作为正确项"))
        if re.search(r"a\s*>\s*0", prompt):
            if correct and "开口向上" not in correct:
                blocking.append(_issue("blocking", "fact-s3-quadratic", "scenes[s3].steps[0].interaction.options[0].text", "题干写 a>0，正确项必须说明开口向上"))
    elif model_id == "math.function-grapher":
        if re.search(r"a\s*<\s*0", prompt):
            if correct and not any(x in correct for x in ("下降", "减小", "向下")):
                blocking.append(_issue("blocking", "fact-s3-function", "scenes[s3].steps[0].interaction.options[0].text", "题干写 a<0，正确项必须说明图像下降"))
        if re.search(r"a\s*>\s*0", prompt):
            if correct and not any(x in correct for x in ("上升", "增大", "向上")):
                blocking.append(_issue("blocking", "fact-s3-function", "scenes[s3].steps[0].interaction.options[0].text", "题干写 a>0，正确项必须说明图像上升"))
    elif model_id == "geometry.tangent":
        norm = correct.replace(" ", "").replace("＝", "=")
        tangent_ok = any(x in norm for x in ("d=r", "距离等于半径", "距离=半径", "相切")) or ("距离" in norm and "半径" in norm and "等于" in norm)
        if correct and not tangent_ok:
            blocking.append(_issue("blocking", "fact-s3-tangent", "scenes[s3].steps[0].interaction.options[0].text", "切线判定的正确项必须落到 d=r / 距离等于半径 / 相切"))
    # S6 答案只做“关键词是否出现”的提醒，避免把同义表达误判成错误。
    s6 = _scene(ir, "s6")
    quiz = _interaction(s6, "quiz")
    blanks = quiz.get("blanks") if isinstance(quiz.get("blanks"), list) else []
    expected = {
        "math.quadratic-grapher": (("方向", "开口"), ("位置", "左右", "对称"), ("截距", "y轴", "y 轴")),
        "math.function-grapher": (("斜率", "倾斜", "方向"), ("截距", "y轴", "y 轴")),
        "geometry.tangent": (("距离", "d"), ("半径", "r")),
    }.get(model_id, ())
    for idx, tokens in enumerate(expected):
        if idx >= len(blanks) or not isinstance(blanks[idx], dict):
            continue
        answers = " ".join(_text(x) for x in (blanks[idx].get("acceptedAnswers") or [])).lower()
        if answers and not any(token.lower() in answers for token in tokens):
            warnings.append(_issue("warning", "fact-s6", "scenes[s6].steps[0].interaction.blanks[%d].acceptedAnswers" % idx, "第 %d 空答案建议包含：%s" % (idx + 1, " / ".join(tokens))))
    return blocking, warnings


def check_ir(ir: dict, model_id: str = "", manifest: dict | None = None) -> dict:
    blocking: list[dict] = []
    warnings: list[dict] = []
    add = blocking.append
    warn = warnings.append

    if not isinstance(ir, dict):
        return {"ok": False, "blocking": [_issue("blocking", "ir-root", "", "IR 根节点不是对象")], "warnings": [], "checkedAt": _now()}

    meta = ir.get("meta") if isinstance(ir.get("meta"), dict) else {}
    title = _text(meta.get("title"))
    if not (4 <= len(title) <= 80):
        add(_issue("blocking", "meta-title", "meta.title", "课件标题需 4–80 字"))

    scenes = _scenes(ir)
    ids = [_text(x.get("id")) for x in scenes]
    if len(scenes) != 6:
        add(_issue("blocking", "scene-count", "scenes", "必须正好 6 幕，当前 %d 幕" % len(scenes)))
    if set(ids) != {"s1", "s2", "s3", "s4", "s5", "s6"} or len(ids) != len(set(ids)):
        add(_issue("blocking", "scene-ids", "scenes", "场景 id 必须唯一且为 s1..s6"))
    for sid in ("s1", "s2", "s3", "s4", "s5", "s6"):
        scene = _scene(ir, sid)
        st = _text(scene.get("title"))
        if not (2 <= len(st) <= 46):
            add(_issue("blocking", "scene-title-%s" % sid, "scenes[%s].title" % sid, "%s 标题需 2–46 字" % sid.upper()))

    # S2：结构锁定，参数必须在模型卡范围内。
    s2 = _scene(ir, "s2")
    variant2 = s2.get("variant") if isinstance(s2.get("variant"), dict) else {}
    kernel = _text(variant2.get("kernel"))
    if _text(s2.get("mold")) != "sim" or _text(s2.get("layout")) != "sim":
        add(_issue("blocking", "s2-mold", "scenes[s2]", "S2 必须是 sim/sim，不能改成普通版式"))
    if model_id and kernel != model_id:
        add(_issue("blocking", "s2-kernel", "scenes[s2].variant.kernel", "S2 内核必须是 %s" % model_id))
    params = variant2.get("params") if isinstance(variant2.get("params"), dict) else {}
    if kernel == "math.quadratic-grapher":
        ranges = {"a": (-2.0, 2.0), "b": (-5.0, 5.0), "c": (-5.0, 5.0)}
    elif kernel == "math.function-grapher":
        ranges = {"a": (-5.0, 5.0), "b": (-5.0, 5.0)}
    elif kernel == "geometry.tangent":
        ranges = {"r": (1.0, 8.0), "d": (0.0, 10.0)}
    else:
        ranges = {}
        warn(_issue("warning", "s2-kernel-unknown", "scenes[s2].variant.kernel", "未知 S2 内核：%s" % kernel))
    for key, (lo, hi) in ranges.items():
        try:
            value = float(params.get(key))
        except Exception:
            add(_issue("blocking", "s2-param-%s" % key, "scenes[s2].variant.params.%s" % key, "%s 必须是数字" % key))
            continue
        if not (lo <= value <= hi):
            add(_issue("blocking", "s2-param-%s" % key, "scenes[s2].variant.params.%s" % key, "%s 超出范围 %g–%g" % (key, lo, hi)))

    # S3：三个选项、一个正确项、错误项必须有回退提示。
    s3 = _scene(ir, "s3")
    choice = _interaction(s3, "choice")
    options = choice.get("options") if isinstance(choice.get("options"), list) else []
    if len(options) != 3:
        add(_issue("blocking", "s3-options", "scenes[s3].steps[0].interaction.options", "S3 必须正好 3 个选项，当前 %d 个" % len(options)))
    else:
        texts = [_text(x.get("text")) for x in options if isinstance(x, dict)]
        if any(not x for x in texts):
            add(_issue("blocking", "s3-empty-option", "scenes[s3].steps[0].interaction.options", "S3 选项不能为空"))
        if _duplicate_texts(texts):
            add(_issue("blocking", "s3-duplicate-option", "scenes[s3].steps[0].interaction.options", "S3 选项不能重复"))
        for idx in (1, 2):
            if not _text(options[idx].get("retryNote")) if isinstance(options[idx], dict) else True:
                add(_issue("blocking", "s3-retry-note", "scenes[s3].steps[0].interaction.options[%d].retryNote" % idx, "干扰项必须有 retryNote"))
    if not _text(choice.get("prompt")):
        add(_issue("blocking", "s3-prompt", "scenes[s3].steps[0].interaction.prompt", "S3 题干不能为空"))

    # S4：三列四行，不能有空格子。
    s4 = _scene(ir, "s4")
    variant4 = s4.get("variant") if isinstance(s4.get("variant"), dict) else {}
    columns = variant4.get("columns") if isinstance(variant4.get("columns"), list) else []
    rows = variant4.get("rows") if isinstance(variant4.get("rows"), list) else []
    if len(columns) != 3:
        add(_issue("blocking", "s4-columns", "scenes[s4].variant.columns", "S4 表格必须 3 列，当前 %d 列" % len(columns)))
    if len(rows) != 4:
        add(_issue("blocking", "s4-rows", "scenes[s4].variant.rows", "S4 表格必须 4 行，当前 %d 行" % len(rows)))
    for r_idx, row in enumerate(rows):
        if not isinstance(row, list) or len(row) != 3:
            add(_issue("blocking", "s4-row-shape", "scenes[s4].variant.rows[%d]" % r_idx, "第 %d 行必须 3 列" % (r_idx + 1)))
            continue
        for c_idx, cell in enumerate(row):
            if not _text(cell):
                add(_issue("blocking", "s4-empty", "scenes[s4].variant.rows[%d][%d]" % (r_idx, c_idx), "第 %d 行第 %d 列不能为空" % (r_idx + 1, c_idx + 1)))
    try:
        hi = int(variant4.get("highlightCol"))
        if not (0 <= hi < len(columns)):
            raise ValueError
    except Exception:
        add(_issue("blocking", "s4-highlight", "scenes[s4].variant.highlightCol", "高亮列必须是 0–%d" % max(0, len(columns) - 1)))
    if not _text(variant4.get("note")):
        warn(_issue("warning", "s4-note", "scenes[s4].variant.note", "S4 表格备注为空"))

    # S5：AI 答疑配置必须完整，离线卡不能为空。
    s5 = _scene(ir, "s5")
    chat = _interaction(s5, "ai-chat")
    if not chat:
        add(_issue("blocking", "s5-chat", "scenes[s5]", "S5 必须是 ai-chat"))
    else:
        for key in ("system", "seed", "inputHint"):
            path = "scenes[s5].variant.inputHint" if key == "inputHint" else "scenes[s5].steps[0].interaction.%s" % key
            if not _text(chat.get(key)) and key != "inputHint":
                add(_issue("blocking", "s5-%s" % key, path, "S5 %s 不能为空" % key))
        cards = chat.get("fallbackCards") if isinstance(chat.get("fallbackCards"), list) else []
        if len(cards) < 2:
            warn(_issue("warning", "s5-fallback", "scenes[s5].steps[0].interaction.fallbackCards", "离线问答卡建议至少 2 张"))
        for idx, card in enumerate(cards):
            if not isinstance(card, dict) or not _text(card.get("question")) or not _text(card.get("answer")):
                add(_issue("blocking", "s5-fallback-card", "scenes[s5].steps[0].interaction.fallbackCards[%d]" % idx, "离线问答卡第 %d 张缺问题或答案" % (idx + 1)))

    # S6：填空与答案数量对齐。
    s6 = _scene(ir, "s6")
    quiz = _interaction(s6, "quiz")
    blanks = quiz.get("blanks") if isinstance(quiz.get("blanks"), list) else []
    if not quiz:
        add(_issue("blocking", "s6-quiz", "scenes[s6]", "S6 必须是 quiz"))
    if len(blanks) < 1:
        add(_issue("blocking", "s6-blanks", "scenes[s6].steps[0].interaction.blanks", "S6 至少要有 1 个空"))
    for idx, blank in enumerate(blanks):
        if not isinstance(blank, dict):
            add(_issue("blocking", "s6-blank-shape", "scenes[s6].steps[0].interaction.blanks[%d]" % idx, "第 %d 空必须是对象" % (idx + 1)))
            continue
        answers = blank.get("acceptedAnswers")
        if not isinstance(answers, list) or not answers or any(not _text(x) for x in answers):
            add(_issue("blocking", "s6-answers", "scenes[s6].steps[0].interaction.blanks[%d].acceptedAnswers" % idx, "第 %d 空必须有可接受答案" % (idx + 1)))
        if len(answers or []) > 4:
            add(_issue("blocking", "s6-answers-count", "scenes[s6].steps[0].interaction.blanks[%d].acceptedAnswers" % idx, "第 %d 空最多 4 个可接受答案" % (idx + 1)))
    if not _text(quiz.get("failHint")):
        warn(_issue("warning", "s6-failhint", "scenes[s6].steps[0].interaction.failHint", "S6 失败提示为空"))

    # 文案占位符只做提醒，不阻断。
    summary = _text((s6.get("variant") or {}).get("staticSummary")) if isinstance(s6.get("variant"), dict) else ""
    if summary and not all(token in summary for token in ("{1}", "{2}", "{3}")):
        warn(_issue("warning", "s6-summary-tokens", "scenes[s6].variant.staticSummary", "收束句缺少 {1}/{2}/{3} 占位符"))

    if manifest:
        mid = _text(manifest.get("lessonId"))
        if mid and not mid.startswith("lesson-"):
            pass

    fact_blocking, fact_warnings = _fact_checks(ir, model_id)
    blocking.extend(fact_blocking)
    warnings.extend(fact_warnings)

    return {
        "ok": not blocking,
        "blocking": blocking,
        "warnings": warnings,
        "checkedAt": _now(),
        "summary": "质量门通过" if not blocking else "质量门拦截 %d 项" % len(blocking),
    }


def check_scene_patch(ir: dict, scene_id: str, ops: list[dict]) -> dict:
    """局部改写只允许改当前幕的字段，避免一处改写污染全课。"""
    bad = []
    prefix = ""
    for idx, scene in enumerate(_scenes(ir)):
        if _text(scene.get("id")) == scene_id:
            prefix = "scenes[%d]" % idx
            break
    for op in ops if isinstance(ops, list) else []:
        path = _text(op.get("path")) if isinstance(op, dict) else ""
        if not path.startswith(prefix + "."):
            bad.append(_issue("blocking", "patch-scene-scope", path or "?", "局部改写只能修改 %s 的字段" % scene_id))
    return {"ok": not bad, "blocking": bad}

