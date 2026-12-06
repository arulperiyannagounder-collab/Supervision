# AutoSight AI — Phase 4 Evidence Index

All screenshots below were captured from the live running application (`http://127.0.0.1:5173` + `http://127.0.0.1:8000`) using Playwright with headless Microsoft Edge (`1280x800`), and all dataset evidence files were generated deterministically in an isolated directory (`artifacts/phase-4/evidence_dataset/`).

## 1. Live Application Screenshots (`artifacts/phase-4/screenshots/`)
| Filename | What It Demonstrates | How It Was Generated | Real Execution? | Limitations |
| --- | --- | --- | --- | --- |
| `01_overview.png` | Landing hero, NVIDIA gateway status, real task/validation counters | Playwright visit to `/` | Yes | Shows Offline Mode because `NVIDIA_API_KEY` is unset |
| `02_task_factory.png` | Visual Task Factory controls, generated task queue, and PNG render | Playwright visit to `/factory` | Yes | None |
| `03_ground_truth_overlay.png` | Authorized Ground Truth toggle with SVG bounding-box overlay & metadata | Clicked `Authorized Ground Truth` on `/factory` | Yes | None |
| `04_benchmark_lab.png` | Benchmark Lab run controls, offline validation records, JSON/CSV export links | Playwright visit to `/benchmark` | Yes | Offline validation only without `NVIDIA_API_KEY` |
| `05_engine_explorer_3d.png` | Lazy-loaded Three.js 3D Engine Explorer + 2D challenge context | Playwright visit to `/explorer` | Yes | Simplified procedural 3D geometry |
| `06_inspection_assistant.png` | Product A upload UI and mandatory preliminary-observation disclaimer | Playwright visit to `/inspect` | Yes | Live image analysis requires `NVIDIA_API_KEY` |
| `07_command_dashboard.png` | Command Dashboard KPIs, Recharts defect/difficulty charts, honest offline notice | Playwright visit to `/dashboard` | Yes | Live model metrics not yet populated |
| `08_reports.png` | Reports & Documentation export history, methodology, and limitations | Playwright visit to `/reports` | Yes | None |

## 2. Synthetic Dataset Evidence (`artifacts/phase-4/evidence_dataset/`)
- `dataset_manifest.json`: Manifest of 12 seeded tasks (`base_seed=4242`).
- `dataset_statistics.json`: Normal/defective counts, defect category/type/difficulty/question distributions, `800x600` image dimensions.
- `validation_report.json`: `12/12` tasks passed deterministic schema, bounds, and image checks.
- `reproducibility_report.json`: Pixel-level SHA-256 and metadata comparison across `run_a` and `run_b_verify` (`all_runs_identical: true`).
- `task_summary.csv`: Tabular CSV summary of the evidence batch.
