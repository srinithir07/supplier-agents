# Gemma — AI Supplier Intelligence Dashboard

A supplier intelligence dashboard built with a FastAPI backend and a vanilla HTML/CSS/JavaScript frontend. The frontend is intentionally plain JavaScript and Vite-based, with no React, Bootstrap, Tailwind, Vue, Angular, or Material UI.

## Architecture

- `backend/` contains the FastAPI service, analytics pipeline, and Gemma agent integration.
- `frontend/` contains the Vite-powered vanilla JavaScript dashboard.
- The frontend proxies API requests to the backend at `http://127.0.0.1:8000`.

## Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI routes + CORS
│   │   ├── agent.py           # Gemma agent tool routing
│   │   ├── analytics.py       # ML analytics service
│   │   ├── data_loader.py     # CSV ingestion
│   │   ├── schemas.py         # Pydantic models
│   │   └── generate_data.py   # Synthetic data generator
│   ├── .env                   # API keys (not committed)
│   ├── requirements.txt
│   └── pyproject.toml
├── frontend/
│   ├── index.html
│   ├── src/
│   │   ├── main.jsx          # Vite entrypoint for vanilla JS
│   │   ├── app.js            # dashboard render + API client
│   │   └── style.css         # dashboard styling
│   ├── package.json
│   └── vite.config.js
├── data/                      # CSV datasets
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- A Google Gemini API key for the Gemma chat assistant if you want AI agent responses

### Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate      # Windows
# On macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5185`.

### One-Command Startup

From the repository root, install dependencies and run both frontend and backend together with a single command:

```powershell
npm run setup
npm run dev
```

If you already installed dependencies once, just run:

```powershell
npm run dev
```

## Frontend Notes

- The frontend is built in plain JavaScript.
- `frontend/src/main.jsx` initializes the app and loads styles.
- `frontend/src/app.js` renders the dashboard and calls backend APIs.
- `frontend/src/style.css` contains the enterprise dashboard styling.
- Vite proxies `/api` traffic to the backend at `http://127.0.0.1:8000`.

## Backend API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/dashboard` | Dashboard summary and KPI payload |
| `GET` | `/api/kpis` | KPI card values |
| `GET` | `/api/suppliers` | Supplier risk and performance summaries |
| `GET` | `/api/suppliers/{supplier_id}` | Supplier detail |
| `GET` | `/api/price-anomalies` | Detected price anomalies |
| `GET` | `/api/supplier-clusters` | Clustered supplier segments |
| `GET` | `/api/lead-time-prediction` | Lead time prediction by query params |
| `GET` | `/api/lead-time-all` | Lead times for all suppliers |
| `GET` | `/api/recommendations/{supplier_id}` | Supplier recommendations |
| `GET` | `/api/external-signals` | External market signal data |
| `GET` | `/api/market-signal-insights` | Aggregated market signal insights |
| `GET` | `/api/ml-insights` | ML analytics insights |
| `GET` | `/api/shap` | SHAP feature impact values |
| `POST` | `/api/chat` | Chat with Gemma agent |
| `POST` | `/api/agent/chat` | Tool-aware Gemma agent chat |

## Current Tech Stack

- Backend: Python, FastAPI, pandas, scikit-learn, numpy
- Frontend: Vite, vanilla JavaScript, HTML, CSS
- AI Agent: Google Gemini via Gemma

## Notes

- Old React-based source files have been removed.
- The current frontend directory contains only the vanilla dashboard implementation.
- Backend and frontend are connected through Vite proxy rules in `frontend/vite.config.js`.
