# AirQualitySystem

Air Quality Prediction System — a small demo that predicts and visualizes Air Quality Index (AQI) using a mock model and a simple FastAPI backend.

## Project layout
- `backend/` — FastAPI app, database, utilities, and model code.
- `frontend/` — static UI (HTML/CSS/JS) that consumes the backend API.
- `data/` — sample/mock data used by the project.
- `requirements.txt` — Python dependencies.

## Quick start (local)

1. Create and activate a Python virtual environment:
```powershell
python -m venv .venv
.venv\\Scripts\\Activate.ps1
```

2. Install requirements:
```powershell
pip install -r requirements.txt
```

3. Start the backend (FastAPI / uvicorn):
```powershell
uvicorn backend.app:app --reload
```

4. Open the frontend:
- Option A (recommended): Serve `frontend/` with a static server (so fetch requests work). Example (Python):
```powershell
# from project root
python -m http.server 5500 --directory frontend
# then open http://127.0.0.1:5500 in your browser
```
- Option B: Open `frontend/index.html` directly in a browser (may run into CORS/file origin restrictions).

## Notes
- The frontend expects endpoints such as:
  - `GET /api/aqi_history`
  - `GET /api/pollutant_summary`
  Update backend routes if frontend fetch URLs change or include query params (e.g., `?region=...`).

- The project currently uses a mock model and an SQLite DB (`backend/airquality.db`). Do not commit large binary files (`.pkl`) or the DB if you prefer to keep them local.

## License
This repository is proposed to be released under the MIT License — see `LICENSE` file.
