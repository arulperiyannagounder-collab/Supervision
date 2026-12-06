# AutoSight AI — Phase 2 Regression & Verification Report

## 1. Backend & Engine Regression (`pytest`)
- **Command:** `python -m pytest -v`
- **Executed:** 32 tests (30 Phase 1 engine tests + 2 Phase 2 FastAPI API tests)
- **Passed:** 32
- **Failed:** 0
- **Duration:** 2.28s

## 2. Frontend TypeScript & Vite Production Build
- **Command:** `npm.cmd run build` (in `frontend/`)
- **TypeScript (`tsc -b`):** Passed with 0 errors
- **Vite (`vite build`):** Passed in 387ms; `EngineCanvas3D` lazy-loaded in a separate chunk (`EngineCanvas3D-*.js`)
- **Linter (`npm.cmd run lint`):** Exited with code 0

## 3. Preserved Functionality
- Existing Streamlit dashboard (`app.py`, `dashboard/*`) remains intact and functional.
- Existing 12 synthetic tasks (`data/tasks/AUTO_0001.json`–`AUTO_0012.json`) and offline benchmark exports (`data/results/`) preserved.
- No fake live model metrics or unverified Higgsfield media fabricated.

## 4. Known Limitations
- **Live NVIDIA VLM Inference:** `NVIDIA_API_KEY` is not configured in the current environment; live evaluation and real-image inspection return an explicit offline/unavailable notice until configured.
- **Higgsfield Assets:** No external Higgsfield assets were supplied in the workspace; the hero uses a clean CSS/radial engineering composition so all functionality works offline.
- **3D Engine Explorer:** Uses simplified procedural Three.js geometry for component and defect mapping, with a WebGL ErrorBoundary fallback.
