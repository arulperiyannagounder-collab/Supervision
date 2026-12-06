# AutoSight AI Improvement Backlog

Updated 2026-12-06. “Implemented” items were delivered in this audit; open items remain prioritized.

| ID | Current behaviour / expected behaviour / root cause | Improvement | Priority | Complexity | Risk | Validation | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Q-01 | Export prefix could traverse outside results; evaluator directly interpolated it. Exports must stay in results. | Validate prefix at API and evaluator boundaries. | High | Low | Low | API 422 and direct evaluator regression. | Implemented |
| Q-02 | Upload was read fully before the 10 MiB check. Bound app memory before decode. | Read at most 10 MiB + 1 byte; keep decode verification. | High | Low | Low | Oversize upload returns 413 before decode. | Implemented |
| Q-03 | Raw provider/parser exception text reached responses and saved records. Return actionable, sanitized errors. | Use exception class/status only; never echo paths or bodies. | Medium | Low | Low | Existing missing-image test plus API suite. | Implemented |
| Q-04 | Name tokens could make arbitrary IDs appear vision-capable. Only reviewed IDs should pass local checks. | Remove naming heuristic and distinguish config from service verification. | High | Low | Medium | Known/default ID passes; unreviewed vision-like ID fails. | Implemented |
| Q-05 | Default model's free endpoint is deprecated. Use current verified catalog configuration. | Select current NVIDIA multimodal model; annotate endpoint verification limits. | High | Low | Medium | Official catalog/API docs reviewed; unit allowlist test. Live call needs credentials. | Implemented; live call blocked |
| Q-06 | Static page imports put the entire UI in the initial bundle. Load route modules on navigation. | Lazy-load each route and expose a status fallback. | Medium | Low | Low | Production build and browser route smoke test. | Implemented; route smoke test blocked |
| Q-07 | Timeout/retry values accepted unsafe ranges. Fail early on invalid configuration. | Bound timeout to 1–300 seconds and retries to 0–5. | Medium | Low | Low | Four parameterized settings tests. | Implemented |
| Q-08 | Bad task JSON is silently skipped. Preserve tolerant loading but make corruption visible. | Add sanitized load diagnostics and a test with a malformed record. | Medium | Medium | Medium | Loader test and API response check. | Open |
| Q-09 | Three.js chunk is ~933 kB minified. Keep it out of initial app; split further only if Explorer metrics justify it. | Measure Explorer cold-load bytes and interaction latency. | Low | Medium | Medium | Browser network/performance trace. | Open |
| Q-10 | Six synchronous effect-state lint warnings. Refactor without changing loading/animation behavior. | Add component tests, then derive state or defer updates appropriately. | Low | Medium | Medium | Component interaction tests and lint. | Open |
| Q-11 | No browser E2E suite or responsive regression harness is in the workspace. | Add a small Playwright suite only after a runnable isolated server/test setup is agreed and available. | Medium | Medium | Medium | Exercise primary routes at desktop/tablet/mobile sizes. | Open |
| Q-12 | Python environment has a `gtts`/`click` version conflict outside declared requirements. | Use an isolated project environment and reconcile dependencies there. | Medium | Low | Low | `pip check` in project venv. | Open |
| Q-13 | No dependency vulnerability scanner results are available. | Add/execute an approved Python and npm vulnerability audit. | Medium | Low | Low | Scanner output with lockfile/dependency versions. | Open |
| Q-14 | Default model and local allowlist can age as the NVIDIA catalog changes. | Schedule periodic catalog review; confirm endpoint and image inference before demo. | High | Low | Medium | Live, credentialed smoke request with a generated image. | Open |

## Deferred by evidence or access

- Live NVIDIA integration and model response validation require a configured credential; no test response was fabricated.
- Browser route transitions/responsive viewports need a dedicated test session. Existing local services occupied the expected ports and were left running.
- No expensive caching, database, CI migration, architecture rewrite or new dependency was justified by collected evidence.
