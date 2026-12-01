"""HTTP tests for the laboratory API. Uses a temporary SQLite file."""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[1]
REPO = BACKEND.parent
sys.path.insert(0, str(BACKEND))

import config  # noqa: E402


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db = tmp_path / "predictions.db"
    monkeypatch.setattr(config, "SQLITE_PATH", db)
    import store
    from app import create_app

    store.init_db(db)
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.get_json()
    assert body["status"] == "ok"
    assert body["models"]["iris"] is True
    assert body["models"]["sentiment"] is True


def test_metrics_match_practicals_4_and_5(client):
    res = client.get("/api/metrics")
    assert res.status_code == 200
    models = {item["id"]: item for item in res.get_json()["models"]}
    iris = models["iris-random-forest"]
    sent = models["sentiment-tfidf-logreg"]
    assert iris["accuracy"] == 0.9
    assert iris["n_test"] == 30
    assert iris["correct"] == 27
    assert iris["confusion_matrix"] == [[10, 0, 0], [0, 9, 1], [0, 2, 8]]
    assert iris["labels"] == ["Iris-setosa", "Iris-versicolor", "Iris-virginica"]
    assert sent["accuracy"] == 0.7
    assert sent["n_test"] == 30
    assert sent["correct"] == 21
    assert sent["confusion_matrix"] == [[8, 1, 1], [1, 9, 0], [6, 0, 4]]
    assert sent["labels"] == ["Negative", "Neutral", "Positive"]
    one = client.get("/api/metrics/iris-random-forest")
    assert one.status_code == 200
    assert one.get_json()["macro_f1"] == iris["macro_f1"]


def test_sentiment_examples(client):
    cases = [
        ("I really enjoyed this product.", "Positive"),
        ("I am very disappointed with this product.", "Negative"),
        ("The meeting is scheduled for Monday afternoon.", "Neutral"),
    ]
    for text, expected in cases:
        res = client.post("/api/sentiment", json={"text": text, "source": "text"})
        assert res.status_code == 200, res.get_json()
        body = res.get_json()
        assert body["label"] == expected
        assert 0 <= body["confidence"] <= 1
        assert "probabilities" in body


def test_sentiment_empty(client):
    assert client.post("/api/sentiment", json={"text": "   "}).status_code == 400
    assert client.post("/api/sentiment", json={}).status_code == 400


def test_iris_examples(client):
    cases = [
        ([5.1, 3.5, 1.4, 0.2], "Iris-setosa"),
        ([6.0, 2.9, 4.5, 1.5], "Iris-versicolor"),
        ([6.7, 3.0, 5.2, 2.3], "Iris-virginica"),
    ]
    for features, expected in cases:
        res = client.post("/api/iris", json={"features": features})
        assert res.status_code == 200, res.get_json()
        assert res.get_json()["label"] == expected


def test_iris_named_fields_and_validation(client):
    res = client.post(
        "/api/iris",
        json={
            "sepal_length": 5.1,
            "sepal_width": 3.5,
            "petal_length": 1.4,
            "petal_width": 0.2,
        },
    )
    assert res.status_code == 200
    assert res.get_json()["label"] == "Iris-setosa"
    assert client.post("/api/iris", json={"features": [1, 2, 3]}).status_code == 400
    assert client.post("/api/iris", json={"features": [-1, 1, 1, 1]}).status_code == 400


def test_classify_sample_and_reject_text(client):
    photo = REPO / "samples" / "golden-retriever.jpg"
    data = photo.read_bytes()
    res = client.post(
        "/api/classify",
        data={"image": (io.BytesIO(data), "golden-retriever.jpg")},
        content_type="multipart/form-data",
    )
    assert res.status_code == 200, res.get_json()
    body = res.get_json()
    assert body["label"]
    assert 0 < body["confidence"] <= 1
    assert len(body["top_k"]) == 5
    assert body["model"] == "MobileNetV2"
    # A golden retriever photograph should rank a retriever-related ImageNet class highly.
    labels = " ".join(item["label"].lower() for item in body["top_k"])
    assert "retriever" in labels or "golden" in labels

    bad = client.post(
        "/api/classify",
        data={"image": (io.BytesIO(b"this is not an image"), "notes.txt")},
        content_type="multipart/form-data",
    )
    assert bad.status_code == 400


def test_history_and_stats(client):
    client.post("/api/sentiment", json={"text": "I really enjoyed this product."})
    client.post("/api/iris", json={"features": [5.1, 3.5, 1.4, 0.2]})
    listed = client.get("/api/predictions").get_json()["predictions"]
    assert len(listed) == 2
    stats = client.get("/api/stats").get_json()
    assert stats["total"] == 2
    assert stats["by_kind"]["sentiment"] == 1
    pred_id = listed[0]["id"]
    assert client.delete(f"/api/predictions/{pred_id}").status_code == 200
    assert client.get("/api/stats").get_json()["total"] == 1
    assert client.delete("/api/predictions").get_json()["deleted"] == 1
    assert client.get("/api/stats").get_json()["total"] == 0
