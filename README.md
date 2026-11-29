# 星火次时代引擎 · 项目资料库

> 整理日期：2026-11-26　｜　最近更新：2026-11-29（引擎 V2.0 / M12.0：勾股 18 页、二次函数 17 页、牛顿第三定律 16 页三门长课 + 章节导航 + 案例页 10 案例；studio v0.9 / M9.2 基线不变；云端部署 V2.1：深色可视化面板 + Docker 镜像加速 / 基础镜像多源回退）　｜　用途：把散在 `文档/新引擎`、`文档/规范`、`共用` 里的有效材料，按「方案 → 规范 → 实现 → 验收 → 资产 → 方法」排成一条能直接读的线。
> **在线展示**：[beeasy-l.github.io/starspark-engine](https://beeasy-l.github.io/starspark-engine/)　｜　**GitHub 仓库**：[Beeasy-L/starspark-engine](https://github.com/Beeasy-L/starspark-engine)
> **云端后端部署**：[06_方法与发布/云端后端部署.md](06_方法与发布/云端后端部署.md)（阿里云 ECS / Docker / 环境变量 / 能力边界）　｜　**Windows 可视化部署**：[云端部署-点我开始.bat](06_方法与发布/云端部署-点我开始.bat)（深色面板，密码只在本机内存）　｜　**命令行回退**：[云端部署-命令行.bat](06_方法与发布/云端部署-命令行.bat)　｜　**Linux 一键脚本**：[deploy_aliyun.sh](06_方法与发布/deploy_aliyun.sh)
> **工作区说明（2026-11-26 起）**：本文件夹是**唯一工作区**，`03_引擎实现与数据` 是唯一源码。原 `星火三部曲\产品\引擎` 已物理删除；回退用 `_备份/` 里的发布基线 zip（迁移前原件 + V1.0 / V1.1 / V1.2 / V1.3 / V1.4 / V1.5 / V1.6 / V1.7 / V1.8 / V1.9 / V2.0 + studio v0.3 / v0.4 / v0.5 / v0.6 / v0.9 基线）、v0.2 工作副本与一个整理归档 zip。详见 `WORKSPACE.md`。

---

## 先读这几份

| 顺序 | 文件 | 为什么先读 |
|---|---|---|
| 0 | `04_验收与证据/引擎-V2.0-M12.0-长课标杆与案例网页验收.md` | **当前引擎**：三门 16–18 页标杆长课、章节导航 `#actBar`、`example/focus`、KPI 结论条、长课 selftest、案例页 10 案例 |
| 0a | `04_验收与证据/引擎-V1.9-M11.0-课堂六段与视觉皮肤验收.md` | 上一版：导入 / 讲解 / 例题 / 实验 / 总结 / 发散六段、六套皮肤、example / recap / challenge、平方和实验内核、第七案例卡 |
| 0b | `04_验收与证据/课件生成器-v0.9-M9可编辑课件与分发验收.md` | **生成器基线**：字段级编辑 / 回滚 / 局部 AI、真实质量门、课件库、.xhlesson / PDF / PPTX 分发、14/14 检查 |
| 1 | `04_验收与证据/课件生成器-v0.6-M8标准PPT与HTML导出验收.md` | 上一版：1280×720 标准 PPT、单文件 HTML 导出、五个典型案例、13 项检查 |
| 2 | `04_验收与证据/课件生成器-v0.5-M7真实AI编译器验收.md` | 再上一版：真实 AI 写六幕内容、本地契约锁结构 / 模具 / S2 参数、一次修复、显式回退、12 项检查 |
| 3 | `04_验收与证据/课件生成器-v0.4-二次函数图像内核验收.md` | v0.4：第三内核「二次函数图像」、三个 sim 内核、三模型生成器、11 项检查 |
| 4 | `04_验收与证据/课件生成器-v0.3-函数图像内核验收.md` | v0.3：第二内核「一次函数图像」、模型卡驱动、11 项检查 |
| 5 | `WORKSPACE.md` | 工作区边界、启动命令、改动后怎么验收与回退 |
| 6 | `04_验收与证据/V1.7AI答疑与动画控制验收报告.md` | M6：S5 真实 AI 链路、自动探测 8788、公共演示通道、动画暂停/恢复/拖进度/变速/拍点/键盘与窄屏单列 |
| 7 | `04_验收与证据/V1.6教学动画引擎验收报告.md` | M5 教学动画：第 14 种布局 `motion`、SVG 时间线、三份动画样张、暂停/恢复/重播、static 与移动端验收 |
| 8 | `04_验收与证据/V1.5初高中数学样张库验收报告.md` | 六个初高中数学课题、八份可讲课稿、static 反馈修复与 9/9 验收结果 |
| 9 | `01_项目介绍与方案/星火次时代交互引擎-项目介绍与迭代方案.md` | 交互主线、OpenMAIC 对标、M2.1→M6 引擎迭代；M7 / M8 / M9 的生成器进展见 `04_验收与证据/课件生成器-v0.5` / `v0.6` / `v0.9` |
| 10 | `02_规范与契约/动画与交互引擎_技术规范_v0.1.md` | 原子四件套、五态、AI 三级等待、static 判据、性能红线 |
| 11 | `04_验收与证据/V1.4课程Brief生成验收报告.md` | M4.1 主题 → brief → 六幕 IR 的三种模式、一次修复、牛顿两稿与 9/9 验收结果 |
| 12 | `04_验收与证据/V1.2表格与答疑记忆验收报告.md` | V1.2 表格版式、13 模具闭环、AI 作答记忆的验收结果 |
| 13 | `04_验收与证据/M3表达力验收报告.md` + `V1.1表达力第二批验收报告.md` | V1.0 / V1.1 的模具与版式验收结果 |

---

## 目录结构

```
星火次时代引擎-项目资料库/          ← 工作区根
├── WORKSPACE.md                    ← 先读：哪些能改、怎么启动、怎么同步
├── README.md                       ← 本索引
├── 01_项目介绍与方案/
│   ├── 星火次时代交互引擎-项目介绍与迭代方案.md   ← 主文档（v1.9，V1.7 AI 答疑与动画控制落地）
│   ├── 更新日志.html / 根目录「星火次时代交互引擎-更新日志.pdf」 ← V1.7 日志
│   └── 评审记录/                                   ← R2 前端落地意见、风险清单、static 可行性、全员汇报
├── 02_规范与契约/
│   ├── 动画与交互引擎_技术规范_v0.1.md
│   ├── R4视觉与交互设计规范.md
│   ├── R4组件状态表.md
│   ├── 星火网页动效规范.md
│   └── 版式补齐规范.md
├── 03_引擎实现与数据/               ← 工作副本，日常都改这里
│   ├── m2_engine.html            ← 唯一入口 V2.0 / M12.0（18 种模具、长课 `long-course` + 章节导航 `#actBar`、example 无图 / focus、KPI insight、motion 新语法 / sim 四内核、六套皮肤、AI 答疑、?flow=1、?ppt=1 标准 1280×720、?selftest=1 长课 / 六段 / motion 三档）
│   ├── m0_style.css              ← 样式基座；M12 增加 `#actBar`、`example-focus`、`xh-kpi-insight`（含 paper / 移动端适配）
│   ├── studio/                    ← 课件生成器 v0.9 / M9.2 基线；M10.0 第六案例，M11.0 第七案例，M12.0 三长课至第十案例（AI 编译器 + 质量门 + 字段编辑 / 历史 + 课件库 + 分发）
│   │   ├── export_html.py        ← 把引擎 CSS / 脚本 / IR 合成单文件 export.html；generator meta 已改 M12.0
│   │   ├── export_cases.py       ← 十个典型案例批量导出 + index.json
│   │   ├── cases.html            ← 十个典型案例介绍页（3 长课 + 7 短案例；打开 / 运行 / 下载）
│   │   └── case-exports/         ← 十个单文件案例（含 `pythagoras-long` / `quadratic-long` / `newton-long`）
│   ├── ai_proxy.py               ← 本地 AI 代理 v1.2：健康检查、公共匿名 / DeepSeek / OpenAI / custom / ollama、maxTokens / temperature、429 冷却提示
│   ├── ai_config.json            ← AI 代理配置（provider / base / key / model / timeout / port）
│   ├── 启动AI接口.ps1            ← 一键启动代理（读取同目录 ai_config.json）
│   ├── m5_motion_build.py        ← V1.6 动画构建器：基础 deck → 替换 S2 为 motion → 三份完整 deck / spec / report；M10.0 勾股样张为直接编写
│   ├── m4_generate.py            ← M4.0 生成器：brief / topic → 六幕 IR，生成即校验
│   ├── m4_brief_gen.py           ← M4.1 brief 生成器：offline / mock / model + 一次修复；mock 支持任意 fixture
│   ├── briefs/math/              ← 六份初高中数学 brief（勾股 / 一次函数 / 切线 / 二次函数 / 等差数列 / 古典概型）
│   ├── samples/math/             ← 六份数学概念稿 + 勾股、二次函数两份练习稿，均 9/9
│   ├── samples/m5/               ← V1.6 三份教学动画 deck + specs；M10.0 面积重排 motion；M11.0 六段课堂 lesson；v0.3 切线 / 一次函数两份 sim；v0.4 二次函数 sim，均 9/9 或 10/10
│   ├── samples/m12/              ← M12.0 三门标杆长课 IR：勾股 18 页 / 二次 17 页 / 牛顿 16 页，`meta.lesson='long-course'`
│   ├── tools/build_m12_long_courses.py ← M12 长课生成器（零依赖，可重复运行；组织 M11 的 pyth / newton motion 资产）
│   ├── schema/validate_m12_long.py     ← 长课结构校验器（15–20 页、6 章节、`act` 齐全、链式 go/onEnd）
│   ├── m4_brief_photosynthesis.json ← 光合作用课程 brief
│   ├── m4_brief_newton.json      ← 牛顿第三定律 brief fixture（mock 回归）
│   ├── m4_photosynthesis_concept.ir.json ← M4 概念课生成稿
│   ├── m4_photosynthesis_practice.ir.json ← M4 练习课生成稿
│   ├── m4_newton_full.ir.json    ← M4.1 牛顿概念课，9/9
│   ├── m4_newton_full_practice.ir.json ← M4.1 牛顿练习课，9/9
│   ├── m4_newton_shell.ir.json   ← M4 纯主题骨架稿
│   ├── rich_blocks.ir.json       ← V1.0 / M3 表达力样张 IR
│   ├── expression_v11.ir.json    ← V1.1 时间轴 / 对照 / 引语样张 IR
│   ├── table_v12.ir.json         ← V1.2 表格样张 IR
│   ├── m1_engine.html            ← M1 证据，冻结
│   ├── m0_prototype.html         ← 最小原型
│   ├── m0_style.css              ← 共享样式与 S4/S5/S6、timeline/compare/quote/table 段
│   ├── slope_s1_s3.ir.json       ← 六幕 IR（含 variant.kind / opener）
│   ├── m0_prototype.ir.json
│   ├── README.md                 ← 引擎入口说明
│   ├── M2_S4-S6视觉规格.md
│   ├── _atom_selfcheck.js        ← 四件套逻辑自证
│   └── schema/                   ← sp-1.0 schema、五个校验器、校验结果
├── 04_验收与证据/
│   ├── 本轮变更报告.md / .pdf
│   ├── 核对A_IR与HTML一致性.md
│   ├── 核对B_拍板项落实与规范偏差.md
│   ├── 核对C_CORS记录与数据吻合性.md
│   ├── M1验收结论 / M1复测结论（修复版、最终版、缺陷8）
│   ├── M2六幕引擎验收报告.md
│   ├── M3表达力验收报告.md         ← V1.0 的 9 模具 / 单老师验收
│   ├── V1.7AI答疑与动画控制验收报告.md ← V1.7 S5 真实 AI / 动画控制 / 降级链路
│   ├── V1.6教学动画引擎验收报告.md ← V1.6 `motion` / `anim.teach` / 三份动画 / 9/9
│   ├── V1.5初高中数学样张库验收报告.md ← V1.5 六个数学课题、八份稿与 static 反馈修复
│   ├── V1.4课程Brief生成验收报告.md ← M4.1 三种模式 / 一次修复 / 牛顿两稿
│   ├── V1.3生成管线验收报告.md     ← M4.0 生成器、三份生成稿、通用 flow 9/9
│   ├── V1.2表格与答疑记忆验收报告.md ← V1.2 的 13 模具 / 表格 / AI 记忆验收
│   ├── V1.1表达力第二批验收报告.md ← V1.1 的 12 模具 / 三新版式验收
│   ├── 验收与测试_逐轮验收机制与测试矩阵.md
│   ├── cors试验记录.md + 原始数据 + 页面截图
│   ├── m0截图（仅 report.json）/ m1截图/ m1截图修复版/ m1截图修复版_最终/ m2截图/
│   ├── m3截图/                    ← V1.0 四幕 + 自测 + static 证据
│   ├── m4截图/                    ← M4 概念/练习/骨架 flow + 六幕 + static 全页
│   ├── m41截图/                   ← M4.1 牛顿概念/练习六幕、flow 9/9、static 全页
│   ├── math截图/                  ← V1.5 六个数学课题 S1/S2/S3/S4/S5/static/练习，共 32 张
│   ├── m5截图/                    ← V1.6 三份动画终帧、static 全页、1280 与移动端
│   ├── m6截图/                    ← V1.7 动画控制、S5 真实 AI 回复与窄屏单列
│   ├── v11截图/                   ← V1.1 时间轴 / 对照 / 引语 / static 证据
│   ├── v12截图/                   ← V1.2 表格 / 自测 / static 证据
│   ├── studio截图/                ← studio v0.1–v0.9 控制台、sim、真实 AI、编辑 / 历史、课件库、分发与 M8 / M9 证据
│   ├── 课件生成器-v0.1骨架验收.md / v0.2-sim内核验收.md / v0.3-函数图像内核验收.md / v0.4-二次函数图像内核验收.md / v0.5-M7真实AI编译器验收.md / v0.6-M8标准PPT与HTML导出验收.md / v0.9-M9可编辑课件与分发验收.md / v0.2–v0.6、v0.9-更新日志.pdf
│   └── README.md                   ← 验收区索引与 2026-11-28 整理记录
├── 05_共用资产/
│   ├── 动画规范/emil-motion/      ← 6 份 SKILL 原文
│   ├── 设计令牌/design-tokens.js
│   ├── 工具/check_html.py
│   ├── 字体/专注Pro子集/           ← 196 个 woff2 + 2 个合并 ttf
│   ├── 音频/                      ← 静场/月夜/雨林 3 条
│   ├── 文本/星月诗笺-30句-致星火PPT.md
│   └── README.md                  ← 资产索引与使用边界
└── 06_方法与发布/
    ├── 项目经验总结.md            ← 跨项目工程方法论（续火花 V5.0）
    ├── 发布检查清单.md
    ├── GitHub_ContentsAPI推送与Pages验证.md
    ├── 星火专注Pro-版本沿革简-致介绍页.md
    └── R4参考清单_视觉与交互.md
```

---

## 怎么用

### 读方案
先读主文档，再按需跳到 `02_规范与契约`。主文档里的「现状盘点」「缺口」「迭代方案」三节是决策依据，不需要通读所有验收细节。

### 跑引擎（工作区独立可跑）
```powershell
cd "C:\Users\saucc\Desktop\星火次时代引擎-项目资料库"
python -m http.server 8767 --bind 127.0.0.1
```
- 交互版：`http://127.0.0.1:8767/03_引擎实现与数据/m2_engine.html`
- 自动自测：`...m2_engine.html?fast=1&selftest=1`（按 `meta.lesson` 分派：长课走 `runFlowTest`，六段走 `six-act`，旧坡度课走原 24 项）
- 标准 PPT 画布：`...m2_engine.html?ppt=1&ir=studio/lessons/quadratic-demo/lesson.ir.json`（固定 1280×720、16:9；`?ppt=0` 退出）
- M12 长课（勾股 18 页）：`...m2_engine.html?ir=samples/m12/m12_pythagoras_long.ir.json&at=s1`；`quadratic` / `newton` 换文件名（17 / 16 页）
- M12 长课自测：`...m2_engine.html?ir=samples/m12/m12_pythagoras_long.ir.json&selftest=1`（5/5，18/18 页）；`&static=1` 出 18 个 `.static-sec`
- 通用六幕自测：`...m2_engine.html?flow=1&fast=1&ir=<任意六幕 IR>`（不依赖坡度内容，10 项，含 S2 控件检查）
- 静态投影：`...m2_engine.html?static=1&ir=table_v12.ir.json`
- 直达某幕：`?at=s2|s3|s4|s5|s6`
- 帧率/合帧：`?perf=1`
- V1.0 / M3 样张：`...m2_engine.html?ir=rich_blocks.ir.json`（`&selftest=1` 跑 11 项）
- V1.1 样张：`...m2_engine.html?ir=expression_v11.ir.json`（`&selftest=1` 跑 10 项；`&at=s2|s3|s4` 逐幕）
- V1.2 样张：`...m2_engine.html?ir=table_v12.ir.json`（`&selftest=1` 跑 8 项；`&at=s2` 直达表格）
- M4 概念课：`...m2_engine.html?ir=m4_photosynthesis_concept.ir.json&flow=1&fast=1`（9 项）
- M4 练习课：`...m2_engine.html?ir=m4_photosynthesis_practice.ir.json&flow=1&fast=1`（9 项）
- M4 纯主题骨架：`...m2_engine.html?ir=m4_newton_shell.ir.json&flow=1&fast=1`（9 项；内容为通用骨架）
- M4.1 牛顿概念课：`...m2_engine.html?ir=m4_newton_full.ir.json&flow=1&fast=1`（9 项）
- M4.1 牛顿练习课：`...m2_engine.html?ir=m4_newton_full_practice.ir.json&flow=1&fast=1`（9 项）
- V1.5 数学样张库：`...m2_engine.html?ir=samples/math/m4_math_pythagoras.ir.json&flow=1&fast=1`；把文件名换成 `m4_math_linear_function / m4_math_tangent / m4_math_quadratic_extrema / m4_math_arithmetic_series / m4_math_probability` 跑另外五份
- V1.5 数学练习课：`...m2_engine.html?ir=samples/math/m4_math_pythagoras_practice.ir.json&flow=1&fast=1`；`m4_math_quadratic_extrema_practice.ir.json` 同理
- V1.6 教学动画（切线）：`...m2_engine.html?ir=samples/m5/m5_tangent_motion.ir.json&at=s2`；`series` / `newton` 换文件名即可
- studio v0.3 函数图像 sim：`...m2_engine.html?ir=samples/m5/m5_function_sim.ir.json&at=s2`；static 三图卡加 `&static=1`
- studio v0.4 二次函数 sim：`...m2_engine.html?ir=samples/m5/m5_quadratic_sim.ir.json&at=s2`；static 三图卡加 `&static=1`
- V1.6 动画结构流：`...m2_engine.html?ir=samples/m5/m5_tangent_motion.ir.json&flow=1&fast=1`（三份均 9/9）
- V1.6 动画 static：`...m2_engine.html?ir=samples/m5/m5_tangent_motion.ir.json&static=1`（button 0 / svg 1 / static-sec 6）
- V1.7 AI 答疑：`...m2_engine.html?ir=samples/m5/m5_tangent_motion.ir.json&at=s5`；先起代理，状态条应显示“公共演示模型”或“已连接”。
- AI：先运行 `03_引擎实现与数据/启动AI接口.ps1`（或 `python ai_proxy.py`），S5 会自动探测 8788，不再需要 `?ai=proxy`；`?ai=demo|fail` 可模拟超时。公共匿名通道约 45 秒一次，连续多轮请改 `ai_config.json` 的 provider / key / model。

`file://` 直接双击会因 `fetch('slope_s1_s3.ir.json')` 被浏览器拦截，必须走 http。

### 跑课件生成器（studio v0.9 / M9.2 基线；M10.0 动画案例）
```powershell
cd "C:\Users\saucc\Desktop\星火次时代引擎-项目资料库\03_引擎实现与数据\studio"
python studio_server.py
# 或双击 / 运行：启动课件生成器.ps1
```
- 先起 AI 代理：`cd ..` 后 `python ai_proxy.py`（或运行 `启动AI接口.ps1`）；8788 就绪后 `/api/health` 的 `mode` 才会是 `ai-compiler`。
- 打开：`http://127.0.0.1:8790/03_%E5%BC%95%E6%93%8E%E5%AE%9E%E7%8E%B0%E4%B8%8E%E6%95%B0%E6%8D%AE/studio/index.html`；二次函数内核可加 `?model=math.quadratic-grapher` 直达。
- 左栏输入课题 / 年级 / 教学目标 / 想法 / 资料，并在「实验内核 / 模型」里选 `geometry.tangent` / `math.function-grapher` / `math.quadratic-grapher`；在「编译器」里选 `auto` / `ai` / `local`，再点“生成教学设计”。
- `auto` 与 `ai` 会调真实模型：AI 只写六幕内容，结构 / 模具 / S2 参数仍由本地契约决定；失败会在顶部显示“AI 回退本地”，并把 `fallbackReason` 写进报告，不假装成功。
- 预览框固定 1280×720，再按容器等比缩放；`?ppt=1` 是同一套标准 PPT 画布，`ResizeObserver` 与窗口 `resize` 都会重算缩放。
- 生成后点「⇩ 导出 HTML」直接下载单文件；`/api/export` 也支持按 `lessonId` 重新导出。导出件内联 CSS / 脚本 / IR，不依赖 8790 或 8767，可 `file://` 打开。
- 二次函数模型默认标题为「二次函数 y=ax²+bx+c：a、b、c 怎么改变抛物线」，S2 是 a/b/c 三滑块 + 网格开关 + 三预设；函数仍是 a/b 双滑块，切线仍是 d/r 双滑块。
- **编辑课件**：打开 `studio/editor.html?lessonId=quadratic-demo`；77 个字段白名单、diff、保存 / 预演 / 撤销、历史回滚、局部 AI 改写。坏补丁会在写盘前被质量门 422 拦下，revision 不变。
- **课件库**：打开 `studio/library.html`；4 个课件统一显示 HTML / PDF / PPTX / .xhlesson，支持搜索、编辑、预览、下载、复制、删除、导入。`.xhlesson` 导入会校验路径穿越 / 大小 / 条目数 / 质量门，id 冲突自动加后缀。
- **分发**：`/api/export-pdf` 生成 6 页 PDF 讲义；`/api/export-pptx` 生成 6 页 16:9 静态放映版（每幕截图 + 备注，依赖本机 PowerPoint COM）；`/api/export-bundle` 生成 `.xhlesson`。
- 修改补丁不再只支持“改标题”：M9 的 `/api/edit` 支持 77 个字段路径；AI 局部改写走 `/api/patch-ai`，可先 dryRun / apply=false 审阅。
- 三张契约冒烟：`python validate_contracts.py`，期望 `ALL CONTRACT SMOKE PASS`。
- 目录：`studio/content_guard.py` 质量门；`studio/edit_patch.py` 字段 / 历史；`studio/lesson_archive.py` 课件库 / 归档；`studio/studio_export.py` PDF / PPTX；`studio/export_html.py` 单文件导出；`studio/cases.html` 案例页；`studio/editor.html` 编辑页；`studio/library.html` 课件库。
- 当前最终包：`studio/lessons/quadratic-demo/` revision 7，`passed=true`，14/14 检查，flow 10/10；`export.html` 209,598 B，SHA256 `75624AA2…B43BF`；PDF 6 页 / 1,134,595 B；PPTX 6 页 / 1,622,267 B；`.xhlesson` 4,507,331 B。
- 案例页：`.../studio/cases.html`，十个案例（二次函数 AI / 切线 / 一次函数 / 勾股 / 牛顿动画 / 勾股面积重排 / 课堂六段 + 勾股 18 页 / 二次 17 页 / 牛顿 16 页三门标杆长课）；M12.0 新增“LONG COURSE / 15–20 PAGES”分区、3 张全宽长课卡与 3×2 关键页拼图，已改 M12.0 文案并保留课件库入口。

### 跑 M4 生成器（brief / topic → 六幕 IR）
```powershell
cd "C:\Users\saucc\Desktop\星火次时代引擎-项目资料库\03_引擎实现与数据"
# 有 brief：生成概念课 / 练习课
python m4_generate.py --brief m4_brief_photosynthesis.json --variant concept --out m4_photosynthesis_concept.ir.json --report schema\m4_photosynthesis_concept_results.json
python m4_generate.py --brief m4_brief_photosynthesis.json --variant practice --out m4_photosynthesis_practice.ir.json --report schema\m4_photosynthesis_practice_results.json
# 只有主题：输出通用骨架稿，不假装是完整学科内容
python m4_generate.py --topic "牛顿第三定律" --subject physics --variant concept --out m4_newton_shell.ir.json --report schema\m4_newton_shell_results.json
```
生成器在写文件前调用 `validate_s1_s6`；不通过不落盘。

### 跑 M4.1 brief 生成器（主题 / 笔记 → brief → 六幕 IR）
```powershell
cd "C:\Users\saucc\Desktop\星火次时代引擎-项目资料库\03_引擎实现与数据"

# 固定回归：mock 读 fixture
python m4_brief_gen.py --topic "牛顿第三定律" --mode mock `
  --out m4_brief_newton.json --deck-out m4_newton_full.ir.json `
  --report schema\m4_brief_newton_results.json

# 练习稿
python m4_generate.py --brief m4_brief_newton.json --variant practice `
  --out m4_newton_full_practice.ir.json `
  --report schema\m4_newton_full_practice_results.json

# V1.5 数学样张：任意人工 brief 走 mock fixture
python m4_brief_gen.py --topic "勾股定理" --mode mock `
  --fixture briefs\math\m4_math_pythagoras.json `
  --out briefs\math\m4_math_pythagoras.json `
  --deck-out samples\math\m4_math_pythagoras.ir.json `
  --report schema\math_m4_math_pythagoras_results.json --variant concept

# 真实模型：先起 ai_proxy.py 并设置 Key
python m4_brief_gen.py --topic "牛顿第三定律" --subject physics --mode model `
  --endpoint "http://127.0.0.1:8788/api/chat" --notes-file "笔记.md" --repair 1
```

- `--mode offline` 只出通用骨架（`RESULT SKELETON`），不是学科内容；
- 模型 brief 先过 `validate_brief`，不合格可 `--repair 1` 再请求一次，仍不合格不写盘；
- 生成的 deck 仍先过 `validate_s1_s6`，两段都通过才落盘；
- 真实模型当前未联调，验证据实见 `04_验收与证据/V1.4课程Brief生成验收报告.md`。

### 跑校验
```powershell
cd "C:\Users\saucc\Desktop\星火次时代引擎-项目资料库\03_引擎实现与数据"
python schema\validate_v12.py
python schema\validate_v11.py
python schema\validate_m3.py
python schema\validate_s1_s6.py
```
期望：V1.2 合法、5/5 反例被拦截；V1.1 合法、4/4；M3 合法、5/5；六幕合法、6/6。M4 三份生成稿与 M4.1 牛顿两稿分别由生成器的 `--report` 给出 PASS。

### 查证据
- 想知道某个缺陷怎么修的：`04_验收与证据/核对A/B/C`
- 想看当前生成器 v0.9 的编辑器 / 课件库 / 分发与 flow：`04_验收与证据/studio截图/`（`m9_*`、`m8_*`、`quadratic_ai_*`、`studio_v05_*`）
- 想看 M12 三门长课与案例页：`04_验收与证据/studio截图/`（`m12_*` 27 张 + `m12长课逐页/` 51 张；含 18/17/16 页全览、static、移动端、旧课回归）
- 想看六幕长什么样：`04_验收与证据/m2截图/`
- 想看 V1.0 的 9 模具：`04_验收与证据/m3截图/`
- 想看 M4 的生成稿与 9/9：`04_验收与证据/m4截图/`
- 想看 M4.1 牛顿两稿、static 与 flow：`04_验收与证据/m41截图/`
- 想看 V1.5 的六个数学课题、static 与练习：`04_验收与证据/math截图/`
- 想看 V1.6 的三份教学动画、static、1280 与移动端：`04_验收与证据/m5截图/`
- 想看 V1.7 的动画控制与 S5 真实 AI 回复：`04_验收与证据/m6截图/`
- 想看 V1.1 的时间轴 / 对照 / 引语：`04_验收与证据/v11截图/`
- 想看 V1.2 的表格：`04_验收与证据/v12截图/`
- 想知道每轮的验收口径：`验收与测试_逐轮验收机制与测试矩阵.md`

---

## 本次整理的取舍

- **2026-11-28 清理**：归档 33 个候选文件（7.93 MB）到 `_备份/整理删除_20261128_1615.zip`，实际移除其中 31 个冗余文件（8.06 MB）；保留所有被报告引用的截图。清理当时 `04_验收与证据` 从 192 个文件 / 44.51 MB 降到 164 个文件 / 36.46 MB，PNG 从 154 张降到 130 张。
- **2026-11-28 v0.3 追加**：新增 v0.3 验收报告、更新日志 HTML/PDF 与 13 张函数/切线/studio 截图后，全库为 **528 个文件 / 86.60 MB**；`04_验收与证据` 为 **180 个文件 / 40.69 MB**，PNG **143 张**；`_备份/引擎_V1.7+studio0.3基线_20261128_1640.zip` 为 261,886 B（98 个文件 / 835,592 B，104 条目）。
- **2026-11-28 v0.4 追加**：新增二次函数样张 / 模型卡 / 生成包、v0.4 验收报告、更新日志 HTML/PDF 与 8 张二次函数 / studio 截图后，全库为 **547 个文件 / 约 89.9 MB**；`04_验收与证据` 为 **191 个文件 / 约 43.7 MB**，PNG **151 张**；`_备份/引擎_V1.7+studio0.4基线_20261128_1815.zip` 为 274,818 B（103 个文件 / 884,857 B，111 条目，SHA256 `9A5D7DDD…F0AF1`）。
- **2026-11-28 v0.5 追加**：新增 `studio/ai_compiler.py`、v0.5 验收报告、更新日志 HTML/PDF 与 13 张 AI / 回退 / static 截图后，全库为 **566 个文件 / 98,599,872 B（约 94.03 MB）**；`04_验收与证据` 为 **207 个文件 / 49,785,414 B（约 47.48 MB）**，PNG **164 张**；`studio截图/` 共 **46 个文件 / 12,528,047 B**；`_备份/引擎_V1.7+studio0.5基线_20261128_1900.zip` 为 **105 个文件 / 927,964 B**（zip 105 条目 / 288,042 B，SHA256 `B4702309…1E55`；包内引擎 SHA256 `ABAE5244…24DC`，`testzip()` 为 `None`）。
- **2026-11-28 v0.6 追加**：新增标准 PPT 画布、`export_html.py` / `export_cases.py` / `cases.html` / 五个案例导出、v0.6 验收报告、更新日志 HTML/PDF 与 14 张 M8 截图后，全库为 **596 个文件 / 107,147,001 B（约 102.18 MB）**；`04_验收与证据` 为 **224 个文件 / 55,860,986 B（约 53.27 MB）**，PNG **178 张**；`studio截图/` 共 **60 个文件 / 17,760,857 B**；`_备份/引擎_V1.7+studio0.6基线_20261128_1945.zip` 为 **117 个文件 / 2,644,687 B**（zip 117 条目 / 741,573 B，SHA256 `1A626EF8…61BB`，`testzip()` 为 `None`）。
- **2026-11-28 v0.9 追加**：新增编辑 / 历史 / 质量门 / 课件库 / `.xhlesson` / PDF / PPTX、v0.9 验收报告、更新日志 HTML/PDF 与 12 张 M9 截图后，全库（含 `_备份` 与 `_回收站`）为 **808 个文件 / 289,994,736 B（约 276.56 MB）**；`04_验收与证据` 为 **239 个文件 / 60,876,062 B（约 58.06 MB）**，PNG **259 张**；`studio截图/` 共 **72 个文件 / 21,962,396 B**；`_备份/引擎_V1.7+studio0.9-M9基线_20261128_2157.zip` 为 **170 个文件 / 38,685,400 B**（zip 170 条目 / 36,140,743 B，SHA256 `495A6577…2B18`，`testzip()` 为 `None`）。
- **2026-11-29 V1.8 / M10.0 追加**：新增勾股面积重排 motion 样张、第六案例导出、M10 验收报告 / 更新日志 HTML+PDF、8 张 M10 截图与 V1.8 基线后，全库（含 `_备份` 与 `_回收站`）为 **822 个文件 / 331,588,189 B（约 316.23 MB）**；`04_验收与证据` 为 **250 个文件 / 65,975,935 B（约 62.92 MB）**，PNG **197 张**；`studio截图/` 共 **80 个文件 / 26,148,415 B**；`_备份/引擎_V1.8+M10.0-M10基线_20261129_1130.zip` 为 **172 个文件 / 38,962,703 B**（zip 172 条目 / 36,213,769 B，SHA256 `7F65BAE2…2EAD`，`testzip()` 为 `None`）。
- **2026-11-29 V1.9 / M11.0 追加**：新增六段样张、第七案例导出、M11 验收报告 / 更新日志 HTML+PDF、14 张 M11 截图与 V1.9 基线后，全库（含 `_备份` 与 `_回收站`）为 **842 个文件 / 377,549,413 B（约 360.06 MB）**；`04_验收与证据` 为 **267 个文件 / 75,065,344 B（约 71.59 MB）**，PNG **211 张**；`studio截图/` 共 **94 个文件 / 34,519,803 B**；`_备份/引擎_V1.9+M11.0-M11基线_20261129_1222.zip` 为 **172 个文件 / 39,491,025 B**（zip 172 条目 / 36,341,276 B，SHA256 `406D65F9…7789`，`testzip()` 为 `None`）。
- **2026-11-29 V2.0 / M12.0 追加**：新增三门长课 IR、生成器 / 校验器、M12 验收报告 / 更新日志 HTML+PDF、51 张逐页图 + 27 个 `m12*` 证据文件与 V2.0 基线后，全库（含 `_备份` 与 `_回收站`）为 **933 个文件 / 约 453.1 MB**；`04_验收与证据` 为 **348 个文件 / 约 113.0 MB**，PNG **289 张**；`studio截图/` 共 **172 个文件 / 约 71.8 MB**；`_备份/引擎_V2.0+M12.0-M12基线_20261129_1440.zip` 为 **181 个文件 / 40,522,592 B**（zip 181 条目 / 36,606,955 B，SHA256 `A5199CE7…F911B`，`testzip()` 为 `None`）。
- **收进来的**：规范、方案、评审、验收结论、可复现截图、引擎源码快照、schema 与校验器、共用字体/音频/令牌/工具、跨项目方法论。
- **没进的**：`_diag.py` 等一次性排查脚本、`__pycache__`、临时 DOM dump、`.bak` 备份、`本轮变更报告.pdf` 之外的重复 PDF。它们不承担决策或复现价值。
- **字体与音频是整包复制**，所以 `05_共用资产` 约 30 MB；如果只想轻量带走，可只留 `设计令牌` 与 `动画规范`。

---

## 十个容易踩的坑

1. **m2 的 S4 判语靠目标映射**：k=0 卡片只有 canvas，没有独立 id，`focus.highlight` 走 `V.targets` 才能找到它；改渲染器时别把这个映射删了。
2. **static 判据是数 DOM**：`button`、`input[type=range]` 与 `#stage` 都必须为 0，不是「看起来不像按钮」。
3. **headless 截不到终态**：`--screenshot` 截的是动画早期帧，必须带 `?fast=1`；且每次要用独立 `--user-data-dir`。
4. **M4 的答疑页不能写 `layout:'chat'`**：校验器只认 `layout:'two_col'` + `variant.kind:'chat'`；直接写 `chat` 会被 `validate_s1_s6` 拒绝。
5. **static 收束语不要写死 k/b**：通用课件通过 `variant.staticSummary` 的 `{1}` / `{2}` 占位符取填空答案；旧 M2 样张没这个字段时才回落到「k 管 / b 管」。
6. **static 判断页反馈别用题干关键词**：`feedbackTextOf()` 曾用 `/对|正确|越陡/` 扫第一句，题干含「正确」就会把问题当反馈；V1.5 改为优先取 `target='s3-feedback'` 的原子，兜底再排除 `？` / `?`。
7. **SVG 动画不要写不存在的 CSS token**：`var(--teal)` 在 `m0_style.css` / `m2_engine.html` 里没有定义，会让箭头/配对线变黑；V1.6 的 `motion` 直接写 `#6FD3C7`。
8. **motion 舞台必须 `flex:none` + `aspect-ratio`**：在 flex 列里允许收缩会把 16:9 压成扁条；移动端要让 `xh-stage` 高度随内容，同时把 `container-type` 从 `size` 改 `inline-size`，否则 `aspect-ratio:auto` 时高度归零。
9. **headless `--virtual-time-budget` 不能验收普通 rAF 动画**：它会让 4.5s 动画 6s 只走 1.78%；结构流用 `?flow=1&fast=1`，真实播放/暂停/重播要用 Browser Use 或真实浏览器。
10. **AI 编译器不要让模型碰结构**：m7.2 只让 AI 写 S1–S6 展示内容，`sim` 的 `kernel` / `params` 由本地模板与模型卡锁定；提示词必须单行压缩（公共通道 700 tokens 会把缩进 JSON 截断），首轮失败只修复一次，仍失败显式回退 `local-fallback` 并把 `fallbackReason` 写进报告。







