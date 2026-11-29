#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
星火次世代交互课件 · 云端入口
启动顺序：ai_proxy.py（仅本机 8788）→ studio_server.py（0.0.0.0:$PORT）。
容器平台只需要暴露一个端口，AI Key 留在服务端环境变量，不进浏览器。
"""
from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STUDIO = ROOT / "03_引擎实现与数据" / "studio"
AI_PROXY = ROOT / "03_引擎实现与数据" / "ai_proxy.py"

proxy: subprocess.Popen | None = None


def proxy_ready(timeout: float = 20.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen("http://127.0.0.1:8788/health", timeout=2) as resp:
                return resp.status == 200
        except Exception:
            time.sleep(0.4)
    return False


def _terminate_proxy():
    if proxy and proxy.poll() is None:
        proxy.terminate()
        try:
            proxy.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proxy.kill()


def stop_proxy(*_args):
    _terminate_proxy()
    raise SystemExit(0)


def main():
    global proxy
    os.environ.setdefault("STUDIO_HOST", "0.0.0.0")
    os.environ.setdefault("XH_AI_PROXY", "http://127.0.0.1:8788")
    os.environ.setdefault("XH_AI_PORT", "8788")
    if not os.environ.get("STUDIO_CORS_ORIGINS"):
        os.environ["STUDIO_CORS_ORIGINS"] = "https://beeasy-l.github.io"
    signal.signal(signal.SIGTERM, stop_proxy)
    signal.signal(signal.SIGINT, stop_proxy)

    print("[cloud] 启动 AI 代理 %s" % AI_PROXY, flush=True)
    proxy = subprocess.Popen([sys.executable, str(AI_PROXY)], cwd=str(AI_PROXY.parent))
    if proxy_ready():
        print("[cloud] AI 代理已就绪：127.0.0.1:8788", flush=True)
    else:
        print("[cloud] AI 代理未就绪，studio 将以本地规则模式启动", flush=True)

    sys.path.insert(0, str(STUDIO))
    import studio_server

    print("[cloud] 启动 studio：%s:%s" % (
        os.environ.get("STUDIO_HOST"), os.environ.get("PORT") or os.environ.get("STUDIO_PORT") or "8790"
    ), flush=True)
    try:
        studio_server.main()
    finally:
        _terminate_proxy()


if __name__ == "__main__":
    main()
