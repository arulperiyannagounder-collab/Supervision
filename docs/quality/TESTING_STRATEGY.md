# AutoSight AI Testing Strategy

**Updated:** 2026-12-06

## Current automated commands

Run from the workspace root unless noted.

| Command | Purpose | Current result |
| --- | --- | --- |
| `python -m pytest -q` | Python unit, integration, API and security regressions | **PASS** — 51 passed in 5.91s; on Windows, FastAPI `TestClient` needed local loopback access permitted for its asyncio socket pair. |
| `npm run build` (`frontend/`) | TypeScript project build and Vite production bundle | **PASS** — Vite 8.4.1; still warns about the deferred Three.js chunk over 500 kB. |
| `npm run lint` (`frontend/`) | Oxlint static checks | **PASS WITH WARNINGS** — six `react(set-state-in-effect)` warnings. |
| `npm ls --depth=0` (`frontend/`) | Installed frontend dependency tree | **PASS** — declared top-level dependencies resolve. |
| `python -m pip check` | Installed Python package consistency | **FAIL** — global `gtts 2.5.4` requires `click<8.2`; installed `click` is 8.5.1. `gtts` is not in this project's `requirements.txt`. |

## Test coverage present

- Deterministic scene generation and component bounds.
- All nine injected non-normal defect types and normal controls.
- Independent ground truth across all seven question categories.
- Task validation for generated data, missing images, duplicate IDs and out-of-bounds annotations.
- Answer normalization, text-only/unreviewed model rejection, IoU scoring, offline evaluation and missing image handling.
- FastAPI health/task generation/task retrieval/validation, offline benchmark export, valid-image upload without credentials, corrupt uploads and path guard behavior.
- Added regressions for bounded upload reads, unsafe export prefixes, export-directory containment and bounded timeout/retry settings.

## Validation still needed

- No Playwright or other browser E2E project was found. Historical browser reports are not treated as current results.
- Re-run desktop, tablet and mobile route transitions and overflow checks in an isolated dev session. The existing local Vite/API ports were already occupied during this run, and their processes were left untouched.
- With authorized credentials and a configured endpoint, test a real image request, actual model accessibility, timeout, rate-limit, malformed model response and partial benchmark failure. No test may substitute synthetic live output.
- Add explicit cases for unsupported upload format, empty upload, zero-task benchmark, duplicate benchmark selection, malformed persisted task visibility, and model response with empty content.
- Install a trusted dependency-audit tool and run an online vulnerability audit when network access is authorized; `pip check` is not a vulnerability scanner.

## Test rules

- Keep live NVIDIA calls out of ordinary automated tests. Mock only the transport boundary in clearly identified unit tests.
- Preserve generated datasets during tests; use `tmp_path` for all files that tests create.
- Assert offline validation always has `success=false`, no prediction fields, and `overall_correct=false`.
- Verify export path containment and unique filenames without relying on wall-clock second granularity.
