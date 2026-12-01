"""Runtime settings for the laboratory Flask API."""
from __future__ import annotations

import os
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent
REPO_ROOT = BACKEND_ROOT.parent

PORT = int(os.environ.get("PORT", "8766"))
HOST = os.environ.get("HOST", "0.0.0.0")

# Comma-separated list of browser origins allowed to call the API.
_DEFAULT_ORIGINS = "http://127.0.0.1:5176,http://localhost:5176,http://127.0.0.1:8080,http://localhost:8080"
CORS_ORIGINS = [
    item.strip()
    for item in os.environ.get("FRONTEND_ORIGIN", _DEFAULT_ORIGINS).split(",")
    if item.strip()
]

SQLITE_PATH = Path(os.environ.get("SQLITE_PATH", str(BACKEND_ROOT / "data" / "predictions.db")))
MODELS_DIR = BACKEND_ROOT / "models"
DATA_DIR = BACKEND_ROOT / "data"
METRICS_DIR = BACKEND_ROOT / "metrics"
STATIC_DIR = Path(os.environ.get("STATIC_DIR", str(REPO_ROOT / "frontend" / "dist")))
TORCH_HOME = os.environ.get("TORCH_HOME", str(BACKEND_ROOT / "torch_cache"))

MAX_IMAGE_BYTES = int(os.environ.get("MAX_IMAGE_BYTES", str(5 * 1024 * 1024)))
ALLOWED_IMAGE_MIMES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
ALLOWED_IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
