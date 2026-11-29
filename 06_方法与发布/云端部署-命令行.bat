@echo off
chcp 936 >nul
setlocal EnableExtensions
title 星火次世代交互课件 - 阿里云一键部署
cd /d "%~dp0"

echo ======================================================
echo    星火次世代交互课件 - 阿里云 ECS 一键部署（命令行模式）
echo ======================================================
echo.
echo 这个窗口会通过 SSH 连接你的阿里云 ECS，自动完成：
echo   1. 安装 Docker 并配置国内镜像加速
echo   2. 拉取 GitHub 仓库
echo   3. 构建镜像并启动 studio
echo   4. 生成访问口令
echo.
echo 前提：
echo   - ECS 系统为 Ubuntu 22.04 / 24.04
echo   - 安全组已放行 TCP 8790
echo   - 服务器需要用 root 登录；普通用户请先在服务器执行 sudo -i
echo.

where ssh >nul 2>&1
if errorlevel 1 (
  echo [错误] 没找到 Windows 自带的 ssh 客户端。
  echo 请到「设置 - 应用 - 可选功能」安装 OpenSSH 客户端后重试。
  pause
  exit /b 1
)

if not exist "deploy_aliyun.sh" (
  echo [错误] 同目录下找不到 deploy_aliyun.sh，请确认文件完整。
  pause
  exit /b 1
)

set "SERVER_IP="
set /p "SERVER_IP=请输入 ECS 公网 IP（例如 47.100.1.2）："
if not defined SERVER_IP (
  echo [错误] 公网 IP 不能为空。
  pause
  exit /b 1
)

set "SSH_USER=root"
set /p "SSH_USER=请输入 SSH 用户名（直接回车默认 root，需 root 权限）："

set "SSH_PORT=22"
set /p "SSH_PORT=请输入 SSH 端口（直接回车默认 22）："

echo.
echo 即将连接：%SSH_USER%@%SERVER_IP%:%SSH_PORT%
echo 第一次连接可能会问 fingerprint，输入 yes 回车即可。
echo 之后按提示输入服务器密码。
echo.
ssh -p %SSH_PORT% -o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 "%SSH_USER%@%SERVER_IP%" "bash -s" < "deploy_aliyun.sh"
set "RC=%ERRORLEVEL%"

echo.
if not "%RC%"=="0" (
  echo [失败] 远程部署没有完成，退出码 %RC%。
  echo 请把上面的完整报错发给我，不要重复点。
  pause
  exit /b %RC%
)

echo [完成] 远程部署脚本已执行完毕。
echo 请查看上方打印的「入口」和「访问口令」，把入口发给我做线上验收。
pause
exit /b 0