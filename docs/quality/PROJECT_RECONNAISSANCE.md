# AutoSight AI Project Reconnaissance

**Inspection date:** 2026-12-06  
**Workspace:** `D:\Projects\Innodata`

## Actual architecture

This is an existing mixed Python and React application, not a FastAPI-only or React-only project. It has two Python entry points: `app.py` starts the Streamlit dashboard, while `api/main.py` creates the FastAPI gateway consumed by the React/Vite interface. The benchmark engine is shared by both interfaces.

The main benchmark path is:

`SceneGenerator` → `DefectInjector` → `ImageRenderer` → `QuestionGenerator` → `GroundTruthEngine` → `TaskValidator` → `NvidiaVisionClient` → `AnswerNormalizer` → `metrics` / `BenchmarkEvaluator` → JSON and CSV exports.

Product A accepts a real engine-bay image through either dashboard, calls the same NVIDIA client when configured, and produces a structured preliminary observation and Markdown report. It explicitly disclaims mechanical diagnosis from imagery alone.

## Directory structure and technologies

- `api/`: FastAPI routes, request models, static image mount, CORS, file upload and benchmark endpoints.
- `config/`: Pydantic settings, `.env` loading and runtime data directories.
- `engine/`: Pydantic schemas; deterministic scene/fault generation; Pillow, NumPy and OpenCV rendering; independent ground truth and validation; NVIDIA OpenAI-compatible client; answer normalization, metrics, orchestration and exports.
- `inspection/`: real-image VLM analyzer and report generator.
- `dashboard/`, `app.py`: six-page Streamlit interface and presentation helpers.
- `frontend/`: React 19, TypeScript 7, Vite 8, Tailwind 4, React Router 7, Motion, Recharts and Three.js / React Three Fiber UI.
- `tests/`: pytest unit and API tests; seven `test_*.py` modules were present at inspection.
- `data/tasks/`, `data/generated_images/`, `data/results/`: 22 persisted tasks and PNGs, plus 12 existing benchmark JSON/CSV files. These are existing user data and were not altered during reconnaissance.
- `docs/`: architecture, methodology, demo and prior validation/phase reports.

## Existing functionality

- Deterministic synthetic scenes with nine component types and nine non-normal defect types plus normal controls.
- Counterfactual pair support in the factory and schemas.
- Seven question categories and three difficulty levels.
- Ground truth is computed from metadata independently of model predictions.
- Structural, image, bounding box and normal/fault metadata validation.
- NVIDIA image payload submission, model-readiness checks, bounded retry handling, and explicit offline validation mode.
- Detection, classification, component, localization and evidence scoring, plus JSON/CSV benchmark exports.
- Real-image upload and preliminary visual inspection in Streamlit and React/FastAPI.
- React routes for overview, dashboard, factory, explorer, inspection, benchmark and reports; 3D engine views have a 2D fallback component.

## Integration points and configuration

- NVIDIA NIM / API Catalog via the OpenAI Python SDK using `NVIDIA_API_KEY`, `NVIDIA_BASE_URL`, and `NVIDIA_MODEL`.
- React development server proxies `/api` and `/media` to FastAPI at port 8000; Vite runs on port 5173.
- Runtime data path is configurable through `AUTOSIGHT_DATA_DIR`; timeout and retry settings use `AUTOSIGHT_TIMEOUT_SECONDS` and `AUTOSIGHT_MAX_RETRIES`.
- Persistence is filesystem-based JSON, PNG, and CSV; no database, Docker, or CI configuration was found in the root inventory.

## Baseline and test coverage

- The initial unprivileged pytest run stalled in the Windows `TestClient` path while creating an asyncio socket pair. After the security and model changes, the full suite was rerun with local loopback access permitted and completed: **51 passed**. This is a final result, not a clean pre-change baseline. Existing docs contain historical pass counts that are not used as current results.
- An offline, read-only validation of persisted data found **22 tasks, 22 passed, 0 failed**. It changed in-memory task objects only.
- Frontend production build completed before and after route splitting. Before: main JS 870.04 kB (262.00 kB gzip), 3D chunk 932.68 kB. After: entry JS 377.79 kB (125.50 kB gzip); charts are split to a 414.61 kB chunk and 3D is deferred in a 932.77 kB chunk.
- Frontend lint completed both times with six `react(set-state-in-effect)` warnings across `DashboardPage`, `useHealth`, `AnimatedCounter`, `TaskFactoryPage`, `BenchmarkLabPage`, and `BenchmarkPage`.
- The app root loaded from the existing local Vite process in Chrome. Port 5173 and API port 8000 were already occupied, so those processes were not restarted or stopped. Browser route transitions, console/network inspection and responsive viewports could not be completed after the browser window became unavailable.
- No NVIDIA-related environment variable names were present. Live external inference is therefore blocked and no live model result was produced.

## Missing functionality and technical debt observed

- No Git repository is initialized in this workspace, so existing changes/history cannot be distinguished by Git; files and runtime data are preserved as found.
- No CI workflow or automated browser-test project is present in the discovered tree.
- The FastAPI upload handler reads the full request before enforcing its 10 MiB limit.
- Benchmark export prefix is accepted as an unrestricted string and is interpolated into output paths.
- Some API/NVIDIA error responses include exception text, which can disclose implementation or provider details.
- `load_all_tasks()` silently skips malformed persisted tasks, reducing visibility of data corruption.
- Two large frontend chunks raise first-load cost; there are six lint warnings.
- Model readiness uses a local allowlist; it does not prove live endpoint availability. The broad model-name heuristic has been removed, but the allowlist still needs periodic review.
- Filesystem ID allocation is based on the number of existing records, which can collide if IDs have gaps.

## Scope note

Reconnaissance has not changed application code. This report is based on the checked-out files and commands run in this workspace; prior reports under `docs/phase-*` are treated as historical evidence only.
