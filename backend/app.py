"""Flask API that serves the laboratory models and, in production, the React build."""
from __future__ import annotations

import json
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

import config
import store
from services import predictors, vision

SENTIMENT_EXAMPLES = [
    "I really enjoyed this product.",
    "I am very disappointed with this product.",
    "The meeting is scheduled for Monday afternoon.",
]


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = config.MAX_IMAGE_BYTES + 1024 * 64
    CORS(app, resources={r"/api/*": {"origins": config.CORS_ORIGINS}})
    store.init_db(config.SQLITE_PATH)

    @app.errorhandler(HTTPException)
    def _http_error(exc: HTTPException):
        return jsonify({"error": exc.description, "status": exc.code}), exc.code

    @app.get("/api/health")
    def health():
        vision_status = vision.status()
        return jsonify(
            {
                "status": "ok",
                "service": "Dhaarmi Intelligent Lab API",
                "models": {
                    "iris": True,
                    "sentiment": True,
                    "vision": vision_status,
                },
            }
        )

    @app.get("/api/metrics")
    def metrics_index():
        index_path = config.BACKEND_ROOT / "metrics" / "index.json"
        if not index_path.exists():
            return jsonify({"error": "Metrics have not been evaluated yet."}), 503
        payload = json.loads(index_path.read_text())
        # Include full records so the dashboard can render without a second round-trip.
        models = []
        for item in payload.get("models", []):
            full = _read_metrics(item["id"])
            models.append(full or item)
        return jsonify({"models": models})

    @app.get("/api/metrics/<model_id>")
    def metrics_one(model_id: str):
        payload = _read_metrics(model_id)
        if payload is None:
            return jsonify({"error": f"Unknown metrics id: {model_id}"}), 404
        return jsonify(payload)

    @app.post("/api/sentiment")
    def sentiment():
        body = request.get_json(silent=True) or {}
        text = body.get("text")
        if not isinstance(text, str) or not text.strip():
            return jsonify({"error": "text is required and must not be empty."}), 400
        source = body.get("source") or "text"
        if source not in {"text", "voice"}:
            source = "text"
        cleaned = text.strip()
        result = predictors.predict_sentiment(cleaned)
        record = store.add_prediction(
            config.SQLITE_PATH,
            kind="sentiment",
            source=source,
            input_preview=cleaned[:240],
            label=result["label"],
            confidence=result["confidence"],
            details={"probabilities": result["probabilities"]},
        )
        result["id"] = record["id"]
        result["source"] = source
        result["text"] = cleaned
        return jsonify(result)

    @app.post("/api/iris")
    def iris():
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return jsonify({"error": "JSON object is required."}), 400
        try:
            result = predictors.predict_iris(body)
        except (TypeError, ValueError) as exc:
            return jsonify({"error": str(exc)}), 400
        preview = ", ".join(f"{k}={v}" for k, v in result["features"].items())
        record = store.add_prediction(
            config.SQLITE_PATH,
            kind="iris",
            source="form",
            input_preview=preview,
            label=result["label"],
            confidence=result["confidence"],
            details={"features": result["features"], "probabilities": result["probabilities"]},
        )
        result["id"] = record["id"]
        return jsonify(result)

    @app.post("/api/classify")
    def classify():
        uploaded = request.files.get("image") or request.files.get("file")
        if uploaded is None:
            return jsonify({"error": "Upload an image file in the image field."}), 400
        filename = uploaded.filename or ""
        suffix = Path(filename).suffix.lower()
        mime = (uploaded.mimetype or "").lower()
        if suffix not in config.ALLOWED_IMAGE_SUFFIXES and mime not in config.ALLOWED_IMAGE_MIMES:
            return jsonify({"error": "Only JPEG, PNG, WEBP or GIF images are accepted."}), 400
        data = uploaded.read()
        if not data:
            return jsonify({"error": "The uploaded file is empty."}), 400
        if len(data) > config.MAX_IMAGE_BYTES:
            return jsonify({"error": "Image is larger than the 5 MB limit."}), 400
        try:
            result = vision.classify_bytes(data)
        except Exception as exc:  # noqa: BLE001
            return jsonify({"error": f"Could not classify the image: {exc}"}), 500
        record = store.add_prediction(
            config.SQLITE_PATH,
            kind="image",
            source="upload",
            input_preview=filename or "uploaded image",
            label=result["label"],
            confidence=result["confidence"],
            details={"top_k": result["top_k"], "weights": result["weights"]},
        )
        result["id"] = record["id"]
        result["filename"] = filename
        return jsonify(result)

    @app.get("/api/predictions")
    def predictions():
        kind = request.args.get("kind")
        try:
            limit = int(request.args.get("limit", "200"))
        except ValueError:
            limit = 200
        return jsonify({"predictions": store.list_predictions(config.SQLITE_PATH, kind=kind, limit=limit)})

    @app.delete("/api/predictions/<int:pred_id>")
    def delete_one(pred_id: int):
        ok = store.delete_prediction(config.SQLITE_PATH, pred_id)
        if not ok:
            return jsonify({"error": "Prediction not found."}), 404
        return jsonify({"deleted": pred_id})

    @app.delete("/api/predictions")
    def delete_all():
        count = store.delete_all(config.SQLITE_PATH)
        return jsonify({"deleted": count})

    @app.get("/api/stats")
    def stats():
        return jsonify(store.stats(config.SQLITE_PATH))

    # Production: serve the Vite build from the same origin as the API.
    static_dir = config.STATIC_DIR
    if static_dir.exists():

        @app.get("/")
        def spa_index():
            return send_from_directory(static_dir, "index.html")

        @app.get("/<path:path>")
        def spa_assets(path: str):
            target = static_dir / path
            if path.startswith("api/"):
                return jsonify({"error": "Not found."}), 404
            if target.exists() and target.is_file():
                return send_from_directory(static_dir, path)
            return send_from_directory(static_dir, "index.html")

    return app


def _read_metrics(model_id: str) -> dict | None:
    path = config.BACKEND_ROOT / "metrics" / f"{model_id}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text())


app = create_app()


if __name__ == "__main__":
    # Load vision weights up front when running the development server so the
    # first upload is not delayed by model construction.
    try:
        vision.load()
        print("MobileNetV2 ready.")
    except Exception as exc:  # noqa: BLE001
        print("Vision model not loaded:", exc)
    app.run(host=config.HOST, port=config.PORT, debug=False)
