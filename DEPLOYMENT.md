# Deployment notes (Practical 10)

This project is prepared for a cloud host such as Render (one Docker web service)
with Vercel as an option for the static frontend. **It has not been deployed yet.**
The live URL is left blank until the repository owner creates the hosting account
and publishes the service.

## Option A — one Render service (recommended)

1. Build the production image locally and check that it answers on port 10000:

   ```bash
   docker build -t dhaarmi-intelligent-lab:prod .
   docker run --rm -p 10000:10000 --name dhaarmi-lab-prod dhaarmi-intelligent-lab:prod
   ```

   Then `curl http://127.0.0.1:10000/api/health` should return `"status": "ok"`.

2. Push the repository to GitHub when the owner is ready (this laboratory copy is local-only).
3. In Render, choose **New → Blueprint**, select the repository, and apply `render.yaml`.
4. After the first successful deploy, record the HTTPS URL in the practical journal.

The React app is built inside the image with an empty `VITE_API_URL`, so the browser
calls `/api/...` on the same origin that serves the UI. Flask + gunicorn serve both.

## Option B — Vercel frontend + Render API

Build the frontend with `VITE_API_URL` set to the Render API origin, and set
`FRONTEND_ORIGIN` on the API to the Vercel site. `vercel.json` is a starting point
for the frontend folder only.

## What is not included

- No MongoDB / Atlas URI is required. Prediction history uses a SQLite file.
- Secrets are not stored in the repository. A `.env` file is git-ignored.
