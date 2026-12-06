"""End-to-end benchmark evaluation orchestrator."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional
import pandas as pd
from config.settings import Settings
from engine.answer_normalizer import AnswerNormalizer
from engine.metrics import aggregate_metrics, evaluate_prediction
from engine.nvidia_client import NvidiaVisionClient
from engine.schemas import EvaluationMode, EvaluationResult, VisualTask
from engine.task_validator import TaskValidator


class BenchmarkEvaluator:
    """Runs live NVIDIA VLM evaluation or offline pipeline validation on VisualTasks."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = NvidiaVisionClient(settings)
        self.normalizer = AnswerNormalizer()
        self.validator = TaskValidator()

    def evaluate_tasks(
        self,
        tasks: List[VisualTask],
        mode: Optional[EvaluationMode] = None,
    ) -> List[EvaluationResult]:
        if mode is None:
            ready, _ = self.client.check_readiness()
            mode = EvaluationMode.LIVE_NVIDIA if ready else EvaluationMode.OFFLINE_VALIDATION

        results: List[EvaluationResult] = []
        for task in tasks:
            if mode == EvaluationMode.OFFLINE_VALIDATION:
                # Validate structural & ground-truth integrity without fabricating model scores
                ok, errs = self.validator.validate_task(task, self.settings.data_dir)
                results.append(
                    EvaluationResult(
                        task_id=task.task_id,
                        mode=EvaluationMode.OFFLINE_VALIDATION,
                        model_name="offline_pipeline_validator",
                        success=False,
                        error_message=(
                            "Offline validation only (no NVIDIA credentials/model inference run). "
                            f"Task schema valid={ok}" + (f": {'; '.join(errs)}" if errs else "")
                        ),
                        overall_correct=False,
                        difficulty=task.difficulty,
                        defect_type=task.defect_type,
                        question_category=task.question_category,
                    )
                )
                continue

            # LIVE_NVIDIA mode
            img_path = self.settings.data_dir / task.image
            resp = self.client.query_vision(image_path=img_path, question=task.question)
            if not resp.success:
                results.append(
                    EvaluationResult(
                        task_id=task.task_id,
                        mode=EvaluationMode.LIVE_NVIDIA,
                        model_name=resp.model_name or self.settings.nvidia_model,
                        success=False,
                        error_message=resp.error_message,
                        latency_ms=resp.latency_ms,
                        overall_correct=False,
                        difficulty=task.difficulty,
                        defect_type=task.defect_type,
                        question_category=task.question_category,
                    )
                )
                continue

            norm = self.normalizer.normalize(resp.text)
            scores = evaluate_prediction(norm, task.ground_truth, task.question_category)
            results.append(
                EvaluationResult(
                    task_id=task.task_id,
                    mode=EvaluationMode.LIVE_NVIDIA,
                    model_name=resp.model_name,
                    success=True,
                    latency_ms=resp.latency_ms,
                    raw_response=resp.text,
                    normalized_prediction=norm,
                    detection_correct=scores["detection_correct"],
                    classification_correct=scores["classification_correct"],
                    component_correct=scores["component_correct"],
                    localization_iou=scores["localization_iou"],
                    localization_correct=scores["localization_correct"],
                    explanation_score=scores["explanation_score"],
                    overall_correct=scores["overall_correct"],
                    difficulty=task.difficulty,
                    defect_type=task.defect_type,
                    question_category=task.question_category,
                )
            )

        return results

    def export_results(
        self,
        results: List[EvaluationResult],
        prefix: str = "benchmark",
    ) -> tuple[Path, Path]:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", prefix):
            raise ValueError("Export prefix must be 1-64 letters, digits, underscores, or hyphens and start with a letter or digit.")
        self.settings.ensure_directories()
        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
        json_path = self.settings.results_dir / f"{prefix}_{ts}.json"
        csv_path = self.settings.results_dir / f"{prefix}_{ts}.csv"

        summary = aggregate_metrics(results)
        payload = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "summary": summary,
            "results": [r.model_dump() for r in results],
        }
        json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

        rows = []
        for r in results:
            rows.append(
                {
                    "task_id": r.task_id,
                    "mode": r.mode.value,
                    "model_name": r.model_name,
                    "success": r.success,
                    "overall_correct": r.overall_correct,
                    "detection_correct": r.detection_correct,
                    "classification_correct": r.classification_correct,
                    "component_correct": r.component_correct,
                    "localization_iou": r.localization_iou,
                    "localization_correct": r.localization_correct,
                    "explanation_score": r.explanation_score,
                    "latency_ms": r.latency_ms,
                    "difficulty": r.difficulty.value,
                    "defect_type": r.defect_type.value,
                    "question_category": r.question_category.value,
                    "error_message": r.error_message or "",
                }
            )
        pd.DataFrame(rows).to_csv(csv_path, index=False)
        return json_path, csv_path
