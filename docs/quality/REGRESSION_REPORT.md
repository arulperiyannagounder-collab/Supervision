# AutoSight AI Regression Report

**Date:** 2026-12-06

## Python suite

- **Command:** `python -m pytest -q`
- **Result:** **PASS — 51 passed, 0 failed** in 5.91s.
- This run included the two new API/export regression tests and four parameter cases for settings constraints. It was run with loopback access permitted because FastAPI `TestClient` stalled in the sandbox's Windows asyncio socket-pair initialization.
- A first non-API subset yielded 30 passes and one failure caused by an intentionally sanitized missing-image message changing an existing test assertion. The message was corrected to remain useful without exposing a path; the final full suite passes.

## Frontend

- **Production build:** **PASS** — `tsc -b && vite build` completed. Vite still warns about the 932.77 kB minified deferred Three.js chunk.
- **Lint:** **PASS WITH WARNINGS** — six `react(set-state-in-effect)` warnings remain; no lint errors were reported.
- **Installed dependencies:** **PASS** — `npm ls --depth=0` resolved all declared top-level dependencies.
- **Bundle comparison:** initial entry 870.04 kB / 262.00 kB gzip before route splitting; final entry 377.79 kB / 125.50 kB gzip.

## Data and API

- **Persisted task validation:** **PASS — 22/22 tasks**, run read-only; no files were rewritten.
- **API integration tests:** included in the passing 51-test suite, including generation, health, offline benchmark export, valid image without credentials, corrupt upload, path guards and oversized upload.
- **App root:** loaded from the already running local frontend in Chrome. Other routes and responsive breakpoints were not verified because the current browser window became unavailable. Existing server processes on ports 5173 and 8000 were not modified or stopped.
- **Backend startup:** **BLOCKED** as an isolated live-server check; Uvicorn reported port 8000 already in use. The app imports and serves under `TestClient`, and the Uvicorn CLI help command succeeds.

## Environment and external dependencies

- **Python dependency consistency:** **FAIL** — installed `gtts 2.5.4` requires `click<8.2`; installed `click` is 8.5.1. `gtts` is not a project dependency in `requirements.txt`.
- **Live NVIDIA inference:** **BLOCKED** — no NVIDIA-related environment variable names were present. No credential values were inspected and no response was simulated.
- **Security vulnerability scan:** **BLOCKED / NOT RUN** — no scanner was configured; `pip check` only checks dependency consistency.
