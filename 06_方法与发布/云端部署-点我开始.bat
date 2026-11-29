@echo off
setlocal EnableExtensions
cd /d "%~dp0"

if not exist "deploy_ui.ps1" (
  echo [错误] 找不到 deploy_ui.ps1，请确认文件完整。
  pause
  exit /b 1
)

where pwsh.exe >nul 2>&1
if errorlevel 1 (
  start "" powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "%~dp0deploy_ui.ps1"
) else (
  start "" pwsh.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "%~dp0deploy_ui.ps1"
)
exit /b 0