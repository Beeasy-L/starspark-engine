#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M12 长课样张生成器：三门 16–18 页标杆长课。

只读取 M11 的 motion / sim 资产并重组，不新增第三方依赖。
运行：python tools/build_m12_long_courses.py
输出：samples/m12/*.ir.json
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
M5 = ROOT / "samples" / "m5"
OUT = ROOT / "samples" / "m12"


def step(sid: str) -> dict:
    return {"id": f"{sid}-open", "atoms": [], "interaction": {"type": "continue", "go": "done"}}


def scene(sid: str, act: str, title: str, skin: str, mold: str, layout: str, variant: dict) -> dict:
    return {
        "id": sid,
        "act": act,
        "title": title,
        "skin": skin,
        "mold": mold,
        "layout": layout,
        "variant": variant,
        "steps": [step(sid)],
        "onEnd": "done",
    }


def chain(scenes: list[dict]) -> list[dict]:
    for i, s in enumerate(scenes):
        nxt = f"{scenes[i + 1]['id']}:{scenes[i + 1]['id']}-open" if i + 1 < len(scenes) else "done"
        s["steps"][0]["interaction"]["go"] = nxt
        s["onEnd"] = nxt
    return scenes


def deck(title: str, subject: str, audience: str, duration: str, pages: int, scenes: list[dict]) -> dict:
    return {
        "spec": "sp-1.0",
        "meta": {
            "title": title,
            "subject": subject,
            "audience": audience,
            "duration": duration,
            "theme": "starfire-marker",
            "mode": "interactive",
            "supportedModes": ["interactive", "static"],
            "lesson": "long-course",
            "pages": pages,
            "acts": 6,
        },
        "deps": {"katex": True, "three": False, "chart": "builtin", "aiNetwork": False},
        "vars": {},
        "scenes": chain(scenes),
    }


def copy_motion(sample_name: str, scene_index: int, heading: str, stage_title: str, lead: str, caption: str) -> dict:
    sample = json.loads((M5 / sample_name).read_text(encoding="utf-8"))
    variant = copy.deepcopy(sample["scenes"][scene_index]["variant"])
    variant["heading"] = heading
    variant["stageTitle"] = stage_title
    variant["lead"] = lead
    variant["caption"] = caption
    return variant


def quadratic_motion() -> dict:
    xmin, xmax = -0.4, 4.4

    def px(x: float) -> float:
        return 120 + (x - xmin) / (xmax - xmin) * 760

    def py(y: float) -> float:
        return 470 - (y + 2) / 8 * 370

    pts = []
    for i in range(41):
        x = -0.2 + i * (4.2 + 0.2) / 40
        pts.append(f"{px(x):.1f},{py(x * x - 4 * x + 3):.1f}")
    path = "M" + " L".join(pts)

    actors = [
        {"id": "xAxis", "type": "line", "x1": 120, "y1": py(0), "x2": 880, "y2": py(0), "stroke": "rgba(255,255,255,.22)", "strokeWidth": 1.5},
        {"id": "yAxis", "type": "line", "x1": px(0), "y1": 100, "x2": px(0), "y2": 500, "stroke": "rgba(255,255,255,.22)", "strokeWidth": 1.5},
        {"id": "curve", "type": "path", "d": path, "fill": "none", "stroke": "#F2C66D", "strokeWidth": 2.8, "opacity": 0},
        {"id": "vertex", "type": "circle", "cx": px(2), "cy": py(-1), "r": 7, "fill": "#F2C66D", "stroke": "#F2C66D", "opacity": 0},
        {"id": "vLabel", "type": "text", "x": px(2) + 18, "y": py(-1) + 8, "text": "顶点 (2, −1)", "size": 17, "fill": "#F2C66D", "opacity": 0},
        {"id": "root1", "type": "circle", "cx": px(1), "cy": py(0), "r": 6, "fill": "#6FD3C7", "stroke": "#6FD3C7", "opacity": 0},
        {"id": "root2", "type": "circle", "cx": px(3), "cy": py(0), "r": 6, "fill": "#6FD3C7", "stroke": "#6FD3C7", "opacity": 0},
        {"id": "r1Label", "type": "text", "x": px(1) - 16, "y": py(0) - 22, "text": "x = 1", "size": 16, "fill": "#6FD3C7", "opacity": 0},
        {"id": "r2Label", "type": "text", "x": px(3) - 16, "y": py(0) - 22, "text": "x = 3", "size": 16, "fill": "#6FD3C7", "opacity": 0},
        {"id": "formula", "type": "text", "x": 640, "y": 140, "text": "y = x² − 4x + 3", "size": 25, "anchor": "start", "fill": "#E8ECFF", "opacity": 0},
        {"id": "formulaSub", "type": "text", "x": 640, "y": 176, "text": "= (x − 2)² − 1", "size": 19, "anchor": "start", "fill": "#9FB7E8", "opacity": 0},
        {"id": "openNote", "type": "text", "x": 640, "y": 226, "text": "a = 1 > 0 · 开口向上", "size": 15, "anchor": "start", "fill": "#F2C66D", "opacity": 0},
        {"id": "axisNote", "type": "text", "x": 500, "y": 520, "text": "对称轴 x = 2", "size": 16, "fill": "#9FB7E8", "opacity": 0},
    ]
    timeline = [
        {"target": "xAxis", "prop": "opacity", "at": 0, "dur": 420, "from": 0, "to": 1, "ease": "out"},
        {"target": "yAxis", "prop": "opacity", "at": 0, "dur": 420, "from": 0, "to": 1, "ease": "out"},
        {"target": "curve", "prop": "dash", "at": 320, "dur": 1700, "from": 0, "to": 1, "ease": "inOut"},
        {"target": "curve", "prop": "opacity", "at": 320, "dur": 300, "from": 0, "to": 1, "ease": "out"},
        {"target": "vertex", "prop": "opacity", "at": 1900, "dur": 420, "from": 0, "to": 1, "ease": "out"},
        {"target": "vertex", "prop": "scale", "at": 1900, "dur": 520, "from": 0.4, "to": 1, "ease": "out"},
        {"target": "vLabel", "prop": "opacity", "at": 2050, "dur": 360, "from": 0, "to": 1, "ease": "out"},
        {"target": "root1", "prop": "opacity", "at": 2640, "dur": 340, "from": 0, "to": 1, "ease": "out"},
        {"target": "root2", "prop": "opacity", "at": 2760, "dur": 340, "from": 0, "to": 1, "ease": "out"},
        {"target": "r1Label", "prop": "opacity", "at": 2720, "dur": 340, "from": 0, "to": 1, "ease": "out"},
        {"target": "r2Label", "prop": "opacity", "at": 2840, "dur": 340, "from": 0, "to": 1, "ease": "out"},
        {"target": "formula", "prop": "opacity", "at": 3180, "dur": 420, "from": 0, "to": 1, "ease": "out"},
        {"target": "formulaSub", "prop": "opacity", "at": 3320, "dur": 420, "from": 0, "to": 1, "ease": "out"},
        {"target": "openNote", "prop": "opacity", "at": 3520, "dur": 360, "from": 0, "to": 1, "ease": "out"},
        {"target": "axisNote", "prop": "opacity", "at": 3700, "dur": 360, "from": 0, "to": 1, "ease": "out"},
    ]
    return {
        "kind": "motion",
        "heading": "一条抛物线，是怎么被三个参数拉动的？",
        "stageTitle": "先看标准抛物线，再让它平移、翻转",
        "lead": "a 决定开口，b 与 a 一起决定对称轴，c 决定与 y 轴的交点。",
        "beats": [
            {"at": 0, "kicker": "01 · 先画出来", "text": "从 y = x² 出发，向下平移 1 格，再左右平移 2 格。"},
            {"at": 900, "kicker": "02 · 找顶点", "text": "顶点 (2, −1) 是这条抛物线的最低点。"},
            {"at": 1800, "kicker": "03 · 看交点", "text": "与 x 轴交于 x = 1 和 x = 3；判别式 Δ = 4 > 0。"},
            {"at": 2600, "kicker": "04 · 连回式子", "text": "y = (x − 2)² − 1，顶点式把“顶点在哪”直接写出来。"},
        ],
        "stage": {"w": 1000, "h": 560},
        "duration": 5600,
        "actors": actors,
        "timeline": timeline,
        "caption": "先看形，再找点，最后回到式子；三个参数各自只改一件事。",
    }


def pythagoras() -> list[dict]:
    scenes = []
    scenes.append(scene("s1", "导入", "一根绳子，能不能围出直角？", "cinematic", "title-hero", "cover", {
        "align": "center", "deco": "edge", "visual": "none",
        "coverTags": ["18 页", "6 段", "3 个实验"],
    }))
    scenes[-1]["steps"][0]["atoms"] = [{
        "type": "text.typein", "target": "s1-title",
        "text": "一根绳子，十二个结，能不能围出一个直角？", "speed": 42,
    }]
    scenes.append(scene("s2", "导入", "先别急着背公式", "cinematic", "teach-demo", "quote", {
        "heading": "先记住一句话",
        "quote": "先别急着背 a² + b² = c²；先问：这个直角，是怎么被看见的？",
        "author": "星火课堂", "source": "勾股定理 · 长课开场",
        "note": "这一课把定理拆成三个动作：看见、证明、使用。",
        "caption": "问题先立住，公式才有落点。",
    }))
    scenes.append(scene("s3", "讲解", "先看三个问题", "blueprint", "teach-demo", "bullets", {
        "heading": "先看三个问题",
        "lead": "不要从公式开始；从“为什么需要这个公式”开始。",
        "points": [
            {"title": "直角从哪里来？", "body": "古埃及人把绳子打 12 个等距结，用 3-4-5 折出直角；先有操作，后有式子。"},
            {"title": "为什么是平方和？", "body": "不是三条边直接相加，而是三块正方形面积相等：a² + b² = c²。"},
            {"title": "反过来还成立吗？", "body": "若三边满足 a²+b²=c²，能否断定它是直角三角形？这是下一节课的入口。"},
        ],
        "aside": "先建立问题，再给公式；公式才有地方落。",
        "caption": "三个问题，对应三次“看见”。",
    }))
    scenes.append(scene("s4", "讲解", "面积重排：把 c² 露出来", "blueprint", "teach-demo", "motion",
                         copy_motion("m5_pythagoras_lesson.ir.json", 1,
                                     "为什么 a²+b² 一定等于 c²？",
                                     "把四个三角形放进同一个大正方形",
                                     "大正方形的面积固定；移走四个三角形，剩下的那块就是 c²。",
                                     "面积重排不是装饰，它把“平方和”演成了一次减法。")))
    scenes[-1]["steps"][0]["atoms"] = [{"type": "anim.teach", "target": "motion-stage"}]
    scenes.append(scene("s5", "讲解", "面积法，还是代数法？", "blueprint", "teach-demo", "compare", {
        "heading": "面积法，还是代数法？",
        "lead": "两条路都能到结论，但先走哪一条，决定学生是“看见”还是“记住”。",
        "left": {"title": "面积重排", "note": "看见，而不是算出"},
        "right": {"title": "代数推导", "note": "算给所有直角三角形看"},
        "rows": [
            {"label": "入口", "left": "四个全等三角形 + 一个大正方形", "right": "设 a、b、c，列面积等式"},
            {"label": "关键动作", "left": "移、拼、相减", "right": "展开、消项、化简"},
            {"label": "看到", "left": "c² 正好是剩下的那块", "right": "a²+b² 与 c² 恒等"},
            {"label": "适合", "left": "第一次理解定理", "right": "复习与证明书写"},
        ],
        "verdict": "先用面积法建立直觉，再用代数法把它写成可复制的证明。",
        "caption": "两条路不是替代关系，是先后关系。",
    }))
    scenes.append(scene("s6", "讲解", "四条证明路径", "blueprint", "teach-demo", "grid", {
        "heading": "四条证明路径，你选哪一条？",
        "lead": "同一个结论，可以有四种完全不同的“看见方式”。",
        "cols": 2,
        "activeFirst": True,
        "detailHint": "点一张卡，查看这条证明的关键动作与易错点。",
        "cards": [
            {"tag": "面积", "title": "面积重排", "body": "四个三角形拼进 (a+b)²；减掉 4×½ab，剩下 c²。", "detail": "关键：大正方形边长是 a+b；四个三角形全等。易错：把中间那块当成 (a−b)²。"},
            {"tag": "相似", "title": "相似三角形", "body": "作斜边上的高，得到两对相似三角形，对应边成比例。", "detail": "关键：斜边上的高把原三角形分成两个相似三角形；用比例式消去高。"},
            {"tag": "梯形", "title": "总统证法", "body": "用梯形面积两种算法：½(a+b)(a+b) = ab + ½c²。", "detail": "关键：把两个全等直角三角形拼成梯形；两种面积算法必须算同一个图形。"},
            {"tag": "拼图", "title": "拼图法", "body": "把两个小正方形剪开，重排成斜边正方形。", "detail": "关键：剪拼前后面积不变；适合动手，但课堂讲解要配合编号。"},
        ],
        "caption": "证明不是一条路；能换路，才算真的懂。",
    }))
    scenes.append(scene("s7", "讲解", "常见勾股数", "blueprint", "teach-demo", "table", {
        "heading": "常见勾股数：先认，再算",
        "lead": "记住几组整数组，能帮你在考试里快速判断；但别把“整数”当成定理的前提。",
        "columns": ["三边 a, b, c", "倍数", "面积", "一眼识别"],
        "rows": [
            ["3, 4, 5", "×1", "6", "最小整数组"],
            ["5, 12, 13", "×1", "30", "斜边比长直角边大 1"],
            ["8, 15, 17", "×1", "60", "斜边 17，常考"],
            ["7, 24, 25", "×1", "84", "斜边 25，常考"],
        ],
        "highlightCol": 2,
        "note": "勾股数可以整倍放大；但并非所有直角三角形三边都是整数。",
        "caption": "先认整数组，再用平方和验算；不要只凭眼熟。",
    }))
    scenes.append(scene("s8", "例题", "例题一：已知两条直角边，求斜边", "paper", "teach-demo", "example", {
        "heading": "例题一：已知两条直角边，求斜边",
        "prompt": "一个直角三角形的两条直角边分别是 6 和 8，斜边是多少？",
        "given": ["直角边 a = 6", "直角边 b = 8", "求斜边 c"],
        "a": 6, "b": 8,
        "solutionKicker": "解法 · 先认斜边，再列等式",
        "steps": [
            {"label": "认边", "eq": "c 是斜边，6 和 8 是直角边", "note": "斜边对着直角，是三条边里最长的一条。"},
            {"label": "代入", "eq": "6² + 8² = c²", "note": "36 + 64 = 100。"},
            {"label": "开方", "eq": "c = √100 = 10", "note": "取正数，因为长度不能为负。"},
        ],
        "answer": "c = 10",
        "check": "10² = 6² + 8²，100 = 36 + 64。",
        "caption": "先认斜边，再代入；不要把斜边也平方后忘记开方。",
    }))
    scenes.append(scene("s9", "例题", "例题二：数字变大，方法不变", "paper", "teach-demo", "example", {
        "heading": "例题二：数字变大，方法不变",
        "prompt": "直角边 9 和 12，斜边是多少？先估，再算。",
        "given": ["直角边 a = 9", "直角边 b = 12", "求斜边 c"],
        "a": 9, "b": 12,
        "solutionKicker": "解法 · 先估范围，再算精确值",
        "steps": [
            {"label": "估", "eq": "c 一定大于 12，小于 9 + 12 = 21", "note": "斜边最长，但小于两边之和。"},
            {"label": "代入", "eq": "9² + 12² = c²", "note": "81 + 144 = 225。"},
            {"label": "开方", "eq": "c = √225 = 15", "note": "15 正好落在估计范围内。"},
        ],
        "answer": "c = 15",
        "check": "15² = 225；9²+12² = 81+144 = 225。",
        "caption": "3-4-5 的 3 倍，所以结果也是 5 的 3 倍；倍数关系能帮你验算。",
    }))
    scenes.append(scene("s10", "例题", "解题检查表", "paper", "teach-demo", "table", {
        "heading": "做完题，用四步检查",
        "lead": "勾股定理的错，往往不在计算，而在“认错边”和“用错方向”。",
        "columns": ["步骤", "要问自己", "常见错"],
        "rows": [
            ["1 认边", "哪条边对着直角？", "把直角边当成斜边"],
            ["2 代入", "是加还是减？", "已知斜边求直角边时写反"],
            ["3 开方", "结果取正还是负？", "长度取负值"],
            ["4 验算", "平方和回到了 c² 吗？", "只算一半就下结论"],
        ],
        "highlightCol": 2,
        "note": "已知斜边求直角边时，用 c² − a²，不是 c² + a²。",
        "caption": "四步检查，比多做十道题更有用。",
    }))
    scenes.append(scene("s11", "实验", "实验：拖动 a、b，三块正方形还相等吗？", "lab", "sim", "sim",
                         copy_motion("m5_pythagoras_lesson.ir.json", 3,
                                     "实验：拖动 a、b，三块正方形还相等吗？",
                                     "先预测，再拖动",
                                     "固定一个量，只改另一个；看两块小正方形面积和是否始终等于大正方形。",
                                     "拖动 a、b；面积和会实时告诉你答案。")))
    scenes.append(scene("s12", "实验", "实验记录：三组数，同一个结论", "lab", "teach-demo", "grid", {
        "heading": "实验记录：三组数，同一个结论",
        "lead": "不要只记“相等”；要记下每一组的具体面积。",
        "cols": 3,
        "activeFirst": True,
        "detailHint": "点一组数，展开它的面积验算。",
        "cards": [
            {"tag": "3-4-5", "title": "最小组", "body": "9 + 16 = 25", "detail": "a=3、b=4、c=5；三块正方形面积分别是 9、16、25。"},
            {"tag": "6-8-10", "title": "整体放大 2 倍", "body": "36 + 64 = 100", "detail": "每条边乘 2，面积乘 4；平方和关系不变。"},
            {"tag": "5-12-13", "title": "斜边 13", "body": "25 + 144 = 169", "detail": "a=5、b=12、c=13；169 正好是 13²。"},
        ],
        "caption": "实验不是看热闹；每一组都要留下可复查的数字。",
    }))
    scenes.append(scene("s13", "实验", "从绳子到定理", "lab", "teach-demo", "timeline", {
        "heading": "从绳子到定理：一条很长的路",
        "lead": "定理不是一次发明的；它是测量、证明、教学三层累积。",
        "events": [
            {"time": "公元前 1800", "title": "埃及绳结", "body": "12 个等距结折出直角，先有工地经验。"},
            {"time": "公元前 6 世纪", "title": "毕达哥拉斯学派", "body": "把特例上升为普遍命题，并给出证明传统。"},
            {"time": "公元前 300 年", "title": "《几何原本》", "body": "命题 I.47 给出面积拼图证明。"},
            {"time": "今天", "title": "课堂实验", "body": "拖动 a、b，让面积和当场可见。", "now": True},
        ],
        "note": "先有“能用”，再有“为什么”；今天的证明，是为了让经验变成可传递的知识。",
        "caption": "一条定理，走了两千年才走到你的课本上。",
    }))
    scenes.append(scene("s14", "总结", "一张图，把今天收束", "editorial", "teach-demo", "recap", {
        "heading": "一张图，把今天收束",
        "formulaKicker": "今天只带走一张图",
        "formula": "a² + b² = c²",
        "formulaNote": "c 必须是斜边；只有直角三角形才能直接用。",
        "points": [
            {"title": "条件", "body": "先找直角，斜边是直角对面那条边。"},
            {"title": "证明", "body": "面积重排把三块正方形放进同一个大正方形。"},
            {"title": "使用", "body": "已知两边求第三边；已知斜边求直角边要相减。"},
        ],
        "closing": "把图带走，比把公式背走更稳。",
        "caption": "总结不是重复，是把三件事压成一张图。",
    }))
    scenes.append(scene("s15", "总结", "三个常见误用", "editorial", "teach-demo", "compare", {
        "heading": "三个常见误用：看起来对，其实错",
        "lead": "定理用错，通常不是算错，而是条件、边、方向三件事里有一件没确认。",
        "left": {"title": "看起来像", "note": "表面动作"},
        "right": {"title": "实际上", "note": "必须先确认"},
        "rows": [
            {"label": "适用条件", "left": "任意三角形都写 a²+b²=c²", "right": "只有直角三角形才能直接用"},
            {"label": "认边", "left": "把斜边当成直角边", "right": "先认直角对面的那条边"},
            {"label": "运算方向", "left": "已知斜边求直角边还用 c²+a²", "right": "应该用 c²−a²"},
        ],
        "verdict": "先判断条件，再决定公式方向；两步都不能省。",
        "caption": "错误不是“不认真”，而是“没先确认”。",
    }))
    scenes.append(scene("s16", "发散", "反过来，还成立吗？", "poster", "quiz-checkpoint", "challenge", {
        "heading": "反过来，还成立吗？",
        "question": "如果三边满足 a²+b²=c²，它一定是直角三角形吗？",
        "prompts": [
            {"tag": "先试", "title": "画一个 5-12-13", "body": "量一量最大的角，看看是不是 90°。"},
            {"tag": "再想", "title": "把定理反过来", "body": "原命题成立，逆命题是否也成立？需要什么条件？"},
            {"tag": "最后", "title": "找一个反例", "body": "如果三边不满足平方和，能不能仍然是直角三角形？"},
        ],
        "task": "下课前，用一句话说清“定理”和“逆定理”的区别。",
        "stamp": "逆定理 · 下一站",
        "caption": "会正着用，也要会反着问。",
    }))
    scenes.append(scene("s17", "发散", "定理的价值", "poster", "teach-demo", "quote", {
        "heading": "定理的价值",
        "quote": "定理的价值，不在背下来，而在你遇到新图形时，知道该先找什么。",
        "author": "星火课堂", "source": "勾股定理 · 第 17 页",
        "note": "从一根绳子开始，到能判断一个三角形，这才是“学会”。",
        "caption": "把方法带走，把题目留下。",
    }))
    scenes.append(scene("s18", "发散", "课后三件事", "poster", "teach-demo", "bullets", {
        "heading": "课后三件事",
        "lead": "不用刷十道题；把三件事各做一次。",
        "points": [
            {"title": "量一次", "body": "在教室里找一块矩形，量长、宽、对角线，验算平方和。"},
            {"title": "证一次", "body": "不看讲义，用面积重排把 a²+b²=c² 讲给同学听。"},
            {"title": "找一次", "body": "找一个“看起来像直角三角形、其实不是”的反例。"},
        ],
        "aside": "下一课：逆定理与距离公式。",
        "caption": "长课结束，问题继续。",
    }))
    return scenes


def quadratic() -> list[dict]:
    scenes = []
    scenes.append(scene("s1", "导入", "一条抛物线，三个参数，十七页", "cinematic", "title-hero", "cover", {
        "align": "center", "deco": "edge", "visual": "none",
        "coverTags": ["17 页", "6 段", "1 个实验"],
    }))
    scenes[-1]["steps"][0]["atoms"] = [{
        "type": "text.typein", "target": "s1-title",
        "text": "一条抛物线，三个参数，能不能讲清它的每一次移动？", "speed": 42,
    }]
    scenes.append(scene("s2", "导入", "先别记公式", "cinematic", "teach-demo", "quote", {
        "heading": "先别记公式",
        "quote": "抛物线不是一条“弯线”，它是二次函数把每一个 x 的去向，画给你看。",
        "author": "星火课堂", "source": "二次函数 · 长课开场",
        "note": "这一课只追三件事：开口、顶点、交点。",
        "caption": "先看图像在做什么，再问式子怎么写。",
    }))
    scenes.append(scene("s3", "讲解", "先抓住三件事", "blueprint", "teach-demo", "bullets", {
        "heading": "先抓住三件事",
        "lead": "二次函数的所有图像问题，都可以回到这三件事。",
        "points": [
            {"title": "开口方向", "body": "a 的符号决定向上还是向下；|a| 越大，开口越窄。"},
            {"title": "顶点与对称轴", "body": "顶点是最高或最低点；对称轴是 x = −b/(2a)。"},
            {"title": "与 x 轴的交点", "body": "解的个数由判别式 Δ = b²−4ac 决定。"},
        ],
        "aside": "先看 a，再找顶点，最后看交点；顺序不要反。",
        "caption": "三件事，撑起一整章。",
    }))
    scenes.append(scene("s4", "讲解", "a > 0 与 a < 0", "blueprint", "teach-demo", "compare", {
        "heading": "a > 0 与 a < 0：同一条曲线，两个方向",
        "lead": "只改一个符号，整条抛物线的“性格”就反过来。",
        "left": {"title": "a > 0", "note": "开口向上"},
        "right": {"title": "a < 0", "note": "开口向下"},
        "rows": [
            {"label": "开口", "left": "向上", "right": "向下"},
            {"label": "顶点", "left": "最低点", "right": "最高点"},
            {"label": "值域", "left": "y ≥ 顶点纵坐标", "right": "y ≤ 顶点纵坐标"},
            {"label": "两端", "left": "两端一起升高", "right": "两端一起降低"},
        ],
        "verdict": "先看 a 的符号，再看顶点；顺序不要反。",
        "caption": "符号不是细节，它决定整条图像的方向。",
    }))
    scenes.append(scene("s5", "讲解", "一条抛物线，是怎么被三个参数拉动的？", "blueprint", "teach-demo", "motion",
                         quadratic_motion()))
    scenes[-1]["steps"][0]["atoms"] = [{"type": "anim.teach", "target": "motion-stage"}]
    scenes.append(scene("s6", "讲解", "a、b、c 各管什么", "blueprint", "teach-demo", "grid", {
        "heading": "a、b、c 各管什么？",
        "lead": "三个参数不是三个孤立的旋钮；它们各自负责一件事，又会互相牵连。",
        "cols": 3,
        "activeFirst": True,
        "detailHint": "点一个参数，查看它改变图像的方式。",
        "cards": [
            {"tag": "a", "title": "开口", "body": "符号定方向，绝对值定胖瘦。", "detail": "a=1 与 a=3：后者更窄；a=−1 直接翻面。a 不能为 0，否则就不是二次函数。"},
            {"tag": "b", "title": "对称轴", "body": "和 a 一起决定 x = −b/(2a)。", "detail": "只改 b，顶点会斜着移动，不是简单左右平移；对称轴位置由 a、b 共同决定。"},
            {"tag": "c", "title": "截距", "body": "图像与 y 轴交于 (0,c)。", "detail": "c 只上下平移，不改开口和胖瘦；它与判别式一起决定交点的个数。"},
        ],
        "caption": "先分开看，再合起来看；参数才不是一团乱麻。",
    }))
    scenes.append(scene("s7", "讲解", "三种解析式，各看见什么", "blueprint", "teach-demo", "table", {
        "heading": "三种解析式，各看见什么",
        "lead": "同一个函数可以有三张“脸”；选哪一张，看你需要看见什么。",
        "columns": ["形式", "样子", "一眼看出", "适合"],
        "rows": [
            ["一般式", "y=ax²+bx+c", "c 是与 y 轴交点", "联立、代入"],
            ["顶点式", "y=a(x−h)²+k", "顶点 (h,k)", "求最值、平移"],
            ["交点式", "y=a(x−x₁)(x−x₂)", "两根 x₁、x₂", "求与 x 轴交点"],
        ],
        "highlightCol": 1,
        "note": "形式不是套路；换形式，是为了让需要的信息自己露出来。",
        "caption": "先问“我要看什么”，再选“写成哪一张脸”。",
    }))
    scenes.append(scene("s8", "例题", "例题一：把一般式配成顶点式", "paper", "teach-demo", "example", {
        "heading": "例题一：把一般式配成顶点式",
        "prompt": "把 y = x² − 4x + 3 化成顶点式，并写出顶点。",
        "given": ["a = 1，b = −4，c = 3", "目标：y = a(x − h)² + k"],
        "visual": "none",
        "kicker": "例题 · 配方法",
        "focus": {
            "kicker": "目标形式",
            "formula": "y = a(x − h)² + k",
            "note": "从一般式出发，先把二次项与一次项配成完全平方；常数项最后合并。",
        },
        "solutionKicker": "解法 · 配平方，不背公式",
        "steps": [
            {"label": "找 a", "eq": "a = 1", "note": "二次项系数已经是 1，不用提取。"},
            {"label": "配平方", "eq": "x² − 4x + 3 = (x² − 4x + 4) − 4 + 3", "note": "加上一次项系数一半的平方，再减掉。"},
            {"label": "收拢", "eq": "= (x − 2)² − 1", "note": "前三项写成完全平方，剩下的常数合并。"},
        ],
        "answer": "顶点 (2, −1)",
        "check": "把 x=2 代回：4 − 8 + 3 = −1。",
        "caption": "配方的每一步都要“加上再减掉”，否则值就变了。",
    }))
    scenes.append(scene("s9", "例题", "例题二：求与 x 轴的交点", "paper", "teach-demo", "example", {
        "heading": "例题二：求与 x 轴的交点",
        "prompt": "求 y = x² − 4x + 3 与 x 轴的交点。",
        "given": ["与 x 轴相交，令 y = 0", "x² − 4x + 3 = 0"],
        "visual": "none",
        "kicker": "例题 · 交点",
        "focus": {
            "kicker": "交点条件",
            "formula": "y = 0",
            "note": "与 x 轴相交，就是让函数值为 0；解出的 x 才是横坐标，交点写成 (x, 0)。",
        },
        "solutionKicker": "解法 · 先令 y=0，再解方程",
        "steps": [
            {"label": "因式分解", "eq": "(x − 1)(x − 3) = 0", "note": "找两个数：和为 4，积为 3。"},
            {"label": "令每个因式为 0", "eq": "x − 1 = 0 或 x − 3 = 0", "note": "乘积为 0，至少一个因式为 0。"},
            {"label": "写交点", "eq": "(1, 0)、(3, 0)", "note": "交点要写成坐标，不只写 x 的值。"},
        ],
        "answer": "x₁ = 1，x₂ = 3",
        "check": "1 + 3 = 4 = −b/a；1×3 = 3 = c/a。",
        "caption": "方程的解是 x；交点要写成 (x,0)。",
    }))
    scenes.append(scene("s10", "例题", "同一条抛物线，四个读数", "paper", "teach-demo", "kpi", {
        "heading": "同一条抛物线，四个读数",
        "lead": "y = x² − 4x + 3 的顶点、根、判别式、对称轴，其实互相对得上。",
        "cols": 4,
        "metrics": [
            {"value": 2, "label": "对称轴 x", "note": "x = −b/(2a)"},
            {"value": -1, "label": "顶点纵坐标", "note": "最小值"},
            {"value": 2, "unit": "个", "label": "实根个数", "note": "Δ > 0"},
            {"value": 4, "label": "判别式 Δ", "note": "16−12=4"},
        ],
        "insightLabel": "四个读数互相验证",
        "insight": "顶点 (2, −1) 与对称轴 x = 2 是同一件事的两种写法；Δ = 4 > 0 说明有两个实根；开口向上，所以 −1 是最小值，不是最大值。",
        "caption": "四个读数不是四件事；它们从不同角度描述同一条曲线。",
    }))
    scenes.append(scene("s11", "实验", "实验：只改一个参数，抛物线怎么动？", "lab", "sim", "sim", {
        "kind": "sim",
        "kernel": "math.quadratic-grapher",
        "heading": "实验：只改一个参数，抛物线怎么动？",
        "stageTitle": "先把 a 固定为 1，再改 b、c",
        "lead": "先预测，再拖动；每次只改一个量，比较开口、顶点和实根怎么变。",
        "caption": "拖动 a、b、c；开口方向、顶点和实根数量会告诉你答案。",
        "predict": "先预测，再拖动；每次只改一个量。",
        "params": {"a": 1, "b": -4, "c": 3, "showGrid": True},
        "controls": ["a", "b", "c", "showGrid"],
        "staticNote": "static 投影固定展示 a>0、a<0、Δ<0 三种图像；交互版可拖动 a、b、c。",
    }))
    scenes.append(scene("s12", "实验", "实验记录：只改一个，别的先不动", "lab", "teach-demo", "grid", {
        "heading": "实验记录：只改一个，别的先不动",
        "lead": "控制变量，是把“感觉”变成“证据”的唯一办法。",
        "cols": 3,
        "activeFirst": True,
        "detailHint": "点一条记录，查看参数变化与图像结果。",
        "cards": [
            {"tag": "只改 a", "title": "开口翻面", "body": "a 从 1 变到 −1，开口向下，顶点从最低变最高。", "detail": "a 只负责开口方向与胖瘦；符号一变，值域也跟着变。"},
            {"tag": "只改 b", "title": "对称轴移动", "body": "b 从 −4 变到 0，对称轴从 x=2 移到 x=0。", "detail": "b 与 a 一起决定对称轴；不要以为 b 只让图像左右平移。"},
            {"tag": "只改 c", "title": "整体上下", "body": "c 从 3 变到 0，图像整体下移 3 格，根的位置改变。", "detail": "c 是与 y 轴交点的纵坐标；它不改开口，也不改对称轴。"},
        ],
        "caption": "一次只改一个，才知道是谁在动。",
    }))
    scenes.append(scene("s13", "实验", "抛物线为什么重要", "lab", "teach-demo", "timeline", {
        "heading": "抛物线为什么重要：从圆锥到桥梁",
        "lead": "同一条曲线，从几何、物理到工程，一直在换语言。",
        "events": [
            {"time": "公元前 3 世纪", "title": "圆锥曲线", "body": "阿波罗尼奥斯用平面截圆锥，得到抛物线。"},
            {"time": "17 世纪", "title": "伽利略", "body": "抛体运动轨迹被写成抛物线。"},
            {"time": "17 世纪", "title": "笛卡尔", "body": "坐标系把“方程”与“曲线”接在一起。"},
            {"time": "今天", "title": "屏幕与桥梁", "body": "卫星天线、拱桥、投篮轨迹都在用同一条曲线。", "now": True},
        ],
        "note": "同一个对象，换一种语言就多一种用途；这就是解析几何的力量。",
        "caption": "抛物线不只是考题；它一直在现实里。",
    }))
    scenes.append(scene("s14", "总结", "一张图，三个问题", "editorial", "teach-demo", "recap", {
        "heading": "一张图，三个问题",
        "formulaKicker": "今天只带走一张图",
        "formula": "y = a(x − h)² + k",
        "formulaNote": "顶点 (h,k)；a 的符号决定开口，|a| 决定胖瘦。",
        "points": [
            {"title": "先看 a", "body": "开口方向与胖瘦。"},
            {"title": "再找顶点", "body": "配方，或用 x = −b/(2a)。"},
            {"title": "最后看交点", "body": "令 y=0，解方程。"},
        ],
        "closing": "图先看懂，式子才有意义。",
        "caption": "总结不是重复，是把三个问题压成一张图。",
    }))
    scenes.append(scene("s15", "总结", "三个常见错误", "editorial", "teach-demo", "compare", {
        "heading": "三个常见错误：式子会写，图像却错",
        "lead": "二次函数的错，常常不是算错，而是“式子和图像对不上”。",
        "left": {"title": "错误做法", "note": "只看符号"},
        "right": {"title": "修正", "note": "回到图像"},
        "rows": [
            {"label": "顶点", "left": "只记顶点公式，不看 a", "right": "先判断开口，再写顶点"},
            {"label": "对称轴", "left": "把对称轴写成 x=b/(2a)", "right": "x=−b/(2a)"},
            {"label": "判别式", "left": "Δ<0 说“没有图像”", "right": "图像仍在，只是与 x 轴无交点"},
        ],
        "verdict": "图像、式子、判别式，三件事要能互相翻译。",
        "caption": "会写式子，不等于会看图像。",
    }))
    scenes.append(scene("s16", "发散", "三点能定一条抛物线吗？", "poster", "quiz-checkpoint", "challenge", {
        "heading": "三点能定一条抛物线吗？",
        "question": "如果一条抛物线经过 (1,0)、(3,0)、(2,−1)，它唯一吗？",
        "prompts": [
            {"tag": "先设", "title": "交点式", "body": "设 y=a(x−1)(x−3)，只留一个未知 a。"},
            {"tag": "再代", "title": "代入第三点", "body": "把 (2,−1) 代入，求 a。"},
            {"tag": "最后", "title": "改变 a", "body": "还能经过另外两点吗？为什么？"},
        ],
        "task": "写出两条经过 (1,0)、(3,0) 但顶点不同的抛物线。",
        "stamp": "三点 · 一个参数",
        "caption": "先找“已知”，再把未知压到最少。",
    }))
    scenes.append(scene("s17", "发散", "课后三问", "poster", "teach-demo", "bullets", {
        "heading": "课后三问",
        "lead": "不用刷十道题；把三个问题各回答一次。",
        "points": [
            {"title": "化成顶点式", "body": "把 y=2x²−8x+5 化成顶点式，顶点在哪？"},
            {"title": "判别式", "body": "如果 Δ=0，图像与 x 轴是什么关系？"},
            {"title": "举反例", "body": "举一个“a 相同、顶点不同”的例子。"},
        ],
        "aside": "下一课：用抛物线解实际问题。",
        "caption": "十七页结束，图像继续。",
    }))
    return scenes


def newton() -> list[dict]:
    scenes = []
    scenes.append(scene("s1", "导入", "推一下，谁在推你？", "cinematic", "title-hero", "cover", {
        "align": "center", "deco": "edge", "visual": "none",
        "coverTags": ["16 页", "6 段", "1 个实验"],
    }))
    scenes[-1]["steps"][0]["atoms"] = [{
        "type": "text.typein", "target": "s1-title",
        "text": "你推墙的时候，墙是不是也在推你？", "speed": 42,
    }]
    scenes.append(scene("s2", "导入", "先拆一句话", "cinematic", "teach-demo", "quote", {
        "heading": "先拆一句话",
        "quote": "每一个作用，总有一个大小相等、方向相反的反作用。",
        "author": "牛顿", "source": "《自然哲学的数学原理》",
        "note": "这句话最容易被背错，也最容易被用错。",
        "caption": "先别背；先问“谁对谁”。",
    }))
    scenes.append(scene("s3", "讲解", "先拆三个误解", "blueprint", "teach-demo", "bullets", {
        "heading": "先拆三个误解",
        "lead": "“等大反向”只是开头；真正难的是“作用在不同物体”。",
        "points": [
            {"title": "“大小相等”不等于“效果相同”", "body": "两个力大小相等，但作用在不同物体上，产生的加速度可以完全不同。"},
            {"title": "“同时产生”不等于“先后出现”", "body": "作用力与反作用力同时产生、同时变化、同时消失。"},
            {"title": "“方向相反”不等于“可以抵消”", "body": "它们不在同一个物体上，不能在同一个受力分析里相加为零。"},
        ],
        "aside": "判断一对力，先问：它们作用在几个物体上？",
        "caption": "三句话，拆掉三个最常见的错。",
    }))
    scenes.append(scene("s4", "讲解", "两个力，为什么不能抵消", "blueprint", "teach-demo", "motion",
                         copy_motion("m5_newton_motion.ir.json", 1,
                                     "牛顿第三定律：这对力为什么不能抵消",
                                     "两个力都画出来，再看它们作用在谁身上",
                                     "“等大反向”只对一半；关键在作用在不同物体。",
                                     "两个力同时出现、同时消失；不是先有作用、后有反作用。")))
    scenes[-1]["steps"][0]["atoms"] = [{"type": "anim.teach", "target": "motion-stage"}]
    scenes.append(scene("s5", "讲解", "作用力 / 反作用力", "blueprint", "teach-demo", "compare", {
        "heading": "作用力 / 反作用力：一张表看清",
        "lead": "不是所有“等大反向”的力都是作用力与反作用力；先看物体。",
        "left": {"title": "作用力", "note": "A 对 B"},
        "right": {"title": "反作用力", "note": "B 对 A"},
        "rows": [
            {"label": "施力物体", "left": "A", "right": "B"},
            {"label": "受力物体", "left": "B", "right": "A"},
            {"label": "方向", "left": "与 B 对 A 相反", "right": "与 A 对 B 相反"},
            {"label": "大小", "left": "相等", "right": "相等"},
            {"label": "性质", "left": "同一种性质", "right": "同一种性质"},
            {"label": "效果", "left": "作用在 B 上", "right": "作用在 A 上"},
        ],
        "verdict": "四个“同”里，最重要的是“作用在不同物体”；否则就会把它们当成平衡力。",
        "caption": "先写“谁对谁”，再写大小和方向。",
    }))
    scenes.append(scene("s6", "讲解", "三对力，三个场景", "blueprint", "teach-demo", "grid", {
        "heading": "三对力，三个场景",
        "lead": "同一个规律，在墙、水、燃气里各说各话；但“谁对谁”不变。",
        "cols": 3,
        "activeFirst": True,
        "detailHint": "点一个场景，查看它的两力方向。",
        "cards": [
            {"tag": "人推墙", "title": "墙也推人", "body": "人对墙的推力；墙对人的反作用力。", "detail": "人推墙向右，墙推人向左；两个力作用在不同物体，不能抵消。"},
            {"tag": "桨划水", "title": "水也推桨", "body": "桨对水向后；水对桨向前。", "detail": "船前进的动力来自水对桨的反作用力，不是桨“自己推自己”。"},
            {"tag": "火箭喷气", "title": "燃气推火箭", "body": "火箭对燃气向下；燃气对火箭向上。", "detail": "真空中没有空气可推，但火箭仍可依靠喷出的燃气获得反作用力。"},
        ],
        "caption": "场景在换，句式不换：A 对 B，B 对 A。",
    }))
    scenes.append(scene("s7", "讲解", "受力分析表", "blueprint", "teach-demo", "table", {
        "heading": "受力分析表：先把物体分清",
        "lead": "同一物体上的力才能谈平衡；不同物体之间的一对力，谈的是作用与反作用。",
        "columns": ["研究对象", "受到的力", "施力物体", "方向"],
        "rows": [
            ["书", "重力", "地球", "竖直向下"],
            ["书", "桌面的支持力", "桌面", "竖直向上"],
            ["桌面", "书对桌面的压力", "书", "竖直向下"],
            ["书 + 桌面", "压力与支持力", "彼此", "等大反向，作用在不同物体"],
        ],
        "highlightCol": 2,
        "note": "先把研究对象圈出来；不然“平衡”和“反作用”一定会混。",
        "caption": "受力分析的第一步，不是画箭头，是选物体。",
    }))
    scenes.append(scene("s8", "例题", "例题：苹果放在桌面上，哪两对力？", "paper", "teach-demo", "example", {
        "heading": "例题：苹果放在桌面上，哪两对力？",
        "prompt": "一个苹果静止在水平桌面上。请区分“平衡力”和“作用力与反作用力”。",
        "given": ["苹果受重力 G 与桌面支持力 N", "苹果对桌面有压力 F", "桌面对苹果有支持力 N"],
        "visual": "none",
        "kicker": "例题 · 受力分析",
        "focus": {
            "kicker": "判断句式",
            "formula": "A 对 B，B 对 A",
            "note": "先写施力物体与受力物体，再比较大小和方向；不是所有等大反向的力都成对。",
        },
        "solutionKicker": "解法 · 先定研究对象，再找施力物体",
        "steps": [
            {"label": "看苹果", "eq": "G 与 N 都作用在苹果上，大小相等、方向相反，是一对平衡力。", "note": "平衡力必须作用在同一个物体上。"},
            {"label": "看苹果与桌面", "eq": "苹果对桌面的压力 F 与桌面对苹果的支持力 N，作用在两个物体上，是一对作用力与反作用力。", "note": "施力物体与受力物体正好互换。"},
            {"label": "别混", "eq": "G 与 F 不是一对：G 的施力物体是地球，F 的受力物体是桌面。", "note": "先看“谁施、谁受”，再看大小方向。"},
        ],
        "answer": "两对力：G/N 平衡；F/N 作用与反作用。",
        "check": "先定研究对象，再找施力物体；每一步都写清楚。",
        "caption": "“平衡”看一个物体，“反作用”看两个物体。",
    }))
    scenes.append(scene("s9", "例题", "一对力的四个数字", "paper", "teach-demo", "kpi", {
        "heading": "一对力的四个数字",
        "lead": "等大、同时、两个物体、大小差为零；四个数字，缺一不可。",
        "cols": 4,
        "metrics": [
            {"value": 1, "unit": "N", "label": "两力大小", "note": "A 对 B 与 B 对 A 等大"},
            {"value": 0.5, "decimals": 1, "unit": "s", "label": "同时持续", "note": "同时产生、同时消失"},
            {"value": 2, "unit": "个", "label": "受力物体", "note": "分别作用在 A、B"},
            {"value": 0, "unit": "N", "label": "大小差", "note": "两力等大，差值为 0"},
        ],
        "insightLabel": "不能求合力",
        "insight": "1 N 是两力各自的大小，0.5 s 是共同持续时间，2 个是受力物体，0 N 是两力大小之差。它们作用在不同物体上，所以不能相加求“合力”。",
        "caption": "四个数字不是装饰；它们对应四个判断条件。",
    }))
    scenes.append(scene("s10", "实验", "一次碰撞的五个瞬间", "lab", "teach-demo", "timeline", {
        "heading": "一次碰撞的五个瞬间",
        "lead": "把时间轴对齐，才能看见“同时”到底是什么意思。",
        "events": [
            {"time": "0.00 s", "title": "接触前", "body": "两球各自运动，还没有相互作用。"},
            {"time": "0.01 s", "title": "开始接触", "body": "A 对 B、B 对 A 同时出现。"},
            {"time": "0.02 s", "title": "形变最大", "body": "两个力同时达到最大。"},
            {"time": "0.03 s", "title": "开始分离", "body": "两个力同时减小。"},
            {"time": "0.04 s", "title": "完全分离", "body": "两个力同时消失。", "now": True},
        ],
        "note": "不是先有作用、后有反作用；五个瞬间必须成对读。",
        "caption": "时间轴是“同时”的证据。",
    }))
    scenes.append(scene("s11", "实验", "实验记录：谁对谁", "lab", "teach-demo", "table", {
        "heading": "实验记录：每一行都写“谁对谁”",
        "lead": "只写“推力”不够；必须写清施力物体和受力物体。",
        "columns": ["实验", "观察到的两力", "结论"],
        "rows": [
            ["两弹簧测力计对拉", "读数始终相同，方向相反", "作用力与反作用力等大反向"],
            ["气球放气", "气球向上，气体向下", "反作用力推动气球"],
            ["滑板互推", "两人同时后退", "两个力同时作用在不同物体"],
            ["小车撞墙", "小车受墙的力，墙也受小车的力", "作用与反作用成对出现"],
        ],
        "highlightCol": 1,
        "note": "记录时写“A 对 B”，不要只写“A 受力”。",
        "caption": "实验记录的第一列，永远是“谁对谁”。",
    }))
    scenes.append(scene("s12", "实验", "生活里的反作用力", "lab", "teach-demo", "grid", {
        "heading": "生活里的反作用力",
        "lead": "走路、游泳、发射；三个动作，同一个句式。",
        "cols": 3,
        "activeFirst": True,
        "detailHint": "点一个动作，查看它的“反作用力”方向。",
        "cards": [
            {"tag": "走路", "title": "脚向后蹬地", "body": "地向前推人。", "detail": "脚对地的力向后，地对脚的力向前；人前进靠的是后者。"},
            {"tag": "游泳", "title": "手向后划水", "body": "水向前推人。", "detail": "手对水向后，水对手向前；两个力作用在不同物体。"},
            {"tag": "发射", "title": "火箭向下喷气", "body": "燃气向上推火箭。", "detail": "火箭对燃气向下，燃气对火箭向上；真空中同样成立。"},
        ],
        "caption": "生活里到处都是“A 对 B，B 对 A”。",
    }))
    scenes.append(scene("s13", "总结", "三句话，收束今天", "editorial", "teach-demo", "recap", {
        "heading": "三句话，收束今天",
        "formulaKicker": "今天只带走一个句式",
        "formula": "F_AB = −F_BA",
        "formulaNote": "等大、反向、同性质、同时、作用在不同物体。",
        "points": [
            {"title": "等大反向", "body": "大小相等，方向相反。"},
            {"title": "不同物体", "body": "不能在同一受力分析里抵消。"},
            {"title": "同时", "body": "同时产生、同时消失。"},
        ],
        "closing": "先问“谁对谁”，再谈大小方向。",
        "caption": "一句话，五个条件；少一个都不算。",
    }))
    scenes.append(scene("s14", "总结", "三个常见错误", "editorial", "teach-demo", "compare", {
        "heading": "三个常见错误：背对了，还是用错了",
        "lead": "错误通常不在定义，而在“把一对力放进了同一个物体”。",
        "left": {"title": "错误说法", "note": "听起来很顺"},
        "right": {"title": "修正", "note": "回到物体"},
        "rows": [
            {"label": "抵消", "left": "作用力与反作用力可以抵消", "right": "作用在不同物体，不能抵消"},
            {"label": "先后", "left": "先有作用力，后有反作用力", "right": "同时产生、同时消失"},
            {"label": "效果", "left": "大小相等，效果一定相同", "right": "效果取决于受力物体与质量"},
        ],
        "verdict": "一对力是否“成对”，看物体，不看方向。",
        "caption": "定义背对，不等于会用。",
    }))
    scenes.append(scene("s15", "发散", "火箭在真空中为什么能飞？", "poster", "quiz-checkpoint", "challenge", {
        "heading": "火箭在真空中为什么能飞？",
        "question": "没有空气可推，火箭为什么还能前进？",
        "prompts": [
            {"tag": "先找", "title": "喷出的燃气", "body": "火箭对燃气施加向下的力。"},
            {"tag": "再找", "title": "燃气的反作用力", "body": "燃气对火箭施加向上的力。"},
            {"tag": "最后", "title": "为什么不需要空气", "body": "火箭推的是自己喷出的燃气，不是外面的空气。"},
        ],
        "task": "用“谁对谁”的句式，写出火箭与燃气之间的一对力。",
        "stamp": "真空也能飞",
        "caption": "把“推空气”的错误直觉换掉。",
    }))
    scenes.append(scene("s16", "发散", "课后三件事", "poster", "teach-demo", "bullets", {
        "heading": "课后三件事",
        "lead": "不用背十遍；把三件事各做一次。",
        "points": [
            {"title": "画一次", "body": "画出苹果与桌面的两对力，标清施力物体。"},
            {"title": "找一次", "body": "在操场找一个反作用力的例子，说清“谁对谁”。"},
            {"title": "改一次", "body": "把“作用力与反作用力抵消”改成正确说法。"},
        ],
        "aside": "下一课：牛顿第二定律与受力分析。",
        "caption": "十六页结束，力还在成对出现。",
    }))
    return scenes


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    decks = {
        "m12_pythagoras_long.ir.json": deck(
            "勾股定理 · 十八页长课", "math", "八年级", "18 页 · 45 min", 18, pythagoras()),
        "m12_quadratic_long.ir.json": deck(
            "二次函数 · 十七页长课", "math", "九年级", "17 页 · 45 min", 17, quadratic()),
        "m12_newton_long.ir.json": deck(
            "牛顿第三定律 · 十六页长课", "physics", "八年级", "16 页 · 40 min", 16, newton()),
    }
    for name, data in decks.items():
        path = OUT / name
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{name}: {len(data['scenes'])} scenes, {path.stat().st_size} B")


if __name__ == "__main__":
    main()
