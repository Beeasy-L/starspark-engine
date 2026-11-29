# 星火次时代引擎 · 一键启动 AI 接口
# 直接运行本脚本，再打开课件；S5 会自动探测 127.0.0.1:8788。
# 正式上课建议先编辑同目录 ai_config.json，把 provider 换成 deepseek / openai，并填入 key。

$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $here

$python = (Get-Command python -ErrorAction SilentlyContinue)
if (-not $python) {
  Write-Host '没有找到 python，请先安装 Python 3（本项目零第三方依赖）。' -ForegroundColor Red
  exit 1
}

Write-Host 'AI 接口启动中：http://127.0.0.1:8788' -ForegroundColor Cyan
Write-Host '健康检查：http://127.0.0.1:8788/health' -ForegroundColor DarkGray
if (Test-Path -LiteralPath (Join-Path $here 'ai_config.json')) {
  Write-Host '配置文件：ai_config.json（改 provider / key / model 后重启本脚本）' -ForegroundColor DarkGray
}

& $python.Source (Join-Path $here 'ai_proxy.py')
