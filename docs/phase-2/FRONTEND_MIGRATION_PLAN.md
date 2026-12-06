# AutoSight AI — Phase 2 Frontend Migration Plan

## 1. Workspace Audit Summary
- **Backend Engine (`engine/`, `inspection/`, `config/`)**: Fully functional Python 3.11 modules with deterministic scene generation, 9 controlled defect types, 7 question categories, independent ground truth, task validation, NVIDIA NIM VLM client, answer normalizer, and evaluation metrics.
- **Baseline Verification**: `python -m pytest -q` passes **32/32 tests** (30 core engine tests + 2 FastAPI API tests in `tests/test_api.py`). `data/tasks/` contains 12 validated tasks (`AUTO_0001`–`AUTO_0012`), and `data/results/` contains offline validation exports.
- **Streamlit Fallback**: `app.py` and `dashboard/*` remain intact as a regression reference.
- **FastAPI Gateway (`api/main.py`)**: Already wraps the existing engine modules and serves `/media/images` without duplicating business logic.
- **Frontend (`frontend/`)**: Vite + React 19 + TypeScript + Tailwind CSS v4 + Three.js (`@react-three/fiber`, `@react-three/drei`) + `motion` + `recharts` + `react-router-dom` + `lucide-react` installed. `AppShell`, `api/client.ts`, and `types/api.ts` are in place; pages and `App.tsx` routing need to be built.

## 2. Functionality to Preserve
1. Deterministic synthetic task generation and 6-point validation.
2. Independent metadata-only ground truth (hidden by default in explorer, toggleable in authorized view).
3. Strict IoU localization scoring and honest offline-vs-live separation (never faking model predictions or counting API failures as correct).
4. Product A real-image inspection with mandatory preliminary-observation disclaimer and Markdown report export.
5. JSON and CSV benchmark exports.

## 3. FastAPI Endpoints (Actual Codebase Mapping)
| Endpoint | Method | Purpose |
| --- | --- | --- |
| `/api/health` | `GET` | System readiness, NVIDIA status, task counts, latest benchmark summary |
| `/api/health/verify-nvidia` | `POST` | Live NVIDIA endpoint connectivity check |
| `/api/tasks` | `GET` | List tasks with optional `defect_type`, `difficulty`, `defect_present` filters |
| `/api/tasks/{task_id}` | `GET` | Retrieve single `VisualTask` |
| `/api/tasks/generate` | `POST` | Generate & validate a new batch via `VisualTaskFactory` |
| `/api/tasks/{task_id}/validate` | `POST` | Validate single task |
| `/api/tasks/validate-all` | `POST` | Validate all tasks |
| `/api/tasks/{task_id}/export` | `GET` | Download task JSON |
| `/api/inspect` | `POST` | Multipart upload for Product A `EngineImageAnalyzer` |
| `/api/benchmark/run` | `POST` | Run `BenchmarkEvaluator` (`live_nvidia` or `offline_validation`) |
| `/api/benchmark/results` | `GET` | List saved benchmark runs and latest details |
| `/api/benchmark/export/{filename}` | `GET` | Download saved JSON or CSV benchmark export |
| `/media/images/{filename}` | `GET` | Static serving of `data/generated_images/` |

## 4. Frontend Page Structure (`frontend/src/pages/`)
- `/` — **OverviewPage** (Landing / Command Center): Hero, connection status, quick benchmark overview, CTAs to Task Factory and Engine 3D Explorer.
- `/dashboard` — **DashboardPage**: Real backend KPIs, normal vs defective chart, defect distribution, and honest "Live model evaluation not yet available." state when only offline runs exist.
- `/factory` — **TaskFactoryPage**: Configure count, defect types, difficulties, normal ratio, seed; generate & validate via `/api/tasks/generate`; preview images, questions, and authorized ground-truth toggle.
- `/explorer` — **EngineExplorerPage**: Interactive lazy-loaded Three.js (`@react-three/fiber` + `@react-three/drei`) 3D procedural engine bay with camera orbit/zoom/reset, component selection, normal/flagged/unknown states, side metadata panel, WebGL fallback, **plus** 2D Challenge Explorer with SVG bounding-box overlay.
- `/inspect` — **InspectionPage**: Product A image upload, preview, live NVIDIA analysis, structured abnormalities/evidence/follow-up, mandatory disclaimer, and Markdown report download.
- `/benchmark` — **BenchmarkLabPage**: Select tasks, run evaluation (`live_nvidia` or `offline_validation`), inspect ground truth vs prediction, IoU, latency, API failure counts, and Recharts breakdowns by difficulty and defect type.
- `/reports` — **ReportsPage**: Export JSON/CSV runs, view benchmark history, validation summary, methodology, and model limitations.

## 5. Risks & Mitigations
- **PowerShell `npm.ps1` execution policy**: Use `npm.cmd` in Windows PowerShell scripts.
- **WebGL unavailability**: Wrap the Three.js `<Canvas>` in a React ErrorBoundary + WebGL support check with a clean 2D schematic fallback.
- **No `NVIDIA_API_KEY` in environment**: Keep all live-inference UI clearly labeled when offline and never fabricate scores.
