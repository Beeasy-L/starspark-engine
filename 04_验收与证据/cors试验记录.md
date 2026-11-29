# CORS 连通性试验记录 · M1

> 试验人：验收与测试v2
> 日期：2026-11-26
> 试验环境：Playwright headless Chromium 153.0.8010.12（Windows x64），页面以 `file://` 协议打开，`Origin: null`
> 原始数据：`cors试验原始数据.json`、`cors试验原始数据2.json`、`cors试验页面.png`、`cors试验页面2.png`

---

## 一、试验方法

在本地 HTML 页面内用 `fetch()` 直接发起跨域请求，记录三类事实：

1. **是否被浏览器拦截**——`fetch` 是 reject（`TypeError: Failed to fetch`）还是 resolve（拿到 HTTP 响应）。
2. **HTTP 状态与响应体**——若 resolve，记录状态码与响应体前 300 字符。
3. **请求实际发出形态**——记录 Playwright 观测到的请求方法与请求头，确认是否出现 `OPTIONS` 预检。

测试用 Key 为无效占位串 `sk-dummy-key-for-preflight-test`，只用于观察请求能否到达服务端并读回响应体，不涉及任何真实凭据。

---

## 二、实测结果

### 第一轮：无鉴权头的基础连通性

| # | 目标 | 方法 | 结果 | HTTP 状态 | 错误原文 |
|---|------|------|------|-----------|----------|
| 1 | `api.deepseek.com/chat/completions` | POST | **请求到达，响应可读** | 401 | — |
| 2 | `api.deepseek.com/responses` | POST | **请求到达，响应可读** | 401 | — |
| 3 | `api.openai.com/v1/chat/completions` | POST | **连接失败** | 无 | `TypeError: Failed to fetch`（底层 `net::ERR_CONNECTION_TIMED_OUT`，21075 ms） |
| 4 | `api.deepseek.com/models` | GET | **请求到达，响应可读** | 401 | — |

第 1 项响应体原文：

```json
{"error":{"message":"Authentication Fails (governor) (request_id: 303c9bfd-389b-4a66-be6f-e1400df9eec1)","type":"authentication_error","param":null,"code":"invalid_request_error"}}
```

### 第二轮：带 `Authorization` 头（触发跨域预检条件）

| # | 目标 | 方法 | 结果 | HTTP 状态 | 耗时 |
|---|------|------|------|-----------|------|
| A | `chat/completions` + `Authorization` + `Content-Type: application/json` | POST | **请求到达，响应可读** | 401 | 283 ms |
| B | `models` + `Authorization` | GET | **请求到达，响应可读** | 401 | 179 ms |
| C | `chat/completions` + `Authorization` + `stream:true` | POST | **请求到达，响应可读** | 401 | 180 ms |

A 项响应体原文：

```json
{"error":{"message":"Authentication Fails, Your api key: ****test is invalid (request_id: 2926d84a-ad04-44fe-b494-a62e0268ecde)","type":"authentication_error","param":null,"code":"invalid_request_error"}}
```

### 请求观测

Playwright 捕获到的 DeepSeek 请求**全部为实际业务方法（POST/GET），未出现 `OPTIONS` 预检请求**。请求头带 `origin: null`、`authorization: Bearer …`、`content-type: application/json`。

响应头中 `access-control-allow-origin` / `-allow-headers` / `-allow-methods` 三个 CORS 头在脚本侧均读作 `null`。**这一取值的成因本次数据无法区分**——可能是服务端未返回，也可能是返回了但未暴露给脚本（后者与「实际放行」不矛盾）。但**响应体成功被 JS 读取**，说明就本次请求而言浏览器层并未阻断。

---

## 三、结论

### 3.1 DeepSeek 直连（窄口径成立，不外推）

**在本次试验条件下**（`file://` 打开、`Origin: null`、Playwright headless Chromium 153），对 `api.deepseek.com` 的 **7 次跨域请求均未被浏览器拦截**，响应体可被脚本读取，HTTP 401（占位 Key 鉴权失败）。依据：

- 三类请求（无鉴权头、带 `Authorization`、`stream:true`）的 `fetch` 全部 resolve，拿到了 HTTP 401 响应并成功读取 JSON 错误体。
- 401 是**鉴权失败**，属于服务端业务响应，说明请求已送达 API 网关并被处理。

**但本次数据不足以得出「DeepSeek 对任意来源开放跨域」的一般结论**，理由有三：

1. **未取得 ACAO 真实取值**——脚本侧读作 `null`，成因不可分（服务端未返回 vs 返回但未暴露）。
2. **未观测到预检响应**——带 `Authorization` 与 `Content-Type: application/json` 的请求按 Fetch 规范必然触发 `OPTIONS` 预检，而捕获数组里一次都没有。这更可能说明**本次测试根本没有让浏览器执行 CORS 校验路径**，而非服务端放行。服务端预检策略本次未知。
3. **只验证了 `Origin: null` 一种源**——7 次请求全部来自 `file://`，真实 http/https 源未验证；Chrome Private Network Access 预检路径完全未覆盖。

另需注意：**不能由 401 路径推断 200 路径的 CORS 头相同**——网关或 WAF 可能对 4xx 与 2xx 返回不同的 `Access-Control-Allow-Origin`。

**未记录浏览器启动参数**（是否含 `--disable-web-security`），这一点也影响结论的适用范围。

### 3.2 OpenAI 端点不通（归因成立，但论据与措辞需修正）

本次失败为 `net::ERR_CONNECTION_TIMED_OUT`（21075 ms），**全程未收到任何 HTTP 响应**。CORS 检查在响应到达之后才执行，因此该失败在机制上**不可能是 CORS 拦截**。

需要修正原表述的两点：

- 判别依据不是 `TypeError: Failed to fetch`——那是 fetch 失败的通用错误，CORS 拦截与任何网络故障产出同样文本。真正的判别码是 `net::ERR_CONNECTION_TIMED_OUT`。
- 「属本机链路问题」这层归因**无证据支撑**（仅 1 次样本、未做 DNS/TCP 阶段分解）。准确表述为「非 CORS，具体网络原因待查」。

一般情形下确有「看起来像 CORS 的问题最终表现为超时」的路径（中间设备静默黑洞、预检本身超时），但其成因仍在网络可达性层面，不是 CORS 响应头校验。

---

## 四、对方案的影响

| 项 | 结论 |
|----|------|
| 是否需要本地代理 | **暂不启用**，理由是本次实测未出现浏览器跨域阻断。但触发条件应修订为「**真实部署形态下复测后若仍不可直连**」，而非「出现 CORS 拦截」 |
| 仍需保留降级 | 保留。无 Key / 无网 / 超时 → 切预设问答卡并明示「离线预设 · 非实时 AI」，此为体验要求，与 CORS 无关 |
| 未覆盖项 | 本次用**无效 Key** 测得 401。真实 Key 下的 200 成功响应与 SSE 流式增量内容**尚未验证**（需真实凭据，且不应把 Key 写进课件或提交仓库）。401 路径的 CORS 头不代表 200 路径 |
| 建议补测 | ①**非浏览器对照**（`curl -i` / Node `fetch`）——这是唯一能干净区分「服务端支持跨域」与「浏览器没校验跨域」的办法；②真实 Key 验证 200 + `stream:true` 的 SSE 分片能否被 `ReadableStream` 逐块读到，验后立即丢弃 Key；③在真实 http 源（而非 `file://`）下复测；④记录浏览器启动参数 |

---

## 五、备选方案（当前未启用，留档）

若后续因网络环境或服务端策略变化导致直连不通，再启用本地轻量代理（Node 原生 `http`，约 45 行）：

```js
// proxy.mjs —— 本地轻量代理，仅在直连不通时兜底
// 运行：node proxy.mjs   （需 Node 18+；文件后缀必须是 .mjs，或在 package.json 里设 "type":"module"）
import http from 'node:http';
import { Readable } from 'node:stream';

const KEY = process.env.DEEPSEEK_KEY;           // 从环境变量取，不写进课件
if (!KEY) { console.error('缺少环境变量 DEEPSEEK_KEY'); process.exit(1); }   // 启动即校验，避免静默发出 Bearer undefined

const TARGET = 'https://api.deepseek.com';
const PORT = 8787;

const CORS = (origin) => ({
  'Access-Control-Allow-Origin': origin || '*',
  'Access-Control-Allow-Methods': 'POST, GET, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type, Authorization',
  'Access-Control-Max-Age': '600',
  'Vary': 'Origin',
});

http.createServer((req, res) => {
  const origin = req.headers.origin;

  if (req.method === 'OPTIONS') {
    // 回显请求方要的请求头，并原样回 Origin（file:// 场景 origin 为 "null"）
    const h = CORS(origin);
    h['Access-Control-Allow-Headers'] = req.headers['access-control-request-headers'] || 'Content-Type, Authorization';
    res.writeHead(204, h);
    return res.end();
  }

  req.on('error', () => { if (!res.headersSent) res.writeHead(400); res.end(); });

  const chunks = [];
  req.on('data', c => chunks.push(c));
  req.on('end', async () => {
    const body = Buffer.concat(chunks);
    const headers = { Authorization: `Bearer ${KEY}` };
    if (req.method !== 'GET') headers['Content-Type'] = req.headers['content-type'] || 'application/json';

    let upstream;
    try {
      upstream = await fetch(TARGET + req.url, {
        method: req.method,
        headers,
        body: req.method === 'GET' ? undefined : body,
        signal: AbortSignal.timeout(120000),          // 上游超时兜底
      });
    } catch (e) {
      // 上游失败必须显式回错误码，否则浏览器端 fetch 永久 pending，降级逻辑永远等不到
      res.writeHead(502, { ...CORS(origin), 'Content-Type': 'application/json' });
      return res.end(JSON.stringify({ error: { message: 'upstream failed: ' + e.message } }));
    }

    res.writeHead(upstream.status, {
      ...CORS(origin),
      'Content-Type': upstream.headers.get('content-type') || 'application/json',
      'Cache-Control': 'no-store',
    });
    res.flushHeaders();                              // SSE 分片必须立即冲刷，否则时机被破坏

    try {
      Readable.fromWeb(upstream.body).pipe(res);      // 透传流式响应，保留分片时机
    } catch {
      res.end();
    }
  });
}).listen(PORT, '127.0.0.1', () => console.log(`proxy on http://127.0.0.1:${PORT}`));
```

**启用代理的前置条件（原记录遗漏，属方案级缺陷）**：

1. **课件页必须改为以 `http://localhost` 打开**，不能仍是 `file://`。理由：`file://` 页面的 `Origin` 是不透明源 `null`，
   部分浏览器策略限制 `file:// → http://` 的跨源 fetch；且代理需回一个能匹配该源的 `Access-Control-Allow-Origin`。
2. **代理必须 `listen(PORT, '127.0.0.1')`**，只监听回环地址，避免把服务端 Key 对外暴露。
3. 课件侧把 baseURL 从 `https://api.deepseek.com` 换成 `http://127.0.0.1:8787`；其余逻辑（超时降级、离线问答卡）不变。

---

**试验结论（修订版）：在本次试验条件下（`file://` 打开、`Origin: null`、headless Chromium 153），对 `api.deepseek.com` 的 7 次跨域请求均未被浏览器拦截，响应体可读，HTTP 401。本次数据不足以支撑「DeepSeek 对任意来源开放跨域」的一般结论（ACAO 真实取值未取得、预检响应未观测、仅验证 `Origin: null` 一种源、401 路径不代表 200 路径）。本地代理预案维持暂不启用，触发条件为「真实部署形态下复测后若仍不可直连」。**
