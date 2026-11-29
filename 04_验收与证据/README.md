# 04_验收与证据

这里按“当前版本 → 历史版本 → 专项核对 → 截图”的顺序阅读。报告只看结论与复现路径，截图按版本归档。

## 当前优先读

| 文件 | 内容 |
|---|---|
| `引擎-V2.0-M12.0-长课标杆与案例网页验收.md` | **当前引擎**：勾股 18 页 / 二次 17 页 / 牛顿 16 页三门标杆长课、章节导航 `#actBar`、`example` 无图 / `focus`、KPI 结论条、长课 selftest、案例页 10 案例 |
| `引擎-v2.0-更新日志.pdf` | V2.0 / M12.0 更新日志（A4 一页，红棕 14pt 版本标题；V2.0 → V1.9 → V1.8 → V0.9 → V0.6 新到旧） |
| `引擎-V1.9-M11.0-课堂六段与视觉皮肤验收.md` | 上一版：导入 / 讲解 / 例题 / 实验 / 总结 / 发散六段、六套皮肤、`example / recap / challenge`、平方和实验内核、第七案例卡 |
| `引擎-v1.9-更新日志.pdf` | V1.9 / M11.0 更新日志（A4 一页，红棕 14pt 版本标题；V1.9 → V1.8 → V0.9 → V0.6 → V0.5 新到旧） |
| `引擎-v1.8-更新日志.pdf` | 上一版 V1.8 / M10.0 更新日志（A4 一页，892,900 B） |
| `课件生成器-v0.9-M9可编辑课件与分发验收.md` | **生成器基线**：字段级编辑 / 回滚 / 局部 AI、真实质量门、课件库、`.xhlesson` / PDF / PPTX 分发、14/14 检查、10/10 flow |
| `课件生成器-v0.9-更新日志.pdf` | studio v0.9 更新日志（A4 一页，红棕 14pt 版本标题；本页只记 M9 增量，v0.1–v0.6 见上一版） |
| `课件生成器-v0.6-M8标准PPT与HTML导出验收.md` | 上一版：1280×720 标准 PPT、单文件 HTML 导出、五个典型案例、13 项检查、10/10 flow |
| `课件生成器-v0.5-M7真实AI编译器验收.md` | 上一版：真实 AI 写六幕内容、本地契约锁结构 / 模具 / S2 参数、一次修复、显式回退、12 项检查、10/10 flow |
| `课件生成器-v0.5-更新日志.pdf` | studio v0.5 更新日志（A4 一页，红棕 14pt 版本标题；v0.5 → v0.1 新到旧） |
| `课件生成器-v0.4-二次函数图像内核验收.md` | studio v0.4：第三内核「二次函数图像」、a/b/c 三滑块、static 三图卡、三模型回归、11 项检查、10/10 flow |
| `课件生成器-v0.4-更新日志.pdf` | studio v0.4 更新日志（A4，一页，红棕 14pt 版本标题；v0.4 → v0.1 新到旧） |
| `课件生成器-v0.3-函数图像内核验收.md` | studio v0.3：第二内核「一次函数图像」、a/b 滑块、static 三图卡、切线回归、11 项检查 |
| `课件生成器-v0.3-更新日志.pdf` | studio v0.3 更新日志（A4，一页，红棕 14pt 版本标题） |
| `课件生成器-v0.2-sim内核验收.md` | studio v0.2：切线 S2 `sim` 可操作实验、模型卡驱动、11 项检查 |
| `课件生成器-v0.2-更新日志.pdf` | studio v0.2 更新日志（A4，一页） |
| `课件生成器-v0.1骨架验收.md` | studio v0.1：三栏控制台、三张契约、首轮生成包 |
| `课件生成器-前端壳审计.md` | 生成器前端壳的边界与风险审计 |

studio 截图集中在 `studio截图/`：v0.2 保留 `sim_s2_desktop_v4.png`、`sim_s2_tangent_mobile_v2.png`、`sim_static.png`、`sim_static_mobile.png`、`sim_flow_pass.png`、`sim_params_demo.png`、`studio_v02_desktop_final.png`、`studio_v02_preview_mobile.png`、`studio_v02_models.png`；v0.3 新增 `function_s2_desktop_1440.png`、`function_s2_mobile.png`、`function_s2_fall_mobile.png`、`function_s2_edge_mobile.png`、`function_static_desktop.png`、`function_static_mobile.png`、`function_flow_pass.png`、`tangent_s2_new_engine_mobile.png`、`tangent_flow_pass_v03.png`、`studio_v03_desktop.png`、`studio_v03_function_desktop.png`、`studio_v03_function_mobile.png`、`studio_v03_tangent_mobile.png`；v0.4 新增 `quadratic_s2_desktop_1440.png`、`quadratic_s2_mobile.png`、`quadratic_s2_fall_mobile.png`、`quadratic_static_desktop.png`、`quadratic_static_mobile.png`、`quadratic_flow_pass.png`、`studio_v04_quadratic_desktop.png`、`studio_v04_quadratic_mobile.png`；v0.5 新增 `studio_v05_desktop.png`、`studio_v05_ai_plan_mobile.png`、`studio_v05_ai_package_mobile.png`、`studio_v05_fallback_mobile.png`、`quadratic_ai_s1_mobile.png`、`quadratic_ai_s2_mobile.png`、`quadratic_ai_s2_desktop_1440.png`、`quadratic_ai_s3_mobile.png`、`quadratic_ai_s4_mobile.png`、`quadratic_ai_s5_mobile.png`、`quadratic_ai_s6_final_mobile.png`、`quadratic_ai_static_desktop.png`、`quadratic_ai_flow_pass.png`；v0.6 新增 `m8_studio_mobile_first.png`、`m8_studio_mobile_preview.png`、`m8_studio_desktop_1440.png`、`m8_studio_desktop_1440_v2.png`、`m8_ppt_1280x720.png`、`m8_export_quadratic_1280.png`、`m8_export_file_s2.png`、`m8_export_newton_1280.png`、`m8_quadratic_ai_s2_desktop_1440.png`、`m8_cases_desktop_1440.png`、`m8_cases_mobile_600.png`、`m8_cases_desktop_full.png`、`m8_flow_pass_mobile.png`、`m8_update_log_pdf_page1.png`；v0.9 新增 `m9_editor_desktop_1440.png`、`m9_editor_mobile_600.png`、`m9_library_desktop_1440.png`、`m9_library_mobile_600.png`、`m9_cases_desktop_1440.png`、`m9_cases_full_1440.png`、`m9_quadratic_s2_1440.png`、`m9_pdf_page1.png`、`m9_pptx_slide2.png`、`m9_flow_final.png`、`m9_update_log_pdf_page1.png`；M10.0 新增 `m10_pythagoras_s2.png`、`m10_pythagoras_s2_mobile.png`、`m10_export_s2.png`、`m10_cases_desktop_1440.png`、`m10_cases_full_1440.png`、`m10_cases_mobile_600.png`、`m10_motion_selftest.png`、`m10_update_log_pdf_page1.png`；M11.0 新增 `m11_lesson_s1..s6.png`、`m11_lesson_contact.png`、`m11_lesson_static.png`、`m11_cases_desktop_1440.png`、`m11_cases_full_1440.png`、`m11_cases_mobile_600.png`、`m11_export_s3.png`、`m11_export_s4.png`；M12.0 新增 `m12长课逐页/` 51 张（勾股 S01–18 / 二次 S01–17 / 牛顿 S01–16）、`m12_pythagoras_contact.png`、`m12_quadratic_contact.png`、`m12_newton_contact.png`、`m12_pythagoras_pages.png`、`m12_quadratic_pages.png`、`m12_newton_pages.png`、`m12_static_pythagoras_full.png`、`m12_flow_*.png`、`m12_export_pythagoras_done.png`、`m12_cases_*.png`、`m12_mobile_*.png`、`m12_old_lesson_s3/s6.png`、`m12_update_log_pdf_page1.png`，共 27 个 `m12*` 文件 + 51 张逐页。

## 历史版本

| 版本 | 报告 | 截图目录 |
|---|---|---|
| V2.0 / M12.0 | `引擎-V2.0-M12.0-长课标杆与案例网页验收.md` | `studio截图/`（27 个 `m12*` + `m12长课逐页/` 51 张） |
| V1.9 / M11.0 | `引擎-V1.9-M11.0-课堂六段与视觉皮肤验收.md` | `studio截图/`（M11 14 张） |
| V1.8 / M10.0 | `引擎-V1.8-M10.0-教学动画语法与勾股面积重排验收.md` | `studio截图/`（M10 8 张） |
| V1.7 / M6 | `V1.7AI答疑与动画控制验收报告.md` | `m6截图/`（3 张） |
| V1.6 / M5 | `V1.6教学动画引擎验收报告.md` | `m5截图/`（8 张） |
| V1.5 | `V1.5初高中数学样张库验收报告.md` | `math截图/`（32 张 + README） |
| V1.4 / M4.1 | `V1.4课程Brief生成验收报告.md` | `m41截图/`（9 张） |
| V1.3 / M4 | `V1.3生成管线验收报告.md` | `m4截图/`（11 张） |
| V1.2 | `V1.2表格与答疑记忆验收报告.md` | `v12截图/`（3 张） |
| V1.1 | `V1.1表达力第二批验收报告.md` | `v11截图/`（5 张） |
| V1.0 / M3 | `M3表达力验收报告.md` | `m3截图/`（7 张） |
| M2 | `M2六幕引擎验收报告.md` | `m2截图/`（7 张） |
| M1 | `M1验收结论_截图与缺陷.md` 等 4 份 | `m1截图/`、`m1截图修复版/`、`m1截图修复版_最终/` |
| M0 | `m0截图/report.json`（原始数据） | 旧图已归档，目录只保留 report.json |

## 专项核对

- `核对A_IR与HTML一致性.md`
- `核对B_拍板项落实与规范偏差.md`
- `核对C_CORS记录与数据吻合性.md`
- `cors试验记录.md` + 2 张页面图 + 2 份原始数据
- `验收与测试_逐轮验收机制与测试矩阵.md`
- `本轮变更报告.md / .pdf`

## 2026-11-28 整理记录

- 归档并移除了 **31 个冗余文件、8.06 MB**：M0 旧过程截图、studio 旧版过程图（v1/v2/v3、旧 mobile、旧 v0.2 desktop）、M1 单张未引用图、M6 局部图、重复 `.txt` 报告、空 `.err` 与 mock 日志。
- 原件压在 `_备份/整理删除_20261128_1615.zip`（33 条目，7.93 MB），需要回看旧图时从这里取。
- **所有被报告明确引用的截图都保留在原地**；清理后 `04` 为 164 个文件 / 36.46 MB，PNG 从 154 张降到 130 张。
- 仍在使用中的 `ai_proxy.err`、`studio_server.err` 没有强删，避免影响正在运行的服务。
- **v0.3 追加后**：新增 v0.3 报告、更新日志 HTML/PDF 与 13 张函数/切线/studio 截图，`04` 为 **180 个文件 / 40.69 MB**，PNG **143 张**；全库 **528 个文件 / 86.60 MB**。`studio截图/` 共 25 个文件。
- **v0.4 追加后**：新增 v0.4 报告、更新日志 HTML/PDF 与 8 张二次函数/studio 截图，`04` 为 **191 个文件 / 约 43.7 MB**，PNG **151 张**；全库 **547 个文件 / 约 89.9 MB**。`studio截图/` 共 33 个文件 / 9,535,847 B。v0.4 发布基线为 `_备份/引擎_V1.7+studio0.4基线_20261128_1815.zip`（103 文件 / 884,857 B，zip 111 条目 / 274,818 B，SHA256 `9A5D7DDD…F0AF1`）。
- **v0.5 追加后**：新增 `studio/ai_compiler.py`、v0.5 验收报告、更新日志 HTML/PDF 与 13 张 AI / 回退 / static 截图，`04` 为 **207 个文件 / 49,785,414 B（约 47.48 MB）**，PNG **164 张**；全库 **566 个文件 / 98,599,872 B（约 94.03 MB）**。`studio截图/` 共 **46 个文件 / 12,528,047 B**。v0.5 发布基线为 `_备份/引擎_V1.7+studio0.5基线_20261128_1900.zip`（105 文件 / 927,964 B，zip 105 条目 / 288,042 B，SHA256 `B4702309…1E55`；包内引擎 SHA256 `ABAE5244…24DC`，`testzip()` 为 `None`）。
- **v0.6 追加后**：新增标准 PPT 画布、单文件导出、案例页与五个案例导出、v0.6 验收报告、更新日志 HTML/PDF 和 14 张 M8 截图，`04` 为 **224 个文件 / 55,860,986 B（约 53.27 MB）**，PNG **178 张**；全库 **596 个文件 / 107,147,001 B（约 102.18 MB）**。`studio截图/` 共 **60 个文件 / 17,760,857 B**。v0.6 发布基线为 `_备份/引擎_V1.7+studio0.6基线_20261128_1945.zip`（117 文件 / 2,644,687 B，zip 117 条目 / 741,573 B，SHA256 `1A626EF8…61BB`；包内引擎 SHA256 `BC01CA55…D687`，`testzip()` 为 `None`）。
- **v0.9 追加后**：新增编辑 / 历史 / 质量门 / 课件库 / 分发（`.xhlesson` / PDF / PPTX）、v0.9 验收报告、更新日志 HTML/PDF 和 12 张 M9 截图，`04` 为 **239 个文件 / 60,876,062 B（约 58.06 MB）**，PNG **259 张**；全库（含 `_备份` 与 `_回收站`）**808 个文件 / 289,994,736 B（约 276.56 MB）**。`studio截图/` 共 **72 个文件 / 21,962,396 B**。v0.9 发布基线为 `_备份/引擎_V1.7+studio0.9-M9基线_20261128_2157.zip`（170 文件 / 38,685,400 B，zip 36,140,743 B，SHA256 `495A6577…2B18`，`testzip()` 为 `None`）。
- **V1.8 / M10.0 追加后**：新增勾股面积重排 motion 样张、第六案例导出、M10 验收报告 / 更新日志 HTML+PDF、8 张 M10 截图与 V1.8 基线，`04` 为 **250 个文件 / 65,975,935 B（约 62.92 MB）**，PNG **197 张**；全库（含 `_备份` 与 `_回收站`）**822 个文件 / 331,588,189 B（约 316.23 MB）**。`studio截图/` 共 **80 个文件 / 26,148,415 B**。V1.8 发布基线为 `_备份/引擎_V1.8+M10.0-M10基线_20261129_1130.zip`（172 文件 / 38,962,703 B，zip 36,213,769 B，SHA256 `7F65BAE2…2EAD`，`testzip()` 为 `None`）。



- **V1.9 / M11.0 追加后**：新增六段样张、第七案例导出、M11 验收报告 / 更新日志 HTML+PDF、14 张 M11 截图与 V1.9 基线，`04` 为 **267 个文件 / 75,065,344 B（约 71.59 MB）**，PNG **211 张**；全库（含 `_备份` 与 `_回收站`）**842 个文件 / 377,549,413 B（约 360.06 MB）**。`studio截图/` 共 **94 个文件 / 34,519,803 B**。V1.9 发布基线为 `_备份/引擎_V1.9+M11.0-M11基线_20261129_1222.zip`（172 文件 / 39,491,025 B，zip 36,341,276 B，SHA256 `406D65F9…7789`，`testzip()` 为 `None`）。




