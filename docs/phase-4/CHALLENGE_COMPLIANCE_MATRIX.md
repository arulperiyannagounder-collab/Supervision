# AutoSight AI — Challenge 02 Compliance Matrix

**Audit Date:** 2026-12-06  
**Workspace:** `D:\Projects\Innodata`

| Requirement | Official Source | Mandatory / Optional | Current Implementation | Evidence Location | Compliance Status | Remaining Action |
| --- | --- | --- | --- | --- | --- | --- |
| Synthetic Visual Task Factory (Product B) | Challenge 02 Prompt | Mandatory | Deterministic scene generator, 9 defect types, 7 question categories | `engine/scene_generator.py`, `engine/defect_injector.py`, `engine/question_generator.py` | VERIFIED | None |
| Independent Ground-Truth Engine (zero AI) | Challenge 02 Prompt | Mandatory | Derived strictly from `SceneMetadata` & `DefectMetadata` | `engine/ground_truth.py`, `tests/test_ground_truth.py` | VERIFIED | None |
| Deterministic Task Package Validation | Challenge 02 Prompt | Mandatory | Image, bounds, ID uniqueness, and normal/defective consistency checks | `engine/task_validator.py`, `tests/test_task_validation.py` | VERIFIED | None |
| NVIDIA VLM Integration (Vision-Capable Check) | Challenge 02 Prompt | Mandatory | OpenAI-compatible NIM client, vision allowlist/blocklist, base64 payloads | `engine/nvidia_client.py`, `tests/test_evaluator.py` | PARTIALLY VERIFIED | Configure `NVIDIA_API_KEY` to run live inference |
| Benchmark Evaluation & Strict IoU Metrics | Challenge 02 Prompt | Mandatory | Detection, classification, component ID, IoU >= 0.25, JSON/CSV export | `engine/metrics.py`, `engine/evaluator.py` | VERIFIED | Run live benchmark when `NVIDIA_API_KEY` is set |
| Automotive Inspection Assistant (Product A) | Challenge 02 Prompt | Mandatory | Upload image, server-side VLM call, mandatory disclaimer, `.md` export | `inspection/image_analyzer.py`, `frontend/src/pages/InspectionPage.tsx` | VERIFIED | None |
| Interactive Frontend & 3D Engine Explorer | Phase 2/3 Spec | Mandatory | React + Vite + Tailwind + Three.js + Motion + FastAPI gateway | `frontend/`, `api/main.py` | VERIFIED | None |
| Automated Test Suite | Challenge 02 Prompt | Mandatory | 33 Pytest tests + TypeScript/Vite build + Playwright E2E | `tests/`, `docs/phase-3/FINAL_VERIFICATION_REPORT.md` | VERIFIED | None |
| Harbor v0.25.x / Containerized Task Format | General Submission Note | Unconfirmed | Modular `VisualTask` schema & `TaskValidator` ready for adapter | `engine/schemas.py`, `engine/task_validator.py` | UNCLEAR | Confirm with organizers if Harbor applies to Challenge 02 |
| Cloning `pallets/click`, `colinhacks/zod`, `open-source-parsers/jsoncpp` & Baseline Commit | General Submission Note | Unconfirmed | Not present; those are software-engineering repo targets, not automotive vision | `N/A` | UNCLEAR | Confirm with organizers; likely belongs to another track |
| Public GitHub Repo, Demo Video, & PDF Deck | Challenge 02 Prompt | Mandatory (Submission) | Local codebase, demo script, and deck outline prepared | `docs/phase-4/` | PARTIALLY VERIFIED | Initialize GitHub repo, record video, export PDF deck |
