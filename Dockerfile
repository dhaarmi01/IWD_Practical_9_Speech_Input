# Single production image (Practical 10): build the React app, serve it from Flask + gunicorn.
FROM node:24-alpine AS frontend
WORKDIR /fe
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm install
COPY frontend/ ./
ENV VITE_API_URL=
RUN npm run build

FROM python:3.13-slim
WORKDIR /app/backend
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*
COPY backend/requirements-docker.txt /tmp/requirements-docker.txt
RUN pip install --no-cache-dir -r /tmp/requirements-docker.txt
COPY backend/ /app/backend/
COPY --from=frontend /fe/dist /app/frontend/dist
ENV PYTHONUNBUFFERED=1 \
    PORT=10000 \
    TORCH_HOME=/app/backend/torch_cache \
    STATIC_DIR=/app/frontend/dist \
    PYTHONPATH=/app/backend
RUN useradd --create-home appuser \
    && chown -R appuser:appuser /app
USER appuser
EXPOSE 10000
CMD gunicorn --bind 0.0.0.0:${PORT} --timeout 180 app:app
