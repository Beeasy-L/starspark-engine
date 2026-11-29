# 核对 B · 拍板项落实与规范偏差

> 核对人：独立核对员　　日期：2026-11-26
> 核对范围：M0 原型（`产品/引擎/m0_prototype.html` + `产品/引擎/m0_style.css`）对三份规范与拍板清单的落实情况
> 核对对象文件：
> - `文档/新引擎/02_规范/动画与交互引擎_技术规范_v0.1.md`（下称「引擎规范」）
> - `文档/新引擎/02_规范/R4视觉与交互设计规范.md`（下称「视觉规范」）
> - `文档/新引擎/02_规范/R4组件状态表.md`（下称「状态表」）
> - `文档/新引擎/04_验收/验收与测试_逐轮验收机制与测试矩阵.md`（下称「验收矩阵」）
>
> 证据纪律：所有判定均引具体行号或代码片段；规范未写的条目不列为规范要求。
> 附带参考：`产品/引擎/m0_prototype.ir.json`、`产品/引擎/_atom_selfcheck.js`、`产品/引擎/m1_engine.html`、`文档/新引擎/04_验收/m0截图/report.json`（已有实测证据，本次不重跑脚本）。

---

## 一、拍板项落实清单

拍板清单原文见 `验收矩阵` L136–L146，共 7 条。

### 拍板 1 · 13 模具 + variant

- **判定：部分落实**
- **证据（规范侧）**：`验收矩阵` L140「13 模具 + variant / 选项 A：13 独立模具带 variant / 待拍板」；`视觉规范` L386–L404 给出 13 个 `mold_id` 清单（cover/closing/bullets/two_col/grid/kpi/timeline/steps/compare/quote/table/zigzag/caption）并规定 L404「**variant 是参数，不是新模具。** 13 个 mold_id 之外**不许新增**」。
- **M0 现状**：
  - M0 IR（`m0_prototype.ir.json` L23–L27）只用了 `layout:"two_col"` + `variant:{ratio:"1:1", rule:"hairline"}` —— **variant 字段存在且有参数值**，符合「variant 是参数」的方向。
  - **但 M0 只覆盖 13 模具中的 1 个（two_col）**，`m0_prototype.html` L40–L81 整页只有一个 `.xh-stage` 画布 + 一个 `.workspace` 双栏（L47–L80），没有任何按 `mold_id` 分派的渲染分支。
  - M0 HTML 中**完全没有 `mold` / `layout` 字样**（grep 命中 0 处），模具选择逻辑只存在于 IR JSON 里，未落到渲染器。
  - M1 IR（`slope_s1_s3.ir.json`）采用双层：L25 `mold:"title-hero"` / L26 `layout:"cover"`、L58–L59 `mold:"split-lab"` / `layout:"two_col"`、L130–L131 `mold:"quiz-checkpoint"` / `layout:"steps"`，仍是 13 模具中的 3 个。
- **结论**：**「variant 作为参数」这条已落实；「13 个独立模具带 variant」这条未落实**（13 个中最多覆盖 3 个，且无模具分派渲染层）。

### 拍板 2 · 网页为主 + PPTX 按钮

- **判定：未落实**
- **证据（规范侧）**：`验收矩阵` L141「网页为主 + PPTX 按钮 / 选项 B：static 主输出网页 + 附加 PPTX 导出 / 待拍板」；背景见 `星火PPT并入新引擎static档位_可行性分析.md` L77–L86（方案 §3.2/§15 原写「不做 PPTX」，建议保留一个「导出 PPTX」按钮作为附加功能）。
- **M0 现状**：
  - `m0_prototype.html` 中**没有任何导出按钮**：全文可点控件仅 L44「切换 static」、L67–L68 两个选项、L75–L77 播放/快进/暂停。grep `pptx|PPTX` 命中 0。
  - `m0_prototype.ir.json` L12–L16 `deps` 只有 `katex/three/chart`，**无导出相关声明**。
  - `m0_style.css` L100–L102 只声明了「playing 态显示快进/暂停组」，无导出按钮样式。
- **结论**：网页为主已成立（`m0_prototype.html` 本身即网页课件，static 模式 L187–L201 可切），**PPTX 附加导出按钮完全未实现**。

### 拍板 3 · 允许新增零件（诗笺 `fx.poem`）

- **判定：部分落实**
- **证据（规范侧）**：`验收矩阵` L142「新增零件（诗笺 fx.poem）/ 允许新增，走文档修改流程 / 待拍板」；`状态表` L161–L176 给出诗笺完整规格（`font.serif`、`size.note` 0.73×body、`color.ink.2`、一幕 ≤1 句全课 ≤3 句、仅 `xhFade`、static 原样保留、必须带作者与篇名写死不轮换）；`视觉规范` L405「图表、诗笺是『动作零件/原子』，不是模具」。
- **M0 现状**：
  - **「新增零件是允许的」这条已在规范层成立并被 M0 遵守**：`m0_prototype.ir.json` L34/L39 使用 `shape.draw`、`chart.plot` 两个动作原子（L34–L44），原子与模具分层未混。
  - **但 `fx.poem` 本身未实现**：`m0_prototype.ir.json` 全文 atoms 只有 `shape.draw`/`chart.plot`/`text.fadein` 三类，**无诗笺零件**；`m0_prototype.html` 无任何诗句文本节点（L42–L80 只有标题、读数、滑块、选项、说明条、反馈、结束语）。
  - 规范要求的诗笺要素（衬线、≤1 句/幕、带作者与篇名写死不轮换、仅 `xhFade`）在 M0 中无对应实现，**无法机检**。
- **结论**：新增零件的**机制**已可用；**诗笺这一具体零件本身未落地**。

### 拍板 4 · 在线 AI / 离线降级（无网/无 Key 自动降级为预设问答卡）

- **判定：未落实**
- **证据（规范侧）**：`验收矩阵` L143「在线 AI / 离线降级 / 无网/无 Key 自动降级为预设问答卡 / 方案已明确」；`引擎规范` L104–L118（§4.1 三级等待文案、§4.2 不丢输入、§4.3 静态模式）；`状态表` L114–L130（§3 五级 DOM 与三条铁律 ⑦⑧⑨）。
- **M0 现状**：
  - `m0_prototype.html` 全文**无任何 AI 相关 DOM**：grep `xh-ai|ai-chat|navigator.onLine` 命中 0。`State` 枚举 L92 虽含 `WAIT_AI:'wait-ai'`，但**代码中从未 `setState(State.WAIT_AI)`**，该态不可达。
  - **无 `.xh-ai-input` 输入框**（判据 ⑦ 的观测对象不存在）、**无 `.xh-ai-offline` 问答卡**、**无 `.xh-ai-hint[data-level]`**、**无「离线预设 · 非实时 AI」角标**、**无「再试一次」重试按钮**。
  - `m0_style.css` 仅有 `.xh-ai-time` 的字体 token（L43）——**只是样式名占位，非功能**。
  - `m0_prototype.ir.json` L46–L60 / L71–L84 的 interactions 只有 `param` 与 `choice`，**无 `ai-chat`**。
- **结论**：降级链三级等待、离线问答卡、不丢输入三条均**零实现**，本条未落实。

### 拍板 5 · 体积不设上限（单文件体积不设硬上限，但需性能达标）

- **判定：部分落实**
- **证据（规范侧）**：`验收矩阵` L144「体积不设上限 / 单文件体积不设硬上限，但需性能达标 / 待拍板」；`引擎规范` L150–L152 给出体积预算参考（three.min.js ~600 KB + OrbitControls ~30 KB ≈ 630 KB；单文件含 KaTeX(~270 KB)+引擎(~80 KB)+3D(~630 KB) ≈ 1 MB；**超过 1.5 MB 时 3D 转为按需内联**，IR 声明 `deps.three=true` 才注入）。
- **M0 现状**：
  - **「不设硬上限」在实现上成立**：M0 无任何体积门槛代码，文件规模远低于预算（`m0_prototype.html` 206 行 + `m0_style.css` 218 行）。
  - **「需性能达标」这半句未落实**：规范 L160–L164（§6.1 动画只用 transform/opacity、禁父级 CSS 变量驱动子元素 transform、实时图形走 canvas、滑块拖动 rAF 批量重算、hover 需 `@media (hover:hover) and (pointer:fine)` 门控）中：
    - ✅ hover 门控**已做**：`m0_style.css` L128–L130 `@media (hover:hover) and (pointer:fine){.xh-btn:hover{transform:translateY(-1px)}}`；L93–L94 基线 hover/active 也有。
    - ⚠️ **「滑块拖动走 rAF」未做**：`m0_prototype.html` L184 `slider.addEventListener('input',()=>{k=Number(slider.value);draw();...})` —— **每帧同步重绘 canvas，无 requestAnimationFrame 批处理**，与 L163 规范冲突。
    - ✅ 实时图形走 canvas **已做**：L48 `<canvas id="graph">`，L99–L105 `line()` 用 canvas 绘制，未堆 DOM。
    - ❌ **60fps 量化未测**：`验收矩阵` L115–L123（§2.9 avg ≤18ms / p95 ≤22ms / max ≤50ms）无任何实测数据；`本轮变更报告.md` L57–L63 的 M0 复测项中**无帧率一项**。
- **结论**：体积上限已按「不设」执行；**性能达标这一约束未闭环**（拖动未走 rAF、无帧率实测）。

### 拍板 6 · 保留 3D（Three.js 可选 3D，缺失降级 2D）

- **判定：本阶段不适用**
- **证据（规范侧）**：`验收矩阵` L145「保留 3D / 保留 Three.js 可选 3D，缺失降级 2D / 方案已明确」；`引擎规范` L139–L152（§5.1 版本 r147、内联打包、`deps.three=false` 或加载失败 → 渲染 2D canvas 近似图、不白屏；L148「M0/M1 标杆课件**不用 3D**；M2+ 的 `three-scene` 原子可选启用。3D 是**资产层可选件**，不是引擎依赖」）。
- **M0 现状**：
  - `m0_prototype.ir.json` L14 `"three": false` —— **与规范 L148「M0/M1 不用 3D」完全一致**，声明正确。
  - `m0_prototype.html` 无 three.js 引用（L1–L7 仅外链 `m0_style.css`），无 3D 场景。
  - **降级路径未被验证**：规范 L147「`deps.three=false` 或加载失败 → 渲染为 2D canvas 近似图」要求有一条 2D 兜底渲染路径。M0 只有一条 2D canvas 直线绘制（L99–L105），**并不存在「3D 坐标系投影到 2D」的近似图代码**，因为 M0 无 3D 场景可降级。
- **结论**：按规范 L148 的阶段划分，**M0 无 3D 属预期**，本阶段不适用；但 L147 的 2D 降级实现本身 M0 未提供。

### 拍板 7 · 第二次点击快进（动画点第二次 = 快进，非取消）

- **判定：已落实**
- **证据（规范侧）**：`验收矩阵` L146「第二次快进 / 动画点第二次 = 快进（非取消）/ 待拍板」；`引擎规范` L41「第二次点击──▶ fastForward（progress=1，立即 resolve，状态→done）」、L46「**第二次点击 = 快进，不是取消**」；`视觉规范` L332–L337（§3.4 播放中点击/空格 → 当前原子跳到末态、连续快进不叠加）。
- **M0 现状**：
  - ✅ 原子层有独立 `fastForward()`：`m0_prototype.html` L130 `fastForward(){if(this._raf)clearTimeout(this._raf);this.progress=1;draw();if(this._resolve)this._resolve({done:true,fast:true})}` —— **progress=1 + 立即 resolve**，与引擎规范 L41 完全同构；`abort()` 与 `fastForward()` 是**两个不同方法**（L129 / L130），语义不混淆，符合「非取消」。
  - ✅ 按钮接线：L165 `ffBtn.onclick=fastForward;`、L152–L155 `fastForward()` 函数体把状态推到 `WAIT_INTERACTION` 并提示「已快进。拖一拖 k，再点「继续」。」
  - ✅ 实测证据：`m0截图/report.json` L15–L17「playing 点击快进 → 直达等待操作；class=xh-stage xh-state-wait-interaction」；L52 `"fastforward_wait": true`、L53 `"fastforward_final_readout": "k = 1.0"`。
  - ✅ 自证脚本：`_atom_selfcheck.js` L33–L37 `fastForward(ctx)` 置 progress=1 并 resolve；L65–L66 断言 `b.fastForward(ctx); console.assert(b.progress===1)`。
  - ⚠️ **未覆盖「点击画面/空格」触发快进**：规范 `视觉规范` L334 写「播放中点击/空格 → 当前原子跳到末态」、`状态表` L38「playing ──点击/空格──▶ playing（快进，态不变，原子跳末态）」。M0 中 `m0_prototype.html` 全文**无 canvas/stage 的点击监听**（只有 slider L184 的 `input` 监听），**无键盘事件监听**（grep `keydown|keyup` 命中 0）。即：M0 只有「⏩快进按钮」这一入口，**画面点击与空格两个入口缺失**。
  - ⚠️ **「连续快进不叠加」未显式实现**：`视觉规范` L336 要求一个节拍内只生效一次；M0 L153 `if(currentAtom){currentAtom.fastForward();currentAtom=null}` 靠置 null 达到近似效果，但未做显式的「本节拍已快进」标记。
- **结论**：**快进语义本体已落实**（原子级 fastForward 独立于 abort，有代码与实测双证）；**触发入口只落实了按钮一个**，画面点击/空格入口与「不叠加」显式标记未落实。

---

## 二、可机检判据落实情况

### 2.1 `状态表` §1.2 六条判据（L56–L66）

| 判据 | 规范原文要点 | M0 判定 | 如何满足 / 差什么 |
|---|---|---|---|
| ① 五态互斥：`main.stage.className` 中 `xh-state-*` 恰好出现 1 次 | L56–L57 | **满足** | `m0_prototype.html` L111 `stage.className='xh-stage xh-state-'+s+(...'? static':'')` —— 每次 `setState` **整体覆写** className，结构上不可能出现两个 `xh-state-*`；`m0_style.css` L60/L64/L68/L73/L77 分别定义 5 个态样式。实测佐证 `m0截图/report.json` L50–L51 `playing_class_exclusive:true`、`playing_buttons:true`；`本轮变更报告.md` L57「idle/playing/wait-interaction/paused 各态 `xh-state-` 计数为 1」。⚠️ 但根元素类名是 `xh-stage`（L40）而非规范写的 `main.stage`——**需在验收脚本中把选择器改为 `main.xh-stage`**，否则判据 ① 的字面查询式取不到元素。 |
| ② playing 态下按钮组**同时**含「快进」与「暂停」两个可点按钮 | L58–L59 | **满足** | `m0_prototype.html` L76–L77 两个按钮同时存在；`m0_style.css` L100–L101 `.xh-state-playing .xh-btn--ff, .xh-state-playing .xh-btn--pause{display:inline-flex}` 一起放开；JS L115–L116 同步置 `display:inline-flex`。实测 `report.json` L11「快进/暂停同时可见」、L50 `playing_buttons:true`。⚠️ 缺 `xh-btn--play` 类名（规范 L102 引用 `.xh-state-playing .xh-btn--play{display:none}`），M0 用 `#playBtn` 由 JS L117 控制显示，**规范类名未落地**，建议补类名以对齐状态表 L102。 |
| ③ waiting-interaction 态下点击 `.stage` 不产生节拍推进（`data-beat-index` 不变） | L60–L61 | **不满足（判据无法执行）** | 缺三样东西：① **无 `data-beat-index` 属性**（全文 grep 无命中）；② **无 `.stage` 类名**（M0 用 `.xh-stage`，`m0_style.css` L195–L205 还专门做了 `.stage` ↔ `.xh-stage` 桥接段，但原型 HTML L40 实际类名是 `xh-stage`，桥接段对 M0 不生效）；③ **无「点击画面推进」的任何监听器**——M0 的推进只由 `playBtn.onclick`（L158–L164）触发，故「点击画面」既不推进也不可测。**差什么**：给 `<main>` 挂 `data-beat-index` 属性并随节拍更新；补 `.stage` 类名（或改判据选择器）；补一次「点击画面 → 读取 beat 前后值」的可执行观测点。 |
| ④ 快进后，当前原子的终帧参数 == 该原子 snapshot 的终值（判 `#line` 的 transform / 端点坐标与预期终值相等） | L62–L63 | **部分满足** | 语义层满足：`m0_prototype.html` L130 快进时 `this.progress=1;draw()` 落到终帧；实测 `report.json` L53 `"fastforward_final_readout":"k = 1.0"`（终值正确）。**但判据指定的观测对象不存在**：M0 **无 `#line` 元素**（直线画在 `<canvas id="graph">` 上，L48 + L99–L105），**无 `transform` 可读**，也无「端点坐标」DOM 暴露。**差什么**：要么给 canvas 包一层带 `#line` 的可观测 SVG/`<line>`，要么把判据改写为 canvas 像素/路径端点读取——当前判据**在 M0 上无法机检**。 |
| ⑤ paused 态下 `.stage` 计算样式 `filter` 含 `saturate`，且恢复后 `returnTo` 与进入前一致 | L64–L65 | **部分满足** | `filter:saturate(.4)` **已定义**：`m0_style.css` L79 `.xh-state-paused .xh-canvas-wrap{filter:saturate(.4)}`、L116 `.xh-state-paused .xh-progress{filter:saturate(.4)}`。⚠️ 但 **`.xh-canvas-wrap` 这个包裹元素在 M0 HTML 中不存在**（L48 是裸 `<canvas id="graph">`，无 wrap 层），L79 因此**对 M0 不生效**；且 M0 **无 `.xh-progress` 元素**（L107–L115 定义了样式但 HTML 里没有进度轨节点），L116 同样落空。⚠️ **`.stage` 根元素自身无 filter**，所以「`.stage` 计算样式 filter 含 saturate」**当前不成立**。**差什么**：给 canvas 加 `.xh-canvas-wrap` 包裹（或把 filter 规则改挂到 `.xh-stage`），并补 `.xh-progress` 节点。 |
| ⑥ Esc 在任意态都能进入 paused（6 个态各测一次） | L66 | **不满足** | `m0_prototype.html` 全文**无任何键盘事件监听器**（grep `keydown|keyup|addEventListener('key` 命中 0）。暂停只能通过 `⏸ 暂停` 按钮触发（L77 + L166 `pauseBtn.onclick=pause`）。**这与规范 L58–L59 的意图不冲突**（规范明确「触屏无 Esc，暂停不得只有键盘入口」，M0 的按钮入口已满足），但 **判据 ⑥ 字面要求「Esc 任意态可进 paused」，M0 无法通过**。**差什么**：加 `document.addEventListener('keydown', e=>{if(e.key==='Escape')pause()})`，并补 `returnTo` 记录（见下）。 |

### 2.2 `状态表` §3 三条 AI 判据 ⑦⑧⑨（L126–L129）

| 判据 | 规范原文要点 | M0 判定 | 差什么 |
|---|---|---|---|
| ⑦ L1→L2→L3→离线 任何切换前后，`.xh-ai-input` 的 `value` 保持不变 | L126–L127 | **不满足** | **`.xh-ai-input` 元素在 M0 中不存在**（`m0_prototype.html` L52–L59 只有 `<input id="k" type="range">`；grep `xh-ai` 在 HTML 中命中 0）。无 AI 输入框，也无 `pendingInput` 机制（引擎规范 L116 要求「发送前把 `input.value` 存入 `pendingInput`」，M0 无对应代码）。 |
| ⑧ 离线问答卡 DOM 中必须含「离线」字样 | L128 | **不满足** | **无离线问答卡 DOM**：M0 无 `.xh-ai-offline`、无「离线预设 · 非实时 AI」角标、无「当前离线，下面是本课备好的问答卡」文案。`m0_prototype.html` 全文无「离线」二字。 |
| ⑨ AI 等待期间 `.stage` 不得出现全屏遮罩（不白屏、不盖画面） | L129 | **不满足（无从判定）** | M0 **无 AI 等待态的实际渲染**：`State.WAIT_AI` 在 L92 声明但从未被 `setState` 使用，**该态不可达**。同时 M0 **无任何全屏遮罩层**（无 z-index 覆盖全画布的 overlay 节点；最高 z-index 是 L31 `.xh-retry-note{...z-index:6}` 与 CSS L50 角标 `z-index:5`，均为局部元素），故「不出现全屏遮罩」这一负面条件**事实上成立**，但因 AI 等待态不可达，判据**不可执行**。**差什么**：落地 ai-chat 组件后，M0 需保证等待期只叠加局部提示条。 |

### 2.3 `状态表` §3.1 两条回退判据 ⑩⑪（L141）

| 判据 | 规范原文要点 | M0 判定 | 如何满足 / 差什么 |
|---|---|---|---|
| ⑩ 回退后 `vars` 快照与答错前相等（实验状态保留） | L141 | **满足** | `m0_prototype.html` L177–L179：`step='retry'` 时 `if(snap){k=snap.k;slider.value=k;draw()}` —— 回退**从 `snap` 恢复 k 而非重置**；`snap` 于 L144 在播放开始时建立 `{k,step,progress:0}`，L184 拖动时 `if(snap)snap.k=k` **持续更新快照**（保留的是学生拖到的值）。实测 `m0截图/report.json` L31「k 2→2」、L60 `retry_k_preserved:true`；`本轮变更报告.md` L60「答错回退 k 值保留 PASS，k 2→2 未变」。⚠️ 但 M0 **只保留 `k` 单变量**（引擎规范 L27 `AtomSnapshot.vars` 为 `Record<string,number|string>`，M1 IR L17–L19 已有 `k`+`b` 两变量）——**多变量快照 M0 不具备**，属 M1 扩展项。 |
| ⑪ `.xh-retry-note` 存在且计算样式 `border-left-color` 为金色系而非 `color.up` | L141 | **满足** | DOM 存在：`m0_prototype.html` L70 `<div id="retryNote" class="xh-retry-note hidden">回到刚才的实验，你的 k 还是刚才的值，再试试。</div>`；样式：内联样式 L31 `.xh-retry-note{border-left:3px solid var(--gold);...}`、`m0_style.css` L166–L172 `.xh-retry-note{...border-left:3px solid var(--gold);color:var(--ink2);animation:xhIn .42s var(--spark) both;}`。实测 `report.json` L31「左边色=rgb(242, 198, 109)」、L63 `retry_gold_border:"rgb(242, 198, 109)"` —— **金色非 `color.up` 红**，判据通过。⚠️ 视觉冲突：`本轮变更报告.md` L84「回退说明条与角标重叠（视觉项）」——`m0_style.css` L167 与 L200 说明条 `position:absolute;top:0`，与 L197/L50 角标 `top:2.2cqw` 同区域重叠，**不影响判据⑪，但影响实际观感**。 |

### 2.4 `状态表` §6 static 总判据（L193）

- **判定：满足**
- **规范**：`状态表` L193「**static 总判据**：`document.querySelectorAll('button,input[type=range]').length === 0`」（L194 补充「quiz 的 button 也被替换为定帧，不允许残留可点但无响应的控件」）；`引擎规范` L131–L135 三处重复同一条。
- **M0 如何满足**：采用**「移除 DOM」而非「仅隐藏」**的强做法：
  - `m0_prototype.html` L187–L201：切 static 时 L190 `document.getElementById('mode').remove()`、L191 `document.querySelector('.actions').remove()`（**移除播放/快进/暂停三按钮所在容器**）、L192 `choiceBox.remove();retryNote.remove();feedback.remove();endNote.remove()`（移除选项按钮所在容器）、L193 `slider.remove()`（移除 range）。
  - 另有 CSS 双保险：`m0_prototype.html` L25 `.static button,.static input[type=range]{display:none !important}`；`m0_style.css` L192–L193 `.xh-static button,.xh-static input[type=range]{display:none !important}`、L204–L205 `.stage.xh-static ...` 桥接。
- **实测**：`m0截图/report.json` L68–L71 `"static_button_count":0,"static_range_count":0,"static_charts_count":4,"static_pass":true`；L46 截图说明「button=0；range=0；关键值图=4」。
- **同时满足 `状态表` L184 的 param static 判据**「小图数 ∈[3,5]」：M0 L195 生成 4 张（k=-2/0/1/3），与 `视觉规范` L357 指定的 k=-2/0/1/3 一致。⚠️ 小图数是 4（3–5 区间内），但 `状态表` L184 要求「**每图带数值标注**」——M0 L197 在 canvas 内 `fillText('k = '+v)` 画了标注，**满足**。

---

## 三、规范偏差清单

### 3.1 阻塞 M1 的偏差

| 规范要求 | 规范出处行号 | M0 现状 | 差距 | 建议怎么补 |
|---|---|---|---|---|
| AI 对话三级等待 L1/L2/L3 + 离线问答卡 + 「再试一次」 | 引擎规范 L106–L118；状态表 L114–L122；视觉规范 L314–L330 | M0 无任何 AI DOM 与逻辑；`WAIT_AI` 态不可达（L92） | 降级链整条缺失，无法演示「双击即开仍能讲课」 | 在 `m1_engine.html` 增加 `.xh-ai-wrap` / `.xh-ai-hint[data-level="1|2|3"]` / `.xh-ai-offline` / 重试按钮，按 0–2s/2–5s/超时三档驱动 `data-level` |
| 降级时保留用户输入（`pendingInput` 不清空） | 引擎规范 L114–L118；状态表 L126–L127 | 无 `.xh-ai-input`，无 pendingInput | 判据 ⑦ 无观测对象 | 加 `<input class="xh-ai-input">`，发送前存 `pendingInput`，任何 `setState` 不碰其 value |
| 离线问答卡必须明示「离线」 | 状态表 L128；视觉规范 L329 | 全文无「离线」字样 | 判据 ⑧ 不通过 | 问答卡角标写死「离线预设 · 非实时 AI」，并加 `.xh-ai-offline` 类名 |
| 幻灯片/画面与空格触发快进（不是只有按钮） | 状态表 L38；视觉规范 L334 | 无 canvas/stage 点击监听、无键盘监听 | 拍板 7 只落地 1/3 入口 | 给 `<canvas id="graph">` 与 `<main>` 加 click → `fastForward()`；加 `keydown` 监听 `Space` |
| Esc 在任意态可进 paused + 记录 `returnTo` | 状态表 L44–L45、L66；引擎规范 L76 | 无键盘监听；无 `returnTo` 变量 | 判据 ⑥ 不通过；paused 恢复后不一定回原态 | `pause()` 记 `returnTo=state`；`playBtn` 恢复时 `setState(returnTo)`；加 Esc 监听 |
| paused 时 `.stage` 计算样式 filter 含 saturate | 状态表 L64–L65 | `m0_style.css` L79 挂在不存在的 `.xh-canvas-wrap`；根 `.xh-stage` 无 filter | 判据 ⑤ 的样式部分不成立 | 给 canvas 加 `.xh-canvas-wrap` 包裹层，或把 L79 改挂 `.xh-state-paused .xh-stage`/`.xh-stage` 自身 |
| 进度轨（节拍指示）存在且随态变化 | 状态表 L145–L157（§4）；引擎规范 L52–L67 | `m0_style.css` L107–L116 定义了 `.xh-progress` 全套样式，但 **HTML 中无该节点** | 规范定义的进度轨在 M0 完全缺席；判据 ⑤ 的 `.xh-state-paused .xh-progress` 规则落空 | 在 `<main>` 内加 `<div class="xh-progress"><div class="xh-progress__done"></div></div>` 并随节拍更新宽度 |
| 滑块拖动走 requestAnimationFrame 批量重算 | 引擎规范 L163；状态表 L84 | `m0_prototype.html` L184 每次 `input` 事件同步 `draw()` | 拖动时逐帧同步重绘，有跟手延迟风险，不符性能红线 | 在 `input` 里只置 dirty 标记，`requestAnimationFrame` 循环内统一重算 |
| 60fps 量化实测（avg≤18ms / p95≤22ms / max≤50ms） | 引擎规范 L181–L192（§6.3）；验收矩阵 L115–L123（§2.9） | 无任何帧率实测数据 | 「性能达标」无证据 | 用 Playwright rAF 采样 10 秒，产出 avg/p95/max 数字 |
| 13 模具 + variant 的模具层（mold_id 分派渲染） | 视觉规范 L386–L404；验收矩阵 L140 | M0 只用 1 个 layout（two_col），HTML 中无 mold/layout 逻辑 | 13 模具中覆盖 1–3 个 | 建立 `mold_id → 渲染器` 注册表，M1 先落地 cover/two_col/steps 三套 |
| PPTX 附加导出按钮 | 验收矩阵 L141；可行性分析 L77–L86 | 零实现 | 拍板 2 未落实 | M1 在 static 模式加「导出 PPTX」按钮 + 导出模块 |
| `fx.poem` 诗笺零件 | 状态表 L161–L176；视觉规范 L405 | 无诗笺原子、无诗句节点 | 拍板 3 只落实机制未落实零件 | 在 IR atoms 里支持 `fx.poem`（衬线 / size.note / ink.2 / 仅 xhFade / 带出处写死），并出 static 与 interactive 两态 |

### 3.2 可后置的偏差

| 规范要求 | 规范出处行号 | M0 现状 | 差距 | 建议怎么补 |
|---|---|---|---|---|
| 规范用 `main.stage` 作状态挂载点 | 状态表 L16、L56 | M0 用 `<main class="xh-stage ...">`（HTML L40） | 判据 ① 的字面查询式取不到元素 | 验收脚本改查 `main.xh-stage`；或给 `<main>` 同时加 `stage` 类（`m0_style.css` L195–L205 已有桥接段） |
| 规范用 `.xh-btn--play` 类名控制主按钮隐藏 | 状态表 L102；`m0_style.css` L102 | M0 主按钮是 `#playBtn`，无 `--play` 类，隐藏靠 JS L117 | 类名体系与规范不齐 | 给 `#playBtn` 加 `xh-btn--play` 类，隐藏逻辑可回归 CSS |
| 快进「连续不叠加」显式标记 | 视觉规范 L336 | 靠 L153 `currentAtom=null` 近似，未显式标记本节拍已快进 | 极端情况下可重复触发 | 加 `ffUsedInStep` 标记 |
| 规范要求 `AtomSnapshot` 含 sceneId/stepIndex/atomIndex/progress/vars | 引擎规范 L22–L28 | M0 快照仅 `{progress}`（L131）与 `{k,step,progress}`（L144） | 快照字段不完整，回退精度不足 | 按 L22–L28 补齐 5 字段 |
| `Atom` 接口签名 `play(ctx)/abort(ctx)/snapshot()/restore(s,ctx)` | 引擎规范 L15–L20 | M0 的 `LineGrowAtom` 为无参实现（L122–L133） | 与规范签名不一致 | 对齐签名，ctx 承载 motion token 与 render 回调 |
| 3D 加载失败降级为 2D 近似图 | 引擎规范 L147 | 无 3D 场景，也无「3D→2D 投影」兜底代码 | M0 阶段无 3D，属预期 | M2 引入 three-scene 时同步写降级路径 |
| 诗笺「每图/每幕 ≤1 句、全课 ≤3 句」「出处写死不轮换」 | 状态表 L171、L174 | 无诗笺实现 | 无从检查 | 随 `fx.poem` 一并实现并加计数断言 |
| `waiting-interaction` 态下隐藏前进入口 | 状态表 L22、L49 | `m0_style.css` L103–L104 规则写的是 `.xh-state-wait-interaction`，而 M0 的实际类名是 `xh-state-wait-interaction`（HTML L111 拼接 `xh-state-` + `wait-interaction`）→ **规则命中**，但 `.xh-controls` 容器在 M0 HTML 中不存在（L74 用的是 `.actions`） | 规则对 M0 不生效 | 统一控件容器类名或改规则挂 `.actions` |
| 内部态 `done` 的「再看一遍」文案 | 状态表 L31；引擎规范 L77 | M0 结束走 L170 `gotoEnd()` → `setState(State.IDLE)`，`#endNote` 显示「本节结束。」 | 无 `done` 态、无「再看一遍」 | 引入 done 态与重播入口 |
| `stepping` 切拍中沿用上一拍视觉 | 状态表 L26、L30 | M0 无 stepping 内部态，切拍是瞬时同步切 | 无视觉可核 | 引擎实现切拍时引入，视觉侧沿用上一拍 |
| KaTeX 公式渲染（static 也不降级为纯文本） | 状态表 L189；引擎规范 L207 | M0 无公式，`deps.katex=false`（IR L13） | 当前无公式需求 | 首次出现公式的课件再引入并内联 KaTeX |

---

## 四、M1 引擎侧待办

> 每条一句话，均注明依据的规范行号。标 ★ 者为阻塞 M1 验收的项。

1. ★ 落地 AI 对话三级等待 DOM（`.xh-ai-hint[data-level="1|2|3"]`，0–2s / 2–5s / 超时三档切换）——依据 引擎规范 L106–L112、状态表 L118–L120。
2. ★ 落地离线问答卡 `.xh-ai-offline`，角标写死「离线预设 · 非实时 AI」并附「再试一次」按钮——依据 状态表 L120–L122、视觉规范 L324–L325。
3. ★ 降级链路中保留 `.xh-ai-input` 的 `value`（发送前存入 `pendingInput`，任何状态切换不清空）——依据 引擎规范 L114–L118、状态表 L126–L127。
4. ★ 补 Esc 全局键盘监听与 `returnTo` 记录，使 Esc 在任意态进 paused、恢复时回原态——依据 状态表 L44–L45、L66、引擎规范 L76。
5. ★ 给 canvas 加 `.xh-canvas-wrap` 包裹层（或把 saturate 规则改挂到 `.xh-stage` 自身），使 paused 态下根元素计算样式 filter 含 `saturate`——依据 状态表 L64–L65、`m0_style.css` L79。
6. ★ 在 `<main>` 内补 `.xh-progress` 进度轨节点，并随节拍更新 `.xh-progress__done` 宽度（playing 300ms spark 过渡、paused 降饱和）——依据 状态表 L145–L157、`m0_style.css` L107–L116。
7. ★ 给 `<main>`/`<canvas>` 增加点击 → 快进的监听，并加空格键快捷键，补齐快进的三条入口——依据 状态表 L38、视觉规范 L334、引擎规范 L41。
8. ★ 给 `<main>` 增加 `data-beat-index` 属性并随节拍更新，使「waiting-interaction 下点击画面不推进」成为可机检项——依据 状态表 L60–L61。
9. ★ 滑块拖动改为 `input` 置脏标记 + `requestAnimationFrame` 内批量重算，不再每事件同步重绘——依据 引擎规范 L163、状态表 L84。
10. ★ 补 60fps 量化实测（rAF 连续采样 10 秒，出 avg/p95/max 三数）并写入验收报告——依据 引擎规范 L181–L192、验收矩阵 L115–L123。
11. 建立 `mold_id → 渲染器` 注册表，把 13 模具的 `layout` 与 `variant` 参数真正接到渲染层（M1 先落 cover / two_col / steps）——依据 视觉规范 L386–L404、验收矩阵 L140。
12. 在 static 模式加「导出 PPTX」按钮并接导出模块（主输出仍为网页）——依据 验收矩阵 L141、可行性分析 L83–L86。
13. 实现 `fx.poem` 诗笺原子：衬线、`size.note`（0.73×body）、`color.ink.2`、仅 `xhFade`、一幕 ≤1 句全课 ≤3 句、出处写死不轮换——依据 状态表 L161–L176、视觉规范 L405。
14. 把 `LineGrowAtom` 的方法签名与快照结构对齐规范（`play(ctx)/abort(ctx)/snapshot()/restore(s,ctx)`，快照补齐 sceneId/stepIndex/atomIndex/progress/vars）——依据 引擎规范 L15–L28。
15. 引入 `done` 内部态与「再看一遍」文案、`stepping` 沿用上一拍视觉的约定——依据 状态表 L26、L31、引擎规范 L75–L77。
16. 补 `fx.poem` 与 3D→2D 降级的兜底渲染路径（3D 部分可延到 M2，但接口需先留 `deps.three` 开关）——依据 引擎规范 L147–L148、L152。
17. 统一状态类名与规范写法：给 `<main>` 补 `stage` 类（CSS L195–L205 已有桥接段）、给主按钮补 `xh-btn--play` 类、把 `.xh-controls` 规则改挂到 M0 实际使用的 `.actions` 容器——依据 状态表 L16、L56、L102 与 `m0_style.css` L103–L104、L195–L205。
18. 修正 `m0_style.css` L119–L120 定义的 `xhFade`（纯透明度）与 L166–L172 `.xh-retry-note` 顶部绝对定位导致与角标重叠的视觉冲突——依据 状态表 L143（说明条顶部淡入）与 `本轮变更报告.md` L84（重叠问题）。

---

## 五、核对结论摘要

1. **拍板 7 条中：已落实 1 条（第二次点击快进）、部分落实 3 条（13 模具+variant、体积不设上限、允许新增零件）、未落实 2 条（网页为主+PPTX 按钮、AI 在线离线降级）、本阶段不适用 1 条（保留 3D）**。
2. **快进本体已落实但入口不全**：原子层有独立 `fastForward()`（`m0_prototype.html` L130，progress=1 + 立即 resolve，与 abort L129 分离），按钮接线 L165，实测 `report.json` L52–L53 通过；但**画面点击与空格两个入口完全缺失**（无 click/keydown 监听）。
3. **可机检判据：§1.2 六条中 ①② 满足、④⑤ 部分满足、③⑥ 不满足；§3 的 ⑦⑧⑨ 三条全部不满足；§3.1 的 ⑩⑪ 两条满足；§6 static 总判据满足**（button=0、range=0、关键值图 4 张，证据 `report.json` L68–L71）。
4. **最阻塞 M1 的是 AI 降级链整条缺席**：M0 无 `.xh-ai-input`/`.xh-ai-offline`/`.xh-ai-hint`，`WAIT_AI` 态声明于 L92 但永不可达，三条 AI 判据因此无一可执行。
5. **paused 的降饱和样式写了但挂不上**：`.xh-state-paused .xh-canvas-wrap{filter:saturate(.4)}`（`m0_style.css` L79）的 `.xh-canvas-wrap` 在 M0 HTML 中不存在；`.xh-progress` 样式（L107–L116）同样无对应节点——**规范定义的进度轨在 M0 完全缺席**。
6. **状态类名体系与规范不齐**：M0 用 `<main class="xh-stage">`（L40），而状态表 L16/L56 写的是 `main.stage`；CSS L195–L205 已备好 `.stage` 桥接段但 HTML 未用上，**判据 ① 的字面查询式当前取不到元素**。
7. **性能侧两处未闭环**：拖动未走 rAF（L184 每次 input 同步 draw，违引擎规范 L163）；无任何 60fps 实测数据，致拍板 5「需性能达标」这半句无证据。
8. **static 侧是 M0 最扎实的一块**：采用「移除 DOM」而非「仅隐藏」（L190–L193 逐个 remove），比规范 L194「不留可点但无响应的控件」更彻底，已达 L193 的 0 控件硬指标。

---

**本核对仅读取文件，未修改任何既有文件，未运行脚本，未联网。所有判定均可按文中行号复算。**
