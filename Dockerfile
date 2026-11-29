FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    STUDIO_HOST=0.0.0.0 \
    STUDIO_DATA_DIR=/var/data

WORKDIR /app
COPY index.html cloud_entry.py README.md ./
COPY 03_引擎实现与数据 ./03_引擎实现与数据
COPY 04_验收与证据/studio截图 ./04_验收与证据/studio截图
COPY 04_验收与证据/m5截图 ./04_验收与证据/m5截图
COPY 04_验收与证据/math截图 ./04_验收与证据/math截图
COPY 06_方法与发布/云端后端部署.md ./06_方法与发布/云端后端部署.md

RUN apt-get update \
    && apt-get install -y --no-install-recommends chromium fonts-noto-cjk ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 1000 --create-home --shell /bin/bash studio \
    && mkdir -p /var/data \
    && chown -R studio:studio /app /var/data

USER studio
EXPOSE 8790

CMD ["python", "cloud_entry.py"]
