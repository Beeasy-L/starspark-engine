import json
from pathlib import Path

S = Path(__file__).resolve().parents[1] / "samples" / "m12"

# 勾股 s5：面积重排终帧
p = S / "m12_pythagoras_long.ir.json"
d = json.loads(p.read_text(encoding="utf-8"))
for s in d["scenes"]:
    if s["id"] == "s5":
        s["variant"]["freeze"] = {
            "at": 6000,
            "kicker": "FREEZE · 定格",
            "formula": "大正方形 − 4 个三角形 = c²",
            "takeaway": "外框面积不变；搬走四个三角形，中间只剩斜边正方形。",
            "position": "center",
            "compact": True,
        }
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# 二次 s6：抛物线五要素终帧
p = S / "m12_quadratic_long.ir.json"
d = json.loads(p.read_text(encoding="utf-8"))
for s in d["scenes"]:
    if s["id"] == "s6":
        s["variant"]["freeze"] = {
            "at": 4500,
            "kicker": "FREEZE · 定格",
            "formula": "y = (x − 2)² − 1",
            "takeaway": "顶点式把顶点 (2,−1)、对称轴 x=2 直接写在式子里。",
            "position": "center",
            "compact": True,
        }
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("freeze added to pyth s5, quad s6")
