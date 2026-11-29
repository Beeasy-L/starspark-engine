# 核对报告：CORS 试验记录与原始数据吻合性

> 核对人：独立核对员
> 核对日期：2026-11-26
> 核对对象：
> - `文档\新引擎\04_验收\cors试验记录.md`（下称「记录文档」）
> - `文档\新引擎\04_验收\cors试验原始数据.json`（下称「数据1」）
> - `文档\新引擎\04_验收\cors试验原始数据2.json`（下称「数据2」）
> - `文档\新引擎\04_验收\cors试验原始数据.txt`（下称「数据txt」）
> 核对方式：逐字只读比对，**未联网、未发起任何网络请求、未运行脚本、未修改任何被核对文件**。

---

## 0. 总体结论速览

| 维度 | 判定 |
|------|------|
| 表格中的状态码、耗时毫秒数、request_id | **全部一致**，未发现任何数字对不上 |
| 文档引用的两段响应体原文 | **逐字一致**，无出入 |
| 结论 (a)「DeepSeek 未被 CORS 拦截」 | **表述过强**（结论在窄口径下成立，机制与外推均无证据支撑） |
| 结论 (b)「OpenAI 不通非 CORS 原因」 | **归因成立**，但论据表述有一处错误（`Failed to fetch` 并非 CORS 专属特征） |
| 「约 30 行本地代理」代码块 | **存在多处实际缺陷**，其中 1 项会导致进程崩溃、1 项会导致客户端永久挂起、1 项会直接跑不起来 |
| 「未覆盖项」清单 | **有实质遗漏**（预检响应本身、真实 Origin 源、ACAO 真实取值、SSE 分片、非浏览器对照、PNA 等） |
| 数据文件层面 | `cors试验原始数据.txt` 与 `cors试验原始数据.json` **内容完全相同**，不构成独立的第二轮采样；记录文档的「原始数据」清单未列出该 txt |

---

## 一、逐条数字核对

### 1.1 第一轮表格（记录文档第 26–31 行）vs 数据1 `results[0..3]`

| 文档行 | 文档写的 | 数据实际是 | 判定 |
|---------|----------|------------|------|
| 28 | `api.deepseek.com/chat/completions` / POST / 请求到达，响应可读 / **401** | `url: "https://api.deepseek.com/chat/completions"`, `method: "POST"`, `status: 401`, `outcome: "HTTP_RESPONSE_REACHED"`, `bodyHead` 非空 | ✅ 一致 |
| 29 | `api.deepseek.com/responses` / POST / 请求到达，响应可读 / **401** | `url: "https://api.deepseek.com/responses"`, `method: "POST"`, `status: 401`, `outcome: "HTTP_RESPONSE_REACHED"`, `bodyHead` 非空 | ✅ 一致 |
| 30 | `api.openai.com/v1/chat/completions` / POST / 连接失败 / 无状态码 / `TypeError: Failed to fetch` / 底层 `net::ERR_CONNECTION_TIMED_OUT` / **21075 ms** | `url: "https://api.openai.com/v1/chat/completions"`, `method: "POST"`, `outcome: "FETCH_REJECTED"`, `errorName: "TypeError"`, `errorMessage: "Failed to fetch"`, `status: null`, `ms: 21075`；console 第 3 行 `"[requestfailed] https://api.openai.com/v1/chat/completions :: net::ERR_CONNECTION_TIMED_OUT"` | ✅ 一致 |
| 31 | `api.deepseek.com/models` / GET / 请求到达，响应可读 / **401** | `url: "https://api.deepseek.com/models"`, `method: "GET"`, `status: 401`, `outcome: "HTTP_RESPONSE_REACHED"`, `bodyHead` 非空 | ✅ 一致 |

**核对结论：第一轮四行的状态码、耗时（仅第 3 行）、错误原文、URL、方法全部对得上，未发现数字错误。**

补充说明（属「记录不完整」而非「数据不符」）：记录文档的第一轮表格**没有耗时列**，而数据1 实际记录了三个 DeepSeek 请求的耗时：

| 目标 | 数据1 `ms` | 文档是否呈现 |
|------|------------|--------------|
| `/chat/completions` | **313** | ❌ 未呈现 |
| `/responses` | **222** | ❌ 未呈现 |
| `/models` (GET) | **237** | ❌ 未呈现 |

**建议**：在第一轮表格补上耗时列（313 / 222 / 237 ms），否则文档声称「记录三类事实」但漏掉了实测数据中已有的量。

### 1.2 第二轮表格（记录文档第 41–45 行）vs 数据2 `results[0..2]`

| 文档行 | 文档写的 | 数据实际是 | 判定 |
|---------|----------|------------|------|
| 43 | A：`chat/completions` + `Authorization` + `Content-Type: application/json` / POST / 请求到达，响应可读 / **401** / **283 ms** | `name: "DeepSeek POST + Authorization + JSON"`, `url: ".../chat/completions"`, `method: "POST"`, `hasAuth: true`, `outcome: "HTTP_RESPONSE_REACHED"`, `status: 401`, `ms: 283` | ✅ 一致 |
| 44 | B：`models` + `Authorization` / GET / 请求到达，响应可读 / **401** / **179 ms** | `name: "DeepSeek GET models + Authorization"`, `method: "GET"`, `hasAuth: true`, `status: 401`, `ms: 179` | ✅ 一致 |
| 45 | C：`chat/completions` + `Authorization` + `stream:true` / POST / 请求到达，响应可读 / **401** / **180 ms** | `name: "DeepSeek POST stream=true + Authorization"`, `method: "POST"`, `hasAuth: true`, `status: 401`, `ms: 180` | ✅ 毫秒与状态码一致；`stream:true` 仅见于 `name` 字段（见 §3.3） |

**核对结论：第二轮三个毫秒数 283 / 179 / 180 与数据完全一致。**

### 1.3 响应体原文引用核对

**第一轮第 1 项（记录文档第 36 行）：**

```
{"error":{"message":"Authentication Fails (governor) (request_id: 303c9bfd-389b-4a66-be6f-e1400df9eec1)","type":"authentication_error","param":null,"code":"invalid_request_error"}}
```
→ 与数据1 `results[0].bodyHead` **逐字一致**（含 request_id `303c9bfd-389b-4a66-be6f-e1400df9eec1`、括号 `(governor)`、`param:null`、字段顺序）。✅

**第二轮 A 项（记录文档第 50 行）：**

```
{"error":{"message":"Authentication Fails, Your api key: ****test is invalid (request_id: 2926d84a-ad04-44fe-b494-a62e0268ecde)","type":"authentication_error","param":null,"code":"invalid_request_error"}}
```
→ 与数据2 `results[0].bodyHead` **逐字一致**（含 request_id `2926d84a-ad04-44fe-b494-a62e0268ecde`、脱敏串 `****test`）。✅

**核对结论：两处引用原文均无出入。**

### 1.4 环境与试验条件核对（记录文档第 5、18 行）

| 文档写的 | 数据实际是 | 判定 |
|----------|------------|------|
| Playwright headless Chromium **153.0.8010.12** | 数据2 `requests[*].headers["user-agent"]` = `Mozilla/5.0 (Windows NT 10.0; Win64; x64) ... HeadlessChrome/153.0.8010.12 Safari/537.36`；`sec-ch-ua` 含 `"Chromium";v="153"` | ✅ 一致 |
| **Windows x64** | UA 含 `Windows NT 10.0; Win64; x64`；`sec-ch-ua-platform: "\"Windows\""` | ✅ 一致 |
| 页面以 `file://` 打开，`Origin: null` | 数据2 三个请求的 `headers.origin` 均为字符串 `"null"`；`referer: ""` | ✅ 一致（但见 §3.4：Origin 为 null 也可能来自 sandbox iframe，本次无其它证据可区分） |
| 测试 Key = `sk-dummy-key-for-preflight-test` | 数据2 三个请求 `headers.authorization` = `Bearer sk-dummy-key-for-preflight-test` | ✅ 一致 |

### 1.5 数据文件本身的核对

- `cors试验原始数据.txt` 与 `cors试验原始数据.json`：**console 数组、results 数组、全部字段、全部 request_id、全部 ms 数值完全相同**。即 txt 是同一份数据的重复导出，**不是第二次独立采样**。
- 记录文档第 6 行「原始数据」清单列为 `cors试验原始数据.json`、`cors试验原始数据2.json`、`cors试验页面.png`、`cors试验页面2.png`，**未列出 `cors试验原始数据.txt`**。
  - **建议**：要么在清单中补上 txt，要么删除这个重复文件，避免读者误以为存在额外的独立数据源。
- 记录文档第 6 行引用的两张 PNG（`cors试验页面.png`、`cors试验页面2.png`）不在本次核对范围（按指示只读 4 个文件），故其内容未被核验；记录文档正文亦未引用这两张图中的任何信息，因此不影响本报告结论。

---

## 二、发现的全部不一致 / 表述问题清单

> 编号 P1–P12。P1–P3 属「结论与数据不符」，P4–P8 属「表述过强 / 逻辑越界」，P9–P12 属「证据缺口与记录遗漏」。

### P1【结论与数据不符 · 严重】「未出现 OPTIONS」被当成「服务端直接放行」的证据

- **文档写的**（第 67 行）：「未观测到 `OPTIONS` 预检请求，说明服务端对 `Origin: null`（`file://` 打开）这一来源直接放行并回送可读响应。」
- **数据实际是**：数据2 的 `requests` 数组共 3 条，全部是业务请求（POST `/chat/completions`、GET `/models`、POST `/chat/completions`），**确实没有 OPTIONS 记录**。
- **问题**：数据只能证明「捕获数组里没有 OPTIONS 记录」，**不能推出服务端的行为**。缺失一次预检至少有三种互斥解释：
  1. 浏览器认为该请求**不触发预检**（即本次请求根本没有走 CORS 校验路径，例如测试环境以 `--disable-web-security` 启动、或 `file://` 源被视为同源/不透明源而走了豁免路径）；
  2. 预检**确实发生了**，但 Playwright 的请求捕获未包含预���请求（Playwright 历史上对 CORS 预检请求的事件上报存在过缺口），所以数组里看不到；
  3. 预检发生了且被捕获——但这与数据矛盾，排除。
  更关键的是：**第 2 行「第二轮：带 Authorization 头（触发跨域预检条件）」的小节标题本身就断言「触发了预检条件」，而第 55 行又说「未出现 OPTIONS」——文档内部自相矛盾。** 按 Fetch 规范，`Authorization` 头与 `Content-Type: application/json` **都不是** CORS 安全列表头，只要请求被判定为跨域就**必须**先发 OPTIONS 预检。数据里既没有 OPTIONS、请求又成功了，二者只能用「本次没有真正走 CORS 校验路径」或「捕获不完整」来解释，**没有一种解释支持「服务端直接放行」**。
- **结论强度判定：过强。**
- **建议表述**：删除「说明服务端……直接放行」这半句，改为客观陈述：
  > 「捕获数组中未出现 `OPTIONS` 预检记录。数据不足以区分『该请求未被判定为跨域（未进入 CORS 校验路径）』与『预检已发生但未被捕获』两种情况，因此**本次数据无法证明服务端对预检的处理策略**。」

### P2【结论与数据不符 · 严重】「响应头为 null」的成因被单方面断言

- **文档写的**（第 57 行）：「响应头中 `access-control-allow-origin` / `-allow-headers` / `-allow-methods` 均读作 `null`（**未在可读响应头中暴露**），但响应体成功被 JS 读取，说明浏览器层并未阻断。」
- **数据实际是**：数据2 三条记录的 `corsAllowOrigin`、`corsAllowHeaders`、`corsAllowMethods` 全部为 `null`；数据1 的 `corsHeader` 也全部为 `null`。
- **问题**：括号里的「未在可读响应头中暴露」是**对成因的断言**，而数据只记录了取值 `null`，**没有区分**：
  - (i) 服务端**根本没有返回**这三个头；还是
  - (ii) 服务端**返回了**，但浏览器对跨域响应做了响应头过滤（跨域响应的可见响应头仅限 CORS 安全列表 + `Access-Control-Expose-Headers` 指定项），脚本读取不到。
  两种情况都会产生 `null`，**本次数据无法区分**。文档直接选了 (ii)，而这恰恰是任务所问的「有没有可能是响应头没暴露但实际是放行的」——**答案是有可能，而且数据无法排除**。
- **附带的独立推理（不依赖上述歧义）**：既然响应体**确实被 JS 读到了**，那么在 CORS 校验生效的前提下，服务端**一定**返回了一个与 `Origin: null` 匹配且可用的 `Access-Control-Allow-Origin`。所以「服务端没有 CORS 头、浏览器其实放行了」这一解释在「校验生效」前提下不成立——真正的问题不是「有没有 CORS 头」，而是「**本次测试有没有让浏览器真正执行 CORS 校验**」（见 P1）。
- **结论强度判定：前半句「浏览器层并未阻断」成立（就本次读取到的响应体而言）；但把 `null` 的成因归为「未暴露」是**未经证据支持的断言**，应降级为并列可能性。**
- **建议表述**：
  > 「三个 CORS 相关响应头在脚本侧均读作 `null`。该取值有两种互斥解释：服务端未返回这些头，或服务端返回但未暴露给脚本（跨域响应的响应头可见性受浏览器过滤规则限制）。本次数据无法区分。但**响应体确实被 JS 成功读取**，说明在本次运行中浏览器没有把该响应拦在 CORS 层之外。要确定服务端实际返回的头，必须以 devtools 网络面板或 `curl -i -H "Origin: null"` 直接观测为准——本次未采集该观测。」

### P3【结论与数据不符 · 中】「未观测到 OPTIONS」被用于支撑「越过浏览器跨域检查」

- **文档写的**（第 66 行）：「401 是**鉴权失败**，属于服务端业务响应，**证明请求已越过浏览器跨域检查**、送达 API 网关并被处理。」
- **数据实际是**：4 条（数据1）+ 3 条（数据2）DeepSeek 记录均为 `outcome: "HTTP_RESPONSE_REACHED"`、`status: 401`、`bodyHead` 非空。
- **问题**：「拿到 401 且能读响应体」这一事实**确实**排除了「被 CORS 拦截」这一种失败模式（被拦截时 `fetch` 会 reject，根本拿不到状态码和响应体）。但把它表述为「**证明**请求已越过浏览器跨域检查」是**逻辑越界**：要「越过跨域检查」，前提是**存在一次跨域检查**；而 P1 已说明本次很可能根本不存在跨域检查。正确的说法是「**未观察到跨域拦截导致失败**」，而不是「**证明了跨域检查已通过**」。
- **结论强度判定：过强（把「没看到拦截」写成「证明了检查通过」）。**
- **建议表述**：
  > 「401 属于服务端业务响应，且响应体可被 JS 读取——这说明**本次运行中不存在『被浏览器 CORS 拦截导致请求失败』的现象**。至于浏览器是否真的执行了跨域检查、以及检查结果如何，由于既无预检记录也无 CORS 响应头取值，本次无法判定。」

### P4【表述过强 · 中】结论 (a) 的适用范围被无根据地放大

- **文档写的**（第 63 行、第 133 行）：「**DeepSeek API 浏览器直连未被 CORS 拦截。**」「**试验结论：DeepSeek 直连可用，CORS 不构成阻塞；**本地代理暂不启用。**」
- **数据实际是**：全部 7 次请求的源均为 `file://` 打开的页面，`Origin` 恒为字符串 `"null"`。**没有任何一次请求来自 `http://` 或 `https://` 源。**
- **问题**：`Origin: null` 是一个**不透明源（opaque origin）**，与具体 origin（`http://localhost:8080`、`https://cdn.example.com`）在 CORS 匹配规则上**不等价**。服务端可以只对 `Origin: null` 放行（例如返回字面量 `Access-Control-Allow-Origin: null`）而对一切真实 origin 不放行——本次数据**完全无法区分**这两种服务端策略。因此本次证据**不能**支撑「DeepSeek 允许跨域调用」这一一般性属性，只能支撑「在 `Origin: null` 这一特定条件下，本次观测到的响应可读」。
- **另有一处被忽略的物理前提**：现代 Chrome 对「本地/私有网络地址」实施 **Private Network Access（PNA）** 预检。若课件最终以 `http://localhost` 打开（很多课件场景是这样），那么「https 公共 API」这一方向会触发额外的 `Access-Control-Request-Private-Network` 预检；本次以 `file://` 打开**恰好绕开了**这条路径，课件部署形态一变就可能出现新的预检失败。**本次未覆盖。**
- **结论强度判定：过强。**
- **建议表述**：
  > 「**在本次试验条件下（页面以 `file://` 打开、请求 `Origin: null`、使用 Playwright headless Chromium 153），对 `api.deepseek.com` 的 7 次跨域请求均未被浏览器拦截，响应体可被脚本读取，HTTP 状态码为 401（占位 Key 鉴权失败）。**
  > 本次数据**不足以**得出「DeepSeek 对任意来源开放跨域」的一般结论，原因有二：其一，未取得 `Access-Control-Allow-Origin` 的真实取值（脚本侧读作 `null`，成因不可分）；其二，本次唯一被验证的来源是 `Origin: null`，真实 origin（`http://localhost` / `https://…`）下的行为、以及 Private Network Access 预检行为**均未验证**。
  > 因此，**本地代理预案维持「暂不启用」是合理的**（现状可用、无观测到阻塞），但其触发条件应从「CORS 拦截」修订为「**在真实部署形态下复测后若仍不可直连**」。」

### P5【表述过强 · 轻】「401 属于业务响应」一句掩盖了一个未验证前提

- **文档写的**（第 66 行）：「401 是鉴权失败，属于服务端业务响应。」
- **数据实际是**：`bodyHead` 的 `message` 为 `Authentication Fails (governor) (request_id: …)`，第二轮为 `Authentication Fails, Your api key: ****test is invalid (request_id: …)`。确实是 DeepSeek 网关侧的鉴权错误。
- **问题**：这条本身是成立的。真正的缺口在于——**同一套鉴权失败响应是否带有 CORS 头，与 200 成功响应是否带有 CORS 头，不能假定相同**。网关/网关前的 WAF/边缘层可能对 4xx 与 2xx 返回不同的 `Access-Control-Allow-Origin`。文档的「未覆盖项」只提了「200 未验证 / SSE 未验证」，**没有点出「401 路径与 200 路径的 CORS 头可能不同」这一具体风险**，这才是「用 401 推断 200 可用」的真实薄弱处（见 §5 遗漏项 O2）。

### P6【论据错误 · 中】结论 (b) 的判别依据写错了

- **文档写的**（第 69 行）：「…**不是 CORS 拒绝**——若是 CORS 拦截，浏览器会立即 reject 并给出 `Failed to fetch`，且控制台会报 CORS policy 原文；此处表现为 21 秒连接超时…」
- **数据实际是**：数据1 的 `errorName: "TypeError"`、`errorMessage: "Failed to fetch"`，console 第 3 行 `[requestfailed] … net::ERR_CONNECTION_TIMED_OUT`、第 4 行 `[error] Failed to load resource: net::ERR_CONNECTION_TIMED_OUT`。
- **问题**：文档把「`Failed to fetch`」当成了 CORS 拦截的特征，**这是错的**——`TypeError: Failed to fetch` 是 fetch 失败的**通用**错误，**CORS 拦截和任何网络层失败都产出同一个错误文本**。本次 OpenAI 请求**同时**具备 `Failed to fetch` 和 `net::ERR_CONNECTION_TIMED_OUT`，如果只看 `Failed to fetch` 就根本无法区分 CORS 与网络故障。真正起判别作用的是 **`net::ERR_CONNECTION_TIMED_OUT` 这个底层原因码**，文档结论引用了它（正确），但把它降级成了「底层」细节并把判别责任错记给了 `Failed to fetch`。
- **结论强度判定：(b) 的结论本身成立，但论据表述有误。**
- **建议表述**：
  > 「OpenAI 端点本次不通，原因是**连接层超时**：`net::ERR_CONNECTION_TIMED_OUT`，耗时 21075 ms，未收到任何 HTTP 响应。**CORS 检查发生在响应到达之后**，连接层超时意味着响应从未产生，因此该失败**不可能是 CORS 拦截**。判别依据是 Chromium 上报的 `net::ERR_CONNECTION_TIMED_OUT` 原因码，而非 `TypeError: Failed to fetch` 文本——后者是 fetch 失败的通用错误，CORS 拦截与网络故障都会产出同样的文本。」

### P7【论据不严谨 · 轻】把超时直接归因为「本机链路问题」

- **文档写的**（第 69 行）：「…属**本机到 `api.openai.com` 的链路问题**，不构成对 CORS 的结论。」
- **数据实际是**：数据1 只有一条 `net::ERR_CONNECTION_TIMED_OUT` 记录，**没有** DNS 解析耗时、TCP 阶段分解、代理设置、IPv4/IPv6 尝试记录、也**没有第二次重试**。
- **问题**：「非 CORS」这一层是成立的（见 P6）；但「**是本机链路问题**」是一个**未经证实的具体归因**。连接超时至少有多种可能：目标不可达 / 被中间设备静默丢弃 / IPv6 路由黑洞 / 代理或防火墙策略 / 该出口对该域名的定向限制 / 一次偶发抖动。**单次样本无法定位到「本机链路」这一层。**
- **结论强度判定：前半句成立，后半句过强。**
- **建议表述**：
  > 「…该失败发生在连接层，**与 CORS 无关**（CORS 检查在响应到达后才执行，而本次未收到任何响应）。至于连接层为何超时（目标不可达 / 中间设备静默丢弃 / 代理或防火墙策略 / 偶发抖动），本次未做进一步定位，也未复现验证，**本报告不对具体原因下结论**。」

### P8【表述问题 · 轻】「立即 reject」与「21 秒」的对比不成立为判别标准

- **文档写的**（第 69 行）：「若是 CORS 拦截，浏览器会**立即** reject…」
- **问题**：CORS 拦截发生在**响应到达之后**，其时延由响应本身的耗时决定，完全可能是数秒甚至更久；因此「立即 vs 21 秒」不是可靠判别标准。真正的判别是**有没有收到 HTTP 响应**（有响应 + 无 ACAO 匹配 = CORS 拦截；无响应 = 连接层失败）。
- **建议表述**：把「立即」改为「**在收到响应之后**」，并把判别标准写成「是否收到过 HTTP 响应」。

### P9【证据缺口 · 中】「请求头带 content-type: application/json」对 GET 请求不成立

- **文档写的**（第 55 行）：「请求头带 `origin: null`、`authorization: Bearer …`、**`content-type: application/json`**。」
- **数据实际是**：数据2 `requests[0]`（POST /chat/completions）有 `content-type: application/json`；`requests[1]`（**GET** /models）的 headers 里**没有** `content-type`；`requests[2]`（POST /chat/completions）有。
- **问题**：该句以复数形式笼统描述三个请求，把只属于两个 POST 的头说成三个请求共同具备。
- **建议表述**：「三个请求均带 `origin: null` 与 `authorization: Bearer …`；两个 POST 另带 `content-type: application/json`，GET 请求无该头。」

### P10【证据缺口 · 中】「第一轮无鉴权头」这一条件在数据里没有对应字段

- **文档写的**（第 24 行标题、第 31 行）：「第一轮：**无鉴权头**的基础连通性」；且第二轮 B 项也描述为「`models` + `Authorization`」。
- **数据实际是**：数据1 的 `results` 条目**没有 `hasAuth` 字段**（数据2 才有 `hasAuth: true`）。因此「第一轮不带鉴权头」在数据1 中**没有任何字段可以核验**——既没有 `hasAuth:false`，也没有请求头捕获（数据1 根本没有 `requests` 数组）。
- **问题**：轮次划分的关键变量（是否带 `Authorization`）在第一轮**不可核验**。这不是「文档写错了」，而是「数据没记」，但结果是：文档声称的第一轮/第二轮对照（有无 Authorization）**缺少可核验的支撑**。
- **建议**：要么在数据1 中补记 `hasAuth` 字段（并保留 `requests` 数组），要么在记录文档中注明「第一轮是否携带 Authorization 头未记录」。

### P11【证据缺口 · 轻】`stream:true` 仅由 `name` 字段自证；A 项与 C 项在请求捕获中不可区分

- **文档写的**（第 45 行）：C = 「`chat/completions` + `Authorization` + `stream:true`」。
- **数据实际是**：数据2 中 C 项的 `stream:true` **只出现在 `name` 字符串**里；`requests` 数组**不记录请求体**，且 `requests[0]`（POST /chat/completions）与 `requests[2]`（POST /chat/completions）的 headers **完全相同**（同 url、同 method、同 header 集合）。
- **问题**：无法从原始数据独立确认哪一条 POST 带了 `stream:true`；A 与 C 在请求观测层面不可区分。更要紧的是：**C 项返回的是 401 JSON 错误体而非 SSE**（`bodyHead` 是 `application/json` 形态的错误对象），所以本次**根本没有出现过一次 SSE 流**，「保留 SSE 分片时机」「SSE 分片读取」在本轮**零覆盖**（记录文档第 79 行已承认，但见 §5 O3）。
- **建议**：数据采集脚本应记录请求体（脱敏后）或至少记录 `stream` 标志位，便于事后核验。

### P12【记录遗漏 · 轻】原始数据中已存在的 request_id 未被文档记录

- **数据实际是**：数据1 另有两条 DeepSeek 的 request_id（`cadd610f-e2b5-43a7-ab06-a54921f775f9` 对应 `/responses`，`e4221c4c-3bcc-4681-b86e-72174bc11018` 对应 `/models`）；数据2 另有两条（`f636cf35-b832-4ec7-ac9c-2315111f5eee` 对应 B，`66b4b76f-4953-4eed-8eaf-4668f61b259e` 对应 C）。
- **文档只引用了其中 2 条**（`303c9bfd…` 与 `2926d84a…`）。
- **建议**：把四条 request_id 全部补入表格，便于后续向 DeepSeek 侧对账时按 request_id 检索原始网关日志。

---

## 三、结论 (a)「DeepSeek API 浏览器直连未被 CORS 拦截」专项审查

### 3.1 现有证据到底支持什么

原始数据能确定的事实只有三条：

1. 7 次对 `api.deepseek.com` 的 `fetch` **全部 resolve**，拿到了 HTTP **401**，并且**响应体被脚本成功读取**（`bodyHead` 字段非空且内容完整）。
2. 捕获到的 3 条请求里**没有 OPTIONS**。
3. 三个 CORS 相关响应头在脚本侧**读作 `null`**。

由此可以推出、且仅可以推出：

> **在本次运行环境下，浏览器没有把「读取 DeepSeek 响应体」这一动作拦在 CORS 层之外。**

这是一条**关于观测结果的陈述**，不是**关于服务端策略的陈述**，更不是**关于任意来源的一般性陈述**。

### 3.2 关键反证：本次很可能**根本没有走 CORS 校验路径**

这是本次审查最值得强调的一点。按 Fetch 规范，只要请求被判定为跨域且带有非安全列表头（`Authorization`、`Content-Type: application/json`），浏览器**必须**先发 `OPTIONS` 预检，且预检响应中必须含可匹配的 `Access-Control-Allow-Origin` / `-Allow-Headers` / `-Allow-Methods`。

实际情况是：

- 数据2 的 B 项是 **GET + `Authorization`**。`Authorization` 不是 CORS 安全列表头 → 必然触发预检。
- 数据2 的 A/C 项是 **POST + `Authorization` + `Content-Type: application/json`** → 同样必然触发预检。
- 三次都成功、且**一次预检都没被捕获**。

只有两种解释：

- **(i) 浏览器没把这些请求当作跨域请求处理**（例如测试环境以 `--disable-web-security` 启动、或 `file://` 源走了豁免路径）——那么 CORS 校验压根没执行，本次观测**与 CORS 无关**；
- **(ii) 预检确实发生了，但捕获代码没有记录到**——那么「服务端对预检的处理策略」依旧未知。

**两种解释都不支持「服务端对 `Origin: null` 直接放行」这一断言。** 换言之，记录文档第 67 行的那条推理链，在逻辑上是**从证据推不出结论**。

### 3.3 「响应头没暴露但实际放行」的可能性——成立，且本次无法排除

任务提出的这个问题值得正面回答：

- **可能性确实存在。** 浏览器对跨域响应会做**响应头可见性过滤**：脚本可见的响应头仅限 CORS 安全列表（`Cache-Control`、`Content-Language`、`Content-Length`、`Content-Type`、`Expires`、`Last-Modified`、`Pragma`）加上 `Access-Control-Expose-Headers` 显式暴露的项。`Access-Control-Allow-Origin` 一般不在可直接读取的范围内。因此**服务端即使返回了这些头，脚本读取到 `null` 也是完全正常的**。
- **本次数据无法区分「服务端没返回」与「返回了但没暴露」**，因为原始数据只记了取值 `null`，既没有 devtools 网络面板的原始响应头，也没有 `curl -i` 的对照。
- **但要注意一个反向推论**：既然**响应体确实被读到了**，那么在「CORS 校验确实生效」的前提下，服务端**一定**返回了可用的 `Access-Control-Allow-Origin`。所以真正悬而未决的不是「DeepSeek 有没有 CORS 头」，而是「**这次到底有没有执行 CORS 校验**」（§3.2）与「**真实 origin 下是否同样放行**」（§3.4）。

### 3.4 `Origin: null` 的特殊性使结论无法外推

`file://` 页面发出的请求，`Origin` 头是字符串 `"null"`，对应一个**不透明源（opaque origin）**。它与真实 origin 的匹配规则不同：

- 服务端若返回 `Access-Control-Allow-Origin: *` → 对 `Origin: null` 通常也可用（非凭据请求）；
- 服务端若返回 `Access-Control-Allow-Origin: null`（字面量）→ **只对 `file://` / sandbox 这类不透明源生效**，对 `http://localhost:8080` 之类的真实 origin **不生效**。

本次**无法观测到服务端返回的是哪一个**，因此无法回答「课件换成 `http://` 部署后还能不能直连」。而课件的实际部署形态（本地 `file://` 打开 vs. 局域网 `http://` 打开 vs. 内嵌 webview）直接决定这个答案。

### 3.5 结论 (a) 的证据强度评级与严谨表述

> **证据强度评级：弱（结论在窄口径下成立，但现有表述的外推范围明显超出证据能支撑的范围；且文档用来支撑结论的那条推理（P1）在逻辑上不成立）。**

**建议替换文本（可直接写入记录文档第三节）：**

> **DeepSeek API 在本次试验条件下未被浏览器跨域拦截。**
>
> 依据与限度：
> - 7 次对 `api.deepseek.com` 的 `fetch` 全部 resolve，取得 HTTP 401，且**响应体被脚本成功读取**。响应体可读这一事实，直接排除了「被 CORS 拦截导致失败」这一失败模式。
> - 401 属服务端鉴权错误（响应体含 `Authentication Fails` 与 `request_id`），说明请求已送达 API 网关并被处理。
>
> **本次数据不能证明以下三点，结论不应外推：**
> 1. **未取得 `Access-Control-Allow-Origin` 的真实取值。** 脚本侧读作 `null`，成因不可分（服务端未返回 / 返回但未暴露）。需以 devtools 网络面板或 `curl -i -H "Origin: null"` 直接观测补齐。
> 2. **未观测到预检请求，无法据此判断服务端对预检的策略。** 且「带 `Authorization` 与 `Content-Type: application/json` 却不发预检」这一现象本身，更可能说明**本次测试并未真正走 CORS 校验路径**，而非服务端「直接放行」。本次未记录 Playwright 启动参数（是否含 `--disable-web-security` 等），该元数据缺失是判定这一点的关键。
> 3. **本次唯一被验证的来源是 `Origin: null`（`file://` 打开）。** 真实 origin（`http://localhost:…` / `https://…`）下的行为、以及 Chrome Private Network Access 预检行为**均未验证**，不能据此外推。
>
> **对方案的影响**：现有证据支持「在 `file://` 课件形态下直连可用」，因此**本地代理预案维持暂不启用**是合理的；但建议把该预案的触发条件从「CORS 拦截」修订为「**在真实部署形态（`http://` 或 `https://` 源）下复测后若仍不可直连**」。

---

## 四、结论 (b)「OpenAI 不通是非 CORS 原因」专项审查

### 4.1 归因是否成立

**成立。** 理由是机制性的、而非经验性的：

- Chromium 报告的失败原因是 `net::ERR_CONNECTION_TIMED_OUT`，即**连接建立阶段超时**，全程**没有收到任何 HTTP 响应**（数据1 中该条 `status: null`，`outcome: "FETCH_REJECTED"`，console 第 3 行明确标注 `[requestfailed]`）。
- **CORS 检查在响应到达之后才执行。** 没有响应 ⇒ 浏览器从未走到 CORS 判定这一步 ⇒ 该失败**在机制上不可能是 CORS 拦截**。

因此「OpenAI 本次不通**不是** CORS 原因」这一句**经得起推敲**，结论保留。

### 4.2 但 CORS 拦截是否「也可能表现为超时」？

任务特别问了这一点，需要区分两个层面：

- **就这一次请求而言：不可能。** `ERR_CONNECTION_TIMED_OUT` 是连接层错误码，浏览器在收到响应之前无从执行 CORS 判定。因此本次超时**确实**不是 CORS 造成的。
- **就一般情况而言：存在间接关联的可能。** 下列情形下，一个「与 CORS 有关」的现象最终**也可能**以超时的面貌呈现（但成因仍在网络/策略层，仍不是「CORS 拦截」）：
  1. **中间设备静默丢包**：某些出口对特定域名的连接被静默黑洞掉，表现为超时——这是网络策略问题，与 CORS 无关，但会让人误以为「是不是被拦了」。
  2. **预检超时**：若真实 origin 下请求需要预检，而预检请求本身被超时阻断，那么最终现象是 `Failed to fetch` / 超时，用户会怀疑 CORS；但根因仍在预检的**网络可达性**上，而非 CORS 响应头校验。
  3. **HTTPS 中间盒拦截**：证书/代理层阻断也表现为连接或 TLS 阶段失败，同样不是 CORS。

  即：**「看起来像 CORS 的问题」有可能表现为超时，但「CORS 拦截」这一具体机制不会表现为 `ERR_CONNECTION_TIMED_OUT`。** 记录文档把这两件事分开表述的思路是对的。

### 4.3 结论 (b) 的证据强度评级与严谨表述

> **证据强度评级：中（机制上的归因成立且可靠；但「属本机链路问题」这层归因无证据支撑，且论据表述有误）。**

**建议替换文本：**

> **OpenAI 端点本次不通，且该失败与 CORS 无关。**
>
> 依据：Chromium 上报失败原因为 `net::ERR_CONNECTION_TIMED_OUT`，耗时 21075 ms，全程**未收到任何 HTTP 响应**。CORS 检查在响应到达之后才执行，连接层超时意味着浏览器从未进入 CORS 判定，因此该失败**在机制上不可能是 CORS 拦截**。
>
> 判别依据是上述 `net::ERR_CONNECTION_TIMED_OUT` 原因码，**不是** `TypeError: Failed to fetch` 文本——后者是 fetch 失败的通用错误，CORS 拦截与任何网络层故障都会产出同样的文本，不能用于区分。
>
> 至于连接层为何超时（目标不可达 / 中间设备静默丢弃 / 代理或防火墙策略 / 偶发抖动），本次仅 1 次样本、未做 DNS/TCP 阶段分解、未复现验证，**本记录不对具体原因下结论**，仅确认「非 CORS」这一层。

---

## 五、「约 30 行本地代理方案」代码块核对

### 5.1 代码块现状

记录文档第 88–127 行的代码块，共 38 行（去掉注释与空行约 31 行），自称「约 30 行」。**行数的说法基本成立，但下面这些缺陷修完后实际约 45 行**，「30 行」的说法会进一步偏乐观。

### 5.2 逐行问题清单

| # | 文档行号 | 问题 | 严重度 | 说明 |
|---|----------|------|--------|------|
| C1 | 89, 90, 91 | **`import` + 文件名 `proxy.js` + 无 `package.json` 的 `"type":"module"` ⇒ 启动即 `SyntaxError: Cannot use import statement outside a module`** | **致命（跑不起来）** | ESM `import` 只在 `.mjs` 或 `"type":"module"` 的包里可用。注释里写的是 `proxy.js`，按注释保存必然启动失败。 |
| C2 | 91 | **`import { readFileSync } from 'node:fs'` 是无用导入**（全文未使用） | 轻 | 无功能影响，但属于死代码；且 `readFileSync` 的引入暗示原本打算用它做静态文件服务，实际没用上。 |
| C3 | 109–116 | **`await fetch(...)` 没有 `try/catch`** | **致命（客户端永久挂起）** | 上游 DNS 失败/连接被拒/超时 → `fetch` reject → 这个 async 回调抛出未捕获异常 → **既不返回状态码也不 `res.end()`** → 浏览器侧 `fetch` 永远 pending，课件表现为「AI 不回话」的挂死。这正是本项目最需要避免的失败模式（降级逻辑永远等不到）。 |
| C4 | 124 | **`out.pipeTo(...).finally(...)` 未处理 promise rejection** | **严重（进程可能崩溃）** | `pipeTo` 返回的 promise 在流中途出错时会 reject；`.finally()` 只保证 `res.end()` 被调用，**不会吞掉 rejection**。Node 15+ 默认 `--unhandled-rejections=throw`，该 rejection 会变成未捕获异常并**终止进程**。 |
| C5 | 118–124 | **缺少 `res.flushHeaders()`** | **中（与注释宣称相悖）** | 代码注释写「透传流式响应，保留 SSE 分片时机」，但 Node 在响应头未 flush 前会缓冲；上游 SSE 的第一个 `data:` 事件要等缓冲攒够才吐给浏览器，**流式时机被破坏**。要真正逐块可读，需 `res.flushHeaders()`（并在管道建立后让 `res.write` 直接落盘）。 |
| C6 | 104 | **OPTIONS 响应未回显 `Access-Control-Request-Headers`** | 中 | 浏览器预检会发 `Access-Control-Request-Headers: authorization, content-type`；服务端固定回 `Content-Type, Authorization` 大体能应付，但规范做法是回显请求方请求的头。另建议加 `Access-Control-Max-Age`。 |
| C7 | 98 | **`Access-Control-Allow-Origin: '*'` 在 `credentials:'include'` 下非法** | 轻 | 本项目若课件侧用了带凭据的 fetch，`*` 会直接被浏览器拒绝。回显 `req.headers.origin` 并加 `Vary: Origin` 更稳。 |
| C8 | 113 | **`KEY` 缺失时静默发出 `Bearer undefined`** | 中 | 未做启动期校验，`process.env.DEEPSEEK_KEY` 为空时代理会持续用无效凭据请求上游，返回 401，排查成本高。应在启动时 `if (!KEY) process.exit(1)`。 |
| C9 | 115 | **`body: req.method === 'GET' ? undefined : body`** | 轻 | `HEAD` 请求会带上 body；且 GET 仍被强行加上 `Content-Type: application/json`（无体的 GET 带 Content-Type 语义可疑，且某些网关会因此行为异常）。 |
| C10 | 105–107 | **未处理 `req.on('error')`、未设置上游超时** | 中 | 客户端半路断开会留下悬挂请求；上游 hang 住时代理会一直占用连接，无 `AbortSignal` 兜底。 |
| C11 | 129（正文） | **「课件侧只需把 baseURL 换成 `http://localhost:8787`，其余逻辑不变」——这一步单独做并不能保证成功** | **严重（方案级缺陷）** | 课件页仍以 `file://` 打开时，浏览器发出的请求带 `Origin: null`，属于不透明源跨域请求；代理必须回一个**可匹配 `Origin: null`** 的 `Access-Control-Allow-Origin`。同时 `file://` 页面向 `http://` 目标的 fetch 在部分浏览器/策略下会被额外限制。**因此代理启用时，除了换 baseURL，还必须同时做「用 `http://localhost` 本地起课件页」或「放宽浏览器策略」这两件事之一**，否则代理也读不通。 |
| C12 | — | **代理注入服务端 `Authorization`，但客户端若仍带自己的 `Authorization` 会重复** | 轻 | 需在启用说明里写明「启用代理后课件侧不得再自带 Authorization 头」。 |

### 5.3 修正后的完整代码块

> 修正点：C1（改 `.mjs` + 显式标注 ESM 要求）、C2（删除无用导入）、C3（`try/catch` + 502 兜底响应）、C4（改用 `Readable.fromWeb().pipe()`，消除未处理 rejection）、C5（`res.flushHeaders()` 保 SSE 时机）、C6（回显 `Access-Control-Request-Headers` + `Max-Age`）、C7（回显 Origin + `Vary: Origin`）、C8（启动即校验 KEY）、C9（GET/HEAD 不带体、不强加 Content-Type）、C10（`req.on('error')` + `AbortSignal.timeout`）。

```js
// proxy.mjs —— 本地轻量代理，仅在直连不通时兜底
// 运行：DEEPSEEK_KEY=sk-xxx node proxy.mjs
// 注意：必须命名为 .mjs（或在 package.json 中设 "type":"module"），否则 ESM import 无法加载
import http from 'node:http';
import { Readable } from 'node:stream';

const KEY = process.env.DEEPSEEK_KEY;
if (!KEY) { console.error('缺少环境变量 DEEPSEEK_KEY'); process.exit(1); }   // C8

const TARGET = 'https://api.deepseek.com';
const PORT = 8787;

http.createServer(async (req, res) => {
  // C7: 回显来源而非写死 '*'，兼容 credentials:'include'；C6: 回显请求方请求头
  const origin = req.headers.origin;
  const cors = {
    'Access-Control-Allow-Origin': origin || '*',
    'Vary': 'Origin',
    'Access-Control-Allow-Methods': 'POST, GET, OPTIONS',
    'Access-Control-Allow-Headers':
      req.headers['access-control-request-headers'] || 'Content-Type, Authorization',
    'Access-Control-Max-Age': '600',
  };
  if (req.method === 'OPTIONS') { res.writeHead(204, cors); return res.end(); }

  const chunks = [];
  req.on('data', c => chunks.push(c));
  req.on('error', () => res.destroy());                                   // C10
  req.on('end', async () => {
    try {
      const hasBody = !['GET', 'HEAD'].includes(req.method);              // C9
      const upstream = await fetch(TARGET + req.url, {
        method: req.method,
        headers: {
          'Content-Type': 'application/json',
          'Accept': req.headers.accept || 'application/json',
          'Authorization': `Bearer ${KEY}`,                               // 代理注入，课件侧不要再带
        },
        body: hasBody ? Buffer.concat(chunks) : undefined,
        signal: AbortSignal.timeout(60000),                               // C10
      });
      res.writeHead(upstream.status, {
        ...cors,
        'Content-Type': upstream.headers.get('content-type') || 'application/json',
        'Cache-Control': 'no-store',
      });
      res.flushHeaders();                                                 // C5: 立刻发头，保住 SSE 分片时机
      if (upstream.body) Readable.fromWeb(upstream.body).pipe(res);       // C4: 无未处理 rejection
      else res.end();
    } catch (err) {                                                       // C3: 绝不让客户端挂死
      if (!res.headersSent) {
        res.writeHead(502, { ...cors, 'Content-Type': 'application/json' });
      }
      res.end(JSON.stringify({
        error: { message: `proxy upstream failed: ${err.message}`, type: 'proxy_error' },
      }));
    }
  });
}).listen(PORT, () => console.log(`proxy on http://localhost:${PORT}`));
```

### 5.4 配套的启用说明（必须一并修改记录文档第 129 行）

> **课件侧改动不止换 baseURL。** 启用代理时需同时满足：
> 1. **课件页改以 `http://localhost` 打开**（而不是 `file://`）。原因：`file://` 源的 `Origin` 为不透明源 `null`，代理需要回一个能匹配它的 `Access-Control-Allow-Origin`；某些浏览器/策略还会直接限制 `file://` → `http://` 的 fetch。把课件页起在本地 http 服务上，可让 `Origin` 变成具体的 `http://localhost:<port>`，行为与生产一致。
> 2. **课件侧请求头不再自带 `Authorization`**（凭据由代理从环境变量注入），否则会出现重复头。
> 3. 代理仅监听回环地址（`127.0.0.1`）——当前 `listen(PORT)` 默认即绑定 `::`/`0.0.0.0`，**局域网内其它机器可借用你的 Key**，建议显式 `server.listen(PORT, '127.0.0.1')`。
> 4. 代理会**无条件注入服务端 Key 并转发请求**，等于把一个可计费凭据暴露给任何能访问该端口的本地页面；仅在确有需要时启用，用完即停。

---

## 六、「未覆盖项」遗漏补充

记录文档第 79–80 行目前列出的未覆盖项为：**真实 Key 下的 200 成功响应**、**SSE 流式增量内容**，以及一条补测建议。

**结论：存在实质遗漏。** 本次试验实际还有以下关键点未被验证，按优先级排列：

| 编号 | 遗漏项 | 为什么关键 | 建议补测方式 |
|------|--------|------------|--------------|
| **O1** | **预检（`OPTIONS`）响应本身完全没有样本** | 文档第 67 行的核心推理依赖「服务端对预检直接放行」，但本次连一次预检都没观测到；服务端对预检的实际响应头（`ACAO`/`ACAH`/`ACAM`/`Access-Control-Max-Age`）**一个样本都没有** | 显式发一次 `OPTIONS https://api.deepseek.com/chat/completions`，带 `Origin: null` + `Access-Control-Request-Method: POST` + `Access-Control-Request-Headers: authorization, content-type`，用 `curl -i -X OPTIONS` 观测完整响应头 |
| **O2** | **401 错误路径与 200 成功路径的 CORS 头是否一致，未验证** | 本次所有成功响应都是 401。网关/WAF/边缘层对 4xx 与 2xx 可能返回**不同的** `Access-Control-Allow-Origin`；用 401 推断 200 可读是本次论证最脆弱的一环（比「SSE 未验证」更关键） | 用临时真实 Key 跑一次 200，并**同时**记录该响应的 CORS 头（见 O1 的观测手段） |
| **O3** | **SSE 分片读取路径零覆盖** | C 项带 `stream:true`，但服务端返回的是 401 **JSON 错误体**，全程**没有出现过一个 `data:` 事件**。文档第 79 行提到「SSE 未验证」，但没有点明「本次实际连一个 SSE 响应都没拿到」这一事实强度 | 真实 Key + `stream:true`，用 `response.body.getReader()` 逐块读，确认能拿到 `data: {...}` 分片且首块延迟合理 |
| **O4** | **真实 origin 的源未验证（仅 `file://` / `Origin: null`）** | 服务端可能只对不透明源放行；课件实际部署形态（`http://localhost` / `https://` / 内嵌 webview）下行为未知 | 起一个本地 `http://localhost:8080` 页面重复 O1–O3；对照 `Origin: http://localhost:8080` 的预检与实际响应 |
| **O5** | **`Access-Control-Allow-Origin` 的真实取值从未取得** | 三个头读作 `null`，成因不可分；这是 P2/P4 的关键缺口 | 用 devtools 网络面板或 `curl -i -H "Origin: null" https://api.deepseek.com/models` 直接观测原始响应头 |
| **O6** | **非浏览器对照（Node / curl）未做** | 这是区分「服务端本来就支持跨域」与「本次浏览器压根没校验 CORS」的关键对照，也是判定 P1/P2 的**唯一干净办法** | `curl -i -H "Origin: null" -H "Authorization: Bearer <dummy>" https://api.deepseek.com/models` 观察响应头；以及用 Node `fetch` 直连（无 CORS 概念）确认可达 |
| **O7** | **Chrome Private Network Access（PNA）预检未验证** | 课件若以 `http://localhost` 运行，请求 `https://api.deepseek.com` 在现代 Chrome 下可能触发 `Access-Control-Request-Private-Network` 预检；本次以 `file://` 打开恰好绕开了该路径 | 在 `http://localhost` 页面上重复请求，观察是否出现带 `Private-Network` 的预检及其响应 |
| **O8** | **`file://` → `https://` 的 Mixed Content / `file://` → `http://` 的本地访问策略未验证** | 代理方案启用后课件仍是 `file://`，则代理的 CORS 头要匹配 `Origin: null`，且部分浏览器策略会直接限制 `file://` 发出的 fetch | 见 §5.4 第 1 条；启用代理时必须先改课件页的打开方式 |
| **O9** | **限流 / 风控路径（429 / 403 / 5xx）的 CORS 头未覆盖** | 只测了 401；限流响应常由不同层返回，其 CORS 头可能缺失，导致「用得好好的突然读不到」 | 触发一次限流（或用无效高频请求），观察 429 响应是否可读 |
| **O10** | **`/responses` 端点带 `Authorization` 的预检路径未覆盖** | 第一轮测了 `/responses` 但未带鉴权头（第二轮只测了 `/chat/completions` 与 `/models`）；该端点的预检与响应头策略未知 | 对 `/responses` 重复 O1–O2 |
| **O11** | **`stream:true` 的请求体未被捕获**（P11） | 原始数据的 `requests` 数组不记录请求体，A/C 两项在观测层面不可区分，无法独立确认哪次带了 `stream:true` | 采集脚本增加请求体（或脱敏后的 `stream` 标志）记录 |
| **O12** | **浏览器启动参数未记录** | 是否带 `--disable-web-security` 等，直接决定本次测试**有没有真正走 CORS 校验路径**——这是判定 P1 的关键元数据，缺了它，本次结论的上限就被锁死 | 在记录文档的「试验环境」一节写明完整启动参数；并补一次带标准参数（不带禁用开关）的复测 |
| **O13** | **单次样本，无重复性验证** | 所有结论基于各 1 次采样；OpenAI 超时是否稳定复现、DeepSeek 延迟是否稳定，均未验证 | 每项至少重复 3 次，记录成功率与延迟分布 |
| **O14** | **原始数据无时间戳** | 数据文件里没有任何时间字段，文档第 4 行的「日期：2026-11-26」无法由数据自证 | 采集时写入 ISO 时间戳（含时区） |

### 建议改写后的「未覆盖项」条目

> **未覆盖项**
> 1. 本次全部使用无效占位 Key，成功响应为 **401**；**真实 Key 下的 200 成功响应未验证**，且**未验证 200 与 401 两条路径的 CORS 响应头是否一致**（这是用 401 推断 200 的主要风险）。
> 2. **预检（`OPTIONS`）响应一个样本都没有**——服务端对预检的处理策略完全未知；且「带 `Authorization`/`Content-Type: application/json` 却不发预检」这一现象本身，更可能说明本次**未真正走 CORS 校验路径**（浏览器启动参数未记录，见第 12 项）。
> 3. **`Access-Control-Allow-Origin` 的真实取值从未取得**（脚本侧读作 `null`，成因不可分）。
> 4. **SSE 路径零覆盖**：带 `stream:true` 的请求返回的是 401 JSON 错误体，全程未出现一个 `data:` 事件，`ReadableStream` 分块读取未验证。
> 5. **仅验证了 `file://`（`Origin: null`）一种源**；真实 origin（`http://localhost` / `https://`）与 **Chrome Private Network Access 预检**均未验证。
> 6. **无非浏览器对照**（Node / `curl` 直连），无法区分「服务端支持跨域」与「浏览器未校验跨域」。
> 7. 限流/风控响应（429/403/5xx）的 CORS 头、`/responses` 带鉴权头的预检路径、`file://` 本地访问策略均未覆盖。
> 8. 所有结论基于**单次采样**且原始数据**无时间戳**。

### 建议补测清单（合并后的最小动作集）

1. 记录/复核 Playwright 启动参数，确认未禁用 web security；补一次标准参数下的复测。
2. `curl -i` 直接观测 `https://api.deepseek.com/models` 与 `/chat/completions` 在 `Origin: null` 与 `Origin: http://localhost:8080` 下的**完整响应头**（含 401 与 200 两种）。
3. `curl -i -X OPTIONS` 显式发预检，观测服务端的预检响应头（关闭 O1）。
4. 在 `http://localhost` 页面上重复一次直连，验证真实 origin + PNA 预检（关闭 O4/O7）。
5. 用临时真实 Key 验证 200 + `stream:true` 的 SSE 分块读取，验证后立即丢弃 Key（关闭 O2/O3）。
6. 对每项做 ≥3 次重复采样（关闭 O13）。

---

## 七、核对结论汇总

1. **数据层面零差错**：记录文档中的全部状态码（401 × 7、OpenAI 无状态码）、全部毫秒数（21075 / 283 / 179 / 180）、全部被引用的 request_id（`303c9bfd…`、`2926d84a…`）、两段响应体原文，与三份原始 JSON **逐字一致，未发现任何一处对不上**。文档的表格是可信的数据转录。
2. **两处结论的问题不在数据，而在推理强度**：结论 (a)「未被 CORS 拦截」的**窄口径结论成立**（响应体确被读到，说明本次没有因 CORS 而失败），但文档用来支撑它的第 67 行推理（「未见 OPTIONS ⇒ 服务端直接放行」）**在逻辑上推不出结论**，且它对「响应头为 null」成因的断言（第 57 行）**超出了数据能支撑的范围**——「服务端未返回」与「返回了但未暴露给脚本」两种解释本次无法区分，而任务所问的「响应头没暴露但实际放行」**完全成立**。
3. **一个被忽略的更强反证**：带 `Authorization` 与 `Content-Type: application/json` 的请求按规范**必然触发预检**，而捕获数组里一次 OPTIONS 都没有——这更可能说明**本次测试根本没有让浏览器执行 CORS 校验**，而非「服务端放行」。因此结论应降级为「在本次运行条件下未被浏览器跨域拦截」，并明确标注三条不能外推的事项（ACAO 真实取值未知、服务端预检策略未知、仅验证了 `Origin: null` 一种源）。
4. **结论 (b) 成立，但论据写错了**：CORS 检查在响应到达后才执行，本次**全程没有收到任何 HTTP 响应**（`net::ERR_CONNECTION_TIMED_OUT`，21075 ms），因此该失败**机制上不可能**是 CORS 拦截。但文档把判别依据写成了 `TypeError: Failed to fetch`——那是 fetch 失败的**通用**错误，CORS 拦截与网络故障产出同样的文本；真正的判别码是 `net::ERR_CONNECTION_TIMED_OUT`。同时「属本机链路问题」这层归因**无证据支撑**（仅 1 次样本、未做阶段分解），应改为「非 CORS，但具体网络原因待查」。至于「CORS 拦截是否也可能表现为超时」：**就本次请求不可能**；一般情形下确有「看起来像 CORS 的问题最终表现为超时」的路径（中间设备静默黑洞、预检本身超时），但成因仍在网络可达性层面。
5. **代理代码块有 2 个致命缺陷 + 1 个严重缺陷**：① `import` 语法 + 文件名 `proxy.js` + 无 `"type":"module"` ⇒ **启动即 `SyntaxError`**；② `await fetch(...)` 无 `try/catch` ⇒ 上游失败时**响应永不返回，浏览器侧永久挂起**，降级逻辑等不到；③ `pipeTo(...).finally(...)` 未吞 rejection ⇒ Node 15+ 默认**因未处理拒绝而终止进程**。另有 `flushHeaders()` 缺失导致 SSE 分片时机被破坏、启动不校验 `KEY` 会静默发出 `Bearer undefined`、未回显 `Access-Control-Request-Headers`、GET 强加 `Content-Type`、无用导入 `readFileSync` 等中轻问题。修正后的完整代码块见 §5.3。
6. **代理方案还缺一个前置条件**：记录文档第 129 行「课件侧只需把 baseURL 换成 `http://localhost:8787`，其余逻辑不变」**不成立**。课件页仍以 `file://` 打开时 `Origin` 为不透明源 `null`，代理必须回一个能匹配它的 `Access-Control-Allow-Origin`，且部分浏览器/策略会限制 `file://` → `http://` 的 fetch。启用代理必须同时「把课件页改为以 `http://localhost` 打开」，并显式把代理绑定到 `127.0.0.1`（当前 `listen(PORT)` 默认对外暴露你的 Key）。
7. **「未覆盖项」有实质遗漏**，共补充 14 项（O1–O14），其中最关键的三项是：**预检响应本身零样本**（文档的核心推理恰恰依赖它）、**401 路径与 200 路径的 CORS 头一致性未验证**（这是「用 401 推断 200 可用」的真实薄弱处）、**非浏览器对照（Node/curl）缺失**（这是唯一能干净区分「服务端支持跨域」与「浏览器没校验跨域」的办法）。另需补充：真实 origin 源、Chrome PNA 预检、限流路径、`/responses` 带鉴权头的预检、请求体未捕获、浏览器启动参数未记录、单次采样、原始数据无时间戳。
8. **数据文件层面的两点小事**：`cors试验原始数据.txt` 与 `cors试验原始数据.json` **内容完全相同**，是重复导出而非独立采样，且未被记录文档的「原始数据」清单列出；记录文档第 6 行引用的两张 PNG 不在本次核对范围内（其内容未被核验，但正文亦未引用其中信息，不影响结论）。另，第一轮三个 DeepSeek 请求的耗时（313 / 222 / 237 ms）已在原始数据中却未出现在文档表格里。

---

*本报告仅基于上述 4 个文件的只读比对，未联网、未运行脚本、未修改任何被核对文件。除本报告外未写入任何其他文件。*
