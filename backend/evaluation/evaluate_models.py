#!/usr/bin/env python3
"""Re-evaluate the saved Iris and sentiment models on the same hold-out splits.

The splits match Practicals 4 and 5 (test_size=0.2, random_state=42, stratify).
Results are written under backend/metrics/ and must agree with the earlier
laboratory measurements (Iris accuracy 0.9, sentiment accuracy 0.7).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.model_selection import train_test_split

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))

from evaluation.common import compute_metrics  # noqa: E402

RANDOM_STATE = 42
TEST_SIZE = 0.2
FEATURES = ["SepalLengthCm", "SepalWidthCm", "PetalLengthCm", "PetalWidthCm"]


def _proba_confidence(model, X) -> list[float]:
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(X)
        return [float(row.max()) for row in proba]
    return [1.0] * len(X)


def evaluate_iris() -> dict:
    bundle = joblib.load(BACKEND / "models" / "iris_model.pkl")
    model = bundle["model"]
    df = pd.read_csv(BACKEND / "data" / "Iris.csv")
    X = df[FEATURES]
    y = df["Species"]
    _, X_test, _, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
    )
    y_pred = model.predict(X_test)
    labels = list(model.classes_)
    metrics = compute_metrics(y_test, y_pred, labels, confidences=_proba_confidence(model, X_test))
    info = json.loads((BACKEND / "models" / "iris_model_info.json").read_text())
    payload = {
        "id": "iris-random-forest",
        "name": "Iris Random Forest",
        "task": "iris",
        "algorithm": info.get("algorithm", "RandomForestClassifier"),
        "n_estimators": info.get("n_estimators", 100),
        "random_state": RANDOM_STATE,
        "test_size": TEST_SIZE,
        "n_train": info.get("n_train", 120),
        "source": info.get("source"),
        **metrics,
    }
    return payload


def evaluate_sentiment() -> dict:
    pipe = joblib.load(BACKEND / "models" / "sentiment_model.pkl")
    df = pd.read_csv(BACKEND / "data" / "sample_sentiment.csv")
    _, X_test, _, y_test = train_test_split(
        df["text"],
        df["label"],
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=df["label"],
    )
    y_pred = pipe.predict(X_test)
    labels = list(pipe.classes_)
    metrics = compute_metrics(y_test, y_pred, labels, confidences=_proba_confidence(pipe, X_test))
    info = json.loads((BACKEND / "models" / "sentiment_model_info.json").read_text())
    payload = {
        "id": "sentiment-tfidf-logreg",
        "name": "Sentiment TF-IDF + Logistic Regression",
        "task": "sentiment",
        "algorithm": info.get("algorithm"),
        "random_state": RANDOM_STATE,
        "test_size": TEST_SIZE,
        "n_train": info.get("n_train", 120),
        "source": info.get("source"),
        **metrics,
    }
    return payload


def main() -> None:
    out_dir = BACKEND / "metrics"
    out_dir.mkdir(parents=True, exist_ok=True)
    iris = evaluate_iris()
    sentiment = evaluate_sentiment()
    (out_dir / "iris-random-forest.json").write_text(json.dumps(iris, indent=2) + "\n")
    (out_dir / "sentiment-tfidf-logreg.json").write_text(json.dumps(sentiment, indent=2) + "\n")
    index = {
        "models": [
            {k: iris[k] for k in ("id", "name", "task", "algorithm", "accuracy", "macro_f1", "n_test")},
            {k: sentiment[k] for k in ("id", "name", "task", "algorithm", "accuracy", "macro_f1", "n_test")},
        ]
    }
    (out_dir / "index.json").write_text(json.dumps(index, indent=2) + "\n")
    print("Iris accuracy:", iris["accuracy"], "macro F1:", iris["macro_f1"], "n=", iris["n_test"])
    print("Confusion (Iris):", iris["confusion_matrix"])
    print("Sentiment accuracy:", sentiment["accuracy"], "macro F1:", sentiment["macro_f1"], "n=", sentiment["n_test"])
    print("Confusion (sentiment):", sentiment["confusion_matrix"])
    print("Wrote metrics JSON under", out_dir)


if __name__ == "__main__":
    main()
