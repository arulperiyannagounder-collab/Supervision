# AutoSight AI — Phase 3 Execution Audit

**Audit Date:** 2026-12-06  
**Workspace:** `D:\Projects\Innodata`

> **Historical phase report.** Its environment and test counts describe a prior execution. Current results are recorded in [`docs/quality/REGRESSION_REPORT.md`](../quality/REGRESSION_REPORT.md).

## 1. Repository & Environment State
- **Git Status:** Not a Git repository (no `.git` directory present).
- **Python Environment:** Python 3.11.9 with FastAPI 0.162.7, Uvicorn 0.54.0, Pillow, OpenCV (`opencv-python-headless`), NumPy, Pandas, Pydantic, OpenAI SDK, Streamlit, and Pytest.
- **Node Environment:** Node.js v22.23.4 (`npm.cmd` used on Windows due to PowerShell `npm.ps1` execution policy).
- **NVIDIA Credentials:** `NVIDIA_API_KEY` is not set in the current environment; `.env` is not present (`.env.example` exists and `.gitignore` excludes `.env`).

## 2. Existing Implementation Inventory
- **Core Engine (`engine/`):** `schemas.py`, `component_library.py`, `scene_generator.py`, `defect_injector.py`, `image_renderer.py`, `question_generator.py`, `ground_truth.py`, `task_validator.py`, `nvidia_client.py`, `answer_normalizer.py`, `metrics.py`, `evaluator.py`, `factory.py`.
- **Product A (`inspection/`):** `image_analyzer.py`, `report_generator.py`.
- **FastAPI Gateway (`api/main.py`):** Exposes health, NVIDIA verification, task CRUD/generation/validation/export, `/api/inspect`, `/api/benchmark/run`, `/api/benchmark/results`, `/api/benchmark/export/{filename}`, and static `/media/images`.
- **React Frontend (`frontend/`):** 7 routed pages (`OverviewPage`, `DashboardPage`, `TaskFactoryPage`, `EngineExplorerPage`, `InspectionPage`, `BenchmarkLabPage`, `ReportsPage`) + lazy-loaded Three.js `EngineCanvas3D.tsx`.
- **Legacy Streamlit Fallback (`app.py`, `dashboard/`):** Intact and preserved.
- **Persisted Data (`data/`):** 12 generated PNGs, 12 validated JSON tasks (`AUTO_0001`–`AUTO_0012`), 2 offline benchmark export files (JSON + CSV).

## 3. Findings & Hardening Targets Identified
1. **Path Traversal Guard on `task_id` Routes:** `/api/tasks/{task_id}`, `/api/tasks/{task_id}/validate`, and `/api/tasks/{task_id}/export` should strictly validate `task_id` format (`^[A-Za-z0-9_-]+$`) before constructing file paths.
2. **Image Upload Size & Decode Validation:** `/api/inspect` lacks a maximum upload size limit (e.g., 10 MB) and server-side Pillow image verification (`Image.verify()`), and `InspectionPage.tsx` lacks client-side size validation and object URL cleanup.
3. **Global Reduced-Motion Support:** `App.tsx` should wrap routes in `<MotionConfig reducedMotion="user">` so OS reduced-motion preferences apply across all Motion transitions.
4. **Live Server & End-to-End Verification:** Need to boot both Uvicorn (`:8000`) and Vite (`:5173`) and verify live HTTP endpoints, static media serving, and full user journeys.
