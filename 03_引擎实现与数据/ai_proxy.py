#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
星火次时代引擎 · 本地 AI 代理（零依赖）
------------------------------------------------
作用：浏览器里的课件只请求本机 127.0.0.1，由这个代理带着 Key 去请求上游模型。
好处：Key 不进网页、不进仓库、不进截图；浏览器不用处理上游的 CORS。

启动：
    python ai_proxy.py

默认公共演示通道（不配 Key 也能跑通真实模型，适合验收 / 演示）：
    provider = pollinations
    base     = https://text.pollinations.ai/openai
    model    = openai-fast
注意：这是公共匿名通道，可能限流；正式上课建议在 ai_config.json 里换成
DeepSeek / OpenAI / 火山方舟 / 自建 OpenAI 兼容接口。

换成自己的上游（任选其一）：
    ai_config.json:
        {
          "provider": "deepseek",
          "base": "https://api.deepseek.com/v1",
          "key": "sk-xxxx",
          "model": "deepseek-chat",
          "timeout": 60,
          "port": 8788
        }
    或环境变量：
        set XH_AI_PROVIDER=deepseek
        set XH_AI_BASE=https://api.deepseek.com/v1
        set XH_AI_KEY=sk-xxxx
        set XH_AI_MODEL=deepseek-chat
        python ai_proxy.py

课件里：
    m2_engine.html?ai=proxy
    # 或不带参数：进入 S5 时自动探测本机 8788
    # 或 ?aiendpoint=http://127.0.0.1:8788/api/chat

接口：
    GET  /health        健康检查（不回显 Key）
    POST /api/chat      {system, slot, maxTurns, messages[]} → {reply}
    OPTIONS 任意路径     CORS 预检

环境变量：
    XH_AI_PROVIDER  pollinations / deepseek / openai / custom / ollama
    XH_AI_BASE      上游根地址；可写完整 /chat/completions 或 /openai
    XH_AI_KEY       上游 Key（pollinations 可省略）
    XH_AI_MODEL     模型名，默认随 provider
    XH_AI_PORT      监听端口，默认 8788
    XH_AI_TIMEOUT   上游读超时秒，默认 60
    XH_AI_CONFIG    配置文件路径，默认同目录 ai_config.json
    XH_AI_MOCK=1    不连上游，返回固定回复（只用于联调链路，不用于上课）
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = "1.2"
HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CONFIG = os.path.join(HERE, "ai_config.json")
DEFAULT_POLLINATIONS_BASE = "https://text.pollinations.ai/openai"
DEFAULT_OPENAI_BASE = "https://api.openai.com/v1"
DEFAULT_DEEPSEEK_BASE = "https://api.deepseek.com/v1"


def _env(name):
    value = os.environ.get(name)
    return value.strip() if isinstance(value, str) and value.strip() else ""


def _load_config():
    """读取 ai_config.json，环境变量优先；坏配置只警告，不中断服务。"""
    path = _env("XH_AI_CONFIG") or DEFAULT_CONFIG
    raw = {}
    source = "默认值"
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                raw = json.load(fh)
            if not isinstance(raw, dict):
                raise ValueError("根节点必须是对象")
            source = path
        except Exception as exc:
            sys.stdout.write("[proxy] 配置读取失败，改用环境变量/默认值：%s\n" % exc)
            raw = {}
            source = "默认值"

    provider = (_env("XH_AI_PROVIDER") or str(raw.get("provider") or "")).strip().lower()
    base = _env("XH_AI_BASE") or str(raw.get("base") or "").strip()
    key = _env("XH_AI_KEY") or str(raw.get("key") or "").strip()
    model = _env("XH_AI_MODEL") or str(raw.get("model") or "").strip()
    auth = raw.get("auth")
    mock = _env("XH_AI_MOCK") == "1" or bool(raw.get("mock"))
    try:
        timeout = float(_env("XH_AI_TIMEOUT") or raw.get("timeout") or 60)
    except Exception:
        timeout = 60
    try:
        port = int(_env("XH_AI_PORT") or raw.get("port") or 8788)
    except Exception:
        port = 8788

    if not provider:
        provider = "pollinations" if (not key and not _env("XH_AI_BASE")) else "custom"

    if provider == "pollinations":
        base = base or DEFAULT_POLLINATIONS_BASE
        model = model or "openai-fast"
        key = ""  # 公共匿名通道不需要 Key，也不允许把别的 Key 带过去
        anonymous = True
        auth = False
    elif provider == "deepseek":
        base = base or DEFAULT_DEEPSEEK_BASE
        model = model or "deepseek-chat"
        anonymous = False
        auth = True if auth is None else bool(auth)
    elif provider == "openai":
        base = base or DEFAULT_OPENAI_BASE
        model = model or "gpt-4o-mini"
        anonymous = False
        auth = True if auth is None else bool(auth)
    elif provider == "ollama":
        base = base or "http://127.0.0.1:11434/v1"
        model = model or "qwen2.5:7b"
        anonymous = False
        auth = False if auth is None else bool(auth)
    else:
        base = base or DEFAULT_OPENAI_BASE
        model = model or "gpt-4o-mini"
        anonymous = False
        auth = True if auth is None else bool(auth)

    if not base:
        base = DEFAULT_OPENAI_BASE
    base = base.rstrip("/")

    ready = bool(mock or anonymous or (key if auth else True))
    return {
        "path": path if os.path.exists(path) else DEFAULT_CONFIG,
        "source": source,
        "provider": provider,
        "base": base,
        "key": key,
        "model": model,
        "auth": bool(auth),
        "anonymous": bool(anonymous),
        "mock": bool(mock),
        "timeout": timeout,
        "port": port,
        "ready": ready,
    }


CFG = _load_config()
PROVIDER = CFG["provider"]
BASE = CFG["base"]
KEY = CFG["key"]
MODEL = CFG["model"]
AUTH = CFG["auth"]
ANONYMOUS = CFG["anonymous"]
MOCK = CFG["mock"]
TIMEOUT = CFG["timeout"]
PORT = CFG["port"]
READY = CFG["ready"]


def _json_bytes(obj):
    return json.dumps(obj, ensure_ascii=False).encode("utf-8")


def _base_host(base):
    try:
        return urllib.parse.urlsplit(base).netloc
    except Exception:
        return ""


def _upstream_url():
    base = BASE.rstrip("/")
    if base.endswith("/chat/completions") or base.endswith("/openai"):
        return base
    return base + "/chat/completions"


def _health():
    return {
        "ok": True,
        "version": VERSION,
        "provider": PROVIDER,
        "model": MODEL,
        "baseHost": _base_host(BASE),
        "keyConfigured": bool(KEY),
        "anonymous": ANONYMOUS,
        "mock": MOCK,
        "ready": READY,
        "endpoint": "http://127.0.0.1:%d/api/chat" % PORT,
        "port": PORT,
        "timeout": TIMEOUT,
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "XH-AI-Proxy/1.2"

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Max-Age", "86400")
        self.send_header("Cache-Control", "no-store")

    def _send(self, code, obj):
        body = _json_bytes(obj)
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self):
        if self.path.split("?")[0] in ("/health", "/"):
            self._send(200, _health())
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path.split("?")[0] not in ("/api/chat", "/v1/chat"):
            self._send(404, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
            if length > 512 * 1024:
                self._send(413, {"error": "请求体过大"})
                return
            payload = json.loads(self.rfile.read(length) or b"{}")
            if not isinstance(payload, dict):
                raise ValueError("根节点必须是对象")
        except Exception as exc:
            self._send(400, {"error": "请求体不是合法 JSON: %s" % exc})
            return

        system = str(payload.get("system") or "").strip()
        slot = str(payload.get("slot") or "tutor")
        messages = payload.get("messages") or []
        if not isinstance(messages, list):
            self._send(400, {"error": "messages 必须是数组"})
            return
        if len(messages) > 32:
            messages = messages[-32:]

        if MOCK:
            self._send(200, {
                "reply": "【本地代理联调】收到 %d 条消息，槽位 %s。这条回复不经过真实模型。" % (len(messages), slot),
                "model": "mock",
                "provider": "mock",
            })
            return
        if not READY:
            self._send(503, {"error": "未配置 XH_AI_KEY，代理拒绝假装成功", "provider": PROVIDER})
            return

        upstream_messages = []
        if system:
            upstream_messages.append({"role": "system", "content": system[:6000]})
        for item in messages:
            if not isinstance(item, dict):
                continue
            role = str(item.get("role") or "user").lower()
            if role not in ("user", "assistant"):
                role = "user"
            content = item.get("content")
            if not isinstance(content, str):
                content = str(content or "")
            content = content.strip()
            if content:
                upstream_messages.append({"role": role, "content": content[:6000]})
        if not any(m["role"] == "user" for m in upstream_messages):
            self._send(400, {"error": "没有可发送的用户消息"})
            return

        try:
            max_tokens = int(payload.get("maxTokens") or 700)
        except Exception:
            max_tokens = 700
        max_tokens = max(128, min(2400, max_tokens))
        try:
            temperature = float(payload.get("temperature") if payload.get("temperature") is not None else 0.4)
        except Exception:
            temperature = 0.4
        temperature = max(0.0, min(1.0, temperature))

        body = {
            "model": MODEL,
            "messages": upstream_messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "XH-AI-Proxy/1.2",
        }
        if AUTH and KEY:
            headers["Authorization"] = "Bearer " + KEY
        req = urllib.request.Request(
            _upstream_url(),
            data=_json_bytes(body),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                raw = resp.read().decode("utf-8", "replace")
                data = json.loads(raw)
        except urllib.error.HTTPError as exc:
            detail = ""
            try:
                detail = exc.read().decode("utf-8", "replace")[:300]
            except Exception:
                pass
            retry_after = (exc.headers.get("Retry-After") or "").strip() if exc.headers else ""
            if exc.code in (402, 429):
                msg = "公共演示通道冷却中，请稍后再试" if ANONYMOUS else "上游限流，请稍后再试"
                payload = {"error": msg, "provider": PROVIDER}
                if retry_after:
                    payload["retryAfter"] = retry_after
                self._send(429, payload)
                return
            code = 502
            self._send(code, {"error": "上游 HTTP %s" % exc.code, "detail": detail, "provider": PROVIDER})
            return
        except Exception as exc:
            self._send(504, {"error": "上游请求失败: %s" % exc, "provider": PROVIDER})
            return

        reply = ""
        try:
            content = data["choices"][0]["message"]["content"]
            if isinstance(content, list):
                reply = "".join(str(x.get("text") if isinstance(x, dict) else x) for x in content)
            else:
                reply = content
        except Exception:
            reply = data.get("reply") or data.get("content") or ""
        if not str(reply).strip():
            self._send(502, {"error": "上游返回空回复", "provider": PROVIDER})
            return
        self._send(200, {
            "reply": str(reply).strip(),
            "model": MODEL,
            "provider": PROVIDER,
        })

    def log_message(self, fmt, *args):
        sys.stdout.write("[proxy] " + (fmt % args) + "\n")


def main():
    if MOCK:
        print("[proxy] MOCK 模式：不连上游，仅联调链路")
    elif ANONYMOUS:
        print("[proxy] 公共演示通道：provider=%s model=%s（可能限流，正式上课请换 Key）" % (PROVIDER, MODEL))
    elif not READY:
        print("[proxy] 警告：未设置 XH_AI_KEY，/api/chat 会返回 503。")
    print("[proxy] 配置来源：%s" % CFG["source"])
    print("[proxy] 监听 http://127.0.0.1:%d" % PORT)
    print("[proxy] 上游 %s · 模型 %s · provider=%s" % (BASE, MODEL, PROVIDER))
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
