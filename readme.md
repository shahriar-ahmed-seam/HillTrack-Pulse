<div align="center">

<img src="frontend/public/favicon.svg" width="84" alt="HillTrack Pulse logo" />

# HillTrack Pulse

### AI-Powered, Offline-First Healthcare Surveillance for the Chittagong Hill Tracts

Detect disease outbreaks before they spread. Optimise medical logistics across mountains and lakes. Empower field volunteers with on-device AI — even with no internet.

<p>
  <img alt="React" src="https://img.shields.io/badge/React-18-149ECA?logo=react&logoColor=white" />
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-5.5-3178C6?logo=typescript&logoColor=white" />
  <img alt="Vite" src="https://img.shields.io/badge/Vite-5-646CFF?logo=vite&logoColor=white" />
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-0.109-009688?logo=fastapi&logoColor=white" />
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white" />
  <img alt="License" src="https://img.shields.io/badge/License-MIT-22c55e" />
</p>

[Live Demo](#-deployment) · [Quick Start](#-quick-start) · [Features](#-features) · [Architecture](#-architecture) · [API](#-api-reference)

</div>

---

## 🌄 Overview

Remote hill communities in Bangladesh face a deadly combination: no connectivity, difficult terrain, and disease outbreaks that spread undetected. **HillTrack Pulse** closes that gap with a single, deployable platform:

- **Offline-first data capture** — volunteers record patient data with zero connectivity; it syncs automatically when a signal returns.
- **AI outbreak detection** — a DBSCAN clustering engine continuously surfaces statistically significant disease hotspots on a live map.
- **Smart medical logistics** — multi-modal route planning (road → boat → hill trek) routes the nearest available medical team to a cluster.
- **On-device + cloud AI** — an AI medical consultant runs on a **local Ollama (`gemma3:4b`)** model for privacy and offline resilience, with **Google Gemini** as a cloud fallback.

> Built for the Future Builders 2025 hackathon and re-engineered into a production-grade, deployable product.

---

## ✨ Features

### 🗺️ Admin Command Center
- **Live geospatial map** of every patient (Leaflet) with pulsing biohazard markers for active clusters.
- **One-click AI analysis** — runs DBSCAN, turns outbreak zones red, and surfaces a mission lifecycle (idle → dispatched → resolved).
- **Logistics graph** — animated multi-modal route visualisation with per-leg distances (React Flow).
- **Live field feed** — auto-refreshing stream of incoming volunteer reports.
- **Trend analytics** — 7-day disease trajectory charts (Recharts).
- **PDF reports** — AI-authored epidemiological briefings, generated server-side (ReportLab).

### 🩺 Volunteer Field Portal
- **Offline mode** with a local queue and batch sync; survives refresh via `localStorage`.
- **OCR prescription scanner** — extract medication text from photos on-device (Tesseract.js).
- **AI medical assistant** — flag patients for an AI consult grounded in their clinical context.
- **Emergency contacts** — location-aware directory of UNOs, hospitals, boat ambulances and hotlines.
- **Credentials & leaderboard** — gamified volunteer engagement.

### 🤖 AI Engine
- **DBSCAN** spatial clustering (configurable ε ≈ 500 m, min-samples = 3).
- **Pluggable LLM layer**: `auto` → local Ollama if reachable → Gemini → deterministic fallback. Never crashes, always responds.

---

## 🧱 Architecture

```
┌──────────────────────────┐         ┌────────────────────────────┐
│   Frontend (Vercel)      │  HTTPS  │   Backend API (Render)     │
│  React + TS + Vite       │ ───────▶│   FastAPI (Python)         │
│  Tailwind · Leaflet      │         │                            │
│  Recharts · React Flow   │         │  • DBSCAN clustering       │
│                          │         │  • PDF reports (ReportLab) │
│  lib/api.ts ──┐          │         │  • AI provider layer ──────┼──▶ Ollama (gemma3:4b, local)
│   mock mode ◀─┘ (standalone)       │                            ├──▶ Google Gemini (cloud)
└──────────────────────────┘         └────────────────────────────┘
```

**Standalone demo mode:** if no `VITE_API_URL` is configured, the frontend serves realistic in-browser mock data — so the Vercel deployment is fully demonstrable with no backend running.

```
.
├── backend/                 # FastAPI service
│   ├── main.py              # App + routes
│   ├── config.py            # Env-driven settings (no secrets in code)
│   ├── ai_providers.py      # Ollama + Gemini abstraction
│   ├── clustering.py        # DBSCAN outbreak detection
│   ├── data_engine.py       # Synthetic field data
│   ├── reports.py           # PDF report generation
│   ├── requirements.txt
│   └── .env.example
├── frontend/                # React + Vite app
│   ├── src/
│   │   ├── lib/api.ts       # Centralised API client + mock fallback
│   │   ├── lib/mockData.ts  # In-browser demo dataset
│   │   ├── components/      # Map, charts, feed, OCR, logistics
│   │   ├── context/         # Auth provider
│   │   └── pages/           # Login, Admin, Volunteer, Assistant, Contacts
│   ├── vercel.json
│   └── .env.example
├── render.yaml              # One-click backend deploy blueprint
└── LICENSE
```

---

## 🛠️ Tech Stack

| Layer | Technologies |
| --- | --- |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, React Router |
| Visualisation | Leaflet, React Flow, Recharts |
| On-device | Tesseract.js (OCR) |
| Backend | FastAPI, Uvicorn, NumPy, scikit-learn (DBSCAN), ReportLab |
| AI | Ollama (`gemma3:4b`), Google Gemini |
| Deploy | Vercel (frontend), Render (backend) |

---

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.10+
- *(Optional)* [Ollama](https://ollama.com) with `gemma3:4b` for local AI: `ollama pull gemma3:4b`

### 1 · Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # macOS/Linux: cp .env.example .env
uvicorn main:app --reload       # → http://localhost:8000  (docs: /docs)
```

### 2 · Frontend
```bash
cd frontend
npm install
copy .env.example .env.local    # set VITE_API_URL=http://localhost:8000
npm run dev                     # → http://localhost:5173
```

> No backend handy? Leave `VITE_API_URL` empty and the app runs in standalone demo mode with mock data.

### Demo credentials
| Role | Login |
| --- | --- |
| Admin | email `admin` · password `admin` |
| Volunteer | any Volunteer ID + Location Code |

---

## 🔑 Configuration

### Backend (`backend/.env`)
| Variable | Default | Description |
| --- | --- | --- |
| `AI_PROVIDER` | `auto` | `auto` \| `ollama` \| `gemini` \| `none` |
| `GEMINI_API_KEY` | — | Required for the Gemini provider |
| `GEMINI_MODEL` | `gemini-2.0-flash` | Gemini model id |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Local Ollama server |
| `OLLAMA_MODEL` | `gemma3:4b` | Local model id |
| `CORS_ORIGINS` | `*` | Comma-separated allowed origins |
| `DBSCAN_EPS` / `DBSCAN_MIN_SAMPLES` | `0.005` / `3` | Outbreak sensitivity |

### Frontend (`frontend/.env.local`)
| Variable | Description |
| --- | --- |
| `VITE_API_URL` | Backend base URL. Empty = standalone mock mode. |
| `VITE_USE_MOCKS` | `true` to force mock mode even with a backend URL. |

> 🔒 Secrets live only in environment variables and are never committed. Rotate any key that has ever been shared in plain text.

---

## ☁️ Deployment

### Frontend → Vercel
1. Import the repo in Vercel and set **Root Directory** to `frontend`.
2. Add env var `VITE_API_URL` = your Render backend URL (or leave empty for demo mode).
3. Deploy. `vercel.json` configures the Vite build and SPA routing.

### Backend → Render
1. New → **Blueprint** → select this repo (it reads `render.yaml`).
2. Set `GEMINI_API_KEY` and `CORS_ORIGINS` (your Vercel URL) in the dashboard.
3. Deploy. Health check: `/health`.

> Cloud deployments use **Gemini** for AI (Ollama is for local/edge use). Point `CORS_ORIGINS` at your Vercel domain in production.

---

## 📡 API Reference

Base URL: `http://localhost:8000` · Interactive docs at `/docs`.

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` | Service status |
| `GET` | `/health` | Health, environment & active AI provider |
| `GET` | `/api/data` | All patient records |
| `POST` | `/api/analyze` | Run DBSCAN outbreak detection |
| `POST` | `/api/sync` | Sync volunteer offline queue |
| `GET` | `/api/recent-reports` | Live field feed |
| `POST` | `/api/chat` | AI medical consultation |
| `GET` | `/api/generate-report` | Download AI PDF report |

<details>
<summary>Example — sync volunteer data</summary>

```bash
curl -X POST http://localhost:8000/api/sync \
  -H "Content-Type: application/json" \
  -d '[{"patientName":"John Doe","age":"34","symptoms":"Fever, Headache","location":"Rangamati","lat":22.6533,"lng":92.1789,"volunteerId":"VOL-001"}]'
```
</details>

---

## 👥 Team — NSU_BUET_AIUB

| Name | Institution |
| --- | --- |
| Shahriar Ahmed Seam | BUET |
| Shakil Ahmed | NSU |
| Khaled Saifullah | AIUB |

---

## 📄 License

Released under the [MIT License](LICENSE).

<div align="center">

**HillTrack Pulse** — Healthcare where it matters most. 🏔️

</div>
