# Dhaarmi Intelligent Lab

A laboratory full-stack app for the Intelligent Web Designing course. The
browser UI is React (Vite). The API is Flask. The models are the ones trained
in earlier practicals, plus a pretrained MobileNetV2 image classifier.

| Page | API | Built in |
| --- | --- | --- |
| Home `/` | `GET /api/stats`, `GET /api/metrics` | Practical 12 |
| Sentiment `/sentiment` | `POST /api/sentiment` (text or voice) | Practicals 5, 6, 9 |
| Iris `/iris` | `POST /api/iris` | Practical 4, 6 |
| Image `/image` | `POST /api/classify` | Practical 8 |
| Performance `/performance` | `GET /api/metrics` | Practical 7 |
| History `/history` | `GET` / `DELETE /api/predictions` | Practical 12 |

## Models (measured, not invented)

- **Iris** — `RandomForestClassifier` (100 trees, `random_state=42`), UCI Iris through
  scikit-learn written as `Iris.csv`. Hold-out accuracy **0.90** (27/30), macro F1 **0.8997**.
- **Sentiment** — `TfidfVectorizer` (1–2 grams) + `LogisticRegression` on
  `data/sample_sentiment.csv` (150 sentences prepared for this laboratory; not a
  published corpus). Hold-out accuracy **0.70** (21/30), macro F1 **0.6911**.
- **Vision** — torchvision MobileNetV2, `IMAGENET1K_V1` weights, run on the CPU.

Prediction history is stored in a local SQLite file so the app can be tested
without MongoDB or any cloud account.

## Run locally

Use a Python environment that already has Flask, scikit-learn, torch and torchvision
(CPU). From the repository root:

```bash
# evaluate metrics (already committed under backend/metrics/)
python backend/evaluation/evaluate_models.py

# API on http://127.0.0.1:8766
python backend/app.py

# UI on http://127.0.0.1:5176 (proxies /api to the Flask server)
cd frontend && npm install && npm run dev
```

Automated API tests:

```bash
cd backend && pytest -q
```

## Deploy and containers

See `DEPLOYMENT.md` and `DOCKER.md`. A live cloud URL is **to be published**
when the repository owner deploys the app. This copy is a local laboratory tree.

## Docker Compose on this laboratory host

`docker compose up --build` starts the API and the nginx frontend. On this machine the
compose bridge did not pass TCP between containers, so the API is also published on
`localhost:8767` and nginx proxies `/api/` through the host gateway. See `DOCKER.md`.
The single production image in `Dockerfile` does not need that workaround.
