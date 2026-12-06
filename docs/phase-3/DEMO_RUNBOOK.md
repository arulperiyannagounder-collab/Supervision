# AutoSight AI — Phase 3 Demo Runbook

## 1. Exact Backend Startup Command
From `D:\Projects\Innodata`:
```powershell
python -m uvicorn api.main:app --reload --port 8000
```

## 2. Exact Frontend Startup Command
From `D:\Projects\Innodata\frontend`:
```powershell
npm.cmd run dev
```

## 3. Local Application URL
- **React Application:** `http://127.0.0.1:5173`
- **Legacy Streamlit Fallback:** `python -m streamlit run app.py` (`http://localhost:8501`)

## 4. Local API Documentation URL
- **FastAPI Swagger UI:** `http://127.0.0.1:8000/docs`
- **Health Endpoint:** `http://127.0.0.1:8000/api/health`

## 5. Required Environment Variables
Set in `.env` (see `.env.example`, never committed to Git):
- `NVIDIA_API_KEY`: Your NVIDIA API Catalog / NIM key (optional for offline demo; required for live VLM inference).
- `NVIDIA_BASE_URL`: Defaults to `https://integrate.api.nvidia.com/v1`.
- `NVIDIA_MODEL`: Reviewed vision model ID (default: `nvidia/nemotron-3.5-super-vl-120b-a12b`). Local readiness does not confirm NVIDIA endpoint availability; verify connectivity and an actual image inference before presenting live results.
- `AUTOSIGHT_DATA_DIR`: Optional data directory override (default: `data`).

## 6. How to Generate a Synthetic Challenge
1. Navigate to **Task Factory** (`/factory`).
2. Choose **Task Count**, **Normal Ratio**, **Base Seed**, **Difficulty Levels**, and **Defect Categories**.
3. Click **Generate Challenge Batch**.
4. Tasks are generated on the FastAPI backend, saved as PNGs in `data/generated_images/` and JSON in `data/tasks/`, and validated automatically.

## 7. How to Inspect Ground Truth
1. In **Task Factory** (`/factory`) or **Engine 3D** (`/explorer`), select any generated task (e.g., `AUTO_0001`).
2. By default, ground truth is hidden.
3. Click **Authorized Ground Truth** (or **Inspect GT** in Explorer) to reveal the expected answer, component, quadrant, visual evidence, and bounding-box overlay.

## 8. How to Run an Evaluation
1. Navigate to **Benchmark Lab** (`/benchmark`).
2. Select tasks from the queue (or click **Select All**).
3. Choose **Live NVIDIA VLM** (when `NVIDIA_API_KEY` is configured) or **Offline Pipeline Validation**.
4. Click **Run on N Tasks** to execute evaluation and view detection, classification, component, and IoU localization results.

## 9. How to Explore the 3D Engine
1. Navigate to **Engine 3D** (`/explorer`).
2. Drag to orbit, scroll to zoom, and click **Reset Camera** to return to the default angle.
3. Click any 3D component (or use the component buttons) to inspect its metadata and normal/flagged/unknown state against the selected challenge task.

## 10. How to Export a Report
- **Benchmark JSON/CSV:** In **Benchmark Lab** (`/benchmark`) or **Reports & Docs** (`/reports`), click **Download JSON** or **Download CSV**.
- **Single Task JSON:** In **Task Factory** (`/factory`), click **JSON** on the selected task.
- **Real-Image Inspection Report:** In **AI Inspection** (`/inspect`), click **Download Report (.md)** after analysis completes.

## 11. What to Do If NVIDIA API Is Unavailable
- The application automatically operates in **Offline Validation Mode**.
- Synthetic scene generation, defect injection, independent ground truth, deterministic task validation, 3D Engine Explorer, and offline pipeline validation all remain 100% functional.
- Live VLM accuracy metrics are explicitly shown as unavailable rather than fabricated.

## 12. Known Limitations
- Generated synthetic scenes are programmatic 2D engine-bay illustrations for controlled VLM benchmarking, not photorealistic engine scans.
- Product A (`AI Inspection`) provides preliminary visual observations only and cannot diagnose internal mechanical faults.
- Live NVIDIA VLM inference requires a valid `NVIDIA_API_KEY` and a multimodal vision model; text-only models are rejected.
