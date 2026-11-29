#!/usr/bin/env bash
# 星火次世代交互课件 · 阿里云 ECS 一键部署
# 适用：Ubuntu / Debian / Aliyun Linux / CentOS（需要 root 或 sudo）
# 作用：安装 Docker、拉取仓库、构建镜像、启动 studio、生成访问口令。
# 不覆盖已有数据：数据固定放在 /srv/starspark-studio/data。
set -euo pipefail

if [[ "${EUID}" -ne 0 ]]; then
  echo "请用 root 或 sudo 运行：sudo bash $0" >&2
  exit 1
fi

REPO_URL="${REPO_URL:-https://github.com/Beeasy-L/starspark-engine.git}"
APP_DIR="${APP_DIR:-/opt/starspark-studio}"
DATA_DIR="${DATA_DIR:-/srv/starspark-studio/data}"
ENV_FILE="${ENV_FILE:-/etc/starspark-studio.env}"
HOST_PORT="${HOST_PORT:-8790}"
DOMAIN="${DOMAIN:-}"
STUDIO_ACCESS_TOKEN="${STUDIO_ACCESS_TOKEN:-}"
STUDIO_CORS_ORIGINS="${STUDIO_CORS_ORIGINS:-https://beeasy-l.github.io}"
AI_PROVIDER="${AI_PROVIDER:-pollinations}"
AI_BASE="${AI_BASE:-}"
AI_KEY="${AI_KEY:-}"
AI_MODEL="${AI_MODEL:-}"

need_cmd() { command -v "$1" >/dev/null 2>&1; }

install_base_packages() {
  if need_cmd apt-get; then
    apt-get update
    apt-get install -y --no-install-recommends ca-certificates curl git openssl
  elif need_cmd dnf; then
    dnf install -y ca-certificates curl git openssl
  elif need_cmd yum; then
    yum install -y ca-certificates curl git openssl
  else
    echo "未识别的包管理器；请先手动安装 curl、git、openssl。" >&2
    exit 1
  fi
}

install_docker() {
  if need_cmd docker; then
    return
  fi
  echo "==> 安装 Docker"
  curl -fsSL https://get.docker.com | sh
  systemctl enable --now docker
}

if ! need_cmd curl || ! need_cmd git; then
  install_base_packages
fi

if ! need_cmd docker; then
  install_docker
fi

echo "==> 同步仓库：${APP_DIR}"
if [[ -d "${APP_DIR}/.git" ]]; then
  git -C "${APP_DIR}" fetch origin main
  git -C "${APP_DIR}" reset --hard origin/main
else
  rm -rf "${APP_DIR}"
  git clone --depth 1 "${REPO_URL}" "${APP_DIR}"
fi

mkdir -p "${DATA_DIR}"
# 容器内 studio 固定 UID 1000，绑定目录必须可写，否则课件库保存会失败
chown -R 1000:1000 "${DATA_DIR}"
chmod 755 "${DATA_DIR}"

if [[ -z "${STUDIO_ACCESS_TOKEN}" ]]; then
  if need_cmd openssl; then
    STUDIO_ACCESS_TOKEN="xh-$(openssl rand -hex 16)"
  else
    STUDIO_ACCESS_TOKEN="xh-$(head -c 16 /dev/urandom | od -An -tx1 | tr -d ' \\n')"
  fi
fi

echo "==> 写入环境变量：${ENV_FILE}"
cat > "${ENV_FILE}" <<EOF
STUDIO_HOST=0.0.0.0
STUDIO_DATA_DIR=/var/data
STUDIO_ACCESS_TOKEN=${STUDIO_ACCESS_TOKEN}
STUDIO_CORS_ORIGINS=${STUDIO_CORS_ORIGINS}
XH_AI_PROVIDER=${AI_PROVIDER}
XH_AI_BASE=${AI_BASE}
XH_AI_KEY=${AI_KEY}
XH_AI_MODEL=${AI_MODEL}
EOF
chmod 600 "${ENV_FILE}"

echo "==> 构建镜像（首次较慢，需要下载 Chromium 和中文字体）"
docker build -t starspark-studio:latest "${APP_DIR}"

echo "==> 重启容器"
docker rm -f starspark-studio >/dev/null 2>&1 || true
if [[ -n "${DOMAIN}" ]]; then
  PUBLISH="127.0.0.1:${HOST_PORT}:8790"
else
  PUBLISH="${HOST_PORT}:8790"
fi
docker run -d \
  --name starspark-studio \
  --restart unless-stopped \
  -p "${PUBLISH}" \
  -v "${DATA_DIR}:/var/data" \
  --env-file "${ENV_FILE}" \
  starspark-studio:latest

echo "==> 等待健康检查"
HEALTH_OK=0
for _ in $(seq 1 45); do
  if curl -fsS "http://127.0.0.1:${HOST_PORT}/api/health" >/dev/null 2>&1; then
    HEALTH_OK=1
    break
  fi
  sleep 2
done

if [[ "${HEALTH_OK}" -ne 1 ]]; then
  echo "健康检查未通过，最近日志：" >&2
  docker logs --tail 80 starspark-studio >&2 || true
  exit 1
fi

if [[ -n "${DOMAIN}" ]]; then
  echo "==> 启用 Caddy HTTPS：${DOMAIN}"
  mkdir -p /etc/starspark-studio
  cat > /etc/starspark-studio/Caddyfile <<EOF
${DOMAIN} {
  reverse_proxy 127.0.0.1:${HOST_PORT}
  encode gzip
}
EOF
  docker rm -f starspark-caddy >/dev/null 2>&1 || true
  docker run -d \
    --name starspark-caddy \
    --restart unless-stopped \
    --network host \
    -v /etc/starspark-studio/Caddyfile:/etc/caddy/Caddyfile:ro \
    -v starspark-caddy-data:/data \
    caddy:2
  URL="https://${DOMAIN}/03_引擎实现与数据/studio/index.html?token=${STUDIO_ACCESS_TOKEN}"
else
  IP="$(curl -fsS https://api.ipify.org 2>/dev/null || true)"
  URL="http://${IP:-<ECS公网IP>}:${HOST_PORT}/03_引擎实现与数据/studio/index.html?token=${STUDIO_ACCESS_TOKEN}"
fi

cat <<EOF

部署完成。

入口：
${URL}

访问口令已写入：${ENV_FILE}
数据目录：${DATA_DIR}
容器：starspark-studio
查看日志：docker logs -f starspark-studio

阿里云安全组：
- 先用 IP 测试：放行 TCP ${HOST_PORT}（测通后可关闭，改走 80/443）。
- 绑定域名：放行 TCP 80、443；DOMAIN 必须已解析到本机，且中国大陆地域需要 ICP 备案。
- 不要把 8788 暴露到公网；AI 代理只在容器内部监听。

EOF
