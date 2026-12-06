"""Tests for binary confusion matrix, precision, recall, F1, FPR, and FNR metrics."""

from __future__ import annotations

from engine.metrics import aggregate_metrics
from engine.schemas import (
    DefectType,
    DifficultyLevel,
    EvaluationMode,
    EvaluationResult,
    NormalizedPrediction,
    QuestionCategory,
)


def _make_result(
    task_id: str,
    gt_defect: DefectType,
    pred_present: bool,
    overall_correct: bool,
    success: bool = True,
) -> EvaluationResult:
    return EvaluationResult(
        task_id=task_id,
        mode=EvaluationMode.LIVE_NVIDIA if success else EvaluationMode.OFFLINE_VALIDATION,
        model_name="meta/llama-3.2-90b-vision-instruct",
        success=success,
        overall_correct=overall_correct,
        detection_correct=((gt_defect != DefectType.NONE) == pred_present),
        defect_type=gt_defect,
        difficulty=DifficultyLevel.MEDIUM,
        question_category=QuestionCategory.DEFECT_PRESENCE,
        normalized_prediction=NormalizedPrediction(
            raw_text="yes" if pred_present else "no",
            defect_present=pred_present,
        ),
    )


def test_confusion_matrix_precision_recall_f1_fpr_fnr() -> None:
    # 2 TP, 1 FP, 1 FN, 2 TN
    results = [
        _make_result("T1", DefectType.OIL_STAIN, True, True),       # TP
        _make_result("T2", DefectType.CRACKED_BELT, True, True),    # TP
        _make_result("T3", DefectType.NONE, True, False),           # FP
        _make_result("T4", DefectType.MISSING_CAP, False, False),   # FN
        _make_result("T5", DefectType.NONE, False, True),           # TN
        _make_result("T6", DefectType.NONE, False, True),           # TN
    ]
    summary = aggregate_metrics(results)
    cm = summary["confusion_matrix"]
    assert cm == {"tp": 2, "fp": 1, "tn": 2, "fn": 1}
    assert summary["precision"] == round(2 / 3, 4)
    assert summary["recall"] == round(2 / 3, 4)
    assert summary["f1_score"] == round(2 / 3, 4)
    assert summary["false_positive_rate"] == round(1 / 3, 4)
    assert summary["false_negative_rate"] == round(1 / 3, 4)


def test_offline_results_do_not_fabricate_confusion_metrics() -> None:
    results = [
        _make_result("T1", DefectType.OIL_STAIN, False, False, success=False),
        _make_result("T2", DefectType.NONE, False, False, success=False),
    ]
    summary = aggregate_metrics(results)
    assert summary["evaluated_tasks"] == 0
    assert summary["confusion_matrix"] == {"tp": 0, "fp": 0, "tn": 0, "fn": 0}
    assert summary["precision"] is None
    assert summary["recall"] is None
    assert summary["f1_score"] is None
    assert summary["false_positive_rate"] is None
    assert summary["false_negative_rate"] is None
