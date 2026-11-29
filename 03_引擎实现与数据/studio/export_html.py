#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
星火次世代交互课件 · 单文件 HTML 导出（M12.0 / studio v0.9）

把 m2_engine.html、m0_style.css 与 lesson.ir.json 合成一个可直接双击打开的
export.html：
- 样式全部内联，不依赖 m0_style.css；
- IR 以 application/json 内嵌，引擎启动时优先读取，不再 fetch 外部文件；
- 默认开启 1280×720 标准 PPT 画布（window.XH_PPT_DEFAULT=true），仍可用 ?ppt=0 退出；
- 不嵌入任何 API Key；S5 AI 答疑在无本机 8788 代理时自动走离线问答卡。
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

STUDIO = Path(__file__).resolve().parent
ROOT = STUDIO.parents[1]
ENGINE = ROOT / "03_引擎实现与数据" / "m2_engine.html"
STYLE = ROOT / "03_引擎实现与数据" / "m0_style.css"
EXPORT_NAME = "export.html"

STYLE_LINK = '<link rel="stylesheet" href="m0_style.css">'
SCRIPT_ANCHOR = '<script>\n"use strict";'


def _embedded_json(ir: dict) -> str:
    """单行 JSON；把 < 转义，防止内容里出现 </script> 提前闭合。"""
    raw = json.dumps(ir, ensure_ascii=False, separators=(",", ":"))
    return raw.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def build_export_html(ir: dict, title: str | None = None) -> str:
    if not isinstance(ir, dict) or not ir.get("scenes"):
        raise ValueError("IR 为空，无法导出 HTML")
    engine = ENGINE.read_text(encoding="utf-8")
    style = STYLE.read_text(encoding="utf-8")
    if STYLE_LINK not in engine:
        raise ValueError("引擎里找不到 m0_style.css 引用，导出模板需要同步")
    if SCRIPT_ANCHOR not in engine:
        raise ValueError("引擎里找不到启动脚本锚点，导出模板需要同步")

    deck_title = str(title or (ir.get("meta") or {}).get("title") or "星火交互课件")
    safe_title = deck_title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    engine = re.sub(r"<title>.*?</title>", "<title>%s · 星火单文件课件</title>" % safe_title, engine, count=1, flags=re.S)
    # 手机打开单文件时，把布局视口固定成 1280，整张 PPT 等比缩到屏幕内；
    # 桌面浏览器会忽略 width=1280 的移动视口声明。
    engine = engine.replace(
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="viewport" content="width=1280,initial-scale=1">',
        1,
    )
    engine = engine.replace(
        STYLE_LINK,
        '<meta name="xh-canvas" content="1280x720">\n'
        '<meta name="xh-export" content="single-file">\n'
        '<meta name="generator" content="星火 studio v0.9 / M12.0">\n'
        '<style id="xh-export-style">\n' + style + "\n</style>",
        1,
    )
    json_block = (
        '<script id="xh-embedded-ir" type="application/json">' + _embedded_json(ir) + "</script>\n"
        '<script>window.XH_PPT_DEFAULT=true;window.XH_EXPORTED=true;</script>\n'
    )
    engine = engine.replace(SCRIPT_ANCHOR, json_block + SCRIPT_ANCHOR, 1)
    return engine


def write_export_file(path: Path, ir: dict, title: str | None = None) -> dict:
    html = build_export_html(ir, title)
    raw = html.encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return {
        "file": path.name,
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "canvas": "1280x720",
        "singleFile": True,
        "embeddedIR": True,
        "createdAt": datetime.now().astimezone().isoformat(timespec="seconds"),
    }


def write_export_html(lesson_dir: Path, ir: dict, title: str | None = None) -> dict:
    return write_export_file(lesson_dir / EXPORT_NAME, ir, title)


def export_lesson(lesson_dir: Path, manifest: dict | None = None, ir: dict | None = None) -> dict:
    manifest = manifest or json.loads((lesson_dir / "manifest.json").read_text(encoding="utf-8"))
    ir = ir or json.loads((lesson_dir / "lesson.ir.json").read_text(encoding="utf-8"))
    meta = write_export_html(lesson_dir, ir, manifest.get("title"))
    manifest["exportFile"] = EXPORT_NAME
    manifest["export"] = meta
    (lesson_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return meta


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        raise SystemExit("用法：python export_html.py studio/lessons/<lesson-id>")
    target = Path(sys.argv[1]).resolve()
    print(json.dumps(export_lesson(target), ensure_ascii=False, indent=2))

