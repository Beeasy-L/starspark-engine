$ErrorActionPreference = 'Stop'
$studio = Split-Path -Parent $MyInvocation.MyCommand.Path
$server = Join-Path $studio 'studio_server.py'
$port = 8790
$encoded = [System.Uri]::EscapeDataString('引擎实现与数据')
$url = "http://127.0.0.1:$port/03_$encoded/studio/index.html"
$env:STUDIO_PORT = "$port"

function Test-Studio {
  try {
    $r = Invoke-RestMethod -Uri "http://127.0.0.1:$port/api/health" -TimeoutSec 2
    return [bool]$r.ok
  } catch { return $false }
}

if (-not (Test-Studio)) {
  $python = (Get-Command python -ErrorAction Stop).Source
  Start-Process -FilePath $python -ArgumentList @("`"$server`"") -WorkingDirectory $studio -WindowStyle Minimized
  $ok = $false
  for ($i = 0; $i -lt 20; $i++) {
    Start-Sleep -Milliseconds 500
    if (Test-Studio) { $ok = $true; break }
  }
  if (-not $ok) {
    Write-Host "studio_server 未在 $port 启动。请在该目录手动运行：python studio_server.py" -ForegroundColor Red
    exit 1
  }
}

Start-Process $url
Write-Host "星火次世代交互课件生成器已启动：$url" -ForegroundColor Green
