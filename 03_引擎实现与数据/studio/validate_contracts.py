#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""三张契约的最小冒烟检查（纯标准库，不替代正式 JSON Schema 校验器）。"""
import json
import re
from pathlib import Path

STUDIO = Path(__file__).resolve().parent
MODELS = STUDIO / "models"
STYLES = STUDIO / "styles"
SCHEMAS = STUDIO / "schemas"
SAMPLE = STUDIO.parent / "samples" / "m5" / "m5_tangent_motion.ir.json"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def req_keys(obj, keys, label):
    missing = [k for k in keys if k not in obj]
    assert not missing, "%s 缺字段: %s" % (label, missing)


def main():
    for name in ("lesson-package", "design-profile", "model-card"):
        schema = load(SCHEMAS / (name + ".schema.json"))
        assert schema.get("$schema"), name + " 缺 $schema"
        assert schema.get("type") == "object", name + " 应是 object"
        print("SCHEMA PASS", name)

    for path in sorted(MODELS.glob("*.json")):
        data = load(path)
        req_keys(data, ["schemaVersion", "id", "name", "subject", "grades", "version",
                        "kernel", "summary", "params", "controls", "outputs", "tasks",
                        "status", "tests"], str(path))
        assert re.fullmatch(r"[a-z0-9]+(\.[a-z0-9-]+)+", data["id"]), "model id 不合法: " + data["id"]
        assert len(data["tests"]) >= 1, "model tests 为空: " + data["id"]
        print("MODEL PASS", data["id"], data["status"], len(data["tests"]), "tests")

    for path in sorted(STYLES.glob("*.json")):
        data = load(path)
        req_keys(data, ["schemaVersion", "id", "kind", "name", "tokens", "constraints"], str(path))
        assert data["kind"] in ("ui", "course"), "style kind 不合法: " + data["id"]
        for token in ("bg", "bgAlt", "panel", "ink", "inkMuted", "accent", "accentStrong", "fontHeading", "fontBody", "radius"):
            assert token in data["tokens"], "%s 缺 token %s" % (data["id"], token)
        print("STYLE PASS", data["id"], data["kind"])

    assert SAMPLE.exists(), "缺少 M5 切线样张"
    ir = load(SAMPLE)
    assert len(ir.get("scenes", [])) >= 4, "M5 样张场景不足"
    print("IR PASS", SAMPLE.name, len(ir["scenes"]), "scenes")
    print("ALL CONTRACT SMOKE PASS")


if __name__ == "__main__":
    main()
