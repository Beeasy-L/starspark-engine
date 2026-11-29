# M1 · S1–S3 IR 与 schema

- IR：`../slope_s1_s3.ir.json`
- 形式化规范：`sp-1.0.schema.json`（JSON Schema Draft 2020-12）
- 可运行校验：`validate_s1_s3.py`（Python 标准库，无新增依赖）
- 实测结果：`validation_results.json`

运行：在本目录执行 `python validate_s1_s3.py`。

本次结果：合法 IR 通过；缺标题、scenes 类型错、未注册原子、未声明变量、分支死路 5 个反例全部被拦。

校验器覆盖本 M1 所需结构约束，并额外检查跨场景 `go/onEnd` 引用、param 绑定及 static 3–5 个关键值。它不是通用 JSON Schema 解释器；正式引擎可在已有标准 Draft 2020-12 校验器的环境中直接复用 `sp-1.0.schema.json`，再运行同一引用闭包检查。

模具分两层：`mold` 为标杆语义模具（title-hero/split-lab/quiz-checkpoint），`layout` 为已拍板的 13 模具 ID。对应关系为 title-hero→cover、split-lab→two_col、quiz-checkpoint→steps；`variant` 只调整参数，不新增模具。

S3 答错跳回 `s2:s2-experiment`，`preserveVars=true` 保留 k、b，`retryNote` 明示回退位置。S3 正确路径到 `s3-end`，场景 `onEnd=done`。

---

# M2 · S1–S6 扩充

同一 `slope_s1_s3.ir.json` 已扩为六幕；文件名保留以维持既有引擎引用，标题与场景内容为 S1–S6。新增 `validate_s1_s6.py`，实测结果 `validation_s1_s6_results.json`：合法六幕通过，6/6 M2 反例被拦。

- S4：三态 choice + `setVars`，`shape.morph` 与 `focus.highlight`，到 S5。
- S5：`ai-chat` 使用 tutor，声明 `aiNetwork=true`；含 maxTurns、超时、离线标识、三张离线问答卡，到 S6。
- S6：`text.stagger` 填空、`fx.starfield` 收束，到 done。
- `summary-star` 对应封版 `layout=closing`，variant=`kind:action`。
- `deps.katex=true` 声明公式排版依赖；本 IR 暂无 KaTeX 原子，不声称已使用公式渲染。
- M2 校验器复用 M1 通用结构与引用闭包，仅跳过其固定无 KaTeX/AI 基线；新增 AI/填空/依赖检查。仍不是通用 JSON Schema 解释器。

本轮由方案与规范独立完成，未招子智能体；未改引擎代码，未进入 M3。

---

# M11 · 课堂六段与视觉皮肤

`m5_pythagoras_lesson.ir.json` 在六幕骨架上把叙事线扩为「导入 → 讲解 → 例题 → 实验 → 总结 → 发散」，并新增三套版式：

- `example`：左题右解，题面 / 条件 / 几何图 + 四步解法 + 答案条 + 检验。
- `recap`：左侧巨型公式，右侧三条收束点，底部一句 closing。
- `challenge`：顶部 kicker + 大问题，三张方向卡 + 底部任务条。

校验器同步扩到 18 个 `layout`（新增 `example / recap / challenge`）。`meta.lesson=six-act` 的课堂六段样张允许用 `recap` 收束而不强制 `ai-chat`；非六段样张仍保留 `aiNetwork=true` 与 `ai-chat` 的原有硬约束。M11 样张 `validate(deck)` 返回 `[]`。
