"""Load the laboratory sklearn models and run single predictions."""
from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

import joblib
import pandas as pd

from config import MODELS_DIR

IRIS_FEATURES = ["SepalLengthCm", "SepalWidthCm", "PetalLengthCm", "PetalWidthCm"]
FEATURE_ALIASES = {
    "sepal_length": "SepalLengthCm",
    "sepal_width": "SepalWidthCm",
    "petal_length": "PetalLengthCm",
    "petal_width": "PetalWidthCm",
    "sepallengthcm": "SepalLengthCm",
    "sepalwidthcm": "SepalWidthCm",
    "petallengthcm": "PetalLengthCm",
    "petalwidthcm": "PetalWidthCm",
}


@lru_cache(maxsize=1)
def iris_bundle() -> dict:
    return joblib.load(MODELS_DIR / "iris_model.pkl")


@lru_cache(maxsize=1)
def sentiment_pipe():
    return joblib.load(MODELS_DIR / "sentiment_model.pkl")


def iris_info() -> dict[str, Any]:
    return json.loads((MODELS_DIR / "iris_model_info.json").read_text())


def sentiment_info() -> dict[str, Any]:
    return json.loads((MODELS_DIR / "sentiment_model_info.json").read_text())


def _probabilities(model, X, classes) -> dict[str, float]:
    if not hasattr(model, "predict_proba"):
        return {}
    row = model.predict_proba(X)[0]
    return {str(name): round(float(p), 4) for name, p in zip(classes, row)}


def predict_iris(payload: dict[str, Any]) -> dict[str, Any]:
    values = _extract_iris_features(payload)
    frame = pd.DataFrame([values], columns=IRIS_FEATURES)
    bundle = iris_bundle()
    model = bundle["model"]
    label = str(model.predict(frame)[0])
    probs = _probabilities(model, frame, model.classes_)
    confidence = probs.get(label, 0.0)
    return {
        "label": label,
        "confidence": confidence,
        "probabilities": probs,
        "features": values,
        "model": "RandomForestClassifier",
    }


def predict_sentiment(text: str) -> dict[str, Any]:
    pipe = sentiment_pipe()
    label = str(pipe.predict([text])[0])
    probs = _probabilities(pipe, [text], pipe.classes_)
    confidence = probs.get(label, 0.0)
    return {
        "label": label,
        "sentiment": label,
        "confidence": confidence,
        "probabilities": probs,
        "model": "TfidfVectorizer + LogisticRegression",
    }


def _extract_iris_features(payload: dict[str, Any]) -> dict[str, float]:
    if "features" in payload:
        raw = payload["features"]
        if not isinstance(raw, (list, tuple)) or len(raw) != 4:
            raise ValueError("features must be a list of four numeric measurements.")
        values = [float(v) for v in raw]
        if any(v < 0 for v in values):
            raise ValueError("feature values must be non-negative.")
        return dict(zip(IRIS_FEATURES, values))

    collected: dict[str, float] = {}
    for key, value in payload.items():
        alias = FEATURE_ALIASES.get(str(key).replace(" ", "").lower(), None)
        if alias is None and key in IRIS_FEATURES:
            alias = key
        if alias:
            collected[alias] = float(value)
    if len(collected) != 4:
        raise ValueError(
            "Provide SepalLengthCm, SepalWidthCm, PetalLengthCm and PetalWidthCm "
            "(or a features list of four numbers)."
        )
    if any(v < 0 for v in collected.values()):
        raise ValueError("feature values must be non-negative.")
    return {name: collected[name] for name in IRIS_FEATURES}
