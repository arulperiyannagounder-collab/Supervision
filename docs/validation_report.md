# AutoSight AI — Validation Report

> **Historical snapshot:** This report records an earlier run and is not current verification. The current tests, build, lint, data, and blocker results are in [`docs/quality/REGRESSION_REPORT.md`](quality/REGRESSION_REPORT.md) and [`docs/quality/FINAL_READINESS_REPORT.md`](quality/FINAL_READINESS_REPORT.md).

## 1. Automated Test Execution (`pytest`)
- **Command:** `python -m pytest -v`
- **Executed:** 30 tests across 6 test modules
- **Passed:** 30
- **Failed:** 0
- **Duration:** 15.90s

### Test Coverage Summary
| Test Module | Count | Status | Scope Verified |
| --- | --- | --- | --- |
| `tests/test_scene_generation.py` | 3 | Passed | Seed reproducibility, cross-seed visual diversity, all 9 component types & bounds |
| `tests/test_defect_injection.py` | 10 | Passed | All 9 defect types + normal (`none`) control, metadata & bbox validity |
| `tests/test_ground_truth.py` | 8 | Passed | Independent ground-truth calculation for all 7 question categories + normal scene |
| `tests/test_task_validation.py` | 3 | Passed | Batch generation validation, missing image detection, duplicate IDs, out-of-bounds bbox |
| `tests/test_answer_normalization.py` | 2 | Passed | Defect/component/quadrant/bbox extraction & normal response parsing |
| `tests/test_evaluator.py` | 4 | Passed | Strict IoU localization (no vague-text pass), text-only model rejection, offline mode, missing image handling |

## 2. End-to-End Pipeline Smoke Check
- **Generated Tasks:** 12 synthetic engine-bay challenges (`AUTO_0001` – `AUTO_0012`)
- **Task Validation Passed:** 12 / 12
- **Offline Evaluation & Export:** Verified JSON and CSV export to `data/results/` (`benchmark_offline_20261206_130858.json`, `benchmark_offline_20261206_130858.csv`)
- **Streamlit App Import:** `app.py` imported cleanly with exit code 0

## 3. Known Limitations & Compliance Notes
- **Live NVIDIA VLM Inference:** `NVIDIA_API_KEY` is not set in the current environment. Live NVIDIA model accuracy scores were not measured and are not fabricated; the system runs in **Offline Pipeline Validation** mode until credentials are provided in `.env`.
- **Harbor v0.25.x / Designated Repository Compliance:** No Harbor specification or baseline commit was present in the initial empty workspace, so applicability to Challenge 02 could not be confirmed. The task schema (`engine/schemas.py`) and validator (`engine/task_validator.py`) are modularized so a Harbor adapter can be added without refactoring the core generator.
- **Synthetic Scope:** Generated scenes are programmatic 2D automotive engine-bay illustrations for controlled VLM benchmarking, not photorealistic engine scans or confirmed mechanical diagnostics.
