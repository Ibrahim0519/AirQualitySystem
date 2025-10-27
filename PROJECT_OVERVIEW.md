# AirQualitySystem — Project Overview

This document explains the project structure, how data flows through the system, where to find important code and assets, how to run the project locally, and where to look when the project evolves. Treat this as the single-file "from 0 to 100" explainer for developers and maintainers.

> Note: keep this file updated as the project advances (real dataset arrival, model re-trainings, schema migrations, CI added, etc.). At the bottom there is a small changelog section for that purpose.

---

## Quick summary

- Frontend: static HTML/CSS/JS in the `frontend/` folder. A dashboard lets users pick a region and view AQI numbers and charts.
- Backend: FastAPI in `backend/` serving REST API endpoints and the dashboard HTML. Uses SQLAlchemy + SQLite for storage.
- ML: A mock RandomForest regressor is trained from synthetic data in `backend/model/train_mock.py` and saved to `backend/model/mock_model.pkl`.
- Data: mock dataset saved to `data/mock_data.csv`. `backend/seed_demo.py` inserts demo DB rows for the dashboard.

Open the dashboard at: http://localhost:8000/dashboard (when the app is running locally with uvicorn)

---

## How to run locally (minimal)

1. Create a Python environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. (Optional) If you changed or generated the model/dataset, run the trainer to generate fresh mock data and model:

```powershell
python backend/model/train_mock.py
```

3. Seed demo records (optional, populates the DB):

```powershell
# If you need to import local packages, set PYTHONPATH to repo root
$env:PYTHONPATH = $PWD
python backend/seed_demo.py
```

4. Run the API server (FastAPI + Uvicorn):

```powershell
uvicorn backend.app:app --reload --host 127.0.0.1 --port 8000
# Then open: http://localhost:8000/dashboard
```

5. Quick test endpoints (once server runs):

- GET /api/aqi_history?region=Kuala_Lumpur
- GET /api/pollutant_summary?region=Kuala_Lumpur
- POST /predict (JSON with PM10, PM2_5, NO2, SO2, CO, O3, temperature, humidity, wind_speed, optional region)

---

## Files and purpose (walkthrough)

Top-level files:

- `requirements.txt` — Python dependencies. Keep in sync when adding packages.
- `data/` — contains `mock_data.csv` produced by training script.
- `frontend/` — static assets (HTML/CSS/JS) powering the dashboard.
- `backend/` — FastAPI app and helper modules.

Key frontend files:

- `frontend/index.html` — Dashboard page. Contains the header, region selector, AQI summary card, and chart canvases.
- `frontend/style.css` — Styles for the dashboard, including responsive layout and AQI color classes.
- `frontend/script.js` — Client logic:
  - Builds API URLs and appends `?region=...` when a region is selected.
  - Fetches `/api/aqi_history` and `/api/pollutant_summary`.
  - Updates the AQI summary card (number, color class, health string) and Chart.js charts.

Where to look for behavior changes:

- Search `buildApiUrl` and `region` in `frontend/script.js` to see how the UI calls the backend.
- `updateAQICard` (or similar) controls how the AQI number maps to color classes.

Key backend files:

- `backend/app.py` — FastAPI application and route handlers. Main endpoints:
  - `GET /` — health check.
  - `POST /predict` — accepts readings and optional `region`, drops `region` before prediction, returns predicted_AQI, category, and message, and saves the record.
  - `GET /api/aqi_history` — returns simplified history (timestamp, predicted_AQI, category), supports `region` query param.
  - `GET /api/pollutant_summary` — returns recent pollutant readings (supports `region`).
  - `GET /dashboard` — serves `frontend/index.html` directly.

- `backend/database.py` — SQLAlchemy setup, `Prediction` model and `SessionLocal`. Also contains `ensure_region_column()` that runs at startup to add `region` and `PM2_5` columns if an older DB is missing them.

- `backend/utils.py` — small utilities (e.g., `categorize_aqi` that maps AQI values to categories and health messages).

- `backend/preprocessing.py` — preprocessing helpers (label encoding of `region`, scaling numeric features including `PM2_5`). Useful when training a model on real data or when adding `region` as a feature.

Model & training files:

- `backend/model/train_mock.py` — generates synthetic dataset (`N_SAMPLES`), computes a synthetic AQI using a formula that mixes pollutants, saves `data/mock_data.csv`, trains RandomForestRegressor, and saves the model to `backend/model/mock_model.pkl`.
  - If you change features or feature order here, update `backend/app.py` predict function to prepare the same ordered columns before calling `model.predict()`.

- `backend/model/mock_model.pkl` — the persisted sklearn model loaded by `backend/app.py` to serve predictions.

Seeding and tests:

- `backend/seed_demo.py` — inserts demo `Prediction` rows into the database for different regions and pollutant values.
- `backend/test_api.py` — minimal script using FastAPI's TestClient or httpx to test endpoints quickly without a running server.

Other helpful files:

- `PROJECT_OVERVIEW.md` — (this file) a single-source explainer.
- `README.md` — repository README (project intro). Keep both files in sync.

---

## Data flow (simple)

1. The user selects a region in the frontend UI.
2. The frontend calls `/api/pollutant_summary?region=...` and `/api/aqi_history?region=...` to populate charts and the AQI card.
3. The backend queries the `Prediction` table (via SQLAlchemy), optionally filters by `region`, computes aggregates/limits, and returns JSON.
4. If the user submits a reading for prediction (POST `/predict`), the backend:
   - Converts request JSON to a DataFrame row,
   - Drops non-feature fields like `region` before prediction,
   - Ensures columns are ordered as the model expects,
   - Calls `model.predict()` and returns the predicted AQI and category,
   - Persists the record to the DB (including the `region` string) so the dashboard can show it later.

If you later add `region` as a numeric feature (via encoding in `preprocessing.py`), update both the training pipeline and the `predict` prep so they match exactly.

---

## Where to look for data processing logic

- Synthetic data + generation logic: `backend/model/train_mock.py`.
- Preprocessing steps (encoding/scaling): `backend/preprocessing.py`.
- Prediction-time feature ordering & model invocation: `backend/app.py` in `predict()`.
- Database schema and migrations (add-column helper): `backend/database.py` (see `ensure_region_column`).

---

## Running tests and quick checks

- Use `python backend/test_api.py` to run the scripted checks (or run via pytest if you convert tests to pytest format).
- You can also call endpoints manually with curl / PowerShell Invoke-RestMethod; example payload for POST /predict:

```json
{
  "PM10": 60,
  "PM2_5": 25,
  "NO2": 15,
  "SO2": 4,
  "CO": 0.6,
  "O3": 30,
  "temperature": 29,
  "humidity": 70,
  "wind_speed": 1.2,
  "region": "Kuala_Lumpur"
}
```

---

## Best practices and common gotchas

- Keep feature order consistent: the model expects features in the order used during training. If you change `train_mock.py`, update `backend/app.py` predict feature ordering.
- DB migrations are minimal: current code supports adding new columns (non-destructive). For major changes, use a proper migration tool like Alembic.
- If the frontend shows empty charts for a region, check DB contents (`backend/airquality.db`) and `seed_demo.py` inserts.

---

## Project advancement / changelog (add entries here when things change)

- 2025-10-27: Added `PM2_5` end-to-end, region support in DB/APIs, updated frontend with region selector and AQI card, created `PROJECT_OVERVIEW.md` and committed workspace changes.

- [future entry] When a real dataset becomes available, note:
  - source path / access credentials
  - any cleaning steps added to `backend/preprocessing.py`
  - retraining command used and model file path

Feel free to append additional notes under this section when you perform big actions (retrain, change schema, add CI, push to remote, etc.).

---

If anything in this document is unclear or you'd like the structure reorganized (for example a developer quickstart vs. an ops runbook), tell me how you'd like it structured and I'll update it.
