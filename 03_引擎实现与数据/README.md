# 星火次时代交互引擎 · 入口说明

> 交互版是唯一主线。`static` 只是同一份 IR 的投影证据，不是第二个产品。

## 唯一入口

| 文件 | 角色 | 状态 |
|---|---|---|
| `m2_engine.html` | **正式引擎 V2.0 / M12.0**：IR 驱动、五态、原子四件套、18 种页面模具、`motion` 教学动画 / `sim` 可操作实验、六套 `skin-*` 视觉皮肤；M12 新增 `meta.lesson='long-course'` 15–20 页长课、章节导航 `#actBar`、`example` 无图 / `focus` 卡、`kpi` 结论条 `insight`、长课 / 六段分派 `?selftest=1`、static KPI 结论条、移动端 KPI 2×2；`?flow=1`、`?ppt=1` 1280×720 | 唯一维护 |
| `m0_style.css` | 样式基座（29,136 B）；M12 新增 `.eng-act` / `#actBar`、`.xh-kpi-insight`、`paper` 皮肤与移动端覆盖 | 与引擎同步维护 |
| `slope_s1_s3.ir.json` | 数学六幕标杆 IR | 回归基准 |
| `rich_blocks.ir.json` | M3 表达力样张 IR（bullets / grid / kpi / quizLog） | V1.0 模具演示 |
| `expression_v11.ir.json` | V1.1 表达力样张 IR（timeline / compare / quote） | 新版式演示 |
| `table_v12.ir.json` | V1.2 表格样张 IR（table） | 第 13 种版式演示 |
| `m4_generate.py` | M4.0 生成器：brief / topic → 六幕 IR，写文件前先过校验 | 生成管线入口 |
| `m4_brief_gen.py` | M4.1 brief 生成器：offline / mock / model → 结构化课程 brief，带严格校验与一次修复；mock 可读任意 fixture | 生成管线入口 |
| `briefs/math/*.json` | V1.5 六份初高中数学 brief（勾股定理、一次函数、切线判定、二次函数、等差数列、古典概型） | 数学样张输入 |
| `samples/math/*.ir.json` | V1.5 六份数学概念稿 + 勾股、二次函数两份练习稿 | 数学样张，均 9/9 |
| `m5_motion_build.py` | V1.6 教学动画构建器：读基础 deck，替换 S2 为 `motion`，写三份完整 deck / spec / report | 动画样张唯一生成入口 |
| `samples/m5/*.ir.json` | 四份教学动画：切线、等差数列、牛顿第三定律、勾股面积重排（M10.0）；v0.3 切线 / 一次函数两份 sim；v0.4 二次函数 sim | 动画 / sim 样张 |
| `samples/m5/m5_pythagoras_motion.ir.json` | M10.0 勾股面积重排：19 actors / 28 timeline / 5 beats / 6400ms；`targets+stagger`、`path dash`、`focus blur`、`keyframes` 逐帧 ease | 新动效样张 |
| `samples/m5/m5_pythagoras_lesson.ir.json` | M11.0 课堂六段：导入 / 讲解 / 例题 / 实验 / 总结 / 发散；六幕六皮肤；`example / recap / challenge` 三套版式 + `geometry.pythagoras-squares` | 课堂六段样张 |
| `samples/m12/*.ir.json` | M12.0 三门标杆长课：勾股 18 页 / 二次 17 页 / 牛顿 16 页；`meta.lesson='long-course'`，6 章节、链式 `go/onEnd`、末页 `done` | 长课样张 |
| `tools/build_m12_long_courses.py` | M12 长课生成器（52,548 B，零依赖，可重复运行）；组织 M11 的 pyth / newton motion 资产，生成三门 IR | 长课唯一生成入口 |
| `schema/validate_m12_long.py` | M12 长课结构校验器（15–20 页、6 章节、`act` 齐全、链式跳转）；结果写 `validation_m12_long_results.json`，3/3 PASS | 长课校验 |
| `samples/m5/specs/*.json` | 三份 S2 `motion` 规格（actors / timeline / beats） | 动画数据源 |
| `m4_brief_photosynthesis.json` | M4 课程 brief（光合作用：光反应与暗反应） | 生成器输入样例 |
| `m4_brief_newton.json` | M4.1 牛顿第三定律 brief（人工 fixture，同时作 mock 输入） | 固定回归样例 |
| `m4_photosynthesis_concept.ir.json` | M4 概念课生成稿（S2 bullets + S4 table） | 生成结果样例 |
| `m4_photosynthesis_practice.ir.json` | M4 练习课生成稿（S2 table + S4 compare） | 生成结果样例 |
| `m4_newton_full.ir.json` | M4.1 牛顿概念课生成稿（S2 bullets + S4 table） | 9/9 样例 |
| `m4_newton_full_practice.ir.json` | M4.1 牛顿练习课生成稿（S2 table + S4 compare） | 9/9 样例 |
| `m4_newton_shell.ir.json` | M4 纯主题骨架稿（通用话术，不是完整学科内容） | topic-only 样例 |
| `m1_engine.html` | M1 证据（S1–S3） | **已冻结**，不再修改 |
| `m0_prototype.html` | 最小原型 | 留档 |
| `ai_proxy.py` | 本地 AI 代理 v1.2（零依赖，Key 不进网页；公共匿名 / DeepSeek / OpenAI / custom / ollama；支持 `maxTokens` / `temperature`） | 可用 |
| `studio/` | 课件生成器 v0.9 / M9.2 基线；M10.0 第六卡，M11.0 第七卡，M12.0 三长课至第十卡：`content_guard.py` 质量门、`edit_patch.py` 字段 / 历史、`lesson_archive.py` 课件库 / `.xhlesson`、`studio_export.py` PDF / PPTX、`editor.html` 编辑页、`library.html` 课件库、`ai_compiler.py` 真实 AI 编译器、`export_html.py` 单文件导出、`studio_server.py`；`cases.html` 已改 M12.0 十案例 | 当前主线 |
| `studio/lessons/quadratic-demo/` | v0.9 最终包：revision 7，`passed=true`，14/14，`export.html` 209,598 B / `75624AA2…B43BF`；PDF 6 页 / PPTX 6 页 / `.xhlesson` 4,507,331 B | 回归基准 |
| `studio/case-exports/` | **十个**典型案例的单文件 HTML 与 `index.json`（二次函数 / 切线 / 一次函数 / 勾股 / 牛顿动画 / 勾股面积重排 / 课堂六段 + 勾股 18 页 / 二次 17 页 / 牛顿 16 页三门长课），M12.0 重导出 | 案例库 |
| `ai_config.json` | 代理配置：`provider / base / key / model / timeout / port` | 当前 `pollinations` 公共演示 |
| `启动AI接口.ps1` | 读取同目录 `ai_config.json` 后启动代理 | 一键启动 |

## 启动（工作区内）

```powershell
cd "C:\Users\saucc\Desktop\星火次时代引擎-项目资料库"
python -m http.server 8767 --bind 127.0.0.1
# 交互版
http://127.0.0.1:8767/03_引擎实现与数据/m2_engine.html
```

`file://` 双击会被浏览器拦截 `fetch('slope_s1_s3.ir.json')`，必须走 http。

标准 PPT 画布：`http://127.0.0.1:8767/03_引擎实现与数据/m2_engine.html?ir=studio/lessons/quadratic-demo/lesson.ir.json&ppt=1`
（固定 1280×720、16:9；`&ppt=0` 退出；studio 预览与单文件导出默认开启。）

单文件导出：`.../studio/lessons/quadratic-demo/export.html`（默认 1280×720，内联 CSS / 脚本 / IR，可 `file://` 离线打开；支持 `?at=s2`、`?flow=1`、`?ppt=0`、`?static=1`）。

M3 样张：`http://127.0.0.1:8767/03_引擎实现与数据/m2_engine.html?ir=rich_blocks.ir.json`
（加 `&at=s2..s5` 直达要点 / 卡阵 / 指标 / 答疑；加 `&selftest=1` 跑 M3 11 项自测。）

V1.1 样张：`http://127.0.0.1:8767/03_引擎实现与数据/m2_engine.html?ir=expression_v11.ir.json`
（加 `&at=s2|s3|s4` 直达时间轴 / 对照 / 引语；加 `&selftest=1` 跑 V1.1 10 项自测。）

V1.2 表格样张：`http://127.0.0.1:8767/03_引擎实现与数据/m2_engine.html?ir=table_v12.ir.json`
（加 `&at=s2` 直达表格；加 `&selftest=1` 跑 V1.2 8 项自测。）

M4 生成稿：`...m2_engine.html?ir=m4_photosynthesis_concept.ir.json&flow=1&fast=1`
（概念课；`m4_photosynthesis_practice.ir.json` 为练习课，`m4_newton_shell.ir.json` 为纯主题骨架；均跑 9 项 flow。）

M4.1 牛顿全课：`...m2_engine.html?ir=m4_newton_full.ir.json&flow=1&fast=1`
（概念课；`m4_newton_full_practice.ir.json` 为练习课，均跑 9 项 flow。）

V1.5 数学样张库：`...m2_engine.html?ir=samples/math/m4_math_pythagoras.ir.json&flow=1&fast=1`
（概念课；把文件名换成 `m4_math_linear_function / m4_math_tangent / m4_math_quadratic_extrema / m4_math_arithmetic_series / m4_math_probability` 跑另外五份。练习课为 `m4_math_pythagoras_practice.ir.json`、`m4_math_quadratic_extrema_practice.ir.json`。八份均 9/9。）

V1.6 教学动画：`...m2_engine.html?ir=samples/m5/m5_tangent_motion.ir.json&at=s2`
（`series / newton` 换文件名；结构流加 `&flow=1&fast=1`，三份均 9/9；static 加 `&static=1`，button 0 / svg 1 / static-sec 6。）

M11.0 课堂六段：`...m2_engine.html?ir=samples/m5/m5_pythagoras_lesson.ir.json&at=s1`
（六幕六皮肤；`&at=s1..s6` 直达各段，`&static=1` 6 个 static-sec / 无控件；案例页第七卡与 `case-exports/pythagoras-lesson.html` 同源。）

M12.0 三门长课：`...m2_engine.html?ir=samples/m12/m12_pythagoras_long.ir.json&at=s1`
（勾股 18 页，`quadratic` / `newton` 换文件名（17 / 16 页）；`&selftest=1` 跑长课 5 项，`&static=1` 出 18 / 17 / 16 个 `.static-sec`；`?ppt=0` 用于手机视口。）

M10.0 面积重排动画：`...m2_engine.html?ir=samples/m5/m5_pythagoras_motion.ir.json&at=s2`
（19 actors / 28 timeline / 5 beats / 6400ms；加 `&fast=1` 出终帧，加 `&selftest=motion` 跑 11 项动画专项断言；`&static=1` 只出终帧，button 0 / range 0。案例页第六卡与 `case-exports/pythagoras-motion.html` 同源。）

studio v0.3 函数图像 sim：`...m2_engine.html?ir=samples/m5/m5_function_sim.ir.json&at=s2`
（a/b 滑块 + 网格开关；结构流加 `&flow=1&fast=1` 10/10；static 加 `&static=1`，三张图卡 a>0 / a<0 / b=2。）

studio v0.4 二次函数 sim：`...m2_engine.html?ir=samples/m5/m5_quadratic_sim.ir.json&at=s2`
（a/b/c 三滑块 + 网格开关；结构流加 `&flow=1&fast=1` 10/10；static 加 `&static=1`，三张图卡 a>0 / a<0 / Δ<0。）

```powershell
# 重新生成三份动画样张
python m5_motion_build.py
```

## M4.1 brief 生成器（主题 / 笔记 → brief → 六幕 IR）

```powershell
cd "C:\Users\saucc\Desktop\星火次时代引擎-项目资料库\03_引擎实现与数据"
# 固定回归：人工 fixture 当 mock 上游
python m4_brief_gen.py --topic "牛顿第三定律" --mode mock `
  --out m4_brief_newton.json `
  --deck-out m4_newton_full.ir.json `
  --report schema\m4_brief_newton_results.json

# 练习稿
python m4_generate.py --brief m4_brief_newton.json --variant practice `
  --out m4_newton_full_practice.ir.json `
  --report schema\m4_newton_full_practice_results.json

# 无模型骨架
python m4_brief_gen.py --topic "勾股定理" --subject math --mode offline --out brief.json

# V1.5 数学样张：任意人工 brief 走 mock fixture
python m4_brief_gen.py --topic "勾股定理" --mode mock `
  --fixture briefs\math\m4_math_pythagoras.json `
  --out briefs\math\m4_math_pythagoras.json `
  --deck-out samples\math\m4_math_pythagoras.ir.json `
  --report schema\math_m4_math_pythagoras_results.json --variant concept

# 真实模型（先起 ai_proxy.py 并设置 Key）
python m4_brief_gen.py --topic "牛顿第三定律" --subject physics --mode model `
  --endpoint "http://127.0.0.1:8788/api/chat" `
  --notes-file "笔记.md" --repair 1 `
  --out m4_brief_newton.json --deck-out m4_newton_full.ir.json
```

- `--mode mock` 读 `--fixture`，不联网；`--topic` 与 fixture 标题必须互相包含，否则返回 1 且不写盘。`--mode offline` 只出通用骨架，`RESULT SKELETON`，不是学科内容。
- 模型 brief 先过 `validate_brief`：4 条 points、3×4 table、3 行 compare、3 张答疑卡、2 个填空；不合格时 `--repair` 允许再请求一次，仍不合格不写盘。
- `--notes-file` 是事实来源，会拼进 prompt 并要求模型不得改写其中的具体事实。
- 生成的 deck 仍先过 `validate_s1_s6`；两段校验都通过才落盘。

## M4 生成器（brief → 六幕 IR）

```powershell
cd "C:\Users\saucc\Desktop\星火次时代引擎-项目资料库\03_引擎实现与数据"
python m4_generate.py --brief m4_brief_photosynthesis.json --variant concept --out m4_photosynthesis_concept.ir.json --report schema\m4_photosynthesis_concept_results.json
python m4_generate.py --brief m4_brief_photosynthesis.json --variant practice --out m4_photosynthesis_practice.ir.json --report schema\m4_photosynthesis_practice_results.json
python m4_generate.py --topic "牛顿第三定律" --subject physics --variant concept --out m4_newton_shell.ir.json --report schema\m4_newton_shell_results.json
```

- 固定六幕：cover → 拆解 → 判断 → 边界 → 答疑 → 收束。
- `--variant concept`：S2 `bullets`、S4 `table`；`--variant practice`：S2 `table`、S4 `compare`。
- 生成后立即调用 `validate_s1_s6.validate()`；不通过不写文件。
- `--topic` 只产出通用骨架稿，骨架不是学科内容；有 `--brief` 才有实质课程内容。
- 这是零依赖、离线确定性编译器，不调用真实模型 / 不引入 LangGraph。

## 页面模具（18 种）

`cover` 封面 · `param` 双栏实验 · `scan` 特殊值扫描 · `chat` 对话 · `steps` 分支判断 · `summary` 收束 · **`bullets` 要点** · **`grid` 对比卡阵** · **`kpi` 指标** · **`timeline` 时间轴** · **`compare` 两栏对照** · **`quote` 引语** · **`table` 表格** · **`motion` 教学动画** · **`sim` 可操作实验** · **`example` 例题左题右解** · **`recap` 总结公式 + 三收束点** · **`challenge` 发散问题 + 三方向卡**。

- `bullets`：`variant.points[]`，每条 `title + body`；可选 `aside` 金句。
- `grid`：`variant.cards[]`，每张 `tag? + title + body + detail`；`cols` 1–4，点卡换详解。
- `kpi`：`variant.metrics[]`，`value` 必须是数字，`unit / label / note` 必填，可选 `delta / deltaTone`。
- `timeline`：`variant.events[]` 2–5 项，每项 `time + title + body`，末项可标 `now`；可选 `note`。
- `compare`：`variant.left / right` 各带 `title + note`；`variant.rows[]` 2–5 行，每行 `label / left / right`；可选 `verdict`。
- `quote`：`variant.quote` 至少 8 字，`author` 必填，`source / note` 可选。
- `table`：`variant.columns[]` 2–6 列；`variant.rows[]` 2–8 行，每行单元格数与列数一致；可选 `highlightCol`、`note`。
- `motion`：`variant.kind='motion'`；`beats[]` 为讲解段，`stage` 是 0–1000 坐标系的 16:9 舞台，`actors[]` 是 SVG 演员。`timeline[]` 支持三种写法：① 基础 `at/dur/target/prop/from/to/ease`；② `keyframes:[{p,v,ease?}]` 多段插值，逐帧 `ease` 覆盖条目级；③ `targets:[id…] + stagger:ms` 自动展开为按顺序错开的条目（`focus` 的 `targets` 不展开）。`focus` 条目用 `at/dur/fade/dim/blur/hold/targets` 压暗并虚化非目标。`path` 演员可用 `prop:'dash'` 0→1 做描边；`dash` 也兼容 `line`。`anim.teach` 原子只写 `type + target`。
- `sim`：`variant.kernel='geometry.tangent'` 时用 `params.r` / `params.d` 画圆与直线，展示相离 / 相切 / 相交；`variant.kernel='math.function-grapher'` 时用 `params.a` / `params.b` / `params.showGrid` 画一次函数图像、截距与 x 轴交点；`variant.kernel='math.quadratic-grapher'` 时用 `params.a` / `params.b` / `params.c` / `params.showGrid` 画抛物线、顶点、对称轴、判别式与实根。右侧分别为 a/b 双滑块、a/b/c 三滑块或 d/r 双滑块。static 分别投影三态 / 三张函数图卡 / 三张二次函数图卡；`variant.kernel='geometry.pythagoras-squares'` 时用 `params.a` / `params.b` 画三边正方形与面积读数，2–12 滑块、3-4-5 / 6-8-10 / 5-12-13 预设，static 出三组勾股数；当前四个内核。
- 通用封面：`cover` 支持 `variant.visual='none'` 关闭斜率坐标图，改读 `variant.coverTags[]` 渲染概念标签；不填仍画原图。
- 通用答疑：`chat` 支持 `variant.visual='none'` 关闭 canvas，改渲染 `.chat-brief` 提问板（`boardKicker / boardTitle / boardNote / boardTags`），输入提示优先读 `variant.inputHint`。
- 答错提示：`interaction.failHint` 优先；不填仍用通用句，不再固定讲 k/b。
- 选项标记：正确项带 `data-correct="1"`，错误项带 `data-correct="0"`；`?flow=1` 据此挑正确项，不假设正确项总在第一位。
- 答疑：固定一位 `tutor`，语气与开场白从 `variant.opener` 与 `interaction.system` 读取；**不做角色切换条**。旧 IR 若还带 `variant.roles`，引擎忽略，不报错。
- 答疑记忆：`S.quizLog` 最近 3 条会格式化后拼进 AI 的 `system`，输入区标注「AI 会带上最近 N 条作答」。

## AI（本地代理）

```powershell
cd "C:\Users\saucc\Desktop\星火次时代引擎-项目资料库\03_引擎实现与数据"
powershell -ExecutionPolicy Bypass -File .\启动AI接口.ps1
# 或直接：python ai_proxy.py
```

S5 进入时自动探测 `http://127.0.0.1:8788/health`，**不再需要**在 URL 加 `?ai=proxy`；`?ai=proxy` 仍兼容。代理 `ready`（有 Key / 公共匿名 / mock）时状态条显示“已连接 / 公共演示模型 / 本地联调”，否则显示“未启动 / 代理在线·缺 Key”，发送失败按设计切离线问答卡。

### 配置 `ai_config.json`

```json
{
  "provider": "pollinations",
  "base": "https://text.pollinations.ai/openai",
  "key": "",
  "model": "openai-fast",
  "timeout": 60,
  "port": 8788
}
```

| provider | 默认 base | 默认 model | 说明 |
|---|---|---|---|
| `pollinations` | `https://text.pollinations.ai/openai` | `openai-fast` | 无需 Key，公共匿名通道约 45 秒一次 |
| `deepseek` | `https://api.deepseek.com/v1` | `deepseek-chat` | 需 `key` |
| `openai` | `https://api.openai.com/v1` | `gpt-4o-mini` | 需 `key` |
| `custom` | 自定义 `base` | 自定义 | 任意 OpenAI 兼容端点 |
| `ollama` | `http://127.0.0.1:11434/v1` | `qwen2.5:7b` | 本机 Ollama，无需 Key |

也可用环境变量覆盖：`XH_AI_PROVIDER / XH_AI_BASE / XH_AI_KEY / XH_AI_MODEL / XH_AI_PORT / XH_AI_TIMEOUT / XH_AI_CONFIG / XH_AI_MOCK`。`XH_AI_MOCK=1` 返回固定回复，只用于联调链路。

- 402 / 429 统一返回 HTTP 429 + `{"error":"公共演示通道冷却中，请稍后再试","retryAfter":...}`；页面不把上游 JSON 原样塞进离线卡。
- Key 只放在 `ai_config.json`（不提交公开仓库）或代理进程环境变量里，不进网页、文档、截图。
- 公共通道只适合演示与单轮验收；连续多轮请换自有 Key。

## 课件生成器 studio v0.9 / M9.2（M10.0 案例扩展）

```powershell
cd "C:\Users\saucc\Desktop\星火次时代引擎-项目资料库\03_引擎实现与数据\studio"
python studio_server.py
# 或运行：启动课件生成器.ps1；AI 代理另开一个终端：cd ..; python ai_proxy.py
```

- 页面：`http://127.0.0.1:8790/03_%E5%BC%95%E6%93%8E%E5%AE%9E%E7%8E%B0%E4%B8%8E%E6%95%B0%E6%8D%AE/studio/index.html`；二次函数可加 `?model=math.quadratic-grapher`。
- 三种编译器：`auto`（AI 优先，失败显式回退）/ `ai`（强制 AI）/ `local`（本地规则）。初始静默 plan 固定 `local`，点“生成教学设计”才走所选编译器。
- 标准 PPT：预览 iframe 固定 1280×720，外层等比缩放；引擎 `?ppt=1` 同一套画布，`?ppt=0` 退出。
- 单文件导出：生成后「⇩ 导出 HTML」或 `POST /api/export`；`export_html.py` 内联 CSS / 脚本 / IR，viewport 改为 `width=1280`，不依赖服务器。
- 编辑页：`.../studio/editor.html?lessonId=quadratic-demo`；77 字段白名单、diff、保存 / 预演 / 撤销、历史回滚、局部 AI 改写；坏补丁在写盘前被质量门 422 拦下，revision 不变。
- 课件库：`.../studio/library.html`；4 个课件统一 HTML / PDF / PPTX / `.xhlesson`，支持搜索、编辑、预览、下载、复制、删除、导入。
- 分发：`POST /api/export-pdf` 6 页 PDF；`POST /api/export-pptx` 6 页 16:9 静态放映版（每幕截图 + 备注，依赖本机 PowerPoint COM）；`POST /api/export-bundle` `.xhlesson`。
- 案例页：`.../studio/cases.html`，十个案例（二次函数 AI / 切线 / 一次函数 / 勾股 / 牛顿动画 / 勾股面积重排 / 课堂六段 + 勾股 18 页 / 二次 17 页 / 牛顿 16 页三门长课）；单文件在 `studio/case-exports/`，索引 `index.json` 10 条；长课卡带 6 段页目录与全览图入口。
- AI 边界：`studio/ai_compiler.py` 只让 AI 写 S1–S6 的标题、意图与展示内容；场景结构、模具、`sim` 的 `kernel` 与 `params` 由本地契约锁定；首轮 JSON 不合法时带错误修复一次，仍失败返回 `local-fallback`，把 `fallbackReason` 写进报告。
- 提示词 m7.2：单行压缩 JSON、每字段一句话、除 S6 外每串 ≤28 个汉字、总量 ≤1800 字；避免公共通道 700 tokens 截断。
- 质量门：`content_guard.py` 检查六幕结构、S2 参数范围、S3 选项 / 正确项 / retryNote、S4 3×4 空格子、S5 配置、S6 填空与答案数量；二次函数 / 一次函数 / 切线有可判定事实校验；warning 去重。
- 最终包：`studio/lessons/quadratic-demo/` revision 7，`passed=true`，14/14；`compiler.mode=ai-proxy`，`aiCompiler` 为 pollinations / openai-fast / 1 次 / 10,421 ms / m7.2；S2 参数仍为 `a=1.0,b=0.0,c=0.0,showGrid=true`；`export.html` 209,598 B / `75624AA2…B43BF`；PDF 1,134,595 B；PPTX 1,622,267 B；`.xhlesson` 4,507,331 B。
- 回归：`python validate_contracts.py` 期望 `ALL CONTRACT SMOKE PASS`；最终包 `...m2_engine.html?ir=studio/lessons/quadratic-demo/lesson.ir.json&flow=1&ppt=1` 必须不带 `at=` 从 S1 起跑，期望 **10/10**；导出件 `.../export.html?flow=1` 同样 10/10。
- 三模型真实联调：二次函数 1 次 / 9.1s；一次函数 1 次 / 8.9s；切线 2 次 / 19.0s（首轮 JSON 不严格，修复轮成功）。停 8788 后点“强制 AI”会显示 `AI 回退本地` 与 WinError 10061，不假装成功。
- 边界：公共匿名通道会 429，自有 Key 走 `XH_AI_KEY` / `ai_config.json` 服务端配置；M9 已能自动拦截结构错误与部分可判定事实，S3 选项 / S4 表格 / S6 答案仍需教师复核；static 的 S5 仍是离线预设问答卡；单文件不嵌 Key；PPTX 是静态放映版。

## 验收参数

| 参数 | 作用 |
|---|---|
| `?at=s2..s6` | 直达某幕（六幕为 s2..s6，M3 样张为 s2..s5，V1.1 为 s2..s4，V1.2 为 s2） |
| `?ir=<file>.json` | 载入指定 IR（默认 `slope_s1_s3.ir.json`；另有 `rich_blocks` / `expression_v11` / `table_v12` / 五份 `m4_*` / 四份 `samples/m5/m5_*_motion`） |
| `?fast=1` | 所有原子落终帧（截图用） |
| `?static=1` | 静态长页（判据：button 0、range 0、stage 0） |
| `?flow=1` | 通用六幕自测：按交互类型自动点选 / 填空 / 发 AI / 进收束，9 项；二次函数模型 10 项（多一个判别式 / 实根检查） |
| `?perf=1` | 合帧计数 + 重绘基准 |
| `?selftest=1` | 按 `meta.lesson` 分派：`long-course` 走长课 5 项（15–20 页 / 控件可操作 / 每页经过 / done）；`six-act` 走六段分支；旧坡度课仍跑 24 项；M3 11 项、V1.1 10 项、V1.2 8 项、M4 9 项断言上屏 |
| `?selftest=motion` | M10.0 动画专项：11 项断言（播放器 / 外框 dash / stagger / focus dim+blur / 终帧 c²） |
| `?ai=demo|fail` | 模拟超时 / 失败降级 |
| `?ai=proxy` | 兼容旧链接：强制指向 `http://127.0.0.1:8788/api/chat`；不写也会自动探测 8788 |
| `?aiendpoint=https://...` | 直接指向远端 AI 接口（需自己保证 CORS 与安全） |

## 校验

```powershell
cd "C:\Users\saucc\Desktop\星火次时代引擎-项目资料库\03_引擎实现与数据"
python schema\validate_s1_s6.py
python schema\validate_v12.py
python schema\validate_v11.py
python schema\validate_m3.py
```

期望：`合法六幕通过；6/6 反例被拦截`、`V1.2 样张合法；5/5`、`V1.1 样张合法；4/4`、`M3 样张合法；5/5`。

M4 三份生成稿的校验结果分别写在 `schema/m4_photosynthesis_concept_results.json`、`...practice_results.json`、`...newton_shell_results.json`，均为 PASS；M4.1 牛顿概念 / 练习分别写在 `schema/m4_brief_newton_results.json`、`schema/m4_newton_full_practice_results.json`，均为 PASS。V1.5 八份数学稿报告为 `schema/math_m4_math_*.json`，全部 PASS，`?flow=1` 均 9/9。V1.6 三份动画报告为 `schema/m5_*_results.json`，切 17 / 29 / 4、等差 16 / 17 / 4、牛顿 12 / 9 / 4，全部 PASS；M10.0 新勾股面积重排样张 `19 actors / 28 timeline / 5 beats / 6400ms`，`validate_s1_s6` 返回 `[]`。全库 `validate_s1_s6` 实测 **21/21 六幕样张 PASS**（不含 4 份非六幕 / 旧 M1 样张：`expression_v11` / `rich_blocks` / `table_v12` / `m0_prototype`）。M12 长课由 `validate_m12_long.py` 校验，结果 `schema/validation_m12_long_results.json`：勾股 18 页 / 二次 17 页 / 牛顿 16 页 **3/3 PASS**；三门 `?selftest=1` 各 5/5、逐页到 `done`（18/18、17/17、16/16），static `.static-sec` 18/17/16。

已知基线异常：`python schema\validate_s1_s3.py` 对 `slope_s1_s3.ir.json` 报 `deps 声明不符合 M1 无 KaTeX/3D 基线`，因为该样例声明 `katex=true` 且带 `aiNetwork`，而 M1 校验器仍按“无 KaTeX/3D”旧口径精确比对；`validate_s1_s6` 会跳过这条 M1 专属 deps 检查。这不是 V1.6 引入的回归。

## 契约速记

- 原子：`play / abort / snapshot / restore / fastForward`，abort resolve `{aborted:true}`。
- 五态：`idle / playing / wait-interaction / wait-ai / paused / done`。
- 播放中再点 = 快进；暂停必须有可点按钮，Esc 只是快捷键。
- 答错回退保留 vars，并给一句状态说明。
- AI 三级等待 + 离线卡 + `pendingInput` 不丢原文。
- 答疑上下文只带最近 3 条作答，不把整段历史塞进 `system`；`quizLog` 里的场景序号会转成 `S1` 这类可读标签。
- 通用封面 / 答疑用 `variant.visual='none'` 关闭默认图，不是另开一套页面。
- static 收束语可由 `variant.staticSummary` 提供（`{1}` / `{2}` 取两个填空答案）；旧 M2 样张缺省时保留原「k 管 / b 管」。
- static 判据是数 DOM，不是「看起来不像按钮」。
- static 判断页反馈优先取 `target='s3-feedback'` 的原子；不要再用题干里的「正确」当反馈关键词（V1.5 修过这个错取）。
- `anim.teach` 只允许 `type` + `target` 两个字段；动画数据全部放 `scene.variant`（`kind='motion'`）。`motion` 的顶层字段是 `heading / stageTitle / lead / beats / stage / actors / timeline / duration / staticNote`；`timeline` 基础项是 `at / dur / target / prop / from / to / ease`，并支持 `keyframes[{p,v,ease}]`、`targets + stagger`、`focus{dim,blur,hold}`、`path/line` 的 `dash`。
- `targets + stagger` 只用于非 `focus` 条目：引擎按 `at + i*stagger` 展开成一条一条，`focus` 的 `targets` 保持语义，不展开。
- `focus` 的 `dim` 默认 0.16、`fade` 默认 320ms；`blur` 单位 px；`hold:true` 持续到下一个 focus，否则在 `at+dur` 结束并恢复。`static` 投影不播 focus，只出终帧。
- `motion` 的 `buildScene()` 重置时必须清空 `V.motion`；`staticScene()` 的 `motion` 分支只出终帧 + beat，不生成播放/重播按钮。




