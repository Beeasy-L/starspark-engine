#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
星火次世代交互课件 · 分发导出（M9.2 / studio v0.9）

- slides/s1..s6.png：Edge headless 逐幕截 1280×720
- teaching.pdf：6 页 1280×720 讲义（PyMuPDF）
- slides.pptx：6 页 16:9 静态放映版，每页整幅图 + 演讲者备注
  使用本机 PowerPoint COM（Windows 已有 Office 即可，不新增 Python 依赖）；
  没有 PowerPoint 时显式报错，不生成坏文件。

为什么 PPTX 不做原生可编辑：M9.2 的目标是“老师能直接放映/发讲义”；
原生可编辑 PPTX 需要把六幕 DOM 结构翻译成形状树，属于另一个量级的工程，
本版明确交付静态放映版，并在 README/更新日志里写清边界。
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
from datetime import datetime
from pathlib import Path

import export_html

STUDIO = Path(__file__).resolve().parent
EDGE_CANDIDATES = (
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    Path("/usr/local/bin/chromium"),
    Path("/usr/bin/chromium"),
    Path("/usr/bin/chromium-browser"),
    Path("/usr/bin/google-chrome"),
)
SCENES = ("s1", "s2", "s3", "s4", "s5", "s6")
SLIDE_W = 1280
SLIDE_H = 720
PPTX_W = 960  # points = 13.333in
PPTX_H = 540
_PPTX_LOCK = threading.Lock()


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def read_json(path: Path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _edge() -> Path | None:
    for candidate in EDGE_CANDIDATES:
        if candidate.exists():
            return candidate
    for name in ("msedge", "chromium", "chromium-browser", "google-chrome"):
        found = shutil.which(name)
        if found:
            return Path(found)
    return None


def _scene_image(lesson_dir: Path, scene: str) -> Path:
    return lesson_dir / "slides" / ("%s.png" % scene)


def _slides_ready(lesson_dir: Path) -> bool:
    return all(_scene_image(lesson_dir, s).exists() and _scene_image(lesson_dir, s).stat().st_size > 20000 for s in SCENES)


def _text(value) -> str:
    return " ".join(str(value or "").split()).strip()


def scene_notes(ir: dict, scene: dict) -> str:
    sid = _text(scene.get("id"))
    variant = scene.get("variant") if isinstance(scene.get("variant"), dict) else {}
    bits = [sid.upper(), _text(scene.get("title"))]
    for key in ("lead", "stageTitle", "caption", "predict", "heading", "note", "opener", "boardTitle", "boardNote", "staticSummary", "staticVerdict"):
        if _text(variant.get(key)):
            bits.append(_text(variant.get(key))[:120])
    for step in scene.get("steps") or []:
        if not isinstance(step, dict):
            continue
        interaction = step.get("interaction") if isinstance(step.get("interaction"), dict) else {}
        if _text(interaction.get("prompt")):
            bits.append("题干：" + _text(interaction.get("prompt"))[:120])
        if interaction.get("type") == "choice":
            for idx, option in enumerate(interaction.get("options") or []):
                if isinstance(option, dict) and _text(option.get("text")):
                    bits.append("%s：%s" % ("ABC"[idx] if idx < 3 else "-", _text(option.get("text"))[:90]))
        if interaction.get("type") == "quiz":
            for idx, blank in enumerate(interaction.get("blanks") or []):
                if isinstance(blank, dict) and blank.get("acceptedAnswers"):
                    bits.append("第%d空：%s" % (idx + 1, " / ".join(_text(x) for x in blank["acceptedAnswers"][:4])))
    return "\n".join(dict.fromkeys([x for x in bits if x]))[:900]


def render_slides(lesson_dir: Path, manifest: dict, ir: dict, force: bool = False) -> dict:
    lesson_dir = Path(lesson_dir).resolve()
    edge = _edge()
    if not edge:
        return {"ok": False, "error": "未找到 Microsoft Edge，无法截图", "status": 503}
    export = lesson_dir / export_html.EXPORT_NAME
    if not export.exists():
        meta = export_html.write_export_html(lesson_dir, ir, str(manifest.get("title") or (ir.get("meta") or {}).get("title") or ""))
        if not export.exists():
            return {"ok": False, "error": "export.html 生成失败：%s" % meta.get("error", ""), "status": 500}
    if not force and _slides_ready(lesson_dir):
        return {"ok": True, "cached": True, "slides": [{"scene": s, "path": str(_scene_image(lesson_dir, s)), "bytes": _scene_image(lesson_dir, s).stat().st_size} for s in SCENES]}
    slide_dir = lesson_dir / "slides"
    slide_dir.mkdir(parents=True, exist_ok=True)
    profile = Path(tempfile.mkdtemp(prefix="xh-edge-"))
    results = []
    try:
        for scene in SCENES:
            out = _scene_image(lesson_dir, scene)
            if out.exists():
                out.unlink()
            url = export.as_uri() + "?at=%s&ppt=1&fast=1&cb=%d" % (scene, int(time.time() * 1000))
            base = [
                str(edge), "--headless=new", "--disable-gpu", "--no-first-run",
                *(["--no-sandbox"] if os.name != "nt" else []),
                "--no-default-browser-check", "--hide-scrollbars", "--force-device-scale-factor=1",
                "--user-data-dir=%s" % profile,
                "--window-size=%d,%d" % (SLIDE_W, SLIDE_H),
                "--virtual-time-budget=3500",
                "--run-all-compositor-stages-before-draw",
                "--screenshot=%s" % out,
                url,
            ]
            ok = False
            last = ""
            for args in (base, base[:1] + ["--headless"] + base[2:]):
                try:
                    proc = subprocess.run(args, capture_output=True, text=True, timeout=28)
                    last = (proc.stderr or proc.stdout or "")[-300:]
                except Exception as exc:
                    last = str(exc)[:200]
                if out.exists() and out.stat().st_size > 20000:
                    ok = True
                    break
            if not ok:
                return {"ok": False, "error": "截图失败：%s（%s）" % (scene, last), "status": 500}
            results.append({"scene": scene, "path": str(out), "bytes": out.stat().st_size})
        cover = lesson_dir / "cover.png"
        shutil.copy2(_scene_image(lesson_dir, "s1"), cover)
        return {"ok": True, "cached": False, "canvas": "%dx%d" % (SLIDE_W, SLIDE_H), "slides": results, "cover": str(cover)}
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def _pdf_via_chromium(lesson_dir: Path, manifest: dict, target: Path) -> dict:
    """无 PyMuPDF 时，用已截好的 6 张 1280×720 PNG 让 Chromium 直接打印 PDF。"""
    edge = _edge()
    if not edge:
        return {"ok": False, "error": "未找到可用于打印 PDF 的 Edge/Chromium", "status": 503}
    temp = Path(tempfile.mkdtemp(prefix="xh-pdf-"))
    html_path = temp / "slides.html"
    pages = []
    for scene in SCENES:
        image = _scene_image(lesson_dir, scene)
        if not image.exists():
            shutil.rmtree(temp, ignore_errors=True)
            return {"ok": False, "error": "缺少分镜图：%s" % scene, "status": 500}
        pages.append('<section class="page"><img src="%s" alt="%s"></section>' % (image.as_uri(), scene))
    html_path.write_text(
        "<!doctype html><html><head><meta charset='utf-8'><style>"
        "@page{size:13.333in 7.5in;margin:0}"
        "html,body{margin:0;padding:0;background:#fff}"
        ".page{width:1280px;height:720px;page-break-after:always;overflow:hidden}"
        ".page:last-child{page-break-after:auto}"
        "img{display:block;width:1280px;height:720px}"
        "</style></head><body>%s</body></html>" % "".join(pages),
        encoding="utf-8",
    )
    tmp_pdf = target.with_suffix(".pdf.tmp")
    if tmp_pdf.exists():
        tmp_pdf.unlink()
    try:
        proc = subprocess.run(
            [str(edge), "--headless=new", "--disable-gpu", "--no-first-run",
             *(["--no-sandbox"] if os.name != "nt" else []),
             "--no-pdf-header-footer",
             "--virtual-time-budget=1500", "--print-to-pdf=%s" % tmp_pdf, html_path.as_uri()],
            capture_output=True, text=True, timeout=45,
        )
        if not tmp_pdf.exists() or tmp_pdf.stat().st_size < 20000:
            return {"ok": False, "error": "Chromium 打印 PDF 失败：%s" % ((proc.stderr or proc.stdout or "")[-300:]), "status": 500}
        tmp_pdf.replace(target)
        return {"ok": True, "cached": False, "file": target.name, "bytes": target.stat().st_size, "sha256": sha256_file(target), "pages": 6, "mode": "chromium-print"}
    finally:
        shutil.rmtree(temp, ignore_errors=True)


def export_pdf(lesson_dir: Path, manifest: dict, ir: dict, force: bool = False) -> dict:
    lesson_dir = Path(lesson_dir).resolve()
    target = lesson_dir / "teaching.pdf"
    if target.exists() and not force:
        return {"ok": True, "cached": True, "file": target.name, "bytes": target.stat().st_size, "sha256": sha256_file(target), "pages": 6}
    rendered = render_slides(lesson_dir, manifest, ir)
    if not rendered.get("ok"):
        return rendered
    try:
        import fitz  # PyMuPDF
    except Exception:
        return _pdf_via_chromium(lesson_dir, manifest, target)
    doc = fitz.open()
    for scene in SCENES:
        page = doc.new_page(width=SLIDE_W, height=SLIDE_H)
        page.insert_image(page.rect, filename=str(_scene_image(lesson_dir, scene)))
    doc.set_metadata({"title": str(manifest.get("title") or ""), "author": "星火次世代交互课件", "subject": "M9.2 讲义"})
    tmp = target.with_suffix(".tmp")
    doc.save(str(tmp), deflate=True, garbage=3)
    doc.close()
    tmp.replace(target)
    return {"ok": True, "cached": False, "file": target.name, "bytes": target.stat().st_size, "sha256": sha256_file(target), "pages": 6}


def _powershell() -> str | None:
    for name in ("pwsh", "powershell"):
        found = shutil.which(name)
        if found:
            return found
    return None


PPTX_SCRIPT = r"""
$ErrorActionPreference = 'Stop'
$data = Get-Content -LiteralPath $args[0] -Raw -Encoding UTF8 | ConvertFrom-Json
$ppt = New-Object -ComObject PowerPoint.Application
$ppt.DisplayAlerts = 1
try {
  $pres = $ppt.Presentations.Add($false)
  $pres.PageSetup.SlideSize = 7
  $pres.PageSetup.SlideWidth = 960
  $pres.PageSetup.SlideHeight = 540
  foreach ($s in $data.slides) {
    $slide = $pres.Slides.Add($pres.Slides.Count + 1, 12)
    $slide.Shapes.AddPicture($s.image, $false, $true, 0, 0, 960, 540) | Out-Null
    try {
      $notesShape = $null
      foreach ($shape in $slide.NotesPage.Shapes) {
        if ($shape.HasTextFrame -and $shape.PlaceholderFormat.Type -eq 2) { $notesShape = $shape; break }
      }
      if ($null -eq $notesShape) { $notesShape = $slide.NotesPage.Shapes[2] }
      $notesShape.TextFrame.TextRange.Text = [string]$s.notes
    } catch { }
  }
  if (Test-Path -LiteralPath $data.output) { Remove-Item -LiteralPath $data.output -Force }
  $pres.SaveAs($data.output, 24)
  $pres.Close()
} finally {
  $ppt.Quit()
}
"""


def export_pptx(lesson_dir: Path, manifest: dict, ir: dict, force: bool = False) -> dict:
    lesson_dir = Path(lesson_dir).resolve()
    target = lesson_dir / "slides.pptx"
    if target.exists() and not force:
        return {"ok": True, "cached": True, "file": target.name, "bytes": target.stat().st_size, "sha256": sha256_file(target), "slides": 6}
    rendered = render_slides(lesson_dir, manifest, ir)
    if not rendered.get("ok"):
        return rendered
    powershell = _powershell()
    if not powershell:
        return {"ok": False, "error": "未找到 PowerShell，无法调用 PowerPoint COM", "status": 503}
    with _PPTX_LOCK:
        temp = Path(tempfile.mkdtemp(prefix="xh-pptx-"))
        script_path = temp / "build.ps1"
        data_path = temp / "slides.json"
        script_path.write_text(PPTX_SCRIPT, encoding="utf-8-sig")
        payload = {
            "output": str(target),
            "slides": [
                {"scene": scene, "image": str(_scene_image(lesson_dir, scene)), "notes": scene_notes(ir, next((x for x in (ir.get("scenes") or []) if isinstance(x, dict) and x.get("id") == scene), {}))}
                for scene in SCENES
            ],
        }
        data_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        try:
            proc = subprocess.run(
                [powershell, "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", str(script_path), str(data_path)],
                capture_output=True, text=True, timeout=90,
            )
        finally:
            shutil.rmtree(temp, ignore_errors=True)
        if not target.exists() or target.stat().st_size < 100000:
            return {"ok": False, "error": "PowerPoint COM 生成失败：%s" % ((proc.stderr or proc.stdout or "")[-500:]), "status": 500}
    return {"ok": True, "cached": False, "file": target.name, "bytes": target.stat().st_size, "sha256": sha256_file(target), "slides": 6, "mode": "static-screening"}
