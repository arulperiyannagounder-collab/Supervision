# AutoSight AI Quality Audit

**Audit date:** 2026-12-06  
**Scope:** Existing Python benchmark engine, FastAPI gateway, Streamlit dashboard, React/Vite frontend, persisted dataset, configuration and tests.

## Findings

### Q-01 — Benchmark export path accepted user-controlled traversal

- **Current:** `export_prefix` was interpolated into JSON/CSV output paths without validation.
- **Expected:** Export files remain inside `data/results/` and caller-supplied names are bounded.
- **Root cause:** API schema and evaluator accepted arbitrary prefixes.
- **Priority:** High. **Complexity:** Low. **Risk:** Low.
- **Validation:** Pydantic rejects unsafe API prefixes; evaluator has a second guard and regression test verifies no outside file is created.
- **Status:** Fixed.

### Q-02 — Inspection uploaded body was fully read before the size check

- **Current:** Handler used `await file.read()` before enforcing the 10 MiB limit.
- **Expected:** Application memory use is bounded while rejecting oversized uploads.
- **Root cause:** Size validation followed an unbounded read.
- **Priority:** High. **Complexity:** Low. **Risk:** Low.
- **Validation:** Read is capped to limit + 1 byte; API regression test verifies 413 before image decoding.
- **Status:** Fixed. The multipart parser may still spool request bodies before endpoint code; deployment-level request limits should also be configured.

### Q-03 — Provider exception messages were returned to clients and persisted

- **Current:** Several NVIDIA/client errors included raw exception text, and task-load errors returned parser details.
- **Expected:** Useful status and error class without paths, provider payloads or sensitive implementation details.
- **Root cause:** Raw `str(exc)` was used in response messages.
- **Priority:** Medium. **Complexity:** Low. **Risk:** Low.
- **Validation:** Error strings are sanitized; missing-image regression still reports a useful generic message.
- **Status:** Fixed.

### Q-04 — Any model ID containing a vision-like token could be marked locally ready

- **Current:** A naming heuristic treated arbitrary identifiers containing “vision”, “vlm” and related tokens as image-capable.
- **Expected:** Model names alone do not establish image support; local readiness must be distinguished from live endpoint verification.
- **Root cause:** Token matching was used as a fallback beyond the reviewed allowlist.
- **Priority:** High. **Complexity:** Low. **Risk:** Medium because unreviewed custom IDs now require explicit allowlisting.
- **Validation:** Current default confirmed from NVIDIA model/API documentation; unreviewed vision-like IDs are rejected in tests. Persisted result artifacts contain eight historical `live_nvidia` rows (four marked successful, four failed), including two HTTP 410 failures for the old model. These records were not re-run or treated as current evidence. No live call was made in this audit.
- **Status:** Fixed for name-based false positives. Live connectivity remains blocked without credentials.

### Q-05 — Default NVIDIA model targeted a deprecated free endpoint

- **Current:** Default was `meta/llama-3.2-90b-vision-instruct`; NVIDIA marks its free endpoint deprecated, while partner endpoint remains available.
- **Expected:** Default points to a currently listed image-capable NVIDIA endpoint/model and usage docs identify the actual availability limitation.
- **Root cause:** Defaults and setup docs were not periodically checked against NVIDIA's live catalog.
- **Priority:** High. **Complexity:** Low. **Risk:** Medium; default model selection affects inference cost/latency and should be reviewed over time.
- **Validation:** NVIDIA lists `nvidia/nemotron-3.5-super-vl-120b-a12b` with Text/Image/Video input and an OpenAI-compatible chat-completions API; code allowlist test passes. Live inference was not possible.
- **Status:** Default and docs updated. Live model behavior is not claimed.

### Q-06 — First-load JS bundle was large because all page modules were static imports

- **Current:** Main JS was 870.04 kB minified (262.00 kB gzip); 3D was already split.
- **Expected:** Route-specific modules load when users navigate to the corresponding page.
- **Root cause:** All React route pages were imported eagerly by `App.tsx`.
- **Priority:** Medium. **Complexity:** Low. **Risk:** Low; requires route-load smoke checks.
- **Validation:** React pages now use lazy imports with an accessible loading status. Build passes; entry JS is 377.79 kB (125.50 kB gzip).
- **Status:** Implemented. Browser route transition validation blocked by existing server/window state.

### Q-07 — Runtime timeout and retry settings were not bounded

- **Current:** Environment could configure non-positive timeouts or excessive/negative retries.
- **Expected:** Safe supported ranges are validated at startup.
- **Root cause:** Settings accepted parsed integers without constraints.
- **Priority:** Medium. **Complexity:** Low. **Risk:** Low.
- **Validation:** Pydantic bounds plus four parameterized regression cases.
- **Status:** Fixed: timeout 1–300 seconds; retries 0–5.

### Q-08 — Persisted task loader silently skipped malformed JSON

- **Current:** Invalid task files are ignored without a visible warning or count.
- **Expected:** Corrupted records should be reported without exposing file contents.
- **Root cause:** Broad exception handler continues silently.
- **Priority:** Medium. **Complexity:** Medium. **Risk:** Medium because callers may rely on tolerant loading.
- **Validation:** Add a diagnostics/reporting test while preserving tolerant behavior.
- **Status:** Open.

### Q-09 — Large deferred 3D chunk remains

- **Current:** Engine 3D chunk is 932.77 kB minified (246.63 kB gzip), though it is not part of the initial route bundle.
- **Expected:** Keep 3D off the initial load; only split internals further if measured explorer load needs it.
- **Root cause:** Three.js, fiber and Drei dependencies are bundled for the explorer.
- **Priority:** Low. **Complexity:** Medium. **Risk:** Medium.
- **Validation:** Measure route-specific download and interaction performance before further changes.
- **Status:** Deferred; no evidence yet that additional splitting is worth the complexity.

### Q-10 — Six React lint warnings remain

- **Current:** Effects call state setters synchronously in `useHealth`, `AnimatedCounter`, `DashboardPage`, `BenchmarkPage`, `BenchmarkLabPage`, and `TaskFactoryPage`.
- **Expected:** Derive state during render or update only when synchronizing with external systems.
- **Root cause:** Existing hook/component state patterns.
- **Priority:** Low. **Complexity:** Medium. **Risk:** Medium because loading, animation and selection semantics can change.
- **Validation:** Add component-level tests before refactoring; no frontend test runner is configured.
- **Status:** Open.

## Security and dependency assessment

- No NVIDIA/API-related environment variable names were present. Secret values were not inspected or printed; `.env` was absent and `.env.example` contains an empty key placeholder.
- Task-ID format guards and upload image verification were already present. Export-prefix containment and bounded reads were added.
- CORS is limited to localhost origins. No Docker, CI, database or repository metadata exists in the workspace.
- `python -m pip check` fails on a global package mismatch: `gtts 2.5.4` requires `click<8.2`, while `click 8.5.1` is installed. `gtts` is not declared by this project.
- No vulnerability scanner was available/executed. No internet dependency audit was run.

## Performance and UX

- Route code splitting reduces initial JS minified size by 56.6% and initial gzip size by 52.1%.
- The build still emits a warning for the deferred Three.js chunk. Six lint warnings persist.
- Current data validation passed for all 22 persisted tasks and their images.
- Root page loaded in Chrome from a pre-existing local dev server. Other routes, responsive layouts, browser console and network failures were not rechecked.
