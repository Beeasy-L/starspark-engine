#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
星火次世代交互课件 · 字段编辑与版本补丁（M9.0 / studio v0.9）

设计边界：
- 只编辑六幕骨架里的“内容字段”，不改场景 id、模具、S2 kernel；
- 所有可改路径必须来自 field_descriptors()，不接受任意 JSON Pointer；
- 每次写盘前过 content_guard，阻断项直接拒绝，不写坏包；
- 历史快照在 history/rev-NNNN/，回滚生成新 revision，不删旧版。
"""
from __future__ import annotations

import copy
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import ai_compiler
import content_guard

MISSING = object()
TOKEN_RE = re.compile(r"[^.\[\]]+|\[\d+\]")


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


def _tokens(path: str) -> list:
    return [(int(t[1:-1]) if t.startswith("[") else t) for t in TOKEN_RE.findall(str(path or ""))]


def get_path(data: Any, path: str, default=MISSING):
    current = data
    for token in _tokens(path):
        if isinstance(token, int):
            if not isinstance(current, list) or not (0 <= token < len(current)):
                return default
            current = current[token]
        else:
            if not isinstance(current, dict) or token not in current:
                return default
            current = current[token]
    return current


def set_path(data: Any, path: str, value: Any) -> None:
    tokens = _tokens(path)
    if not tokens:
        raise ValueError("空路径")
    current = data
    for token in tokens[:-1]:
        if isinstance(token, int):
            if not isinstance(current, list) or not (0 <= token < len(current)):
                raise KeyError("路径越界：%s" % path)
            current = current[token]
        else:
            if not isinstance(current, dict) or token not in current:
                raise KeyError("路径不存在：%s" % path)
            current = current[token]
    last = tokens[-1]
    if isinstance(last, int):
        if not isinstance(current, list) or not (0 <= last < len(current)):
            raise KeyError("路径越界：%s" % path)
        current[last] = value
    else:
        if not isinstance(current, dict) or last not in current:
            raise KeyError("路径不存在：%s" % path)
        current[last] = value


def _clean(value: Any) -> str:
    return str(value or "").strip()


def _descriptor(path: str, label: str, kind: str = "text", value=None, **extra) -> dict:
    item = {"path": path, "label": label, "type": kind, "value": value if value is not MISSING else None}
    item.update(extra)
    return item


def field_descriptors(ir: dict) -> dict:
    """返回给编辑器的字段表；路径是唯一写入入口。"""
    groups: list[dict] = []
    meta = ir.get("meta") if isinstance(ir.get("meta"), dict) else {}
    groups.append({
        "id": "meta",
        "label": "课件信息",
        "kind": "meta",
        "fields": [
            _descriptor("meta.title", "课件主标题", "text", _clean(meta.get("title")), max=80, required=True),
        ],
    })

    scenes = [x for x in (ir.get("scenes") or []) if isinstance(x, dict)]
    for idx, scene in enumerate(scenes):
        sid = _clean(scene.get("id"))
        variant = scene.get("variant") if isinstance(scene.get("variant"), dict) else {}
        fields: list[dict] = []

        def add(path: str, label: str, kind: str = "text", **extra):
            if get_path(scene, path, MISSING) is not MISSING:
                fields.append(_descriptor("scenes[%d].%s" % (idx, path), label, kind, get_path(scene, path), **extra))

        add("title", "%s 场景标题" % sid.upper(), max=46, required=True)

        if sid == "s1":
            atoms = [a for st in (scene.get("steps") or []) if isinstance(st, dict) for a in (st.get("atoms") or []) if isinstance(a, dict)]
            if atoms:
                add("steps[0].atoms[0].text", "开场问题", "text", max=90)
            for j in range(len(variant.get("coverTags") or [])):
                add("variant.coverTags[%d]" % j, "封面标签 %d" % (j + 1), "text", max=12)

        elif sid == "s2":
            for key, label, limit in (
                ("heading", "实验标题", 60),
                ("stageTitle", "舞台标题", 60),
                ("lead", "引导语", 120),
                ("caption", "操作说明", 100),
                ("predict", "预测提示", 100),
                ("staticNote", "static 投影说明", 120),
            ):
                if key in variant:
                    add("variant.%s" % key, label, "text", max=limit)
            params = variant.get("params") if isinstance(variant.get("params"), dict) else {}
            kernel = _clean(variant.get("kernel"))
            ranges = {
                "math.quadratic-grapher": {"a": (-2, 2, 0.1), "b": (-5, 5, 0.1), "c": (-5, 5, 0.1)},
                "math.function-grapher": {"a": (-5, 5, 0.1), "b": (-5, 5, 0.1)},
                "geometry.tangent": {"r": (1, 8, 0.1), "d": (0, 10, 0.1)},
            }.get(kernel, {})
            for key, (lo, hi, step) in ranges.items():
                if key in params:
                    add("variant.params.%s" % key, "参数 %s 初始值" % key, "number", min=lo, max=hi, step=step, required=True)
            if "showGrid" in params:
                add("variant.params.showGrid", "显示网格", "boolean")

        elif sid == "s3":
            choice = {}
            for st in scene.get("steps") or []:
                if isinstance(st, dict) and isinstance(st.get("interaction"), dict) and st["interaction"].get("type") == "choice":
                    choice = st["interaction"]
                    break
            if choice:
                add("steps[0].interaction.prompt", "判断题干", "text", max=90)
                options = choice.get("options") if isinstance(choice.get("options"), list) else []
                for j, option in enumerate(options):
                    if not isinstance(option, dict):
                        continue
                    prefix = "A · 正确项" if j == 0 else ("%s · 干扰项" % "ABC"[j] if j < 3 else "干扰项")
                    add("steps[0].interaction.options[%d].text" % j, prefix, "text", max=70)
                    if j > 0 and "retryNote" in option:
                        add("steps[0].interaction.options[%d].retryNote" % j, "%s 答错提示" % "ABC"[j], "text", max=90)
            for atom in [a for st in (scene.get("steps") or []) if isinstance(st, dict) for a in (st.get("atoms") or []) if isinstance(a, dict)]:
                if atom.get("target") == "s3-question":
                    add("steps[0].atoms[0].text", "题干动画文本", "text", max=90)
                elif atom.get("target") == "s3-feedback":
                    add("steps[1].atoms[0].text", "答对解析", "text", max=130)

        elif sid == "s4":
            for key, label, limit in (("heading", "表格标题", 50), ("lead", "表格引导", 100), ("note", "表格备注", 90)):
                if key in variant:
                    add("variant.%s" % key, label, "text", max=limit)
            columns = variant.get("columns") if isinstance(variant.get("columns"), list) else []
            for j, column in enumerate(columns):
                add("variant.columns[%d]" % j, "表头 %d" % (j + 1), "text", max=30)
            rows = variant.get("rows") if isinstance(variant.get("rows"), list) else []
            for r, row in enumerate(rows):
                if not isinstance(row, list):
                    continue
                for c in range(len(row)):
                    add("variant.rows[%d][%d]" % (r, c), "第 %d 行 · 第 %d 列" % (r + 1, c + 1), "text", max=48)
            if "highlightCol" in variant:
                add("variant.highlightCol", "高亮列", "number", integer=True, min=0, max=max(0, len(columns) - 1), step=1)

        elif sid == "s5":
            for key, label, limit in (
                ("opener", "开场问题", 110),
                ("boardKicker", "左侧小标题", 40),
                ("boardTitle", "左侧标题", 50),
                ("boardNote", "左侧提示", 90),
                ("inputHint", "输入框提示", 90),
            ):
                if key in variant:
                    add("variant.%s" % key, label, "text", max=limit)
            for j in range(len(variant.get("boardTags") or [])):
                add("variant.boardTags[%d]" % j, "提示标签 %d" % (j + 1), "text", max=12)
            chat = {}
            for st in scene.get("steps") or []:
                if isinstance(st, dict) and isinstance(st.get("interaction"), dict) and st["interaction"].get("type") == "ai-chat":
                    chat = st["interaction"]
                    break
            if chat:
                for key, label, limit in (("system", "AI 系统提示", 260), ("seed", "AI 开场种子", 160)):
                    if key in chat:
                        add("steps[0].interaction.%s" % key, label, "text", max=limit)
                cards = chat.get("fallbackCards") if isinstance(chat.get("fallbackCards"), list) else []
                for j, card in enumerate(cards):
                    if not isinstance(card, dict):
                        continue
                    add("steps[0].interaction.fallbackCards[%d].question" % j, "离线卡 %d 问题" % (j + 1), "text", max=80)
                    add("steps[0].interaction.fallbackCards[%d].answer" % j, "离线卡 %d 答案" % (j + 1), "text", max=120)

        elif sid == "s6":
            for key, label, limit in (("staticSummary", "收束话术", 140), ("staticVerdict", "一句话判语", 90)):
                if key in variant:
                    add("variant.%s" % key, label, "text", max=limit)
            atoms = []
            for st in scene.get("steps") or []:
                if isinstance(st, dict) and st.get("id") == "s6-summary":
                    atoms = [a for a in (st.get("atoms") or []) if isinstance(a, dict)]
                    break
            for j, atom in enumerate(atoms):
                path = "steps[0].atoms[%d].text" % j
                if j < 3:
                    add(path, "填空提示 %d" % (j + 1), "text", max=80)
            quiz = {}
            for st in scene.get("steps") or []:
                if isinstance(st, dict) and isinstance(st.get("interaction"), dict) and st["interaction"].get("type") == "quiz":
                    quiz = st["interaction"]
                    break
            if quiz:
                add("steps[0].interaction.prompt", "填空题干", "text", max=90)
                for j, blank in enumerate((quiz.get("blanks") or [])):
                    if not isinstance(blank, dict):
                        continue
                    if "acceptedAnswers" in blank:
                        add("steps[0].interaction.blanks[%d].acceptedAnswers" % j, "第 %d 空 · 可接受答案" % (j + 1), "list", maxItems=4, required=True)
                    if "feedback" in blank:
                        add("steps[0].interaction.blanks[%d].feedback" % j, "第 %d 空 · 反馈" % (j + 1), "text", max=90)
                if "failHint" in quiz:
                    add("steps[0].interaction.failHint", "失败提示", "text", max=100)

        groups.append({
            "id": sid,
            "label": "%s · %s" % (sid.upper(), _clean(scene.get("title")) or sid),
            "kind": "scene",
            "mold": _clean(scene.get("mold")),
            "fields": fields,
        })
    return {"groups": groups, "count": sum(len(g["fields"]) for g in groups)}


def _normalise_value(desc: dict, value: Any) -> tuple[Any, str | None]:
    kind = desc.get("type")
    label = desc.get("label") or desc.get("path")
    if kind == "text":
        text = _clean(value)
        text = re.sub(r"\s+", " ", text)
        limit = int(desc.get("max") or 0)
        if desc.get("required", True) and len(text) < 1:
            return None, "%s 不能为空" % label
        if limit and len(text) > limit:
            return None, "%s 超过 %d 字" % (label, limit)
        return text, None
    if kind == "number":
        try:
            number = float(value)
        except Exception:
            return None, "%s 必须是数字" % label
        if desc.get("integer"):
            if abs(number - round(number)) > 1e-9:
                return None, "%s 必须是整数" % label
            number = int(round(number))
        if "min" in desc and number < float(desc["min"]):
            return None, "%s 低于最小值 %s" % (label, desc["min"])
        if "max" in desc and number > float(desc["max"]):
            return None, "%s 高于最大值 %s" % (label, desc["max"])
        if desc.get("step") and not desc.get("integer"):
            number = round(number, 1)
        return number, None
    if kind == "boolean":
        if isinstance(value, str):
            return value.strip().lower() in {"1", "true", "yes", "on"}, None
        return bool(value), None
    if kind == "list":
        if isinstance(value, list):
            items = value
        else:
            items = re.split(r"[\n,，、;；]+", _clean(value))
        items = [_clean(x) for x in items if _clean(x)]
        if desc.get("required", True) and not items:
            return None, "%s 不能为空" % label
        if desc.get("maxItems") and len(items) > int(desc["maxItems"]):
            return None, "%s 最多 %d 项" % (label, int(desc["maxItems"]))
        limit = int(desc.get("itemMax") or 0)
        if limit and any(len(x) > limit for x in items):
            return None, "%s 单项超过 %d 字" % (label, limit)
        return items, None
    return value, None


def apply_ops(ir: dict, ops: list[dict], dry_run: bool = True, model_id: str = "") -> dict:
    """应用字段补丁；返回 diff / 质量门结果，不写盘。"""
    schema = field_descriptors(ir)
    allowed = {f["path"]: f for g in schema["groups"] for f in g["fields"]}
    if not isinstance(ops, list) or not ops:
        return {"ok": False, "error": "至少提交一个字段修改", "status": 422}
    errors = []
    changes = []
    new_ir = copy.deepcopy(ir)
    for idx, op in enumerate(ops):
        if not isinstance(op, dict):
            errors.append("第 %d 个修改不是对象" % (idx + 1))
            continue
        path = _clean(op.get("path"))
        desc = allowed.get(path)
        if not desc:
            errors.append("字段不可编辑：%s" % (path or "（空路径）"))
            continue
        old = get_path(new_ir, path, MISSING)
        if old is MISSING:
            errors.append("字段不存在：%s" % path)
            continue
        value, err = _normalise_value(desc, op.get("value"))
        if err:
            errors.append(err)
            continue
        if old == value:
            continue
        try:
            set_path(new_ir, path, value)
        except Exception as exc:
            errors.append("写入失败：%s" % str(exc)[:100])
            continue
        changes.append({"path": path, "label": desc.get("label"), "before": old, "after": value})
    if errors:
        return {"ok": False, "error": "; ".join(errors[:6]), "errors": errors[:12], "status": 422}
    quality = content_guard.check_ir(new_ir, model_id)
    if not changes:
        return {"ok": True, "dryRun": dry_run, "changes": [], "quality": quality, "message": "没有字段发生变化"}
    return {"ok": True, "dryRun": dry_run, "changes": changes, "quality": quality, "ir": new_ir}


# ---------- 历史快照 ----------

def history_dir(lesson_dir: Path) -> Path:
    return lesson_dir / "history"


def list_history(lesson_dir: Path) -> list[dict]:
    root = history_dir(lesson_dir)
    items = []
    if not root.exists():
        return items
    for path in sorted(root.glob("rev-*")):
        meta = read_json(path / "snapshot.json", {}) or {}
        if not meta:
            continue
        items.append({
            "revision": int(meta.get("revision") or 0),
            "title": meta.get("title") or "",
            "createdAt": meta.get("createdAt") or "",
            "parentRevision": meta.get("parentRevision"),
            "summary": meta.get("summary") or "",
        })
    return items


def snapshot_lesson(lesson_dir: Path, manifest: dict, ir: dict, report: dict | None, summary: str = "") -> dict | None:
    revision = int((manifest or {}).get("revision") or 0)
    if revision <= 0:
        return None
    target = history_dir(lesson_dir) / ("rev-%04d" % revision)
    if target.exists():
        return {"revision": revision, "path": str(target), "skipped": True}
    target.mkdir(parents=True, exist_ok=True)
    write_json(target / "manifest.json", manifest)
    write_json(target / "lesson.ir.json", ir)
    if isinstance(report, dict):
        write_json(target / "report.json", report)
    write_json(target / "snapshot.json", {
        "revision": revision,
        "title": (manifest or {}).get("title") or (ir.get("meta") or {}).get("title") or "",
        "createdAt": now_iso(),
        "parentRevision": (manifest or {}).get("parentRevision"),
        "summary": summary,
    })
    return {"revision": revision, "path": str(target), "skipped": False}


def read_snapshot(lesson_dir: Path, revision: int) -> tuple[dict, dict, dict] | None:
    target = history_dir(lesson_dir) / ("rev-%04d" % revision)
    manifest = read_json(target / "manifest.json")
    ir = read_json(target / "lesson.ir.json")
    report = read_json(target / "report.json", {}) or {}
    if not manifest or not ir:
        return None
    return manifest, ir, report


# ---------- 本地指令与 AI 局部改写 ----------

ORDINAL = {"一": 0, "二": 1, "三": 2, "四": 3, "1": 0, "2": 1, "3": 2, "A": 0, "B": 1, "C": 2}


def _split_answers(text: str) -> list[str]:
    return [x.strip() for x in re.split(r"[\n,，、;；]+", text) if x.strip()]


def parse_local_instruction(instruction: str) -> tuple[list[dict], str]:
    text = _clean(instruction)
    ops: list[dict] = []
    m = re.search(r"(?:改标题|标题)\s*[:：]\s*(.+)", text)
    if m:
        return [{"path": "meta.title", "value": m.group(1).strip().strip("“”\"")}], "标题"
    m = re.search(r"(?:S1|第一幕).*?(?:开场问题|开场问句|问题).*?(?:改|换)(?:成|为)\s*[:：]?\s*(.+)", text, re.I)
    if m:
        return [{"path": "scenes[0].steps[0].atoms[0].text", "value": m.group(1).strip()}], "S1 开场问题"
    m = re.search(r"(?:S2|第二幕).*?(?:引导语|lead).*?(?:改|换)(?:成|为)\s*[:：]?\s*(.+)", text, re.I)
    if m:
        return [{"path": "scenes[1].variant.lead", "value": m.group(1).strip()}], "S2 引导语"
    m = re.search(r"(?:S3|第三幕).*?(?:选项)?\s*([ABC一二三123])\s*(?:选项)?.*?(?:改|换)(?:成|为)\s*[:：]?\s*(.+)", text, re.I)
    if m:
        idx = ORDINAL.get(m.group(1).upper(), 1)
        return [{"path": "scenes[2].steps[0].interaction.options[%d].text" % idx, "value": m.group(2).strip()}], "S3 选项 %s" % m.group(1).upper()
    m = re.search(r"(?:S4|第四幕).*?(?:第)?\s*([一二三四1234])\s*行\s*(?:第)?\s*([一二三123])\s*列.*?(?:改|换)(?:成|为)\s*[:：]?\s*(.+)", text, re.I)
    if m:
        return [{"path": "scenes[3].variant.rows[%d][%d]" % (ORDINAL.get(m.group(1), 0), ORDINAL.get(m.group(2), 0)), "value": m.group(3).strip()}], "S4 单元格"
    m = re.search(r"(?:S6|第六幕).*?(?:第)?\s*([一二三123])\s*空.*?(?:答案)?.*?(?:改|换)(?:成|为)\s*[:：]?\s*(.+)", text, re.I)
    if m:
        idx = ORDINAL.get(m.group(1), 0)
        return [{"path": "scenes[5].steps[0].interaction.blanks[%d].acceptedAnswers" % idx, "value": _split_answers(m.group(2))}], "S6 第 %s 空答案" % m.group(1)
    return [], ""


PATCH_HEADER = """你是“星火次世代交互课件”的局部编辑助手。
只输出一个严格 JSON 对象，不要 Markdown、不要代码块、不要解释。
格式：{"ops":[{"path":"...","value":"..."}],"summary":"一句话"}
规则：
1. 只允许修改用户指定那一幕的字段，path 必须来自给出的“可修改字段”列表；
2. 不得改场景 id、模具、S2 kernel、六幕数量、结构或任何 JavaScript；
3. 保留数学事实；不确定的字段不要改；
4. value 用字符串；可接受答案用数组；数字用数字；不要编造新字段。
"""


def build_ai_patch_prompt(group: dict, instruction: str) -> str:
    fields = []
    for f in group.get("fields") or []:
        value = f.get("value")
        if isinstance(value, list):
            value = " / ".join(str(x) for x in value)
        fields.append("- %s｜%s｜当前：%s" % (f.get("path"), f.get("label"), value))
    return "当前幕：%s\n\n可修改字段：\n%s\n\n用户修改要求：%s\n\n请只返回 JSON。" % (
        group.get("label") or group.get("id"), "\n".join(fields), _clean(instruction),
    )


def ai_or_local_patch(ir: dict, scene_id: str, instruction: str, model_id: str = "") -> dict:
    schema = field_descriptors(ir)
    group = next((g for g in schema["groups"] if g.get("id") == scene_id), None)
    if not group:
        return {"ok": False, "error": "没有找到场景 %s" % scene_id, "status": 404}
    local_ops, local_label = parse_local_instruction(instruction)
    if local_ops:
        # 明确指令优先本地解析，稳定、可复现。
        result = apply_ops(ir, local_ops, dry_run=True, model_id=model_id)
        if result.get("ok"):
            result.update({"source": "local", "summary": local_label, "ops": local_ops})
            return result
        return {"ok": False, "error": result.get("error"), "status": 422, "source": "local"}
    health = ai_compiler.health()
    if not health.get("ready"):
        return {"ok": False, "error": "AI 代理未就绪，且本地解析器未识别这条指令；请写具体字段，例如“S3 B 选项改成…”。", "status": 503}
    prompt = build_ai_patch_prompt(group, instruction)
    reply, error, latency = ai_compiler._call_chat(ai_compiler.proxy_base(), PATCH_HEADER, prompt, max_tokens=1200)
    if error:
        return {"ok": False, "error": "局部 AI 改写失败：%s" % error, "status": 502, "latencyMs": latency}
    try:
        data = ai_compiler._parse_json(reply)
    except Exception as exc:
        return {"ok": False, "error": "局部 AI 返回不是合法 JSON：%s" % str(exc)[:120], "status": 502, "latencyMs": latency}
    ops = data.get("ops") if isinstance(data, dict) else None
    scope = content_guard.check_scene_patch(ir, scene_id, ops or [])
    if not scope.get("ok"):
        return {"ok": False, "error": "; ".join(x["message"] for x in scope["blocking"]), "status": 422, "latencyMs": latency}
    result = apply_ops(ir, ops or [], dry_run=True, model_id=model_id)
    if not result.get("ok"):
        return {"ok": False, "error": result.get("error"), "status": 422, "latencyMs": latency, "source": "ai"}
    result.update({
        "source": "ai",
        "summary": _clean(data.get("summary")) or "AI 局部改写",
        "ops": ops,
        "latencyMs": latency,
        "provider": health.get("provider") or "",
        "model": health.get("model") or "",
    })
    return result
