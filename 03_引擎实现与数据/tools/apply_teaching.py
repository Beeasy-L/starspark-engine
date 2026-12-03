#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把教学层 teaching.json 合并进长课 IR 的 meta.teaching。

用法：
  python tools/apply_teaching.py samples/m12/m12_pythagoras_long.ir.json studio/teaching/m12_pythagoras_long.teaching.json

规则：
- teaching.totalMinutes 必须等于 acts.minutes 之和；
- acts.scenes 必须是 IR 中真实存在的 scene id，且不重复；
- pages 的 key 必须是真实 scene id；每页 minutes 之和必须等于 totalMinutes；
- 只改 meta.teaching 与 meta.duration，不碰 scenes。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: apply_teaching.py <ir.json> <teaching.json>")
    ir_path = Path(sys.argv[1])
    teaching_path = Path(sys.argv[2])
    ir = json.loads(ir_path.read_text(encoding="utf-8"))
    teaching = json.loads(teaching_path.read_text(encoding="utf-8"))

    scene_ids = [s["id"] for s in ir.get("scenes", [])]
    total = float(teaching["totalMinutes"])
    act_sum = sum(float(a["minutes"]) for a in teaching["acts"])
    page_sum = sum(float(p["minutes"]) for p in teaching["pages"].values())
    if abs(act_sum - total) > 0.01:
        raise SystemExit(f"acts.minutes 合计 {act_sum} != totalMinutes {total}")
    if abs(page_sum - total) > 0.01:
        raise SystemExit(f"pages.minutes 合计 {page_sum} != totalMinutes {total}")
    if set(teaching["pages"].keys()) != set(scene_ids):
        raise SystemExit(f"pages 必须覆盖全部 scene：缺 {set(scene_ids)-set(teaching['pages'])}，多 {set(teaching['pages'])-set(scene_ids)}")

    seen: list[str] = []
    for act in teaching["acts"]:
        for sid in act["scenes"]:
            if sid not in scene_ids:
                raise SystemExit(f"act {act['id']} 引用不存在的 scene: {sid}")
            if sid in seen:
                raise SystemExit(f"scene {sid} 被多个 act 重复引用")
            seen.append(sid)
    if seen != scene_ids:
        raise SystemExit("acts.scenes 必须按 IR 顺序覆盖全部 scene")

    ir.setdefault("meta", {})["teaching"] = teaching
    ir["meta"]["duration"] = f"{len(scene_ids)} 页 · {int(total)} min"
    ir_path.write_text(json.dumps(ir, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS {ir_path}: teaching {len(teaching['pages'])} pages / {total:g} min")


if __name__ == "__main__":
    main()
