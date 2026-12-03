# -*- coding: utf-8 -*-
"""Build M20.0 Pages assets: 10 course PDFs + 15 case covers.

Designed for GitHub Actions (Ubuntu + Chrome). Also works locally where
CHROME_PATH points at Edge/Chrome.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "03_引擎实现与数据" / "studio" / "course-assets"
SRC = ASSETS / "src"
EXPORTS = ROOT / "03_引擎实现与数据" / "studio" / "case-exports"
COVERS = ROOT / "04_验收与证据" / "截图-当前" / "M19"

COVER_NAMES = {
    "pythagoras-long": "pythagoras",
    "quadratic-long": "quadratic",
    "newton-long": "newton",
    "function-long": "function",
    "tangent-long": "tangent",
    "derivative": "derivative",
    "series": "series",
    "probability": "probability",
    "statistics": "statistics",
    "similar": "similar",
    "exponential": "exponential",
    "logarithm": "logarithm",
    "unit-circle": "unit-circle",
    "vector-sum": "vector-sum",
    "circle-angle": "circle-angle",
}

CHROME_CANDIDATES = [
    os.environ.get("CHROME_PATH", ""),
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/google-chrome",
    "/usr/bin/google-chrome-stable",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
]


def find_chrome() -> str:
    for item in CHROME_CANDIDATES:
        if item and Path(item).exists():
            return item
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    raise SystemExit("Chrome/Edge not found; set CHROME_PATH")


def run_chrome(chrome: str, args: list[str]) -> None:
    cmd = [
        chrome,
        "--headless=new",
        "--no-sandbox",
        "--disable-gpu",
        "--disable-dev-shm-usage",
        "--hide-scrollbars",
        "--run-all-compositor-stages-before-draw",
    ] + args
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
    if proc.returncode != 0:
        tail = (proc.stderr or b"").decode("utf-8", "ignore")[-600:]
        raise RuntimeError(f"chrome failed ({proc.returncode}): {tail}")


def print_pdfs(chrome: str) -> list[Path]:
    made: list[Path] = []
    for html in sorted(SRC.glob("*.html")):
        pdf = ASSETS / (html.stem + ".pdf")
        if pdf.exists():
            pdf.unlink()
        url = html.resolve().as_uri()
        run_chrome(
            chrome,
            [
                "--no-pdf-header-footer",
                "--virtual-time-budget=6000",
                f"--print-to-pdf={pdf}",
                url,
            ],
        )
        if not pdf.exists() or pdf.stat().st_size < 20_000:
            raise RuntimeError(f"PDF missing or too small: {pdf}")
        made.append(pdf)
        print(f"PDF {pdf.name} {pdf.stat().st_size}")
    return made


def make_covers(chrome: str) -> list[Path]:
    COVERS.mkdir(parents=True, exist_ok=True)
    made: list[Path] = []
    for slug, cover in COVER_NAMES.items():
        html = EXPORTS / f"{slug}.html"
        if not html.exists():
            raise RuntimeError(f"case export missing: {html}")
        png = COVERS / f"m19-{cover}-cover.png"
        if png.exists():
            png.unlink()
        url = html.resolve().as_uri() + "?at=s1&fast=1"
        run_chrome(
            chrome,
            [
                "--window-size=1600,900",
                f"--screenshot={png}",
                "--virtual-time-budget=7000",
                url,
            ],
        )
        if not png.exists() or png.stat().st_size < 40_000:
            raise RuntimeError(f"cover missing or too small: {png}")
        made.append(png)
        print(f"COVER {png.name} {png.stat().st_size}")
    return made


def main() -> int:
    chrome = find_chrome()
    print(f"CHROME {chrome}")
    pdfs = print_pdfs(chrome)
    covers = make_covers(chrome)
    print(f"DONE {len(pdfs)} PDFs, {len(covers)} covers")
    return 0


if __name__ == "__main__":
    sys.exit(main())
