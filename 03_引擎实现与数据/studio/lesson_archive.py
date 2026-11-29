#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
星火次世代交互课件 · 课件库与 .xhlesson 归档（M9.2 / studio v0.9）

.xhlesson 是一个可审计的 zip：
manifest.json / lesson.ir.json / report.json / export.html
+ sources/ + assets/ + cover.png + slides/*.png + teaching.pdf + slides.pptx
+ archive.json（文件清单与 sha256）

不包含 history/，不写入 data/ 或任何登录态。
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import re
import shutil
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

import content_guard
import edit_patch
import export_html

STUDIO = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ["STUDIO_DATA_DIR"]).expanduser().resolve() if os.environ.get("STUDIO_DATA_DIR") else None
LESSONS = (DATA_DIR / "lessons") if DATA_DIR else (STUDIO / "lessons")
BUNDLES = (DATA_DIR / "bundles") if DATA_DIR else (STUDIO / "bundles")
RECYCLE = (DATA_DIR / "recycle") if DATA_DIR else (STUDIO.parents[1] / "_回收站")
MAX_IMPORT_BYTES = 80 * 1024 * 1024
MAX_ENTRIES = 500

INCLUDE_DIRS = ("sources", "assets", "slides")
INCLUDE_FILES = ("manifest.json", "lesson.ir.json", "report.json", "export.html", "cover.png", "teaching.pdf", "slides.pptx")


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


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_id(value: str, fallback: str = "lesson") -> str:
    raw = str(value or "").strip().lower()
    raw = re.sub(r"[^a-z0-9-]+", "-", raw).strip("-")[:56]
    if not raw or not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,62}", raw):
        h = hashlib.sha1(str(value).encode("utf-8")).hexdigest()[:10]
        raw = "lesson-%s" % h
    return raw


def unique_id(base: str, lessons: Path) -> str:
    base = safe_id(base)
    if not (lessons / base).exists():
        return base
    for n in range(2, 1000):
        candidate = "%s-%d" % (base, n)
        if not (lessons / candidate).exists():
            return candidate
    return "%s-%s" % (base, int(datetime.now().timestamp()))


def lesson_dir(lesson_id: str) -> Path:
    return LESSONS / safe_id(lesson_id)


def list_lessons(query: str = "") -> list[dict]:
    items = []
    q = str(query or "").strip().lower()
    if not LESSONS.exists():
        return items
    for path in sorted(LESSONS.iterdir()):
        if not path.is_dir():
            continue
        manifest = read_json(path / "manifest.json")
        if not isinstance(manifest, dict):
            continue
        title = str(manifest.get("title") or path.name)
        tags = [str(x) for x in (manifest.get("tags") or [])]
        if q and q not in title.lower() and q not in path.name.lower() and q not in " ".join(tags).lower():
            continue
        report = read_json(path / "report.json", {}) or {}
        checks = report.get("checks") if isinstance(report.get("checks"), list) else []
        passed = bool(report.get("passed"))
        revision = int(manifest.get("revision") or 1)
        export = manifest.get("export") if isinstance(manifest.get("export"), dict) else {}
        formats = {
            "html": {"exists": (path / "export.html").exists(), "bytes": export.get("bytes") or ((path / "export.html").stat().st_size if (path / "export.html").exists() else 0)},
            "xhlesson": {"exists": (BUNDLES / ("%s.xhlesson" % path.name)).exists(), "bytes": (BUNDLES / ("%s.xhlesson" % path.name)).stat().st_size if (BUNDLES / ("%s.xhlesson" % path.name)).exists() else 0},
            "pdf": {"exists": (path / "teaching.pdf").exists(), "bytes": (path / "teaching.pdf").stat().st_size if (path / "teaching.pdf").exists() else 0},
            "pptx": {"exists": (path / "slides.pptx").exists(), "bytes": (path / "slides.pptx").stat().st_size if (path / "slides.pptx").exists() else 0},
        }
        cover = next((x for x in ("cover.png", "slides/s1.png") if (path / x).exists()), "")
        items.append({
            "lessonId": path.name,
            "title": title,
            "grade": manifest.get("grade") or "",
            "durationMin": manifest.get("durationMin") or 0,
            "revision": revision,
            "updatedAt": manifest.get("updatedAt") or "",
            "createdAt": manifest.get("createdAt") or "",
            "tags": tags,
            "passed": passed,
            "checks": {"passed": sum(1 for c in checks if isinstance(c, dict) and c.get("ok")), "total": len(checks)},
            "warnings": len(report.get("warnings") or []),
            "quality": report.get("quality") if isinstance(report.get("quality"), dict) else manifest.get("quality"),
            "cover": cover,
            "models": manifest.get("models") or [],
            "formats": formats,
            "exportUrl": "/" + str(Path("03_引擎实现与数据/studio/lessons") / path.name / "export.html").replace("\\", "/"),
        })
    items.sort(key=lambda x: (x.get("updatedAt") or "", x.get("revision") or 0), reverse=True)
    return items


def _iter_bundle_files(path: Path) -> list[Path]:
    out = []
    for name in INCLUDE_FILES:
        p = path / name
        if p.is_file():
            out.append(p)
    for dirname in INCLUDE_DIRS:
        p = path / dirname
        if p.is_dir():
            for item in sorted(p.rglob("*")):
                if item.is_file() and item.stat().st_size < 20 * 1024 * 1024:
                    out.append(item)
    return out


def bundle_lesson(lesson_id: str) -> dict:
    path = lesson_dir(lesson_id)
    manifest = read_json(path / "manifest.json")
    ir = read_json(path / "lesson.ir.json")
    if not manifest or not ir:
        return {"ok": False, "error": "课件包不存在", "status": 404}
    model_id = str((manifest.get("runtime") or {}).get("kernel") or (manifest.get("models") or ["geometry.tangent"])[0])
    quality = content_guard.check_ir(ir, model_id, manifest)
    report = read_json(path / "report.json", {}) or {}
    report["quality"] = quality
    report["passed"] = bool(report.get("passed")) and bool(quality.get("ok"))
    write_json(path / "report.json", report)
    manifest["quality"] = {"ok": bool(quality.get("ok")), "blocking": len(quality.get("blocking") or []), "warnings": len(quality.get("warnings") or [])}
    # 打包时不自引用“当前包”的最终体积 / 哈希：包内 manifest 去掉上一版 xhlesson 记录，
    # 打包完成后再由服务端把最终文件写回磁盘 manifest；archive.json 只描述包内实际字节。
    exports = dict(manifest.get("exports") or {})
    exports.pop("xhlesson", None)
    manifest["exports"] = exports
    write_json(path / "manifest.json", manifest)
    BUNDLES.mkdir(parents=True, exist_ok=True)
    target = BUNDLES / ("%s.xhlesson" % path.name)
    files = _iter_bundle_files(path)
    archive = {
        "schemaVersion": "1.0",
        "package": "xhlesson",
        "lessonId": path.name,
        "title": manifest.get("title") or "",
        "revision": manifest.get("revision") or 1,
        "exportedAt": now_iso(),
        "files": [],
    }
    archive["archiveFile"] = {"path": "archive.json", "note": "归档清单自身不列入 files；校验 files 中的条目即可"}
    for item in files:
        rel = str(item.relative_to(path)).replace("\\", "/")
        archive["files"].append({"path": rel, "bytes": item.stat().st_size, "sha256": sha256_file(item)})
    payload = json.dumps(archive, ensure_ascii=False, indent=2).encode("utf-8")
    tmp = target.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for item in files:
            rel = str(item.relative_to(path)).replace("\\", "/")
            zf.write(item, rel)
        zf.writestr("archive.json", payload)
    tmp.replace(target)
    data = target.read_bytes()
    return {
        "ok": True,
        "lessonId": path.name,
        "file": target.name,
        "path": str(target),
        "bytes": len(data),
        "sha256": sha256_bytes(data),
        "files": len(files) + 1,
    }


def _safe_member(name: str) -> bool:
    if not name or name.startswith("/") or name.startswith("\\"):
        return False
    if ".." in Path(name).parts:
        return False
    if re.search(r"(?i)(^|/)history/", name):
        return False
    return True


def import_bundle(data_b64: str, filename: str = "lesson.xhlesson") -> dict:
    raw = base64.b64decode(str(data_b64 or ""), validate=False)
    if len(raw) > MAX_IMPORT_BYTES:
        return {"ok": False, "error": "包超过 80 MB 上限", "status": 413}
    try:
        zf = zipfile.ZipFile(io.BytesIO(raw), "r")
    except Exception as exc:
        return {"ok": False, "error": "不是合法 zip：%s" % str(exc)[:100], "status": 422}
    names = zf.namelist()
    if len(names) > MAX_ENTRIES:
        return {"ok": False, "error": "包内文件超过 %d 个" % MAX_ENTRIES, "status": 422}
    if any(not _safe_member(n) for n in names):
        return {"ok": False, "error": "包内含非法路径（.. / 绝对路径 / history）", "status": 422}
    if "manifest.json" not in names or "lesson.ir.json" not in names:
        return {"ok": False, "error": "包缺少 manifest.json 或 lesson.ir.json", "status": 422}
    tmp = Path(tempfile.mkdtemp(prefix="xhlesson-"))
    try:
        for name in names:
            if name.endswith("/"):
                continue
            dest = tmp / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(name) as src, dest.open("wb") as out:
                shutil.copyfileobj(src, out)
        manifest = read_json(tmp / "manifest.json")
        ir = read_json(tmp / "lesson.ir.json")
        if not isinstance(manifest, dict) or not isinstance(ir, dict):
            return {"ok": False, "error": "manifest/IR 不是 JSON 对象", "status": 422}
        model_id = str((manifest.get("runtime") or {}).get("kernel") or (manifest.get("models") or ["geometry.tangent"])[0])
        quality = content_guard.check_ir(ir, model_id, manifest)
        if not quality.get("ok"):
            return {"ok": False, "error": "导入包未过质量门：%s" % "; ".join(x.get("message", "") for x in quality.get("blocking") or []), "status": 422}
        desired = safe_id(manifest.get("lessonId") or Path(filename).stem)
        new_id = unique_id(desired, LESSONS)
        target = LESSONS / new_id
        target.mkdir(parents=True, exist_ok=False)
        for item in _iter_bundle_files(tmp):
            rel = item.relative_to(tmp)
            dst = target / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, dst)
        if not (target / "export.html").exists():
            export_html.write_export_html(target, ir, str((ir.get("meta") or {}).get("title") or manifest.get("title") or new_id))
        manifest["lessonId"] = new_id
        manifest["title"] = str((ir.get("meta") or {}).get("title") or manifest.get("title") or new_id)
        manifest["revision"] = max(1, int(manifest.get("revision") or 1))
        manifest["parentRevision"] = None
        manifest["updatedAt"] = now_iso()
        manifest["status"] = "review"
        manifest["importedFrom"] = str(filename or "")[:120]
        manifest["tags"] = list(dict.fromkeys([str(x) for x in (manifest.get("tags") or [])] + ["imported"]))
        write_json(target / "manifest.json", manifest)
        edit_patch.snapshot_lesson(target, manifest, ir, read_json(target / "report.json", {}) or {}, "导入 .xhlesson 起点")
        return {"ok": True, "lessonId": new_id, "manifest": manifest, "quality": quality, "source": "import"}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def duplicate_lesson(lesson_id: str) -> dict:
    src = lesson_dir(lesson_id)
    manifest = read_json(src / "manifest.json")
    ir = read_json(src / "lesson.ir.json")
    if not manifest or not ir:
        return {"ok": False, "error": "课件包不存在", "status": 404}
    new_id = unique_id(src.name + "-copy", LESSONS)
    target = LESSONS / new_id
    shutil.copytree(src, target, ignore=shutil.ignore_patterns("history"))
    manifest["lessonId"] = new_id
    manifest["title"] = str(manifest.get("title") or ir.get("meta", {}).get("title") or new_id) + "（副本）"
    manifest["revision"] = 1
    manifest["parentRevision"] = None
    manifest["createdAt"] = now_iso()
    manifest["updatedAt"] = now_iso()
    manifest["status"] = "review"
    manifest["tags"] = list(dict.fromkeys([str(x) for x in (manifest.get("tags") or [])] + ["copy"]))
    write_json(target / "manifest.json", manifest)
    edit_patch.snapshot_lesson(target, manifest, ir, read_json(target / "report.json", {}) or {}, "复制起点")
    return {"ok": True, "lessonId": new_id, "manifest": manifest}


def delete_lesson(lesson_id: str) -> dict:
    path = lesson_dir(lesson_id)
    if not (path / "manifest.json").exists():
        return {"ok": False, "error": "课件包不存在", "status": 404}
    RECYCLE.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    target = RECYCLE / ("%s_%s" % (path.name, stamp))
    shutil.move(str(path), str(target))
    return {"ok": True, "lessonId": path.name, "recycledTo": str(target.relative_to(RECYCLE.parent))}
