# AutoSight AI — Reproducibility Guide

## 1. Verified Runtime Versions
- **OS:** Windows (tested on Windows 11 / PowerShell 5.1)
- **Python:** `3.11.9` (`requirements.txt` specifies all backend & core dependencies)
- **Node.js:** `v22.23.4` (`frontend/package.json` + `frontend/package-lock.json`)

## 2. Clean Installation Steps
```powershell
# 1. Python dependencies
python -m pip install -r requirements.txt

# 2. Frontend dependencies
cd frontend
npm.cmd install
cd ..

# 3. Environment configuration (optional for offline mode; required for live NVIDIA VLM)
Copy-Item .env.example .env
```

## 3. Secrets & Path Portability
- `.env` is excluded in `.gitignore`; `.env.example` contains empty/placeholder values only.
- No `NVIDIA_API_KEY` or personal credentials exist in any tracked source file.
- All file paths resolve relative to `PROJECT_ROOT` (`config/settings.py`) or `AUTOSIGHT_DATA_DIR`.

## 4. Verification Commands
```powershell
# Run full Python test suite (33 tests)
python -m pytest -v

# Build React production bundle
cd frontend
npm.cmd run build
cd ..
```

## 5. Generated Output Locations
- Synthetic images: `data/generated_images/AUTO_*.png`
- Task packages: `data/tasks/AUTO_*.json`
- Benchmark exports: `data/results/benchmark_*.json` and `data/results/benchmark_*.csv`
- Phase 4 isolated evidence: `artifacts/phase-4/evidence_dataset/` and `artifacts/phase-4/screenshots/`
