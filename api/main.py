"""FastAPI backend gateway for AutoSight AI."""

from __future__ import annotations

import io
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from PIL import Image
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from config.settings import get_settings
from engine.evaluator import BenchmarkEvaluator
from engine.factory import VisualTaskFactory
from engine.metrics import aggregate_metrics
from engine.nvidia_client import NvidiaVisionClient
from engine.schemas import (
    CounterfactualPair,
    DefectType,
    DifficultyLevel,
    EvaluationMode,
    EvaluationResult,
    QuestionCategory,
    VisualTask,
)
from engine.task_validator import TaskValidator
from inspection.image_analyzer import EngineImageAnalyzer, InspectionObservation
from inspection.report_generator import generate_markdown_report


MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB


def _safe_task_id(task_id: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", task_id):
        raise HTTPException(status_code=400, detail="Invalid task_id format.")
    return task_id


class GenerateTasksRequest(BaseModel):
    count: int = Field(default=6, ge=1, le=50)
    defect_types: Optional[List[DefectType]] = None
    difficulties: Optional[List[DifficultyLevel]] = None
    normal_ratio: float = Field(default=0.25, ge=0.0, le=1.0)
    base_seed: int = Field(default=1000, ge=0)
    question_category: Optional[QuestionCategory] = None


class BenchmarkRunRequest(BaseModel):
    task_ids: Optional[List[str]] = None
    mode: Optional[EvaluationMode] = None
    export_prefix: str = Field(
        default="benchmark",
        min_length=1,
        max_length=64,
        pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]*$",
    )


class GeneratePairsRequest(BaseModel):
    pair_count: int = Field(default=3, ge=1, le=25)
    defect_types: Optional[List[DefectType]] = None
    difficulties: Optional[List[DifficultyLevel]] = None
    base_seed: int = Field(default=1000, ge=0)
    question_category: Optional[QuestionCategory] = None


class InspectionApiResponse(BaseModel):
    observation: InspectionObservation
    markdown_report: str
    image_name: str


def create_app() -> FastAPI:
    settings = get_settings()
    settings.ensure_directories()

    app = FastAPI(
        title="SuperVision API",
        description="Visual Task Factory, NVIDIA VLM Gateway, and Automotive Inspection API",
        version="2.0.0",
    )

    env_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=env_origins
        or [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:4173",
            "http://127.0.0.1:4173",
            "http://localhost:3000",
        ],
        allow_origin_regex=r"^https://.*$|^http://(localhost|127\.0\.0\.1)(:\d+)?$",
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.mount(
        "/media/images",
        StaticFiles(directory=str(settings.generated_images_dir)),
        name="generated_images",
    )

    @app.get("/api/health")
    def get_health() -> Dict[str, Any]:
        s = get_settings()
        client = NvidiaVisionClient(s)
        ready, readiness_msg = client.check_readiness()
        factory = VisualTaskFactory(s)
        tasks = factory.load_all_tasks()
        validated_count = sum(1 for t in tasks if t.validation_status == "passed")
        result_files = sorted(s.results_dir.glob("*.json"), reverse=True)

        latest_summary = None
        if result_files:
            try:
                latest_payload = json.loads(result_files[0].read_text(encoding="utf-8"))
                latest_summary = latest_payload.get("summary")
            except Exception:
                latest_summary = None

        return {
            "status": "ok",
            "nvidia_configured": s.has_nvidia_credentials,
            "nvidia_ready": ready,
            "nvidia_status_message": readiness_msg,
            "nvidia_model": s.nvidia_model,
            "nvidia_base_url": s.nvidia_base_url,
            "total_tasks": len(tasks),
            "validated_tasks": validated_count,
            "saved_benchmark_runs": len(result_files),
            "latest_benchmark_summary": latest_summary,
        }

    @app.post("/api/health/verify-nvidia")
    def verify_nvidia_connection() -> Dict[str, Any]:
        s = get_settings()
        client = NvidiaVisionClient(s)
        ok, msg = client.verify_connection()
        return {
            "connected": ok,
            "message": msg,
            "model": s.nvidia_model,
        }

    @app.get("/api/tasks")
    def list_tasks(
        defect_type: Optional[DefectType] = None,
        difficulty: Optional[DifficultyLevel] = None,
        defect_present: Optional[bool] = None,
    ) -> Dict[str, Any]:
        s = get_settings()
        factory = VisualTaskFactory(s)
        tasks = factory.load_all_tasks()
        if defect_type is not None:
            tasks = [t for t in tasks if t.defect_type == defect_type]
        if difficulty is not None:
            tasks = [t for t in tasks if t.difficulty == difficulty]
        if defect_present is not None:
            tasks = [t for t in tasks if t.defect_present == defect_present]
        return {
            "count": len(tasks),
            "tasks": [t.model_dump() for t in tasks],
        }

    @app.get("/api/tasks/{task_id}")
    def get_task(task_id: str) -> Dict[str, Any]:
        s = get_settings()
        safe_id = _safe_task_id(task_id)
        task_path = s.tasks_dir / f"{safe_id}.json"
        if not task_path.exists():
            raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found.")
        try:
            task = VisualTask.model_validate_json(task_path.read_text(encoding="utf-8"))
        except Exception:
            raise HTTPException(status_code=500, detail="Failed to load the requested task.")
        return task.model_dump()

    @app.post("/api/tasks/generate")
    def generate_tasks(req: GenerateTasksRequest) -> Dict[str, Any]:
        s = get_settings()
        factory = VisualTaskFactory(s)
        tasks = factory.generate_batch(
            count=req.count,
            defect_types=req.defect_types,
            difficulties=req.difficulties,
            normal_ratio=req.normal_ratio,
            base_seed=req.base_seed,
            question_category=req.question_category,
        )
        return {
            "generated_count": len(tasks),
            "tasks": [t.model_dump() for t in tasks],
        }

    @app.get("/api/pairs")
    def list_pairs() -> Dict[str, Any]:
        s = get_settings()
        factory = VisualTaskFactory(s)
        pairs = factory.load_all_pairs()
        return {
            "count": len(pairs),
            "pairs": [p.model_dump() for p in pairs],
        }

    @app.post("/api/pairs/generate")
    def generate_pairs(req: GeneratePairsRequest) -> Dict[str, Any]:
        s = get_settings()
        factory = VisualTaskFactory(s)
        pairs = factory.generate_counterfactual_pairs(
            pair_count=req.pair_count,
            defect_types=req.defect_types,
            difficulties=req.difficulties,
            base_seed=req.base_seed,
            question_category=req.question_category,
        )
        validator = TaskValidator()
        validations = [
            validator.validate_counterfactual_pair(p, s.data_dir).model_dump()
            for p in pairs
        ]
        return {
            "generated_pairs": len(pairs),
            "pairs": [p.model_dump() for p in pairs],
            "validations": validations,
        }

    @app.post("/api/pairs/{pair_id}/validate")
    def validate_pair(pair_id: str) -> Dict[str, Any]:
        s = get_settings()
        safe_id = _safe_task_id(pair_id)
        pair_path = s.pairs_dir / f"{safe_id}.json"
        if not pair_path.exists():
            raise HTTPException(status_code=404, detail=f"Pair '{pair_id}' not found.")
        pair = CounterfactualPair.model_validate_json(pair_path.read_text(encoding="utf-8"))
        validator = TaskValidator()
        result = validator.validate_counterfactual_pair(pair, s.data_dir)
        return result.model_dump()

    @app.post("/api/tasks/{task_id}/validate")
    def validate_single_task(task_id: str) -> Dict[str, Any]:
        s = get_settings()
        safe_id = _safe_task_id(task_id)
        task_path = s.tasks_dir / f"{safe_id}.json"
        if not task_path.exists():
            raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found.")
        task = VisualTask.model_validate_json(task_path.read_text(encoding="utf-8"))
        validator = TaskValidator()
        ok, errs = validator.validate_task(task, s.data_dir)
        task_path.write_text(task.model_dump_json(indent=2), encoding="utf-8")
        return {
            "task_id": task.task_id,
            "valid": ok,
            "errors": errs,
            "validation_status": task.validation_status,
        }

    @app.post("/api/tasks/validate-all")
    def validate_all_tasks() -> Dict[str, Any]:
        s = get_settings()
        factory = VisualTaskFactory(s)
        tasks = factory.load_all_tasks()
        validator = TaskValidator()
        summary = validator.validate_batch(tasks, s.data_dir)
        for t in tasks:
            task_path = s.tasks_dir / f"{t.task_id}.json"
            task_path.write_text(t.model_dump_json(indent=2), encoding="utf-8")
        return summary

    @app.get("/api/tasks/{task_id}/export")
    def export_task(task_id: str) -> JSONResponse:
        s = get_settings()
        safe_id = _safe_task_id(task_id)
        task_path = s.tasks_dir / f"{safe_id}.json"
        if not task_path.exists():
            raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found.")
        content = json.loads(task_path.read_text(encoding="utf-8"))
        return JSONResponse(
            content=content,
            headers={"Content-Disposition": f'attachment; filename="{task_id}.json"'},
        )

    @app.post("/api/inspect", response_model=InspectionApiResponse)
    async def inspect_image(
        file: UploadFile = File(...),
        user_notes: str = Form(default="", max_length=2000),
    ) -> InspectionApiResponse:
        s = get_settings()
        suffix = Path(file.filename or "upload.png").suffix or ".png"
        if suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp", ".bmp"}:
            raise HTTPException(status_code=400, detail="Unsupported image format. Use PNG, JPG, or WEBP.")

        # Read at most one byte beyond the limit so a large upload cannot be
        # copied into application memory before the size check.
        raw_bytes = await file.read(MAX_UPLOAD_BYTES + 1)
        if not raw_bytes:
            raise HTTPException(status_code=400, detail="Uploaded image file is empty.")
        if len(raw_bytes) > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail="Uploaded image exceeds 10 MB limit.")
        try:
            with Image.open(io.BytesIO(raw_bytes)) as img_check:
                img_check.verify()
        except Exception:
            raise HTTPException(status_code=400, detail="Uploaded file is not a valid image.")

        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(raw_bytes)
            tmp_path = Path(tmp.name)

        try:
            analyzer = EngineImageAnalyzer(s)
            obs = analyzer.analyze(tmp_path, user_notes=user_notes)
            report = generate_markdown_report(obs, file.filename or "uploaded_image.png")
            return InspectionApiResponse(
                observation=obs,
                markdown_report=report,
                image_name=file.filename or "uploaded_image.png",
            )
        finally:
            tmp_path.unlink(missing_ok=True)

    @app.post("/api/benchmark/run")
    def run_benchmark(req: BenchmarkRunRequest) -> Dict[str, Any]:
        s = get_settings()
        factory = VisualTaskFactory(s)
        all_tasks = factory.load_all_tasks()
        if not all_tasks:
            raise HTTPException(status_code=400, detail="No generated tasks available to evaluate.")

        if req.task_ids:
            id_set = set(req.task_ids)
            selected = [t for t in all_tasks if t.task_id in id_set]
        else:
            selected = all_tasks

        if not selected:
            raise HTTPException(status_code=404, detail="No matching tasks found for the given task_ids.")

        evaluator = BenchmarkEvaluator(s)
        results: List[EvaluationResult] = evaluator.evaluate_tasks(selected, mode=req.mode)
        json_path, csv_path = evaluator.export_results(results, prefix=req.export_prefix)
        summary = aggregate_metrics(results)

        return {
            "summary": summary,
            "results": [r.model_dump() for r in results],
            "json_file": json_path.name,
            "csv_file": csv_path.name,
        }

    @app.get("/api/benchmark/results")
    def list_benchmark_results() -> Dict[str, Any]:
        s = get_settings()
        s.ensure_directories()
        json_files = sorted(s.results_dir.glob("*.json"), reverse=True)
        runs: List[Dict[str, Any]] = []
        latest_run: Optional[Dict[str, Any]] = None

        for idx, jf in enumerate(json_files):
            try:
                payload = json.loads(jf.read_text(encoding="utf-8"))
                csv_candidate = jf.with_suffix(".csv")
                entry = {
                    "filename": jf.name,
                    "csv_filename": csv_candidate.name if csv_candidate.exists() else None,
                    "generated_at": payload.get("generated_at"),
                    "summary": payload.get("summary", {}),
                }
                runs.append(entry)
                if idx == 0:
                    latest_run = {
                        **entry,
                        "results": payload.get("results", []),
                    }
            except Exception:
                continue

        return {
            "runs": runs,
            "latest": latest_run,
        }

    @app.get("/api/benchmark/export/{filename}")
    def download_benchmark_file(filename: str) -> FileResponse:
        s = get_settings()
        safe_name = Path(filename).name
        target = s.results_dir / safe_name
        if not target.exists() or target.suffix.lower() not in {".json", ".csv"}:
            raise HTTPException(status_code=404, detail="Benchmark export file not found.")
        media_type = "application/json" if target.suffix.lower() == ".json" else "text/csv"
        return FileResponse(path=str(target), filename=safe_name, media_type=media_type)

    dist_dir = settings.project_root / "frontend" / "dist"
    if dist_dir.exists() and (dist_dir / "index.html").exists():
        assets_dir = dist_dir / "assets"
        if assets_dir.exists():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="frontend_assets")

        @app.get("/{full_path:path}")
        def serve_spa(full_path: str) -> FileResponse:
            if full_path.startswith(("api/", "media/")):
                raise HTTPException(status_code=404, detail="Not found.")
            candidate = dist_dir / full_path
            if full_path and candidate.exists() and candidate.is_file():
                return FileResponse(path=str(candidate))
            return FileResponse(path=str(dist_dir / "index.html"))

    return app


app = create_app()
