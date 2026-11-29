#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M12 三门长课的零依赖结构校验；复用六幕校验器并启用 long-course 分支。"""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "schema"))
from validate_s1_s6 import validate as validate_deck

SAMPLES = ROOT / "samples" / "m12"
FILES = [
    "m12_pythagoras_long.ir.json",
    "m12_quadratic_long.ir.json",
    "m12_newton_long.ir.json",
]
OUT = ROOT / "schema" / "validation_m12_long_results.json"


def main() -> None:
    results = []
    for name in FILES:
        path = SAMPLES / name
        deck = json.loads(path.read_text(encoding="utf-8"))
        errors = validate_deck(deck)
        results.append({
            "sample": name,
            "pages": len(deck.get("scenes", [])),
            "expected": "PASS",
            "actual": "PASS" if not errors else "FAIL",
            "errors": errors,
        })
        print(f"{name}: {len(deck.get('scenes', []))} pages → {'PASS' if not errors else 'FAIL'}")
        for error in errors:
            print("  -", error)
    OUT.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    assert all(r["actual"] == "PASS" for r in results), "长课结构校验失败"
    print("RESULT: 3/3 长课通过 15–20 页结构校验")


if __name__ == "__main__":
    main()
