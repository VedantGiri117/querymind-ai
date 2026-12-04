
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app/backend \
    PORT=8000

WORKDIR /app

RUN groupadd --system querymind \
    && useradd --system \
        --gid querymind \
        --create-home \
        querymind

COPY backend/requirements.txt /app/requirements.txt

RUN python -m pip install \
    --no-cache-dir \
    -r /app/requirements.txt

COPY --chown=querymind:querymind \
    backend/app /app/backend/app

RUN (getent group 1000 || groupadd -g 1000 render-secrets) \
    && usermod -aG "$(getent group 1000 | cut -d: -f1)" querymind

USER querymind

EXPOSE 8000

HEALTHCHECK --interval=30s \
    --timeout=10s \
    --start-period=20s \
    --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.getenv('PORT', '8000') + '/health', timeout=8)" || exit 1

CMD ["sh", "-c", "exec python -m uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]
