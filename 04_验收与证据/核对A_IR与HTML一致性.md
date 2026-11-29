# 核对A：M0 原型 IR 数据文件与 HTML 实现一致性核对

- 核对对象
  - IR：`产品/引擎/m0_prototype.ir.json`（共 122 行）
  - HTML：`产品/引擎/m0_prototype.html`（共 206 行）
  - CSS：`产品/引擎/m0_style.css`（共 218 行，仅用于确认样式类名是否存在）
- 核对方法：逐条遍历 IR 的 `vars` / `scenes[].steps[]` / `atoms[]` / `interaction` / `go` 目标，再在 HTML 中检索对应实现；判定只依据具体行号或 JSON 键路径。
- 判定口径
  - **已实现**：HTML 中存在可直接对应 IR 条目的代码，且行为与 IR 声明一致。
  - **部分实现**：HTML 中有对应代码，但存在字段缺失、参数不一致或行为与 IR 不符。
  - **未实现**：HTML 中检索不到任何对应代码。
- 说明：本文件仅做静态比对，未运行 HTML、未联网。

---

## 0. 结论速览

| 层级 | IR 声明条目数 | 已实现 | 部分实现 | 未实现 |
|---|---|---|---|---|
| scene | 1 | 1 | 0 | 0 |
| step | 5 | 4 | 1 | 0 |
| atom | 6 | 4 | 2 | 0 |
| interaction | 5（param/choice/continue×2/隐含 end） | 3 | 2 | 0 |
| vars | 1（k） | 1 | 0 | 0 |
| go 目标 | 4（correct / retry / experiment / end） | 4 | 0 | 0 |

**最重要的三条结论（详见第 3 节）**

1. IR 里 `chart.plot` 原子声明的 `fn: "y = k*x"`（IR 第 41 行）在 HTML 中被实现成 `y = kk*x + b`，其中 `b` 恒为 1（HTML 第 99、105 行）。**IR 与 HTML 的函数模型不一致**，HTML 多出一个 IR 从未声明的截距参数 b。
2. IR 声明的 `interaction.anchors: [-1, 0, 1]`（IR 第 57 行）在 HTML 中被实现为 `-5 / -1 / 0·水平 / 1 / 5`（HTML 第 57 行）——HTML 额外出现 -5 与 5 两个刻度，且 0 锚点被赋予「水平」的语义解释（IR 未声明）。
3. IR 声明的 `interaction.staticValues: [-2, 0, 1, 3]`（IR 第 58 行）在 HTML 中实现为 `[-2,0,1,3]`（HTML 第 195 行），是**唯一完全吻合**的静态投影部分。

---

## 1. 场景（scene）层

### 1.1 `scenes[0]` — id `slope-lab`（IR 第 21–120 行）

| IR 键路径 | IR 值 | HTML 对应 | 判定 | 证据 |
|---|---|---|---|---|
| `scenes[0].id` | `"slope-lab"` | 无 ID 概念，HTML 为单页静态原型 | 已实现（ID 不渲染，功能等价） | HTML 第 40 行 `<main class="xh-stage xh-state-idle" id="stage">` 是唯一舞台；IR 第 22 行 scene id 在 HTML 中不作为字符串出现 |
| `scenes[0].layout` | `"two_col"` | `.workspace{display:grid;grid-template-columns:1.7fr 1fr;...}` | 已实现 | HTML 第 13 行；IR 第 23 行 |
| `scenes[0].variant.ratio` | `"1:1"` | `#graph{aspect-ratio:4/3}` | **部分实现** | HTML 第 14 行实际是 4:3，而 IR 第 25 行声明 1:1 |
| `scenes[0].variant.rule` | `"hairline"` | 网格线 `c.strokeStyle='rgba(255,255,255,.12)';c.lineWidth=1` | 已实现 | HTML 第 100–102 行；IR 第 26 行。网格线宽为 1px，符合 hairline 语义 |
| `scenes[0].onEnd` | `"done"` | `gotoEnd()` 中 `step='end'`、`endNote` 显示、状态置 `State.IDLE` | **部分实现** | IR 第 119 行声明场景结束回调为 `"done"`；HTML 第 170 行 `function gotoEnd(){step='end';feedback.classList.add('hidden');endNote.classList.remove('hidden');setState(State.IDLE)}` — 没有名为 `done` 的终态常量（HTML 第 92 行 `State` 枚举为 idle/playing/wait-interaction/wait-ai/paused，无 `done`） |

**scene 结论**：场景层 1 项，共 5 个字段，其中 3 项已实现、2 项部分实现、0 项未实现。缺失要点：`onEnd: "done"` 这个显式终态在 HTML 中无对应状态值；`variant.ratio` 声明值与实现值不符。

---

## 2. 步骤（step）层

IR `scenes[0].steps` 共 5 个 step（IR 第 28–118 行），顺序为 `experiment → check → retry → correct → end`。

### 2.1 `steps[0]` — id `experiment`（IR 第 29–61 行）

| IR 键路径 | IR 值 | HTML 对应 | 判定 | 证据 |
|---|---|---|---|---|
| `steps[0].id` | `"experiment"` | `let step='experiment'` | 已实现 | HTML 第 94 行；IR 第 30 行 |
| `steps[0].next` | `"check"` | `gotoCheck(){step='check';...}`，由 `playBtn.onclick` 在 `state===WAIT_INTERACTION` 时调用 | 已实现 | HTML 第 160、168 行；IR 第 31 行 |

### 2.2 `steps[1]` — id `check`（IR 第 62–85 行）

| IR 键路径 | IR 值 | HTML 对应 | 判定 | 证据 |
|---|---|---|---|---|
| `steps[1].id` | `"check"` | `let step` 取值 `'check'`；`gotoCheck()` 设置 | 已实现 | HTML 第 94、168 行；IR 第 63 行 |

### 2.3 `steps[2]` — id `retry`（IR 第 86–99 行）

| IR 键路径 | IR 值 | HTML 对应 | 判定 | 证据 |
|---|---|---|---|---|
| `steps[2].id` | `"retry"` | `step='retry'`（选项点击 else 分支） | 已实现 | HTML 第 177 行；IR 第 87 行 |

### 2.4 `steps[3]` — id `correct`（IR 第 100–113 行）

| IR 键路径 | IR 值 | HTML 对应 | 判定 | 证据 |
|---|---|---|---|---|
| `steps[3].id` | `"correct"` | `step='correct'`（选项点击 `go==='correct'` 分支） | 已实现 | HTML 第 175 行；IR 第 101 行 |

### 2.5 `steps[4]` — id `end`（IR 第 114–117 行）

| IR 键路径 | IR 值 | HTML 对应 | 判定 | 证据 |
|---|---|---|---|---|
| `steps[4].id` | `"end"` | `step='end'` | 已实现 | HTML 第 170 行；IR 第 115 行 |
| `steps[4].atoms` | `[]`（空数组） | 无原子渲染 | 已实现 | IR 第 116 行 `atoms: []`；HTML 中 `end` 分支不渲染任何原子 |

**step 结论**：5 个 step 全部有对应实现；`steps[0].next` 显式指向 `check` 且已实现。step 层无「未实现」项。

---

## 3. 原子（atom）层

IR 共 6 个 atom，分属 3 个 step。

### 3.1 `scenes[0].steps[0].atoms[0]` — shape.draw（IR 第 33–37 行）

```json
{ "type": "shape.draw", "target": "axis", "anim": "stroke" }
```

| 判定 | **部分实现** |
|---|---|
| 证据（IR） | IR 第 34–36 行：`type=shape.draw`、`target=axis`、`anim=stroke` |
| 证据（HTML） | HTML 第 100–103 行 `line()` 函数绘制网格线与坐标轴：`c.strokeStyle='rgba(255,255,255,.12)';c.lineWidth=1`（网格）+ `c.strokeStyle='#828AAF';c.beginPath();c.moveTo(w/2,0);c.lineTo(w/2,h);c.moveTo(0,h*.6);c.lineTo(w,h*.6);c.stroke()`（轴） |
| 差异说明 | 1) HTML 把网格与坐标轴画在**同一次 `stroke()`** 中，且网格色为半透明白、轴色为 `#828AAF`；IR 只声明一个 `target:"axis"` 原子，没有网格线的 atom 声明 → **HTML 多画了 IR 未声明的网格元素**。<br>2) HTML 的坐标轴是**两条独立的线段**（竖轴 x=0 与横轴 y=0.6 对应的像素位置 `h*.6`），并非以原点为交点的完整坐标轴；IR 未规定坐标轴形态，但 HTML 的横轴实际位于 y=0.6（因为 `b=1`，见 3.2）。<br>3) `anim:"stroke"`（描边生长动画）未实现：轴线是一次性 `stroke()`，无渐显/逐段生长。 |

### 3.2 `scenes[0].steps[0].atoms[1]` — chart.plot（IR 第 38–44 行）

```json
{ "type": "chart.plot", "target": "line", "fn": "y = k*x", "vars": ["k"], "anim": "grow" }
```

| 判定 | **部分实现** |
|---|---|
| 证据（IR） | IR 第 39–43 行 |
| 证据（HTML） | HTML 第 99 行 `function line(c,kk,b=1)`；第 105 行 `for(let x=-5;x<=5;x+=.05){let y=kk*x+b, ...}` |
| 差异说明 | 1) **函数模型不一致**：IR 声明 `fn: "y = k*x"`（过原点），HTML 实现 `y = kk*x + b` 且 `b` 默认为 1（HTML 第 99 行 `b=1`，第 105 行 `+b`）。HTML 中的直线恒不经过原点，与 IR 声明的函数不同。<br>2) `anim:"grow"` 未真正实现：HTML 第 134–137 行 `drawPartial(p)` 的注释写明「简化：生长动画用透明度模拟」，但函数体实际只是 `line(ctx,k)` 后 `ctx.save(); ctx.globalAlpha=Math.max(.15,p); ctx.restore();` —— `globalAlpha` 在 `save()` 与 `restore()` 之间没有任何绘制操作，**透明度设置完全无效**，画面每一帧都是完整直线，没有任何生长/渐显效果（`LineGrowAtom.play` 第 124–128 行虽然按时间推进 `progress` 并调用 `drawPartial`，但 `drawPartial` 不裁剪绘制范围）。<br>3) `vars: ["k"]` 已实现（HTML 第 105 行 `kk` 即传入的 `k`，第 184 行 `k=Number(slider.value)`）。<br>4) `target:"line"` 无对应 DOM 标识，HTML 用 `<canvas id="graph">`（第 48 行）承载，无法按 target 定位——属于原型层面可接受，但 IR→HTML 的 target 映射链是缺失的。 |

### 3.3 `scenes[0].steps[1].atoms[0]` — text.fadein / question（IR 第 65–69 行）

```json
{ "type": "text.fadein", "target": "question", "text": "k 越大，直线越——？" }
```

| 判定 | **部分实现** |
|---|---|
| 证据（IR） | IR 第 66–68 行 |
| 证据（HTML） | HTML 第 66 行 `<p id="question">k 越大，直线越——？</p>`，位于 `#choiceBox`（第 65 行）内 |
| 差异说明 | 文本内容**逐字一致**（IR 第 68 行 vs HTML 第 66 行），`target:"question"` 与 HTML `id="question"` 一一对应。但 `anim` 类型 `fadein` **未实现**：该 `<p>` 无 `xhFade` 动画类；CSS 中存在 `@keyframes xhFade{from{opacity:0}to{opacity:1}}`（m0_style.css 第 120 行）但 HTML 未在任何元素上使用它。HTML 中 `fadein` 效果实际只出现在 `.xh-retry-note` 上（m0_style.css 第 171 行 `animation:xhIn .42s var(--spark) both`），且 `xhIn` 是位移+淡入而非纯 fadein。 |

### 3.4 `scenes[0].steps[2].atoms[0]` — text.fadein / retry-note（IR 第 88–93 行）

```json
{ "type": "text.fadein", "target": "retry-note", "text": "回到刚才的实验，你的 k 还是刚才的值，再试试" }
```

| 判定 | **已实现**（仅就文本与 target 而言；动画类本身属 HTML 侧的额外能力） |
|---|---|
| 证据（IR） | IR 第 90–92 行 |
| 证据（HTML） | HTML 第 70 行 `<div id="retryNote" class="xh-retry-note hidden">回到刚才的实验，你的 k 还是刚才的值，再试试。</div>` |
| 差异说明 | `target:"retry-note"` ↔ HTML `id="retryNote"`（连字符→驼峰），语义一致。文本内容一致，仅 IR 无句末句号、HTML 有句号（不计为缺陷）。该元素带 `xh-retry-note` 类，在 m0_style.css 第 166–172 行有 `animation:xhIn .42s var(--spark) both`，属淡入+位移效果。 |

### 3.5 `scenes[0].steps[3].atoms[0]` — text.fadein / feedback（IR 第 102–107 行）

```json
{ "type": "text.fadein", "target": "feedback", "text": "对，k 的绝对值越大，直线越陡。" }
```

| 判定 | **部分实现** |
|---|---|
| 证据（IR） | IR 第 104–106 行 |
| 证据（HTML） | HTML 第 71 行 `<p id="feedback" class="hidden">对，k 的绝对值越大，直线越陡。</p>` |
| 差异说明 | 文本与 target 逐字对应。`fadein` 动画未实现：`<p>` 只有 `hidden` 类，无动画类；无 `xhFade`/`xhIn` 引用。 |

### 3.6 `scenes[0].steps[4].atoms` — 空数组（IR 第 116 行）

| 判定 | **已实现**（IR 声明为空，HTML 亦无对应渲染，无偏差） |

**atom 结论**：6 个 atom — 已实现 2、部分实现 4、未实现 0。核心偏差集中在 **`chart.plot` 的函数模型（`y=k*x` vs `y=kx+1`）与 `grow` 动画（实际无效）**。

---

## 4. 交互（interaction）层

IR 共 4 个显式 `interaction` 对象（第 46、71、95、109 行），类型分布为 `param`×1、`choice`×1、`continue`×2。IR 中**未出现** `quiz`、`hotspot`、`ai-chat` 三种类型（详见第 4.5 节）。

### 4.1 `steps[0].interaction` — type `param`（IR 第 46–60 行）

| IR 键路径 | IR 值 | HTML 对应 | 判定 |
|---|---|---|---|
| `interaction.type` | `"param"` | `<input id="k" type="range">` + `output#readout` | 已实现（HTML 第 54–55 行） |
| `interaction.controls[0].id` | `"slider-k"` | `<input id="k">` | **部分实现**：控件存在但 **id 不一致**，HTML 用 `k` 而非 `slider-k`（HTML 第 55 行；IR 第 50 行）。IR→HTML 的控件 ID 映射断裂 |
| `interaction.controls[0].bind` | `"k"` | `slider.addEventListener('input',()=>{k=Number(slider.value);draw();...})` | 已实现（HTML 第 184 行；IR 第 51 行） |
| `interaction.controls[0].min` | `-5` | `min="-5"` | 已实现（HTML 第 55 行；IR 第 52 行） |
| `interaction.controls[0].max` | `5` | `max="5"` | 已实现（HTML 第 55 行；IR 第 53 行） |
| `interaction.controls[0].step` | `0.1` | `step="0.1"` | 已实现（HTML 第 55 行；IR 第 54 行） |
| `interaction.anchors` | `[-1, 0, 1]` | HTML 第 57 行 `<span>-5</span><span>-1</span><span class="xh-anchor--zero">0 · 水平</span><span>1</span><span>5</span>` | **部分实现**：HTML 多出 `-5` 与 `5` 两个刻度；且 `0` 被标注为「水平」，而 IR 只声明锚点值，未声明该语义 |
| `interaction.staticValues` | `[-2, 0, 1, 3]` | HTML 第 195 行 `[-2,0,1,3].forEach(v=>{...})` | **已实现**（完全一致） |
| `interaction.hint` | `"拖动 k，观察直线方向与陡缓"` | HTML 第 62 行初始文案为 `"固定 b = 1，观察斜率的符号与大小。"`；播放后第 146 行改为 `"拖一拖 k，再点「继续」回答问题。"` | **部分实现**：IR 的 hint 文案在 HTML 中**不存在**（HTML 两处 hint 文案均非 IR 原文）；且初始 hint 提到的「固定 b = 1」是 IR 未声明的变量 |
| （IR 未声明） | — | HTML 第 54 行 `<output id="readout">k = 1.0</output>` + 第 106 行 `readout.value=...` | **HTML 多出**：实时读数控件，IR 无对应声明 |

**param 小结**：核心三要素（控件范围/步进/绑定）已实现；偏差集中在控件 ID、锚点集合、hint 文案。

### 4.2 `steps[1].interaction` — type `choice`（IR 第 71–84 行）

| IR 键路径 | IR 值 | HTML 对应 | 判定 |
|---|---|---|---|
| `interaction.type` | `"choice"` | `#choiceBox` + 两个 `.xh-quiz-option` 按钮 | 已实现（HTML 第 65–69 行） |
| `interaction.prompt` | `"k 越大，直线越——？"` | HTML 第 66 行 `<p id="question">k 越大，直线越——？</p>` | 已实现（逐字一致） |
| `interaction.options[0].text` | `"陡"` | HTML 第 67 行 `<button ... data-go="correct">陡</button>` | 已实现 |
| `interaction.options[0].go` | `"correct"` | `data-go="correct"`；点击分支 `if(go==='correct'){step='correct';...}` | 已实现（HTML 第 67、175 行） |
| `interaction.options[1].text` | `"平"` | HTML 第 68 行 `<button ... data-go="retry">平</button>` | 已实现 |
| `interaction.options[1].go` | `"retry"` | `data-go="retry"`；else 分支 `step='retry'` | 已实现（HTML 第 68、177 行） |

**choice 小结**：**IR 中没有任何 `quiz` 类型的 interaction**（IR 第 71 行 `type` 为 `"choice"`，非 `"quiz"`）。HTML 侧的类名 `xh-quiz-option`（第 67–68 行）是「choice 交互的选项」这一 CSS 约定，不代表实现了 `quiz` 交互类型。IR 未声明选项的正确性标记（如 `correct:true`），HTML 也没有；正确性仅由 `go` 目标隐含，且 HTML 第 30 行 CSS 里有 `.xh-quiz-option--correct` 样式但**没有任何元素使用该类**。

### 4.3 `steps[2].interaction` — type `continue`（IR 第 95–98 行）

| IR 键路径 | IR 值 | HTML 对应 | 判定 |
|---|---|---|---|
| `interaction.type` | `"continue"` | 由「播放/继续」按钮 `playBtn` 承担 | 已实现 |
| `interaction.go` | `"experiment"` | `if(step==='retry'){gotoExperiment();return}` → `gotoExperiment(){step='experiment';...}` | 已实现（HTML 第 162、169 行；IR 第 97 行） |

### 4.4 `steps[3].interaction` — type `continue`（IR 第 109–112 行）

| IR 键路径 | IR 值 | HTML 对应 | 判定 |
|---|---|---|---|
| `interaction.type` | `"continue"` | `playBtn` | 已实现 |
| `interaction.go` | `"end"` | `if(step==='correct'){gotoEnd();return}` → `gotoEnd(){step='end';...}` | 已实现（HTML 第 163、170 行；IR 第 111 行） |

### 4.5 IR 声明了但 HTML 完全不存在的交互类型

IR **没有**声明以下三种 interaction，因此不构成「IR 声明但 HTML 缺失」，而是「IR 与 HTML 双方都未涉及」：

| interaction 类型 | IR 中是否存在 | HTML 中是否存在 |
|---|---|---|
| `param` | 存在（IR 第 47 行） | 存在 |
| `choice` | 存在（IR 第 72 行） | 存在 |
| `quiz` | **不存在** | **不存在**（仅有 CSS 类名 `.xh-quiz-option`，见 4.2 说明） |
| `hotspot` | **不存在** | **不存在** |
| `ai-chat` | **不存在** | **不存在**（HTML 第 92 行 `State` 枚举里有 `WAIT_AI:'wait-ai'`，m0_style.css 第 73–74 行也有 `.xh-state-wait-ai` 样式，但**没有任何代码把状态置为 WAIT_AI**；HTML 第 92、109–119 行中 `State.WAIT_AI` 无任何引用点） |

**结论**：IR 与 HTML 在 interaction **类型集合**上是一致的（都只覆盖 param 与 choice/continue）。真正的缺口不在类型上，而在字段级偏差（见第 4.1 节）。

---

## 5. 变量（vars）层

| IR 键路径 | IR 值 | HTML 对应 | 判定 | 证据 |
|---|---|---|---|---|
| `vars.k` | `1` | `let k=1;` | 已实现 | HTML 第 91 行；IR 第 18 行 |
| `vars.k` 的作用域 | 全局 | 单一模块级 `let k`，被 `line(ctx,k)`（第 106、200 行）、`draw()`、`snap`（第 144、178、184 行）共享 | 已实现 | HTML 第 91、99、106、144、178、184 行 |
| （IR 未声明） | — | `b=1`（`line` 函数默认参数，HTML 第 99 行；第 105 行参与 `y=kk*x+b`） | **HTML 多出的变量**：IR 的 `vars` 只声明了 `k` 一个变量，HTML 隐含了第二个常量参数 `b`（=1），且它改变了直线模型（见 3.2） |

**vars 结论**：IR 声明的 1 个变量全部实现；HTML 多出 1 个 IR 未声明的 `b`。

---

## 6. 分支（go 目标）可达性核对

IR 中全部 `go` 目标共 4 个：出现在 IR 第 77 行（`options[0].go="correct"`）、第 81 行（`options[1].go="retry"`）、第 97 行（`steps[2].interaction.go="experiment"`）、第 111 行（`steps[3].interaction.go="end"`）。此外 `steps[0].next="check"`（IR 第 31 行）与 `scenes[0].onEnd="done"`（IR 第 119 行）也是转移声明，一并核对。

| go 目标 | 声明位置 | HTML 中的落点 | 可达性 | 判定 |
|---|---|---|---|---|
| `check`（`next`） | IR 第 31 行 | HTML 第 168 行 `gotoCheck()` | 可达，但**仅在 `state===State.WAIT_INTERACTION` 时**才可触发（HTML 第 160 行 `if(step==='experiment'&&state===State.WAIT_INTERACTION){gotoCheck();return}`） | 已实现，触发条件比 IR 严格（IR 未设此前置条件，见第 7.1 节） |
| `correct` | IR 第 77 行 | HTML 第 175 行 `step='correct'` | 可达 | 已实现 |
| `retry` | IR 第 81 行 | HTML 第 177 行 `step='retry'` | 可达 | 已实现 |
| `experiment` | IR 第 97 行 | HTML 第 169 行 `gotoExperiment()` | 可达 | 已实现 |
| `end` | IR 第 111 行 | HTML 第 170 行 `gotoEnd()` | 可达 | 已实现 |
| `done`（`onEnd`） | IR 第 119 行 | 无 | **不可达 / 无对应实现**：HTML 无 `done` 状态、无 `done` 回调，`gotoEnd()` 只是把状态置为 `State.IDLE`（HTML 第 170 行） | 未实现（onEnd 语义） |

**go 结论**：4 个 `go` 目标 + 1 个 `next` 全部可达且有落点；`onEnd:"done"` 声明缺失对应实现。

---

## 7. 逻辑缺陷

以下为实际比对代码后发现的**行为层缺陷**，每条给出触发条件与实际后果。

### 7.1 缺陷一：选完「陡」之后，`correct` step 的 `continue` 交互需要再点一次「播放」按钮，语义偏差（严重）

- **证据**：
  - IR 第 109–112 行：`steps[3].interaction = { "type": "continue", "go": "end" }` —— `continue` 表示「一次点击即跳转到 end」。
  - HTML 第 175 行（选对分支）：`if(go==='correct'){step='correct';choiceBox.classList.add('hidden');feedback.classList.remove('hidden');setState(State.WAIT_INTERACTION);playBtn.textContent='结束'}` —— 只把状态置为 `WAIT_INTERACTION`，**不调用 `gotoEnd()`**。
  - HTML 第 163 行：`if(step==='correct'){gotoEnd();return}` —— 跳转 `end` 挂在 `playBtn.onclick` 上。
  - HTML 第 118 行：`playBtn.textContent=(s===State.PAUSED)?'▶ 恢复':(s===State.WAIT_INTERACTION)?'继续':'▶ 播放'` —— 但第 175 行在 `setState` **之后**又写了一次 `playBtn.textContent='结束'`，把 `setState` 设的「继续」覆盖掉。
- **触发条件**：学生点击选项「陡」（HTML 第 67 行）→ 进入 `correct` step。
- **实际后果**：
  1. 交互语义被降级为「两次点击」——第一次点选项（切到 correct 并显示反馈），第二次点「结束」按钮才进入 end 步。IR 声明的是单次 `continue`。
  2. 按钮文案状态机出现冲突：第 175 行把按钮写成「结束」，但第 118 行的 `setState` 依据 `WAIT_INTERACTION` 写的是「继续」；由于第 175 行的赋值在 `setState` 之后，最终显示「结束」，与状态机自身的规则不一致。任何后续对 `State.WAIT_INTERACTION` 的 `setState` 调用都会把文案改回「继续」（第 118 行），造成文案在「结束」与「继续」之间漂移。
  3. 同一个问题存在于 `retry` 分支（HTML 第 179 行 `playBtn.textContent='再试一次'`），但 `retry` 的 `continue` 在 IR 中同样是单次跳转（IR 第 97 行），HTML 第 162 行 `if(step==='retry'){gotoExperiment();return}` 确实需要再点一次——**两处都需要额外一次点击，均超出 IR 的 `continue` 语义**。

### 7.2 缺陷二：`drawPartial` 的生长动画完全无效（严重）

- **证据**：HTML 第 134–137 行
  ```js
  function drawPartial(p){ // 生长：只画前 p 比例
    line(ctx,k); // 简化：生长动画用透明度模拟
    ctx.save();ctx.globalAlpha=Math.max(.15,p);ctx.restore();
  }
  ```
  `globalAlpha` 在 `save()` 与 `restore()` 之间**没有任何绘制调用**，设置随即被 `restore()` 撤销。
- **触发条件**：点击「▶ 播放」→ `LineGrowAtom.play()`（HTML 第 124–128 行）以 16ms 间隔调用 `drawPartial(this.progress)`，progress 从 0 递增到 1，历时 1.2 秒。
- **实际后果**：这 1.2 秒内画面上始终是**完整的一条直线**，没有任何生长或渐显过程；同时 `progress` 变量被维护但从不出现在任何绘制计算中（`drawPartial` 只用 `p` 算了一个随即被丢弃的 alpha）。IR 第 43 行声明的 `anim:"grow"` 在用户可见层面等于未实现；`LineGrowAtom` 的 `snapshot()`/`restore()`（第 131–132 行）虽然保存了 `progress`，但恢复后画面与恢复前完全一致，快照机制在此处没有视觉意义。

### 7.3 缺陷三：坐标轴位置与直线模型不自洽，横轴不在 y=0（中等）

- **证据**：
  - HTML 第 103 行：`c.moveTo(0,h*.6);c.lineTo(w,h*.6)` —— 横轴画在画布高度的 60% 处。
  - HTML 第 105 行：`let y=kk*x+b`，其中 `b` 默认 1（第 99 行 `function line(c,kk,b=1)`），横轴屏幕像素换算为 `py=h-(y+4)/10*h`，当 y=0 时 `py=h-0.4h=0.6h`，即 **y=0 恰好落在 h*.6**。
  - 竖轴 `c.moveTo(w/2,0);c.lineTo(w/2,h)` 对应 x=0（第 102 行 `px=(x+5)/10*w`，x=0 时 px=w/2）。
- **触发条件**：任何时刻显示画面。
- **实际后果**：横轴与竖轴在 (w/2, h*0.6) 处相交，但该交点在数据坐标里是 **(0, 0)**，而直线 `y=kx+1` 经过的是 **(0, 1)**（像素 y = h-(1+4)/10*h = h*0.5）。也就是说，**直线与纵轴的交点画在横轴上方 0.1h 处**，看上去像是被平移了——对「k 越大直线越陡」这一教学结论不构成干扰，但直线被固定截距 `b=1` 平移，意味着**在 k=0 时直线是一条位于横轴上方的水平线**，而 HTML 的提示文案（第 62 行）恰恰把 k=0 标为「0 · 水平」（第 57 行）——「水平」成立，但「y=kx」的过原点性质被 `b=1` 破坏，IR 第 41 行的 `fn:"y = k*x"` 在画面上得不到体现。

### 7.4 缺陷四：静态模式切换会移除「切换 static」按钮本身，且按钮无法切回（中等）

- **证据**：HTML 第 187–201 行
  ```js
  document.getElementById('mode').addEventListener('click',()=>{
    const isStatic=stage.classList.toggle('static');
    if(isStatic){
      document.getElementById('mode').remove();   // 第 190 行：把切换按钮自己删掉
      ...
  ```
- **触发条件**：点击「切换 static」按钮（第 44 行）。
- **实际后果**：
  1. 切换进入 static 后，**无法再切回 interactive**——按钮已从 DOM 中 `remove()`，且第 188 行的 `toggle('static')` 已无对应触发源。
  2. IR 第 10 行 `"supportedModes": ["interactive", "static"]` 暗示两种模式并存可切换；HTML 实现了「切过去」但没有实现「切回来」。
  3. `meta.mode`（IR 第 9 行 `"interactive"`）在 HTML 中作为初始状态存在（`<main class="xh-stage xh-state-idle" id="stage">`，第 40 行，未加 `static` 类），默认值一致。

### 7.5 缺陷五：static 模式下的选择/反馈区被直接删除，与 CSS 的 static 规则设计冲突（中等）

- **证据**：
  - HTML 第 192 行：`choiceBox.remove();retryNote.remove();feedback.remove();endNote.remove();`
  - m0_style.css 第 151–163 行专门为 static 模式写了 quiz 样式：`.xh-static .xh-quiz-options{pointer-events:none}`、`.xh-static .xh-quiz-option--correct{border:2px solid var(--gold);...}`、`.xh-static .xh-quiz-explain{display:block !important; ...}`。
- **触发条件**：切换到 static 模式。
- **实际后果**：CSS 为 static 模式准备的「选项保留但不可点、正确答案加金边、解析平铺」这套设计**永远不会生效**，因为 DOM 元素已被 `remove()`。`m0_style.css` 第 156–158 行的 `.xh-quiz-option--correct` 规则在 HTML 中也**从未被任何元素使用**——HTML 第 30 行的内联样式 `.xh-quiz-option--correct{border-color:var(--gold);color:var(--gold)}` 是同名但写在 `<style>` 块里的另一条规则，同样没有元素挂载。静态投影因此只剩 4 张小图（HTML 第 195–197 行），**IR 第 58 行的 `staticValues` 之外，static 模式下的 quiz 答案与解析全部缺失**。

### 7.6 缺陷六：`fastForward` 可把 `step` 留在 `experiment` 且不推进流程（低）

- **证据**：HTML 第 152–155 行
  ```js
  function fastForward(){
    if(currentAtom){currentAtom.fastForward();currentAtom=null}
    setState(State.WAIT_INTERACTION);hint.textContent='已快进。拖一拖 k，再点「继续」。';
  }
  ```
  第 115 行 `ffBtn.style.display=playing?'inline-flex':'none'` —— 快进按钮仅在 `PLAYING` 态可见。
- **触发条件**：在 `experiment` step 播放动画期间点击「⏩ 快进」。
- **实际后果**：快进后状态变为 `WAIT_INTERACTION`，`step` 仍为 `'experiment'`。此时按钮组被隐藏（m0_style.css 第 103–104 行 `.xh-state-wait-interaction .xh-controls{display:none}`，但内联 `.actions` 容器在 HTML 第 74 行并**没有** `xh-controls` 类，因此实际不会被隐藏——见下），而「继续」按钮的第 160 行分支 `step==='experiment'&&state===WAIT_INTERACTION` 会调 `gotoCheck()`，逻辑仍能继续。**实际后果是：`fastForward` 之后 `hint` 文案说「再点『继续』」，但玩家看到的是被 `setState` 换掉文案的播放按钮**，两处提示并存，用户不清楚该点哪个。此外 `ffBtn`/`pauseBtn` 的显隐由内联 `style.display` 控制（HTML 第 115–116 行），而 CSS 第 99–101 行又用 `.xh-state-playing .xh-btn--ff{display:inline-flex}` 做了同类控制——**两套机制并存**，内联样式优先级更高，CSS 的对应规则实际失效。

### 7.7 缺陷七：retry 回退恢复的 `k` 其实是「用户当前值」而非「实验时的值」（低—中）

- **证据**：
  - HTML 第 144 行：`snap={k,step,progress:0}` —— 快照在**动画开始时**拍下。
  - HTML 第 184 行：`slider.addEventListener('input',()=>{k=Number(slider.value);draw();if(snap)snap.k=k})` —— **每次拖动都把新值写回 snap**。
  - HTML 第 178 行（retry 分支）：`if(snap){k=snap.k;slider.value=k;draw()}` —— 从 snap 恢复 k。
- **触发条件**：拖动滑块改变 k → 播放 → 点「继续」进入 check → 点「平」触发 retry。
- **实际后果**：`snap.k` 在拖动时被持续覆盖，因此第 178 行「回退保留实验状态」实际是**把 k 还原成玩家刚才拖到的值**——也就是说回退到 `experiment` 后直线与出错前完全一致，看不出任何「回到刚才的实验」的回退效果。IR 第 92 行的文案「回到刚才的实验，你的 k 还是刚才的值」在字面上成立，但**回退动作本身没有产生任何视觉变化**，分支的存在感被削弱。真正能实现 IR 语义的写法应是「快照保存播放时的 k、拖动不写回快照」。

---

## 8. 汇总：IR 声明但 HTML 缺失 / 缺失项清单

按重要度排序：

| # | 缺失项 | IR 证据 | HTML 证据 | 影响 |
|---|---|---|---|---|
| 1 | `chart.plot` 的函数模型 `fn:"y = k*x"` | IR 第 41 行 | HTML 第 99、105 行实现为 `y = kk*x + b`（b≡1） | **高**：IR 的直线过原点，HTML 的直线不��原点；两者不是同一个数学对象 |
| 2 | `chart.plot` 的 `anim:"grow"` | IR 第 43 行 | HTML 第 134–137 行 `drawPartial` 的 alpha 设置无效 | **高**：生长动画不可见（详见 7.2） |
| 3 | `shape.draw` 的 `anim:"stroke"` | IR 第 36 行 | HTML 第 100–103 行一次性 `stroke()`，无描边生长 | 中：坐标轴无入场动画 |
| 4 | `text.fadein` 的 fadein 动画（question / feedback 两处） | IR 第 66、104 行 | HTML 第 66、71 行元素无动画类；`xhFade` 关键帧（m0_style.css 第 120 行）无人使用 | 中：文字直接出现 |
| 5 | `scenes[0].onEnd = "done"` | IR 第 119 行 | HTML 第 92 行 `State` 枚举无 `done`；第 170 行 `gotoEnd()` 置为 `State.IDLE` | 中：终态语义与 IR 不符，且 `idle` 角标文案是「待播放」（m0_style.css 第 61 行），结束态显示「待播放」会误导 |
| 6 | `interaction.anchors` 的精确集合 `[-1,0,1]` | IR 第 57 行 | HTML 第 57 行为 `-5 / -1 / 0·水平 / 1 / 5` | 中：多出两个刻度，且给 0 附加了 IR 未声明的「水平」语义 |
| 7 | `interaction.hint` 文案「拖动 k，观察直线方向与陡缓」 | IR 第 59 行 | HTML 第 62、146、154、168 行四处 hint 文案均非 IR 原文 | 中：初始 hint 还引入了 IR 未声明的变量 b |
| 8 | `interaction.controls[0].id = "slider-k"` | IR 第 50 行 | HTML 第 55 行 `id="k"` | 低：控件 ID 映射断裂，无法按 IR 的 id 定位控件 |
| 9 | `variant.ratio = "1:1"` | IR 第 25 行 | HTML 第 14 行 `aspect-ratio:4/3` | 低：画幅比例不符 |
| 10 | `steps[0].next = "check"` 的无条件可达性 | IR 第 31 行 | HTML 第 160 行附加了 `state===WAIT_INTERACTION` 前置条件 | 低：IR 未设此限制 |

## 9. 汇总：HTML 有但 IR 未声明

| # | HTML 侧多出的东西 | HTML 证据 | 说明 |
|---|---|---|---|
| 1 | **隐含变量 `b`（恒为 1）** | HTML 第 99 行 `function line(c,kk,b=1)`、第 105 行 `y=kk*x+b`、第 62 行提示文案「固定 b = 1」 | IR `vars`（第 17–19 行）只声明了 `k` |
| 2 | **坐标网格线** | HTML 第 100–102 行绘制 11+11 条网格线 | IR 只有一个 `shape.draw` 原子 `target:"axis"`，无网格 atom |
| 3 | **实时读数 `output#readout`** | HTML 第 54、106 行 | IR 的 param 交互只声明了 `controls`，无读数字段 |
| 4 | **`static` 模式切换按钮** | HTML 第 44、187–201 行 | IR 的 `meta.supportedModes` 声明了两模式，但无「模式切换」这一交互声明 |
| 5 | **播放 / 快进 / 暂停三按钮组** | HTML 第 74–78、140–166 行 | IR 未声明任何 `playback` 类交互；IR 的 `continue` 交互只隐含「点击继续」 |
| 6 | **五态状态机 `State`** | HTML 第 92、109–119 行 | IR 未声明状态机；`WAIT_AI` 状态定义后无任何使用点 |
| 7 | **`#endNote`「本节结束。」** | HTML 第 72 行 | IR `steps[4].atoms` 为空数组（第 116 行），未声明任何终局文案 |
| 8 | **静态小图的 canvas 标签 `k = v`** | HTML 第 197 行 `g.fillText(\`k = ${v}\`,12,26)` | IR 的 `staticValues` 只声明了数值集合，未声明标签渲染 |
| 9 | **CSS 中定义但 HTML 未使用的 `.xh-quiz-option--correct`** | m0_style.css 第 156–158 行 / 第 152–154 行；HTML 第 30 行同名内联规则 | HTML 无任何元素挂载该类，正确项在 static 模式下不会加金边 |

---

## 10. 逐项核对表（全量）

### 10.1 vars

| IR 键路径 | 值 | 判定 | 证据 |
|---|---|---|---|
| `vars.k` | 1 | 已实现 | HTML 第 91 行 `let k=1;` |

### 10.2 scenes / steps / atoms

| IR 键路径 | 判定 | 关键证据 |
|---|---|---|
| `scenes[0]` (id=slope-lab) | 已实现 | HTML 第 13、40 行 |
| `scenes[0].layout` | 已实现 | HTML 第 13 行 |
| `scenes[0].variant.ratio` | 部分实现 | IR 1:1（IR 第 25 行）↔ HTML 4/3（HTML 第 14 行） |
| `scenes[0].variant.rule` | 已实现 | HTML 第 100–102 行 |
| `scenes[0].steps[0]` (experiment) | 已实现 | HTML 第 94、141–151 行 |
| `scenes[0].steps[0].next` | 已实现 | HTML 第 160、168 行 |
| `scenes[0].steps[0].atoms[0]` (shape.draw/axis/stroke) | 部分实现 | HTML 第 100–103 行；无 stroke 生长动画 |
| `scenes[0].steps[0].atoms[1]` (chart.plot/line/grow) | 部分实现 | HTML 第 105 行；`b=1` 与 `y=k*x` 不符；grow 无效 |
| `scenes[0].steps[1]` (check) | 已实现 | HTML 第 168 行 |
| `scenes[0].steps[1].atoms[0]` (text.fadein/question) | 部分实现 | HTML 第 66 行；无 fadein 动画 |
| `scenes[0].steps[2]` (retry) | 已实现 | HTML 第 177 行 |
| `scenes[0].steps[2].atoms[0]` (text.fadein/retry-note) | 已实现 | HTML 第 70 行 |
| `scenes[0].steps[3]` (correct) | 已实现 | HTML 第 175 行 |
| `scenes[0].steps[3].atoms[0]` (text.fadein/feedback) | 部分实现 | HTML 第 71 行；无 fadein 动画 |
| `scenes[0].steps[4]` (end) | 已实现 | HTML 第 170 行 |
| `scenes[0].steps[4].atoms` (空) | 已实现 | IR 第 116 行 |
| `scenes[0].onEnd` | 未实现 | IR 第 119 行 `"done"`；HTML 无 done 状态 |

### 10.3 interactions

| IR 键路径 | 判定 | 关键证据 |
|---|---|---|
| `steps[0].interaction.type` (param) | 已实现 | HTML 第 52–59 行 |
| `steps[0].interaction.controls[0].id` | 部分实现 | IR `slider-k`（第 50 行）↔ HTML `k`（第 55 行） |
| `steps[0].interaction.controls[0].bind` | 已实现 | HTML 第 184 行 |
| `steps[0].interaction.controls[0].min/max/step` | 已实现 | HTML 第 55 行 `min="-5" max="5" step="0.1"` |
| `steps[0].interaction.anchors` | 部分实现 | HTML 第 57 行多出 -5、5 |
| `steps[0].interaction.staticValues` | 已实现 | HTML 第 195 行 `[-2,0,1,3]` |
| `steps[0].interaction.hint` | 部分实现 | HTML 第 62、146 行文案均非 IR 原文 |
| `steps[1].interaction.type` (choice) | 已实现 | HTML 第 65–69 行 |
| `steps[1].interaction.prompt` | 已实现 | HTML 第 66 行 |
| `steps[1].interaction.options[0].text/go` | 已实现 | HTML 第 67、175 行 |
| `steps[1].interaction.options[1].text/go` | 已实现 | HTML 第 68、177 行 |
| `steps[2].interaction.type` (continue) | 已实现 | HTML 第 162、169 行 |
| `steps[2].interaction.go` | 已实现 | HTML 第 169 行 |
| `steps[3].interaction.type` (continue) | 已实现 | HTML 第 163、170 行 |
| `steps[3].interaction.go` | 已实现 | HTML 第 170 行 |

### 10.4 go / next 目标

| IR 键路径 | 目标 | 判定 | 证据 |
|---|---|---|---|
| `steps[0].next` | check | 已实现 | HTML 第 168 行 |
| `steps[1].interaction.options[0].go` | correct | 已实现 | HTML 第 175 行 |
| `steps[1].interaction.options[1].go` | retry | 已实现 | HTML 第 177 行 |
| `steps[2].interaction.go` | experiment | 已实现 | HTML 第 169 行 |
| `steps[3].interaction.go` | end | 已实现 | HTML 第 170 行 |
| `scenes[0].onEnd` | done | 未实现 | HTML 无对应 |

---

## 11. 总体判定

- **场景与流程骨架**（scene → step → go 分支图）**一致**：IR 声明的 5 个 step、4 个 go 目标、1 个 next，在 HTML 中都有明确落点且相互连通，分支图完整（experiment → check → {retry → experiment | correct → end}）。
- **交互类型集合一致**：IR 只声明了 param / choice / continue，HTML 也只实现了这三种；`quiz`、`hotspot`、`ai-chat` 双方均未涉及（HTML 中的 `xh-quiz-option` 只是 CSS 类名约定，不是 quiz 交互）。
- **字段级存在明显偏差**，集中在三类：
  1. **数学模型偏差（最严重）**：IR 的 `fn:"y = k*x"` 在 HTML 中变成 `y = kx + 1`，且引入了 IR 未声明的变量 `b`。这不是实现细节差异，而是学生看到的图形与 IR 规格描述的不是同一个函数。
  2. **动画语义落空**：`grow` 与 `stroke` 两类动画在 HTML 中都没有可观察的实现，其中 `grow` 甚至是「写了但恒等失效」的代码（`drawPartial` 中 alpha 设置无绘制作用）。
  3. **文本与标注偏差**：`hint` 文案、锚点集合、控件 ID 均与 IR 不符，且 HTML 的初始 hint 引入了 IR 中不存在的变量 b。
- **交互语义偏差**：`continue` 类型的两个跳转在 HTML 中都需要额外一次「播放/结束」按钮点击才能完成，比 IR 声明多一步；`retry` 的回退因快照被拖动事件覆盖而不产生任何视觉变化。
- **未实现项**只有一项：IR 第 119 行 `scenes[0].onEnd = "done"`，HTML 中不存在 `done` 终态，终局落到了 `State.IDLE`（角标文案显示「待播放」）。
- HTML 侧多出 9 类 IR 未声明的内容，其中 `b`（变量）、网格线、读数、播放控制组、五态状态机、模式切换按钮是最值得回写进 IR 的部分。

---

*核对人：独立核对员（ir-html-check）　｜　核对基准文件：`产品/引擎/m0_prototype.ir.json`、`产品/引擎/m0_prototype.html`、`产品/引擎/m0_style.css`　｜　本文件为静态比对结论，未运行原型、未联网。*
