# Flask + scikit-learn + MobileNetV2 backend (Practical 11)
FROM python:3.13-slim
WORKDIR /app/backend
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*
COPY requirements-docker.txt /tmp/requirements-docker.txt
RUN pip install --no-cache-dir -r /tmp/requirements-docker.txt
COPY . /app/backend
ENV PYTHONUNBUFFERED=1 \
    PORT=8766 \
    TORCH_HOME=/app/backend/torch_cache \
    PYTHONPATH=/app/backend
RUN useradd --create-home appuser \
    && chown -R appuser:appuser /app
USER appuser
EXPOSE 8766
CMD gunicorn --bind 0.0.0.0:${PORT} --timeout 180 app:app
