# 星火 · 次世代交互课件生成器（studio v0.9 / M9.2 基线；M12.0 三门长课案例）

这是“生成器控制台”，不是新的播放器。它负责：

1. 接收课题、年级、时长、教学目标、想法和资料；
2. 生成六幕教学设计蓝图；
3. 把蓝图编译成课件包（manifest + IR + 质量报告 + 来源 + 单文件 HTML）；
4. 按 1280×720 标准 PPT 画布预览，并允许按字段编辑、预演、保存与回滚；
5. 一键导出单文件 `export.html`、6 页 `teaching.pdf`、6 页 16:9 静态放映版 `slides.pptx` 与 `.xhlesson` 分发包；
6. 用课件库统一管理所有课件的编辑 / 预览 / 下载 / 复制 / 删除 / 导入；
7. 用十个典型案例页展示真实可运行的课件（含 M10.0 面积重排动画、M11.0 课堂六段完整课，以及 M12.0 勾股 / 二次 / 牛顿三门 16–18 页长课）。

M9 的核心变化是把生成器从“一次生成”推进到“可编辑、可校验、可分发”。预览与导出仍统一为 1280×720（16:9，PowerPoint 13.333×7.5 英寸 @96 DPI）；AI 仍只写 S1–S6 的教学标题、意图与展示内容，结构、场景 id、模具、`sim` 的 `kernel` 与 `params` 由本地契约锁定，AI 不碰运行时。

M10.0 是**引擎侧**动画语法升级，不放宽 studio v0.9 的生成契约：`m2_engine.html` 新增 `keyframes` 多段插值 / 逐帧 `ease`、`targets+stagger`、`focus` 的 `dim / blur / hold`、`path` 的 `dash` 描边；新增 `samples/m5/m5_pythagoras_motion.ir.json` 与案例页第六卡。M11.0 继续在引擎侧加“课堂六段 + 六套视觉皮肤 + 三套版式 + 平方和实验内核”，新增 `samples/m5/m5_pythagoras_lesson.ir.json` 与案例页第七卡。M12.0 再在引擎侧加 **15–20 页长课**（`meta.lesson='long-course'`）、章节导航 `#actBar`、`example` 无图 / `focus`、KPI 结论条，新增 `samples/m12/*.ir.json` 三门标杆与案例页第八至十卡；现有 4 个课件包仍不重建，`quadratic-demo` 仍是 M9.2 revision 7。

## 启动

```powershell
# 1) AI 代理（8788）
cd "C:\Users\saucc\Desktop\星火次时代引擎-项目资料库\03_引擎实现与数据"
python ai_proxy.py

# 2) 生成器（8790）
cd "C:\Users\saucc\Desktop\星火次时代引擎-项目资料库\03_引擎实现与数据\studio"
python studio_server.py
```

或分别运行 `启动AI接口.ps1`、`启动课件生成器.ps1`。

- 控制台：`http://127.0.0.1:8790/03_%E5%BC%95%E6%93%8E%E5%AE%9E%E7%8E%B0%E4%B8%8E%E6%95%B0%E6%8D%AE/studio/index.html`
- 编辑页：`.../studio/editor.html?lessonId=quadratic-demo`
- 课件库：`.../studio/library.html`
- 案例页：`.../studio/cases.html`
- 二次函数直达：URL 后加 `?model=math.quadratic-grapher`；不带参数默认切线。

服务默认 `8790`，环境变量 `STUDIO_PORT` 可覆盖。服务同时静态托管项目根，所以 studio 页面与 `m2_engine.html` 同源，iframe 可以直接读取生成的 IR。

## 编译器模式

| 值 | 行为 |
|---|---|
| `auto` | AI 优先；代理不在线或 AI 失败时显式回退本地规则，并在状态行 / 报告里写原因 |
| `ai` | 强制 AI；失败同样显式回退，不悄悄换成本地内容 |
| `local` | 不请求 AI，本地规则出六幕 |

## 目录

```
studio/
├── index.html                  # 三栏控制台（1280×720 预览 + 导出按钮 + 编辑 / 课件库 / 案例入口）
├── editor.html                 # 字段编辑 + 历史 + 质量门 + 局部 AI
├── library.html                # 课件库：HTML / PDF / PPTX / .xhlesson
├── cases.html                  # 十个典型案例介绍页（3 长课 + 7 短案例）
├── ai_compiler.py              # v0.9 真实 AI 编译器（m7.2 / 0.9；429 退避 / 自有 Key）
├── content_guard.py            # 结构 + 可判定事实质量门
├── edit_patch.py               # 77 字段白名单、补丁、diff、history、局部 AI
├── lesson_archive.py           # .xhlesson 打包 / 导入 / 复制 / 回收站
├── studio_export.py            # Edge 截图 → PDF / PPTX 静态放映版
├── export_html.py              # 单文件导出：内联 CSS / 脚本 / IR
├── export_cases.py             # 十个案例批量导出 + index.json
├── studio_server.py            # 纯标准库本地服务；v0.9 / M9.2
├── validate_contracts.py       # 三张契约冒烟检查
├── 启动课件生成器.ps1           # 一键启动并打开页面
├── schemas/                    # 三张契约
├── models/                     # 模型库（三个 sim 内核）
├── styles/                     # 风格库（ui / course）
├── case-exports/               # 十个单文件案例 + index.json（含 3 门长课）
├── bundles/                    # 四个 .xhlesson 分发包
└── lessons/                    # 生成的课件包
    ├── tangent-demo/           # 切线 sim；revision 9，含 PDF / PPTX / history
    ├── function-demo/          # 一次函数 sim；revision 2
    ├── quadratic-demo/         # v0.9 最终包 revision 7，14/14
    └── sim-params-demo/        # r=5、d=2 参数注入验收包
```

## API

| 方法 | 路径 | 作用 |
|---|---|---|
| GET | `/api/health` | 服务、`mode=ai-compiler`、`version=0.9`、`canvas=1280x720`、M9 各项能力 |
| GET | `/api/models` | 模型卡目录 |
| GET | `/api/styles` | 风格 profile 目录 |
| GET | `/api/lessons` | 课件库列表：revision、质量、格式、更新时间 |
| GET | `/api/lesson?lessonId=...` | 读取已生成的课件包 |
| GET | `/api/editor?lessonId=...` | 读取 77 个可编辑字段 + 当前 IR + 质量结果 |
| GET | `/api/history?lessonId=...` | 读取 `history/rev-NNNN` 快照 |
| POST | `/api/plan` | 输入单 + `compilerMode` → 六幕蓝图（AI 或本地） |
| POST | `/api/generate` | 蓝图 → 课件包 → 预览 URL + `exportUrl` |
| POST | `/api/export` | 重新生成 `export.html`，同步报告 `export-html` 的 bytes / sha |
| POST | `/api/edit` | 字段补丁；`dryRun=true` 只预演，实际提交走质量门 |
| POST | `/api/patch-ai` | 自然语言局部改写 → 补丁 ops |
| POST | `/api/restore` | 回滚到指定 revision |
| POST | `/api/revise` | 旧结构化修改入口（保留兼容） |
| POST | `/api/duplicate` | 复制课件包 |
| POST | `/api/delete` | 移入 `_回收站` |
| POST | `/api/import` | 导入 `.xhlesson` |
| POST | `/api/export-pdf` | 6 页 PDF 讲义 |
| POST | `/api/export-pptx` | 6 页 16:9 静态放映版 PPTX |
| POST | `/api/export-bundle` | 打包 `.xhlesson` |
| POST | `/api/ingest` | 资料接入（txt / md / 粘贴） |

## M9 改变了什么

### M9.0 可编辑课件

- **77 字段白名单**：`meta 1 / S1 5 / S2 11 / S3 9 / S4 20 / S5 17 / S6 14`；只允许改内容字段，不让补丁碰结构、模具和运行时。
- **补丁与 diff**：`edit_patch.py` 提供路径 get/set、类型 / 长度 / 范围校验、ops 应用、前后 diff、本地指令解析与 AI 局部改写 prompt。
- **版本快照**：每次成功提交写 `history/rev-NNNN/`，`list_history()` / `read_snapshot()` 可回看；回滚前也校验历史版本质量。
- **写盘前质量门**：`commit_edit()` 先 apply、再查 `quality.ok`，不通过返回 422，revision 不变；不会留下坏包。
- **编辑页三栏**：六幕 + 历史 / 1280×720 预览 + 本次修改 + 局部 AI / 课件信息 + 当前场景字段 + 质量门 + 保存预演撤销；默认加载 S1。
- **窄屏修复**：600px 下六幕横排曾把页面撑到 933px，预览只缩到 0.73；已用 `min-width:0` / `overflow:hidden` / `max-width:100%` 修复，并在 `load` / `ResizeObserver` / `requestAnimationFrame` 重算 `fitPreview()`。

### M9.1 真实 AI 质量门

- **质量门**：六幕结构、S2 kernel 与参数范围、S3 选项 / 正确项 / retryNote、S4 3 列 4 行 / 空格子、S5 AI 答疑配置、S6 填空 / 答案数量 / 占位符；warning 去重。
- **可判定事实校验**：二次函数 `a<0` 正确项必须“开口向下”；一次函数按 `a` 正负要求“上升 / 增大 / 向上”或“下降 / 减小 / 向下”；切线正确项必须落到 `d=r`、距离 + 半径 + 等于、或“相切”。
- **自有 Key**：`ai_proxy.py` 支持 `XH_AI_KEY` / `ai_config.json`（openai / deepseek / custom）；pollinations 匿名通道强制不带 Key；`health()` 暴露 `keyConfigured / baseHost`，不回显 Key。
- **429 退避**：`_call_chat()` 解析 `Retry-After` / `retryAfter`，429 / 402 / 503 有限退避；超过 `CHAT_BACKOFF_MAX=8` 不盲等，显式报错。

### M9.2 课件库与分发

- **课件库**：`library.html` 统一列出 4 个课件的 revision / 质量 / 标签 / HTML / PDF / PPTX / `.xhlesson`，支持搜索、编辑、预览、下载、复制、删除、导入。
- **`.xhlesson`**：zip 包含 manifest / IR / report / export / sources / assets / cover / slides / PDF / PPTX / `archive.json`；不含 `history/`；导入校验路径穿越、大小、条目数、质量门，冲突 id 自动加后缀。
- **PDF 讲义**：`studio_export.py` 用 Edge headless 逐幕截图 6 张 1280×720，合成 6 页 PDF。
- **PPTX 静态放映版**：6 页 16:9，每页一张幕截图 + 备注；走本机 PowerPoint COM，不新增 `python-pptx` 依赖。
- **案例页**：M9.2 五个案例全部重导出，首卡 `REV 7 · AI-PROXY · M9.1`、`14/14 · 质量门通过`，并加“课件库 →”入口；M10.0 扩为六个案例，新增 `pythagoras-motion` 首屏；M11.0 再扩为七个案例，新增 `pythagoras-lesson` 六段完整课，缩略图为六幕拼图；M12.0 扩为十个案例，新增 `LONG COURSE / 15–20 PAGES` 分区与 `pythagoras-long` / `quadratic-long` / `newton-long` 三张全宽卡（3×2 关键页拼图，链接运行版 `ppt=0`、下载 `.html`），首屏文案“十个案例，十种上课方式”。

### M10.0 引擎侧动画语法

- **`keyframes`**：`timeline` 条目可写 `keyframes:[{p,v,ease?}]`，引擎按分段插值；`ease` 写在关键帧上时覆盖条目级 `ease`。
- **`targets + stagger`**：同一条目可写 `targets:["t1","t2","t3","t4"]` 与 `stagger:120`，自动展开成四条错开时间线；`focus` 的 `targets` 不展开。
- **`focus`**：`at / dur / fade / dim / blur / hold / targets`；非目标按 `dim` 压暗，按 `blur` 虚化；`hold:true` 持续到下一个 focus。
- **`dash`**：`path` 与 `line` 都可用 `prop:"dash"` 0→1 描边；`path` 用 `getTotalLength()`，不再只按直线长度估算。
- **专项自测**：`?selftest=motion`，11 项断言，覆盖播放器建立 / 外框描边 / stagger / focus dim+blur / 终帧 c²。
- **案例**：`m5_pythagoras_motion.ir.json` 19 actors / 28 timeline / 5 beats / 6400ms；已导出 `case-exports/pythagoras-motion.html`，并加入六案例页。

## 当前最终包

`lessons/quadratic-demo/` revision 7：

- `passed=true`，14/14：`ir-file / scene-count / model-registered / profile-registered / engine-runtime / model-runtime / sim-scene / sim-kernel / sim-params / sim-tests / ai-content / sources / export-html / quality-gate`；
- `compiler.mode=ai-proxy`；
- `aiCompiler`：pollinations / openai-fast / 1 次 / 10,421 ms / m7.2；`compiler.version=0.6` 保留生成时 provenance；
- `modelParams={"a":1.0,"b":0.0,"c":0.0,"showGrid":true}`，与模板一致，AI 未改 S2 参数；
- S1 title “三个参数的变化”；S2 caption “依次拖动 a、b、c，记录开口方向与顶点位置”；S3 正确项 “开口向下，对称轴x=-b/(2a)随b改变”；
- `export.html` 209,598 B / `75624AA2…B43BF`；PDF 6 页 / 1,134,595 B；PPTX 6 页 / 1,622,267 B；`.xhlesson` 4,507,331 B / `3C39CEF0…EB031`；
- 报告 warnings 1 条（教师复核提醒，已去重）；`manifest.quality={ok:true,blocking:0,warnings:0}`；tags `["0.9","compiler","quadratic-grapher","sim"]`。

## v0.9 边界（必须知道）

- **PPTX 是静态放映版**：每页是 1280×720 幕截图 + 备注，不是原生可编辑图形；依赖本机 PowerPoint COM。
- **PDF 是截图版**：6 页 1280×720 讲义，文字不可选；需要可编辑文字时应回到 HTML / IR。
- **单文件不嵌 Key**：S5 AI 答疑在无本机 8788 代理时走离线预设问答卡；要真 AI 必须在本机起代理。
- **桌面窄窗口会横向滚动**：导出件固定 1280×720；小于 1280 时导出件不缩放（编辑器预览会缩放），手机端靠 `width=1280` viewport 等比缩入屏幕。
- **公共匿名通道会 429**：Pollinations 适合演示与单轮验收；正式连续上课请换自有 Key。
- **事实校验只覆盖可判定题型**：二次函数 / 一次函数 / 切线已有硬规则；S3 其他学科选项、S4 表格、S6 答案仍需教师复核。
- **static 的 S5 仍是离线预设问答卡**：交互版 S5 才走真实 AI。
- **风格只进 manifest**：`designProfile` 已写入 `manifest.json`，引擎尚未按 profile 重新着色。
- **资料只支持文本**：`/api/ingest` 与前端文件读取只处理 txt / md / 粘贴；PDF / DOCX / PPTX 未接。
- **只有三个 sim 内核**：切线、一次函数、二次函数；第四个内核、数轴、概率树未接。

## v0.6 / v0.5 / v0.4 / v0.3 历史

- **v0.6 / M8**：标准 PPT 1280×720 画布、单文件 HTML 导出、案例页与五个案例导出；`quadratic-demo` revision 6，13/13；flow 10/10。
- **v0.5**：真实 AI 编译器，`PROMPT_VERSION=m7.2`、`COMPILER_VERSION=0.5`；AI 只写 S1–S6 标题 / 意图 / 展示文案，结构 / 模具 / S2 参数由本地契约锁定；首轮失败修复一次，仍失败显式回退；`quadratic-demo` revision 5，12/12；二次函数 1 次 / 9.1s，一次函数 1 次 / 8.9s，切线 2 次 / 19.0s。
- **v0.4**：第三内核 `math.quadratic-grapher` 接入 sim；S2 是 a/b/c 三滑块、网格开关与三个预设；static 三图卡 a>0 / a<0 / Δ<0；`quadratic-demo` revision 1，11 项检查；三模型 flow 10/10。当时仍是本地规则编译器。
- **v0.3**：第二内核 `math.function-grapher` 接入 sim；a/b 双滑块、网格开关、三预设；static 三图卡 a>0 / a<0 / b=2；`function-demo` revision 2；`tangent-demo` revision 8 回归。

## 快速验收

```powershell
cd "C:\Users\saucc\Desktop\星火次时代引擎-项目资料库\03_引擎实现与数据\studio"
python -m py_compile ai_compiler.py content_guard.py edit_patch.py lesson_archive.py studio_export.py studio_server.py export_html.py export_cases.py validate_contracts.py
python validate_contracts.py
curl.exe http://127.0.0.1:8788/health
curl.exe http://127.0.0.1:8790/api/health
```

期望：

```
SCHEMA PASS lesson-package
SCHEMA PASS design-profile
SCHEMA PASS model-card
MODEL PASS geometry.tangent experimental 3 tests
MODEL PASS math.function-grapher experimental 3 tests
MODEL PASS math.quadratic-grapher experimental 3 tests
STYLE PASS starfire-marker-course course
STYLE PASS starfire-dark-gold-ui ui
IR PASS m5_quadratic_sim.ir.json 6 scenes
ALL CONTRACT SMOKE PASS
```

API / 产物冒烟：

```powershell
# GET /api/health 应看到 mode=ai-compiler、version=0.9、canvas=1280x720、m9.* true
# GET /api/lessons 应列出 4 个课件，quadratic-demo revision 7 / 14/14
# GET /api/editor?lessonId=quadratic-demo 应返回 77 字段与 quality.ok=true
# GET /api/history?lessonId=quadratic-demo 应列出 rev-0001 … rev-0007
# POST /api/edit，body {"lessonId":"quadratic-demo","ops":[...],"dryRun":true} 只预演
# POST /api/export-bundle，body {"lessonId":"quadratic-demo"} 生成 4,507,331 B 包
```

最终包与导出件结构流：

1. 打开 `/03_引擎实现与数据/m2_engine.html?ir=studio/lessons/quadratic-demo/lesson.ir.json&flow=1&ppt=1`；
2. **必须不带 `at=`**，从 S1 起跑；期望 10/10，S1–S6 都经过，S3 选项 3 项、S6 3 空、S2 3 滑块、终局 done；
3. 打开 `/03_引擎实现与数据/studio/lessons/quadratic-demo/export.html?flow=1`；同样期望 10/10；
4. 导出件自包含检查：无 `href="m0_style.css"`、`src="` 0 处、`<style>` 2 个、含 `xh-embedded-ir`、含 `XH_PPT_DEFAULT`、viewport 含 `width=1280`；
5. 打开 `.../studio/lessons/quadratic-demo/teaching.pdf` 与 `slides.pptx`，各 6 页 1280×720 / 16:9。


