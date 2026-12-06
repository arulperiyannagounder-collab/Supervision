# AutoSight AI Final Readiness Report

**Date:** 2026-12-06  
**Workspace:** `D:\Projects\Innodata`

## 1. Architecture discovered

Shared Python benchmark engine with two backends/frontends: FastAPI + React/TypeScript/Vite and a legacy Streamlit dashboard. Synthetic generation, defect injection, independent ground truth, validation, NVIDIA inference, normalization, evaluation and export live in `engine/`. Product A real-image observation is in `inspection/`.

## 2. Existing functionality verified

- All 22 persisted tasks and their images validate: **22 passed, 0 failed** (read-only).
- Python unit/API/regression suite: **51 passed**.
- Frontend TypeScript production build succeeds; npm top-level dependencies resolve.
- The root page loaded in Chrome from an existing local dev server.
- Saved benchmark artifacts contain 8 historical `live_nvidia` records: 4 marked successful, 4 failed; 2 failed records contain HTTP 410. This audit did not reproduce or independently certify the historical responses.
- Unit/API tests cover deterministic generation, nine defect types, all seven ground-truth question categories, strict IoU, offline mode, task validation, upload validation, API task generation and JSON/CSV offline export.

## 3. Bugs discovered

- Unrestricted benchmark export prefix could escape the results folder.
- Upload handler read the complete file before checking its 10 MiB limit.
- Provider/task parsing exception detail was sent to users.
- Model names containing “vision” could pass local model readiness without verification.
- Default NVIDIA model's free endpoint is marked deprecated by NVIDIA.
- All React page routes were eagerly imported into the initial JS bundle.
- Timeout/retry values lacked bounds.

## 4. Bugs fixed

- Added API and evaluator export-prefix validation; export timestamps include microseconds.
- Bounded upload reads and technician notes; maintained Pillow image verification.
- Sanitized exception messages while retaining useful classes/status and a generic missing-image response.
- Removed model-name-only support inference; local readiness explicitly says endpoint availability is unverified.
- Updated default to the currently listed NVIDIA `nvidia/nemotron-3.5-super-vl-120b-a12b` model and documented the live credential requirement.
- Bounded timeout to 1–300 seconds and retries to 0–5.
- Lazy-loaded page modules and added an accessible route loading status.

## 5. Improvements implemented

- Initial JS entry reduced **56.6%** minified (870.04 → 377.79 kB) and **52.1%** gzip (262.00 → 125.50 kB).
- Added six parameterized timeout/retry regression cases and regressions for upload cap and export traversal.
- Updated Streamlit/React status copy to avoid claiming a provider connection from local configuration alone.

## 6. Files changed

See [IMPLEMENTATION_REPORT.md](IMPLEMENTATION_REPORT.md) for the complete list. No Git repository exists, so no Git diff or pre-existing uncommitted-change baseline was available. Existing data artifacts were preserved.

## 7. Tests executed

- `python -m pytest -q` — **PASS**, 51 passed in 5.91s (run with local loopback access permitted for TestClient).
- `npm run build` — **PASS**, TypeScript and Vite production build.
- `npm run lint` — completed with **six warnings**, no lint errors.
- `npm ls --depth=0` — **PASS**.
- `python -m pip check` — **FAIL**, unrelated global `gtts`/`click` conflict.
- Persisted dataset validation — **PASS**, 22/22 tasks.
- `python -m uvicorn api.main:app --help` — **PASS**; isolated server binding **BLOCKED**, port 8000 already used.
- Manual local root page — **PASS**; other route and responsive checks **BLOCKED** after the browser window became unavailable.

## 8. Tests passed

51 pytest cases; TypeScript/Vite production build; npm tree; read-only persisted-task validation; Uvicorn CLI availability.

## 9. Tests failed

No failures in the final Python suite. `pip check` fails due installed `gtts 2.5.4` requiring `click<8.2` while `click 8.5.1` is installed. Six non-failing frontend lint warnings remain. Vite warns about the large deferred 3D chunk.

## 10. Blocked validations

- Live NVIDIA endpoint and image inference: no NVIDIA API key environment variable is present.
- Full isolated backend/frontend runtime and browser route/responsive run: ports 8000/5173 belonged to pre-existing processes, which were left running; browser window selection was lost during route interaction.
- Dependency vulnerability scan: scanner/network access was not used.
- A clean, completed pre-change pytest baseline was unavailable: sandboxed TestClient blocked before app routes. Historical test counts in older docs are not treated as current evidence.

## 11. Security findings

- No NVIDIA/API-related environment variable names were present; no secret values were inspected or printed.
- Export traversal, unbounded application read and raw exception disclosure issues were fixed.
- Existing task-ID guard, CORS origin allowlist, file suffix allowlist and image verification were retained.
- Deployment still needs a reverse-proxy request-body limit because multipart parsing may spool a large body before endpoint-level bounded reads.

## 12. Performance findings

- Initial JS entry decreased by 56.6% minified and 52.1% gzip. Recharts and 3D modules load separately.
- 3D remains 932.77 kB minified (246.63 kB gzip) but is deferred to Engine Explorer. Further splitting should follow browser measurement.
- No real-model latency or backend concurrency benchmark was possible.

## 13. Remaining limitations

- NVIDIA endpoint availability, image payload behavior and model outputs are unverified without credentials.
- Six React lint warnings, a global Python dependency mismatch, no CI or browser E2E suite, and no automated vulnerability audit remain.
- Data loading still silently skips malformed task files.
- No claim is made that visual inspection diagnoses invisible/internal mechanical problems.

## 14. Deployment readiness

**NOT READY for production deployment.** The API/frontend builds and automated tests pass, but there is no deployment configuration or CI, dependency consistency is not clean in the active Python environment, security scanning was not run, and a live server start was blocked by an occupied port. Retest in an isolated environment before deployment.

## 15. Demonstration readiness

**READY for an offline demonstration, subject to starting the existing services in a controlled session.** Synthetic generation, validation, offline benchmark export, data integrity and frontend build are verified. **Live NVIDIA demonstration is BLOCKED** until a valid key and working endpoint/model are configured and an actual image inference is verified. Do not present offline validation as model accuracy.

## Before versus after

| Measure | Before | After |
| --- | ---: | ---: |
| Initial JS entry, minified | 870.04 kB | 377.79 kB |
| Initial JS entry, gzip | 262.00 kB | 125.50 kB |
| Production build | Pass with large main + 3D chunks | Pass; 3D chunk remains large and deferred |
| Automated Python evidence | No clean pre-change run completed | 51 passed |
| Persisted task validation | Not measured in this audit | 22/22 pass |
| NVIDIA live inference | Historical docs report credentials absent | Blocked; no key name present, no response fabricated |
