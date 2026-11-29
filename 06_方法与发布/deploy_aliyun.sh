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
DOCKER_MIRRORS="${DOCKER_MIRRORS:-https://docker.1panel.live,https://docker.m.daocloud.io,https://docker.1ms.run}"
PYTHON_IMAGE="${PYTHON_IMAGE:-}"
IP="${1:-${IP:-}}"

detect_public_ip() {
  local candidate
  for candidate in \
    "http://100.100.100.200/latest/meta-data/eipv4" \
    "https://api.ipify.org" \
    "https://ifconfig.me/ip" \
    "https://ipinfo.io/ip"; do
    candidate="$(curl -fsS --max-time 6 "${candidate}" 2>/dev/null | tr -d '[:space:]' || true)"
    if [[ "${candidate}" =~ ^[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}$ ]]; then
      echo "${candidate}"
      return 0
    fi
  done
  return 1
}

need_cmd() { command -v "$1" >/dev/null 2>&1; }

install_base_packages() {
  if need_cmd apt-get; then
    apt-get update -o Acquire::Retries=3 -o Acquire::http::Timeout=30 || true
    if ! apt-get install -y --no-install-recommends ca-certificates curl git openssl; then
      echo "[错误] 基础依赖安装失败，请检查 ECS 的 apt 源和网络。" >&2
      exit 1
    fi
  elif need_cmd dnf; then
    if ! dnf install -y ca-certificates curl git openssl; then
      echo "[错误] 基础依赖安装失败，请检查 ECS 的 dnf 源和网络。" >&2
      exit 1
    fi
  elif need_cmd yum; then
    if ! yum install -y ca-certificates curl git openssl; then
      echo "[错误] 基础依赖安装失败，请检查 ECS 的 yum 源和网络。" >&2
      exit 1
    fi
  else
    echo "未识别的包管理器；请先手动安装 curl、git、openssl。" >&2
    exit 1
  fi
}

cleanup_broken_docker_repo() {
  local f
  for f in /etc/apt/sources.list.d/docker.list /etc/apt/sources.list.d/docker-ce.list; do
    if [[ -f "$f" ]] && grep -q 'download.docker.com' "$f"; then
      echo "==> 移除失效的 Docker 官方源：$f"
      rm -f "$f"
    fi
  done
}

install_docker_ce_aliyun_ubuntu() {
  echo "==> 改用阿里云 Docker CE 镜像"
  install -m 0755 -d /etc/apt/keyrings
  if ! curl -fsSL --retry 3 --connect-timeout 10 \
    "https://mirrors.aliyun.com/docker-ce/linux/ubuntu/gpg" \
    -o /etc/apt/keyrings/docker.asc; then
    echo "[错误] 无法下载阿里云 Docker GPG 公钥。" >&2
    return 1
  fi
  chmod a+r /etc/apt/keyrings/docker.asc

  # shellcheck disable=SC1091
  . /etc/os-release
  local arch codename
  arch="$(dpkg --print-architecture)"
  codename="${VERSION_CODENAME:-}"
  if [[ -z "$codename" ]]; then
    echo "[错误] 无法识别 Ubuntu 版本代号。" >&2
    return 1
  fi

  echo "deb [arch=${arch} signed-by=/etc/apt/keyrings/docker.asc] https://mirrors.aliyun.com/docker-ce/linux/ubuntu ${codename} stable" \
    > /etc/apt/sources.list.d/docker.list
  apt-get update -o Acquire::Retries=3 -o Acquire::http::Timeout=30 || true
  if ! apt-get install -y --no-install-recommends docker-ce docker-ce-cli containerd.io; then
    echo "[错误] 阿里云 Docker CE 安装失败。" >&2
    return 1
  fi
}

install_docker() {
  if need_cmd docker; then
    if docker info >/dev/null 2>&1; then
      return
    fi
    echo "==> Docker 已安装但未运行，尝试启动"
    systemctl enable --now docker >/dev/null 2>&1 || systemctl start docker >/dev/null 2>&1 || true
    if docker info >/dev/null 2>&1; then
      return
    fi
    echo "[错误] Docker 命令存在但守护进程无法启动，请运行 systemctl status docker 查看原因。" >&2
    exit 1
  fi

  echo "==> 安装 Docker（优先系统软件源 / 阿里云镜像）"
  cleanup_broken_docker_repo

  if need_cmd apt-get; then
    apt-get update -o Acquire::Retries=3 -o Acquire::http::Timeout=30 || true
    if apt-get install -y --no-install-recommends docker.io; then
      echo "[✓] 已通过系统软件源安装 docker.io"
    else
      echo "[!] 系统软件源没有 docker.io，改用阿里云 Docker CE 镜像"
      if ! install_docker_ce_aliyun_ubuntu; then
        echo "[错误] Docker 安装失败：系统源和阿里云镜像都不可用。" >&2
        echo "请检查 ECS 能否访问 mirrors.aliyun.com，或手动安装 Docker 后重跑。" >&2
        exit 1
      fi
    fi
  elif need_cmd dnf; then
    if ! dnf install -y docker; then
      echo "[错误] dnf 安装 Docker 失败；请手动安装后重跑。" >&2
      exit 1
    fi
  elif need_cmd yum; then
    if ! yum install -y docker; then
      echo "[错误] yum 安装 Docker 失败；请手动安装后重跑。" >&2
      exit 1
    fi
  else
    echo "[错误] 未识别的包管理器，请手动安装 Docker 后重跑。" >&2
    exit 1
  fi

  systemctl enable --now docker >/dev/null 2>&1 || systemctl start docker >/dev/null 2>&1 || true
  if ! docker info >/dev/null 2>&1; then
    echo "[错误] Docker 已安装但无法启动，请运行 systemctl status docker 查看原因。" >&2
    exit 1
  fi
}

cleanup_broken_docker_repo

configure_docker_mirror() {
  echo "==> 配置 Docker 镜像加速"
  mkdir -p /etc/docker
  local daemon="/etc/docker/daemon.json"
  if [[ -f "${daemon}" ]]; then
    cp "${daemon}" "${daemon}.bak.$(date +%Y%m%d%H%M%S)"
  fi

  if need_cmd python3; then
    python3 - "${daemon}" "${DOCKER_MIRRORS}" <<'PY'
import json
import os
import sys

path, mirrors = sys.argv[1], sys.argv[2]
items = [item.strip() for item in mirrors.split(',') if item.strip()]
data = {}
if os.path.exists(path) and os.path.getsize(path) > 0:
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception:
        data = {}
data['registry-mirrors'] = items
with open(path, 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
PY
  else
    printf '{"registry-mirrors":["https://docker.1panel.live","https://docker.m.daocloud.io","https://docker.1ms.run"]}\n' > "${daemon}"
  fi

  if systemctl is-active --quiet docker 2>/dev/null; then
    systemctl restart docker
  elif need_cmd service; then
    service docker restart
  else
    echo "[错误] 无法重启 Docker 服务。" >&2
    exit 1
  fi
  sleep 2
  if ! docker info >/dev/null 2>&1; then
    echo "[错误] 配置镜像加速后 Docker 无法启动，请检查 /etc/docker/daemon.json。" >&2
    exit 1
  fi
  echo "[✓] Docker 镜像加速已配置"
}

pull_python_base() {
  if [[ -n "${PYTHON_IMAGE}" ]]; then
    echo "==> 使用指定的基础镜像：${PYTHON_IMAGE}"
    return 0
  fi

  local candidates=(
    "docker.1panel.live/library/python:3.12-slim"
    "docker.m.daocloud.io/library/python:3.12-slim"
    "docker.1ms.run/library/python:3.12-slim"
    "python:3.12-slim"
  )
  local candidate
  local -a pull_cmd=(docker pull)
  if need_cmd timeout; then
    pull_cmd=(timeout 75 docker pull)
  fi
  for candidate in "${candidates[@]}"; do
    echo "==> 尝试拉取基础镜像：${candidate}"
    if "${pull_cmd[@]}" "${candidate}" >/dev/null 2>&1; then
      PYTHON_IMAGE="${candidate}"
      echo "[✓] 基础镜像就绪：${PYTHON_IMAGE}"
      return 0
    fi
    echo "[!] 拉取失败：${candidate}"
  done

  echo "[错误] 所有基础镜像源都拉取失败；请检查 ECS 出网或手动 docker pull python:3.12-slim。" >&2
  return 1
}

if ! need_cmd curl || ! need_cmd git; then
  install_base_packages
fi

if ! need_cmd docker; then
  install_docker
fi

configure_docker_mirror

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
if ! pull_python_base; then
  exit 1
fi
docker build --build-arg PYTHON_IMAGE="${PYTHON_IMAGE}" -t starspark-studio:latest "${APP_DIR}"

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
  if [[ -z "${IP}" ]]; then
    IP="$(detect_public_ip || true)"
  fi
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

exit 0
