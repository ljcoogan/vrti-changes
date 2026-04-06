FROM ghcr.io/astral-sh/uv:python3.14-bookworm-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       build-essential libgdal-dev python3-dev \
    && rm -rf /var/lib/apt/lists/*

RUN groupadd -r appuser && useradd -r -g appuser -d /app -s /sbin/nologin appuser

WORKDIR /app

COPY requirements.txt /app/requirements.txt

RUN uv pip install --system --no-cache -r /app/requirements.txt

COPY . /app

RUN mkdir -p /app/logs && chown -R appuser:appuser /app

USER appuser

CMD ["gunicorn", "--bind", "0.0.0.0:5001", "--workers", "4", "--timeout", "120", "--worker-tmp-dir", "/tmp", "app:app"]
