# 工作区说明（WORKSPACE）

> 从 2026-11-26 起，**本文件夹是星火次时代交互引擎的唯一工作区**。
> 原 `星火三部曲\产品\引擎` 已物理删除，源码只在这里；回退靠 `_备份/` 里的发布基线 zip、v0.2 工作副本、v0.3 / v0.4 / v0.5 / v0.6 基线 + V1.8 / M10.0 基线 + V1.9 / M11.0 基线 + V2.0 / M12.0 基线 + 一个整理归档 zip。

## 哪里是"活的"

| 路径 | 角色 | 能不能改 |
|---|---|---|
| `03_引擎实现与数据/` | **唯一源码**：m2 引擎、IR、CSS、schema、校验器、AI 代理、studio | ✅ 日常都改这里 |
| `01_项目介绍与方案/` | 方案与迭代计划 | ✅ 每轮追加 |
| `04_验收与证据/` | 验收结论与截图 | ✅ 每轮新增 |
| `02_规范与契约/` | 规范副本 | ⚠️ 改前先确认真源 |
| `05_共用资产/` `06_方法与发布/` | 资产与参考 | ⚠️ 只读为主 |
| `_备份/` | 发布基线 zip（迁移前、V1.0 … V2.0、studio v0.3 / v0.4 / v0.5 / v0.6 / v0.9）+ v0.2 工作副本 + 一个整理归档 zip（2026-11-28 清理冗余） | ❌ 只读，不覆盖 |

## 当前版本（V2.1 云端部署 + 引擎 V2.0 / M12.0 + studio v0.9 / M9.2 基线）

- **V2.1 云端部署（2026-11-29）：**`06_方法与发布/deploy_ui.ps1` 深色 WPF 面板（零依赖，密码只在本机内存，`SSH_ASKPASS` 认证）；`云端部署-点我开始.bat` 隐藏控制台拉起面板，`云端部署-命令行.bat` 保留终端回退；`deploy_aliyun.sh` 增加 `/etc/docker/daemon.json` 镜像加速（1panel / daocloud / 1ms）、`python:3.12-slim` 多源预拉与 `PYTHON_IMAGE` build arg；`Dockerfile` 的 Debian 源切换阿里云。ECS `8.137.60.56` 已装 Docker，首次构建成功（`Successfully built eca880a56759`），容器 `starspark-studio` 启动并通过内部健康检查；外部 `8790` 仍超时，安全组待放行。面板「退出码为空」误报与 `<ECS公网IP>` 占位已修；studio 三栏预览栏改 sticky、滚动条统一深色，左栏滚动时中栏不再出现大块空白。更新日志：`04_验收与证据/引擎-v2.1-更新日志.pdf`（A4 一页，930,291 B，SHA256 `B8586531…9706`）。

- 页面模具 18 种：原 13 种 + `motion`（教学动画）+ `sim`（可操作实验，已接 `geometry.tangent` / `math.function-grapher` / `math.quadratic-grapher` / `geometry.pythagoras-squares` 四个内核）+ `example / recap / challenge` 三套课堂六段版式。
- **studio v0.9 可编辑 + 质量门 + 分发：**`content_guard.py` 做结构 / 事实校验，`edit_patch.py` 提供 77 字段白名单、补丁、diff、`history/rev-NNNN` 快照与回滚，`editor.html` 三栏编辑（六幕 + 历史 / 1280×720 预览 + 本次修改 + 局部 AI / 字段 + 质量门），`library.html` 课件库支持 4 个课件 HTML / PDF / PPTX / `.xhlesson` 全格式；`lesson_archive.py` 打包 / 导入 / 复制 / 回收，`studio_export.py` 生成 6 页 PDF 与 6 页 16:9 静态放映 PPTX。最终 `quadratic-demo` revision 7，`passed=true`，14/14；`export.html` 209,598 B / `75624aa2…b43bf`；PDF 1,134,595 B；PPTX 1,622,267 B；`.xhlesson` 4,507,331 B / `3c39cef0…eb031`；flow 10/10。`/api/health` 返回 `version=0.9`、`m9` 各项 true。
- **v0.5 真实 AI 编译器（v0.9 沿用其链路）：**新增 `studio/ai_compiler.py` 与 `/api/plan` 的 `compilerMode` 分流；`auto` / `ai` 调真实模型，AI 只写 S1–S6 标题 / 意图 / 展示内容，结构、模具、S2 variant 与 params 仍由本地契约锁定；首轮失败带错误修复一次，仍失败显式返回 `local-fallback` 并写入 `fallbackReason`，不假装成功。`quadratic-demo` revision 5 是 M7 的验收包；v0.6 推进到 revision 6 / 13 项，v0.9 推进到 revision 7 / 14 项。
- M5 教学动画保留：`anim.teach` 原子、SVG 演员 + 时间线控制器、三份动画样张（切线 / 等差数列 / 牛顿第三定律），三份 `validate_s1_s6` PASS、`?flow=1&fast=1` 9/9；static 均 `button 0 / range 0 / svg 1 / static-sec 6`。
- **M12.0 15–20 页长课（V2.0）：**新增 `samples/m12/m12_pythagoras_long.ir.json`（18 页）、`m12_quadratic_long.ir.json`（17 页）、`m12_newton_long.ir.json`（16 页），`meta.lesson='long-course'`，六章节 `act` 聚合与链式 `sN-open → done`；引擎新增顶栏下章节导航 `#actBar`（6 chip、当前章高亮、点击跳章首、六段旧课 / static 自动隐藏）、`example` 的 `variant.visual='none'` 与 `focus` 卡（kicker / formula / note）、`kpi` 的 `insightLabel / insight` 结论条；`?selftest=1` 按 `meta.lesson` 分派长课 / 六段 / 旧坡度三档；static KPI 同步输出结论条；移动端 KPI 2×2。长课生成器 `tools/build_m12_long_courses.py`，校验器 `schema/validate_m12_long.py` 3/3 PASS；三门 flow 各 5/5（18/17/16 页全过、done）；static `.static-sec` 18/17/16、`bodyH` 9,085 / 8,485 / 7,999；51 张逐页截图 `overflowX=false`。案例页扩为 10 案例（3 长课 + 7 短课），3 张全宽长课卡 + 3×2 关键页拼图；导出 `pythagoras-long.html` / `quadratic-long.html` / `newton-long.html`，`file://` 下 5/5 + done。studio 4 个课件包仍不重建，`quadratic-demo` 仍为 M9.2 revision 7。
- **M11.0 课堂六段（V1.9）：**新增 `samples/m5/m5_pythagoras_lesson.ir.json`，按“导入 → 讲解 → 例题 → 实验 → 总结 → 发散”六段展开；六套皮肤 `cinematic / blueprint / paper / lab / editorial / poster`；`example` 左题右解、`recap` 公式 + 三收束点、`challenge` 开放问题 + 三方向卡；`geometry.pythagoras-squares` 可拖 a / b，实时显示三块正方形面积与 `a²+b²=c²`；`buildScene()` 切场前暂停旧 motion，修掉 `getTotalLength()` 的 `InvalidStateError`；案例页 7 卡，新增 `case-exports/pythagoras-lesson.html`。
- **M10.0 动画语法（V1.8）：**`m2_engine.html` 的 `motion` 增加 `keyframes` 多段插值 / 逐帧 `ease`、`targets + stagger`、`focus` 的 `dim / blur / hold`、`path` 的 `dash` 描边；新增 `samples/m5/m5_pythagoras_motion.ir.json`（19 actors / 28 timeline / 5 beats / 6400ms），`validate_s1_s6` 返回 `[]`；`?selftest=motion` 11/11；案例页从 5 卡扩为 6 卡，新增 `case-exports/pythagoras-motion.html`。studio v0.9 的 4 个课件包不重建，`quadratic-demo` 仍为 M9.2 revision 7。
- M6 动画可控化：`createMotion` 补 `abort: pause`，修正全局暂停对 motion 空操作的真实缺陷；进度轨可拖、四拍可点、0.5× / 1× / 1.5× / 2× 可切，键盘支持 ArrowLeft / ArrowRight / Home / End / Space；`seekMotion()` 会把新位置写回全局快照，恢复从新位置继续；`replayMotion()` 从 0 重新跑，不把 `runStep` 留在 aborted。
- M6 AI 接入：S5 自动探测 `http://127.0.0.1:8788/health`，无需 `?ai=proxy`；状态条显示已连接 / 公共演示 / 缺 Key / 未启动 / 本地联调；`askAI()` 带完整本段对话（最近 8 条）与最近 3 条作答；硬超时 30s，公共匿名 60s；402 / 429 转成带 `retryAfter` 的友好错误；AI 回复做纯文本公式与列表格式化。
- M7 真实 AI 编译器（v0.5 落地，v0.9 沿用）：`studio/ai_compiler.py` 的 `PROMPT_VERSION=m7.2`、`COMPILER_VERSION=0.9`；提示词单行压缩、每字段一句话、总量 ≤1800 字；`compile_plan()` 记录 `attempts / repaired / latencyMs / provider / model / proxyVersion / firstErrors / firstReplyChars`；前端「编译器」下拉 `auto / ai / local`；公共匿名通道仍可能 429，M9 已有 `Retry-After` / `retryAfter` 有限退避与 `XH_AI_KEY` / `ai_config.json` 自有 Key 路径。
- 代理 v1.2：`ai_proxy.py` + `ai_config.json` + `启动AI接口.ps1`；支持 `pollinations`（公共匿名，无需 Key，约 45 秒一次）/ `deepseek` / `openai` / `custom` / `ollama`；`/api/chat` 支持 `maxTokens`（128–2400）与 `temperature`；`GET /health` 返回 `ready / anonymous / mock / provider / model / timeout`，不回显 Key。
- 本轮真实浏览器：暂无自有 Key，公共匿名通道成功拿到两次真实回复；一次 402 正确降级离线卡；mock 两轮收到 3 → 5 条消息，证明上下文递增；停代理后显示未启动并降级。
- 响应式：S5 ≤900px 改为单栏，聊天区不再挤在 250px；S2 窄屏四拍、当前拍讲解与继续按钮完整。
- 边界：公共匿名通道不能支撑连续多轮，正式上课需自有 Key；M9 已能自动拦截结构错误与部分可判定事实（二次函数 / 一次函数 / 切线），但 AI 生成的教学内容仍需教师复核；动画仍不支持拖动参数（参数归 `param`）。
- 日志：根目录 `星火次时代交互引擎-更新日志.pdf`（V1.7；源文件 `01_项目介绍与方案/更新日志.html`；6 页；1,619,262 B；SHA256 `03E14C13AF903B13C1BDE392A7AAE662776E0D68A223B02CD79A256B1262DABC`；含 V1.7 / V1.6 / V1.5 … V0.9 与 V1.7 复现入口）；M10 增量见 `04_验收与证据/引擎-v1.8-更新日志.pdf`（V1.8 / M10.0，A4 一页，892,900 B）；M11 增量见 `04_验收与证据/引擎-v1.9-更新日志.pdf`（V1.9 / M11.0，A4 一页，695,242 B，SHA256 `5F2623A8B4E71FEB460E1B986D8028A160E2A7EB59A4D4F9A7E1B4A26D3C4B5E`；红棕 14pt 版本标题，V1.9 → V1.8 → V0.9 → V0.6 → V0.5 新到旧）；M12 增量见 `04_验收与证据/引擎-v2.0-更新日志.pdf`（V2.0 / M12.0，A4 一页，576,857 B，SHA256 `EB4AD29BE2052F05BC5D2F901E62E081098FE5528B3A9D3FC71EA645F07E32BD`；源 HTML 6,503 B / SHA256 `D7B8E4F1123FA13E61B28339FFBA30BE75683C09584700B12D4C07C7A4A03834`；红棕 14pt 版本标题，V2.0 → V1.9 → V1.8 → V0.9 → V0.6 新到旧）；V2.1 增量见 `04_验收与证据/引擎-v2.1-更新日志.pdf`（V2.1 云端部署，A4 一页，930,291 B，SHA256 `B858653118C8A3F52B9F223729998E0D76EB7740DC4FD3E090DEEDEFF1CE9706`；源 HTML 7,354 B / SHA256 `446FC3A3E78E8013981B1E77C5F45A2A1B661390E06757CDC9F7C552659EB51F`；红棕 14pt 版本标题，V2.1 → V2.0 → V1.9 → V1.8 → V0.9 新到旧）。
- V1.5 旧能力保留：13 种版式、八份数学稿 9/9、M4.1 brief 生成、static 判断页反馈修复。
- V1.6 旧边界保留：M5 的 token 变体/学科骨架顺延；动画普通速度、暂停/恢复、重播已实测；headless 虚拟时间不作为 rAF 动画验收依据。

## 备份与回退

`_备份/` 里发布基线 zip + v0.2 工作副本 + v0.3 / v0.4 / v0.5 / v0.6 基线 + V1.7 / V1.8 / V1.9 / V2.0 基线 + 一个整理归档：

| 文件 | 内容 | 用途 |
|---|---|---|
| `引擎_迁移前_20261126_2046.zip` | 原 `产品\引擎` 全量（含 schema 与 pycache，17 条目） | 回到迁移前的原始状态 |
| `引擎_V1.0基线_20261126_2140.zip` | V1.0 的 `03` 全量（19 条目，9 模具、单老师、M3 样张） | 回到 V1.0 发布状态 |
| `引擎_V1.1基线_20261126_2205.zip` | V1.1 的 `03` 全量（22 条目，12 模具、三新版式） | 回到 V1.1 发布状态 |
| `引擎_V1.2基线_20261126_2225.zip` | V1.2 的 `03` 全量（25 条目，含 `table_v12.ir.json`、`validate_v12.py`、V1.2 校结果） | 回到 V1.2 发布状态 |
| `引擎_V1.3基线_20261128_1125.zip` | V1.3 的 `03` 全量（含 `m4_generate.py`、三份 M4 生成稿与报告、M4 引擎能力） | 回到 V1.3 发布状态 |
| `引擎_V1.4基线_20261128_1152.zip` | V1.4 的 `03` 全量：39 条目、124,265 B（含 `m4_brief_gen.py`、牛顿 fixture、牛顿两稿与报告、static 封面标签） | 回到 V1.4 发布状态 |
| `引擎_V1.5基线_20261128_1215.zip` | V1.5 的 `03` 全量：61 条目、163,503 B（含六份数学 brief、八份数学稿、数学报告、static 反馈修复） | 回到 V1.5 发布状态 |
| `引擎_V1.6基线_20261128_1320.zip` | V1.6 的 `03` 全量：71 条目、189,015 B（含 `m5_motion_build.py`、三份 M5 动画 deck/spec/报告、`motion` 布局与 `anim.teach`） | 回到 V1.6 发布状态 |
| `引擎_V1.7基线_20261128_1410.zip` | V1.7 的 `03` 全量：73 条目、201,918 B（含 AI 代理 v1.1、`ai_config.json`、`启动AI接口.ps1`、动画控制与真实 AI 验收） | 回到 V1.7 发布状态 |
| `引擎_V1.7+studio0.2工作副本_20261128_1608.zip` | v0.3 改动前的 `03` 工作副本：98 条目、248,682 B（studio v0.2 / 切线 sim / 14 模具校验口径） | 回退 v0.3 改动 |
| `引擎_V1.7+studio0.3基线_20261128_1640.zip` | v0.3 的 `03` 全量：98 个文件、835,592 B（zip 104 条目 / 261,886 B；两个 sim 内核、函数包、切线 revision 8） | 回到 studio v0.3 / 引擎 V1.7 状态 |
| `引擎_V1.7+studio0.4基线_20261128_1815.zip` | v0.4 的 `03` 全量：103 个文件、884,857 B（zip 111 条目 / 274,818 B；三内核、二次函数包、模型卡与引擎 / studio 源码） | 回到 studio v0.4 / 引擎 V1.7 状态 |
| `引擎_V1.7+studio0.5基线_20261128_1900.zip` | v0.5 的 `03` 全量：105 个文件、927,964 B（zip 105 条目 / 288,042 B；AI 编译器、代理 v1.2、12/12 最终包、三内核与 studio 源码） | 回到 studio v0.5 / 引擎 V1.7 状态 |
| `引擎_V1.7+studio0.6基线_20261128_1945.zip` | v0.6 的 `03` 全量：117 个文件、2,644,687 B（zip 117 条目 / 741,573 B；标准 PPT 画布、单文件导出、五个案例、13/13 最终包） | 回到 studio v0.6 / 引擎 V1.7 状态 |
| `引擎_V1.7+studio0.9-M9基线_20261128_2157.zip` | v0.9 的 `03` 全量（最终修订）：170 个文件、38,685,400 B（zip 36,140,743 B；编辑 / 历史 / 质量门 / 课件库、4 个 `.xhlesson`、PDF / PPTX、14/14 最终包；含 history 快照，排除运行日志 / `__pycache__`） | 回到 studio v0.9 / M9.2 状态 |
| `引擎_V2.0+M12.0-M12基线_20261129_1440.zip` | V2.0 的 `03` 全量：181 个文件、40,522,592 B（zip 181 条目 / 36,606,955 B；M12 三门长课 IR / 生成器 / 校验器、章节导航与 KPI 结论条、10 案例导出、studio 源码与 history 快照；排除运行日志 / `.err` / `__pycache__` / `*.pyc`） | 回到引擎 V2.0 / M12.0 状态 |
| `引擎_V1.9+M11.0-M11基线_20261129_1222.zip` | V1.9 的 `03` 全量：172 个文件、39,491,025 B（zip 36,341,276 B；M11 课堂六段、六套皮肤、三套版式、平方和实验、七案例导出、studio 源码与 history 快照；排除运行日志 / `.err` / `__pycache__` / `*.pyc`） | 回到引擎 V1.9 / M11.0 状态 |
| `引擎_V1.8+M10.0-M10基线_20261129_1130.zip` | V1.8 的 `03` 全量：172 个文件、38,962,703 B（zip 36,213,769 B；M10 动画语法、勾股面积重排样张、六案例导出、studio 源码与 history 快照；排除运行日志 / `__pycache__`） | 回到引擎 V1.8 / M10.0 状态 |
| `整理删除_20261128_1615.zip` | 33 条目、7.93 MB：M0 旧截图、studio 旧过程图、未引用截图、重复 txt、空 err 与 mock 日志 | 整理时的冗余原件，按需取回 |

这些发布基线包解出来都是**相对 `03` 的文件平铺**（`m2_engine.html` 直接在根，schema 保留 `schema/` 目录），不是带 `03_…` 目录层。V1.2 包内引擎 SHA256 为 `5C9FA41C749FA0EFB1D8B7E7A892A6673591C8BE5AC0EF6799EC2C339FBB49DC`；V1.3 包为 33 条目、105,401 B，包内引擎 SHA256 `81FBC33F724EE061F391C5B77F46AEF24DAE923395923AE42A7CE353182496FD`，zip SHA256 `A66AB51C80F035A4EDB1EE48B5A4E8907322525D767FE723ECF2CCAF63E8412F`；V1.4 包为 39 条目、124,265 B，包内引擎 SHA256 `E4204E528B785BF962785DF00BFA88984EF3B06AF6C1989BDF928C6D8EBC81D2`，zip SHA256 `724CEFB411F0BB22E13E94624A0D75725486942EC61B7DEA0AABFB201ECB3F3C`；V1.5 包为 61 条目、163,503 B，包内引擎 SHA256 `CC90967610FB58B16BB0BC0577CE0FD44336E9D74C2FC4832634D06273ECD723`，zip SHA256 `EDED4BD7857B3F88CEB11C2C918906E1264E1656130E80F2FE50E34CE2EE3CD0`；V1.6 包为 71 条目、189,015 B，包内引擎 SHA256 `760CE42A780E648C6041992006CC8C1C83D4EE474C580E9BD380212A32C21F48`，zip SHA256 `7175E10C7CE78836BF2DB07A1E899F3BE221A10B2A310082FD16EEC17755F9FD`；V1.7 包为 73 条目、201,918 B，包内引擎 SHA256 `731041218A817855428359C9F38F4D1132C1528EB57300C804F3FDF01A550AAF`，zip SHA256 `2BF3991FB7E72F8111E8DCC2343A7EC2FE887C3BC9D6DEEB26241C19208B2D1B`。v0.3 基线包为 98 个文件 / 835,592 B，zip 104 条目 / 261,886 B，包内引擎 SHA256 `A938A19AEF1F38B25AB6820F787E8BB113ADA6B9BBEC70C080C23B5C5D3A38A2`，zip SHA256 `B1A10292378A16FC369866026E76494615CD186BCD0C8F857A338868EE3C1533`。v0.4 基线包为 103 个文件 / 884,857 B，zip 111 条目 / 274,818 B，包内引擎 SHA256 `ABAE5244D7502B1A1F3250A796BF272275841D884FA4FFCB598F51CD04FD24DC`，zip SHA256 `9A5D7DDDA29765B7D14CCDC5845AEAF061696B13ACC89686CC176360245F0AF1`（已排除 `__pycache__` 与运行日志，`zipfile.testzip()` 为 `None`）。v0.5 基线包为 105 个文件 / 927,964 B，zip 105 条目 / 288,042 B，包内引擎 SHA256 `ABAE5244D7502B1A1F3250A796BF272275841D884FA4FFCB598F51CD04FD24DC`（M7 未改引擎），`ai_proxy.py` SHA256 `9BC4C57E145E74E458F4AC662ABF7BE6D741768532E5719B504E2BF92BD157F1`，`studio/ai_compiler.py` SHA256 `6AFD4E6D31D62DB5E20498AC58D523B6214EAE6FE797F8645F412E5967007BBC`，zip SHA256 `B4702309A00DD08C9FC76AA51CE83D1CB2FBC8B6ADF31BFA9D6CEB202C5F1E55`（`testzip()` 为 `None`）。v0.6 基线包为 117 个文件 / 2,644,687 B，zip 117 条目 / 741,573 B，包内引擎 SHA256 `BC01CA55C375B7C729389A211F8BF375860AAF473CA4CBC96E32F6904B69D687`（M8 标准 PPT 改造），zip SHA256 `1A626EF807DFF1777E7F29B974EA450C03DBB2D00BB77828E585332847B761BB`（`testzip()` 为 `None`）。v0.9 基线包为 170 个文件 / 38,685,400 B，zip 170 条目 / 36,140,743 B，zip SHA256 `495A6577FC5EDAE8843EBB1E859B63C433BA401E5331252CBE0CB88E701F2B18`（`testzip()` 为 `None`；含 `.xhlesson`、PDF / PPTX 与 history 快照，排除运行日志 / `__pycache__`）。V1.8 基线包为 172 个文件 / 38,962,703 B，zip 172 条目 / 36,213,769 B，zip SHA256 `7F65BAE234CFC258F2671AA8D0FA774C0242DDDC90D2283B77FC14FFF18C2EAD`（`testzip()` 为 `None`；包内引擎 SHA256 `93F43414AAEC5052614945F26303A1636CACC01F6185B824A3DD5752BD9DCAC9`，勾股样张 SHA256 `80C91613CD94653830462BB9BA4BA5731D3BC6D4479059D06D28BF8C110F4656`）。V1.9 基线包为 172 个文件 / 39,491,025 B，zip 172 条目 / 36,341,276 B，zip SHA256 `406D65F9003088D46B78FF19D5EA045F87AB67CE59B536AE4292BA317BA07789`（`testzip()` 为 `None`；包内引擎 SHA256 `5696BDD6A8D9BC5981C897F4381D1FAD7D26E9120FD430451CAC1BBD6CE5C29B`，六段样张 SHA256 `85EA353E59586919A3C79CA66804B633E8D466C6A5F154F5CC7459EBB0957A16`）。V2.0 基线包为 181 个文件 / 40,522,592 B，zip 181 条目 / 36,606,955 B，zip SHA256 `A5199CE7A8964DA6A9C708C863843A174A5E4F85C34CB34792BC9671E93F911B`（`testzip()` 为 `None`；包内引擎 SHA256 `5A09FD11B3A0C865906F808C4B9B293D77F2BF07DB7B7DA6D0467A5C9ACFF694`，三门长课 IR SHA256 分别为 `A9F44651D6566389B1A9C6BCD82B9B2BF125D5FF615A3FCB726F64B5C5E7481E` / `80CD96BD04D0CAABC5F01E1D682B8456370850F1862ADAD6338BED7E1B32DAB2` / `202DD5B173A5F3DC084D8690E3C40B53AE92B01C8F127A6CCA01B59847439938`）。

回退步骤：

```powershell
# 1) 先看包里有什么，别盲拆
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::OpenRead("...\_备份\引擎_V1.2基线_20261126_2225.zip").Entries |
  ForEach-Object { $_.FullName }

# 2) 解到临时目录核对，再覆盖 03
Expand-Archive -LiteralPath "...\_备份\引擎_V1.2基线_20261126_2225.zip" -DestinationPath "$env:TEMP\xh_restore" -Force
Copy-Item -Path "$env:TEMP\xh_restore\*" -Destination "...\03_引擎实现与数据" -Recurse -Force
```

覆盖前先把当前 03 也打一个包，避免「回退把新东西弄丢」。

## 以后怎么改

- 每轮动代码前，先给 `03` 打一个带日期的 zip（保留迁移前原件 + 最近 8 个版本，即 V1.0 / V1.1 / V1.2 / V1.3 / V1.4 / V1.5 / V1.6 / V1.7，外加 studio v0.3 / v0.4 / v0.5 / v0.6 基线）。
- 改完跑对应 `?selftest=1`（M5 动画用 `?ir=samples/m5/m5_tangent_motion.ir.json&flow=1&fast=1`，`series / newton` 换文件名；M4.1 用 `?ir=m4_newton_full.ir.json&flow=1&fast=1` 或 `m4_newton_full_practice.ir.json`；V1.5 数学稿用 `?ir=samples/math/m4_math_pythagoras.ir.json&flow=1&fast=1`，其余五份换文件名；V1.2 用 `?ir=table_v12.ir.json&selftest=1`，V1.1 用 `?ir=expression_v11.ir.json&selftest=1`，M3 用 `?ir=rich_blocks.ir.json&selftest=1`，六幕用 `?fast=1&selftest=1`），再跑 `python schema\validate_v12.py`、`python schema\validate_v11.py`、`python schema\validate_m3.py`、`python schema\validate_s1_s6.py`，全过才算这一轮结束；studio v0.6 追加 `python studio\validate_contracts.py`、最终包 `...m2_engine.html?ir=studio/lessons/quadratic-demo/lesson.ir.json&flow=1&ppt=1`（必须不带 `at=` 从 S1 起跑，期望 10/10）、导出件 `.../studio/lessons/quadratic-demo/export.html?flow=1`（期望 10/10）、五个案例页与 `case-exports/index.json` 可访问、AI 一次成功 / 修复成功 / 代理离线显式回退三条路径。
- 动画样张改 `actors / timeline / beats` 后必须重跑 `python m5_motion_build.py`，再打开三份 `?at=s2` 看终帧、暂停/恢复、重播、拖进度后恢复与 `?static=1` 的 0/1/6 计数。
- 长课改动后：`python tools\build_m12_long_courses.py` 重生成三门 IR，再 `python schema\validate_m12_long.py`（期望 3/3 PASS）、`python schema\validate_s1_s6.py`（long-course 分支 + 旧六段）；三门 `?selftest=1` 各 5/5、逐页到 `done`；`&static=1` 分别 18 / 17 / 16 个 `.static-sec`；案例页与 3 份 `case-exports/*-long.html` 的 `file://` 自测同步重跑。
- AI 改动后：`python -m py_compile ai_proxy.py`；起代理查 `/health`；打开 S5 看状态条；至少发一轮真实回复，再停代理验一次离线卡；公共匿名通道撞 402/429 时确认页面不吐出上游 JSON。
- studio AI 编译器改动后：`python -m py_compile studio\ai_compiler.py studio\studio_server.py studio\export_html.py studio\export_cases.py`；查 `/api/health` 的 `aiCompiler.promptVersion` 与 `ai.provider / model`；分别测 `auto` 一次成功、`ai` 修复成功、停 8788 后 `ai` 显式回退；最终包重跑 13 项、flow 10/10，并检查 `export.html` 的 1280×720 / 内联 CSS / 内嵌 IR。
- 生成器改动后至少重跑八份数学稿 + 五份旧课程稿：M4.0 三份 + M4.1 牛顿概念 / 练习；`--mode mock` 与 `--mode offline` 的结果要分开写，骨架不冒充课程内容。
- 不再有「同步回发布仓」这一步：GitHub 发布直接从本工作区取文件。

## 启动（工作区独立可跑）

```powershell
cd "C:\Users\saucc\Desktop\星火次时代引擎-项目资料库"
python -m http.server 8767 --bind 127.0.0.1
```

- 交互版：`http://127.0.0.1:8767/03_引擎实现与数据/m2_engine.html`
- M4 概念课：`...m2_engine.html?ir=m4_photosynthesis_concept.ir.json&flow=1&fast=1`
- M4 练习课：`...m2_engine.html?ir=m4_photosynthesis_practice.ir.json&flow=1&fast=1`
- M4.1 牛顿概念课：`...m2_engine.html?ir=m4_newton_full.ir.json&flow=1&fast=1`
- M4.1 牛顿练习课：`...m2_engine.html?ir=m4_newton_full_practice.ir.json&flow=1&fast=1`
- M4 纯主题骨架：`...m2_engine.html?ir=m4_newton_shell.ir.json&flow=1&fast=1`
- V1.5 数学概念课：`...m2_engine.html?ir=samples/math/m4_math_pythagoras.ir.json&flow=1&fast=1`（其余五份换文件名）
- V1.5 数学练习课：`...m2_engine.html?ir=samples/math/m4_math_pythagoras_practice.ir.json&flow=1&fast=1`；二次函数练习同理
- V1.6 教学动画：`...m2_engine.html?ir=samples/m5/m5_tangent_motion.ir.json&at=s2`（`series / newton` 换文件名；结构流加 `&flow=1&fast=1`，三份均 9/9）
- studio v0.4 二次函数：`...m2_engine.html?ir=samples/m5/m5_quadratic_sim.ir.json&at=s2`（a/b/c 三滑块；结构流加 `&flow=1&fast=1` 10/10；static 加 `&static=1` 三图卡）
- studio v0.3 函数图像：`...m2_engine.html?ir=samples/m5/m5_function_sim.ir.json&at=s2`（a/b 双滑块；结构流 10/10；static 三图卡）
- V1.6 动画 static：`...m2_engine.html?ir=samples/m5/m5_tangent_motion.ir.json&static=1`（button 0 / svg 1 / static-sec 6）
- M12 长课：`...m2_engine.html?ir=samples/m12/m12_pythagoras_long.ir.json&at=s1`（勾股 18 页；二次 / 牛顿换文件名，17 / 16 页）；自测加 `&selftest=1`；static 加 `&static=1`；手机视口用 `ppt=0`
- M12 案例页：`.../studio/cases.html`（10 案例；长课卡可打开 / 运行 `ppt=0` / 下载 `.html`）
- V1.7 AI 答疑：`...m2_engine.html?ir=samples/m5/m5_tangent_motion.ir.json&at=s5`；先起代理，状态条应显示公共演示模型 / 已连接
- V1.2 表格样张：`...m2_engine.html?ir=table_v12.ir.json`
- V1.1 样张：`...m2_engine.html?ir=expression_v11.ir.json`
- M3 样张：`...m2_engine.html?ir=rich_blocks.ir.json`
- 自测：M4.1 `...m2_engine.html?ir=m4_newton_full.ir.json&selftest=1`；M4 `...m2_engine.html?ir=m4_photosynthesis_concept.ir.json&selftest=1`；V1.2 `...m2_engine.html?ir=table_v12.ir.json&selftest=1`；V1.1 `...&ir=expression_v11.ir.json&selftest=1`；六幕 `...m2_engine.html?fast=1&selftest=1`
- 静态：`...m2_engine.html?static=1&ir=m4_newton_full.ir.json`
- 帧率：`...m2_engine.html?perf=1`

已实测：m2、`m0_style.css`、`slope_s1_s3.ir.json` 在本目录下均返回 200，引擎不依赖原项目路径。

### 课件生成器 studio v0.9 / M9.2

```powershell
cd "C:\Users\saucc\Desktop\星火次时代引擎-项目资料库\03_引擎实现与数据\studio"
python studio_server.py
# 或运行：启动课件生成器.ps1
```

- 页面：`http://127.0.0.1:8790/03_%E5%BC%95%E6%93%8E%E5%AE%9E%E7%8E%B0%E4%B8%8E%E6%95%B0%E6%8D%AE/studio/index.html`
- 编辑页：`.../studio/editor.html?lessonId=quadratic-demo`；课件库：`.../studio/library.html`；案例页：`.../studio/cases.html`。
- 服务端口默认 `8790`，可用 `STUDIO_PORT` 覆盖；它同时静态服务整个项目根，因此 studio 页和 `m2_engine.html` 在同一域名下。
- 产物：`studio/lessons/<lessonId>/`，包含 `manifest.json / lesson.ir.json / report.json / export.html / teaching.pdf / slides.pptx / cover.png / slides/ / history/ / sources/ / assets/`；二次函数默认 `quadratic-demo`，函数默认 `function-demo`，切线默认 `tangent-demo`。
- 预览固定 1280×720，外层按容器等比缩放；生成后「⇩ 导出 HTML」直接下载 `export.html`，`/api/export` 也支持按 `lessonId` 重新导出。
- 编辑 / 历史：`/api/editor` 返回 77 字段；`/api/edit` 支持 dryRun，`/api/restore` 回滚；坏补丁写盘前被质量门 422 拦下，revision 不变。
- 分发：`/api/export-pdf` 生成 6 页 PDF；`/api/export-pptx` 生成 6 页 16:9 静态放映版；`/api/export-bundle` 生成 `.xhlesson`；课件库支持导入 / 复制 / 删除。
- 左栏「实验内核 / 模型」可切 `geometry.tangent` / `math.function-grapher` / `math.quadratic-grapher`；切换时会清空旧包/蓝图并按模型重新 plan。
- 左栏「编译器」可选 `auto`（AI 优先，失败显式回退）/ `ai`（强制 AI）/ `local`（本地规则）；初始静默 plan 固定 `local`，只有点“生成教学设计”才请求 AI。
- 契约冒烟：`python validate_contracts.py`，期望 `ALL CONTRACT SMOKE PASS`。
- AI 编译器：先起 8788，查 `http://127.0.0.1:8788/health` 与 `http://127.0.0.1:8790/api/health`（`mode=ai-compiler`、`aiCompiler.promptVersion=m7.2`、`keyConfigured`）；`auto` / `ai` 走真实模型，AI 只写六幕内容，结构 / 模具 / S2 参数仍由本地契约锁定；首轮失败修复一次，仍失败返回 `local-fallback` 并显示原因。
- 当前最终包：`quadratic-demo` revision 7，`passed=true`，14/14；`report.warnings=1`（教师复核）；`compiler.mode=ai-proxy`，`aiCompiler` 为 pollinations / openai-fast / 1 次 / 10,421 ms / m7.2；`export.html` 209,598 B，SHA256 `75624AA2…B43BF`；flow 10/10；PDF 6 页 / PPTX 6 页 / `.xhlesson` 4,507,331 B。
- 边界：公共匿名通道会 429，正式连续上课需自有 Key（`XH_AI_KEY` / `ai_config.json` 服务端配置）；M9 已能自动拦截结构错误与部分可判定事实，但 AI 的 S3/S4/S6 事实仍需教师复核；static 的 S5 仍是离线预设问答卡；单文件不嵌 Key；PPTX 是静态放映版，依赖本机 PowerPoint COM。

## AI 代理（工作区内）

```powershell
cd "C:\Users\saucc\Desktop\星火次时代引擎-项目资料库\03_引擎实现与数据"
powershell -ExecutionPolicy Bypass -File .\启动AI接口.ps1
# 或直接：python ai_proxy.py
```

- 默认 `ai_config.json` 走 `pollinations` 公共匿名通道：无 Key、约 45 秒一次，适合演示与单轮验收。
- 有自有 Key 时把 `provider / base / key / model` 改成 `deepseek / openai / custom`，或设 `XH_AI_PROVIDER / XH_AI_BASE / XH_AI_KEY / XH_AI_MODEL` 后重启。
- S5 自动探测 `http://127.0.0.1:8788/health`，**不需要**再在 URL 加 `?ai=proxy`；`?ai=proxy` 仍兼容。
- `GET /health` 返回 `ready / anonymous / mock / provider / model / timeout`；不返回 Key。
- 没有 Key 且公共通道冷却时，页面按设计切离线问答卡，不会假装成功。

## 规矩

1. 只改 `03`，它是唯一源码；`_备份` 只读。
2. 每轮产物、证据、方案三样齐全，缺图不算视觉通过。
3. Key 只放在 `ai_config.json`（不提交公开仓库）或代理进程环境变量里，不进网页、不进文档、不进截图。
4. 交互版是唯一主线；static 只作投影证据；PPTX 不做。










