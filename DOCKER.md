# Docker notes (Practical 11)

Two ways to run the application in containers are provided.

## 1. Split services (`docker compose`)

```bash
docker compose up --build
```

Open http://localhost:8080. Nginx serves the React build and proxies `/api/` to
the Flask container. Prediction history is kept in a named volume.

## 2. Single production image (also used in Practical 10)

```bash
docker build -t dhaarmi-intelligent-lab:prod .
docker run --rm -p 10000:10000 dhaarmi-intelligent-lab:prod
```

Open http://127.0.0.1:10000.

## Image contents

- Backend: Python 3.13, Flask, gunicorn, the Practical 4 random forest, the
  Practical 5 TF-IDF + logistic regression pipeline, and MobileNetV2
  (ImageNet-1k V1 weights, copied into `backend/torch_cache`).
- Frontend: Node 24 build, nginx (compose) or Flask static files (single image).
- The containers run as a non-root user. `.dockerignore` keeps `.env`,
  `node_modules` and the SQLite database out of the image.

If `docker` cannot talk to the daemon on a given machine, the Dockerfiles are
still the intended build instructions; the journal records only what was actually run.

## Networking note from the laboratory run

On this machine the compose images built and both containers started, but TCP
between the frontend and backend containers on the compose bridge timed out
(ping had 100% loss). The backend was healthy on `127.0.0.1:8766` *inside*
its container, and it was reachable from the host. The compose file therefore
publishes the API on `localhost:8767` and the nginx service proxies `/api/`
to `host.docker.internal:8767`. After that change, http://localhost:8080
served the UI and the API together. The single-image production build in
Practical 10 does not need this workaround, because the UI and API share one
container.
