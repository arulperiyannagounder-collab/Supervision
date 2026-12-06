# SuperVision (AutoSight AI Engine)
### AI-Powered Automotive Visual Fault Detection & Benchmarking Platform

> **"See the Fault. Verify the Intelligence."**

Built for **Innodata AI Hackathon — Challenge 02: Visual Task Factory**.

AutoSight AI combines two interconnected products:
1. **Product B (Primary Deliverable) — Synthetic Visual Task Factory**: Deterministically synthesizes automotive engine-bay scenes, injects controlled visual defects, generates multi-category visual reasoning questions, computes independent ground-truth answers from metadata (never using the evaluated AI), validates task packages, and benchmarks NVIDIA Vision-Language Models.
2. **Product A — Automotive Visual Inspection Assistant**: Allows users to upload real engine-bay photographs for preliminary NVIDIA VLM visual observations, structured evidence summaries, and follow-up recommendations with clear safety disclaimers.

---

## Quick Start

### 1. Prerequisites
- Python 3.11+
- Node.js 20+ (tested on v22.23.4) for the React + Vite frontend
- (Optional) NVIDIA API Catalog / NIM API key (`NVIDIA_API_KEY`) for live VLM inference. Offline generation, validation, and dashboard exploration work without API credentials.

### 2. Installation
```powershell
python -m pip install -r requirements.txt
```

### 3. Configuration
Copy `.env.example` to `.env` and set your NVIDIA credentials if running live inference:
```powershell
Copy-Item .env.example .env
```
Environment variables:
- `NVIDIA_API_KEY`: Your NVIDIA API key (never committed or logged).
- `NVIDIA_BASE_URL`: Defaults to `https://integrate.api.nvidia.com/v1`.
- `NVIDIA_MODEL`: Model ID from the reviewed vision allowlist (default: `nvidia/nemotron-3.5-super-vl-120b-a12b`). Model naming alone is not accepted as proof of image support; local readiness does not confirm endpoint availability.

### 4. Run Automated Tests
```powershell
python -m pytest -v
```

### 5. Launch the Application

**Option A — Premium React + FastAPI Platform (Recommended):**
Start the FastAPI backend gateway:
```powershell
python -m uvicorn api.main:app --reload --port 8000
```
In a second terminal, start the React + Vite frontend:
```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

**Option B — Legacy Streamlit Dashboard:**
```powershell
python -m streamlit run app.py
```

---

## Project Structure
- `api/` — FastAPI gateway (`api/main.py`)
- `frontend/` — React + TypeScript + Vite + Tailwind + Three.js + Motion UI
- `app.py` — Legacy Streamlit entrypoint
- `config/settings.py` — Environment & model configuration
- `engine/` — Synthetic scene generator, defect injector, Pillow/OpenCV renderer, question generator, independent ground-truth engine, validator, NVIDIA VLM client, answer normalizer, metrics, and evaluator
- `inspection/` — Product A real-image analyzer and Markdown report generator
- `dashboard/` — 6-page dark-mode Streamlit UI (legacy fallback)
- `tests/` — Automated Pytest suite
- `docs/` — Phase 1–4 architecture, methodology, runbooks, and evidence reports

## Hackathon Compliance Note
Harbor v0.25.x / designated source repository / baseline commit requirements referenced in general submission guidelines could not be confirmed from the empty local workspace. Rather than fabricating compliance, AutoSight AI isolates its task schema (`engine/schemas.py`) and deterministic validator (`engine/task_validator.py`) so a Harbor container adapter can be added cleanly if required.
