"""Deterministic evaluation metrics and benchmark aggregation."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple
from engine.schemas import (
    DefectType,
    EvaluationResult,
    GroundTruth,
    NormalizedPrediction,
    QuestionCategory,
)


def score_detection(pred: NormalizedPrediction, gt: GroundTruth) -> bool:
    if pred.defect_present is None:
        return False
    return pred.defect_present == gt.defect_present


def score_classification(pred: NormalizedPrediction, gt: GroundTruth) -> bool:
    if not gt.defect_present:
        return pred.defect_present is False
    if pred.defect_type == gt.defect_type.value:
        return True
    raw_low = pred.raw_text.lower()
    return any(alias.lower() in raw_low for alias in gt.accepted_aliases if alias)


def score_component(pred: NormalizedPrediction, gt: GroundTruth) -> bool:
    if not gt.defect_present:
        return pred.defect_present is False
    if pred.component and pred.component.lower() == gt.component.lower():
        return True
    raw_low = pred.raw_text.lower()
    return gt.component.lower() in raw_low


def score_localization(
    pred: NormalizedPrediction,
    gt: GroundTruth,
    iou_threshold: float = 0.25,
) -> Tuple[Optional[float], Optional[bool]]:
    """Compute strict IoU-based localization score.

    Does NOT award localization correctness for vague text-only location mentions
    when a ground-truth bounding box is present.
    """
    if not gt.defect_present or gt.bounding_box is None:
        return None, (pred.defect_present is False)

    if pred.predicted_bbox is None:
        return 0.0, False

    iou = gt.bounding_box.iou(pred.predicted_bbox)
    return iou, (iou >= iou_threshold)


def score_explanation(pred: NormalizedPrediction, gt: GroundTruth) -> float:
    """Transparent heuristic keyword-overlap score (0.0 to 1.0) against ground-truth evidence."""
    ev_tokens = set(re.findall(r"[a-z]{4,}", gt.visual_evidence.lower()))
    if not ev_tokens:
        return 0.0
    pred_tokens = set(re.findall(r"[a-z]{4,}", pred.explanation.lower()))
    overlap = len(ev_tokens & pred_tokens)
    return round(overlap / len(ev_tokens), 4)


def evaluate_prediction(
    pred: NormalizedPrediction,
    gt: GroundTruth,
    question_category: QuestionCategory,
) -> Dict[str, Any]:
    det_ok = score_detection(pred, gt)
    cls_ok = score_classification(pred, gt)
    comp_ok = score_component(pred, gt)
    iou, loc_ok = score_localization(pred, gt)
    exp_score = score_explanation(pred, gt)

    if question_category == QuestionCategory.DEFECT_PRESENCE:
        overall = det_ok
    elif question_category == QuestionCategory.DEFECT_IDENTIFICATION:
        overall = cls_ok
    elif question_category == QuestionCategory.LOCALIZATION:
        overall = bool(loc_ok)
    elif question_category == QuestionCategory.COMPONENT_IDENTIFICATION:
        overall = comp_ok
    elif question_category == QuestionCategory.NORMAL_VS_ABNORMAL:
        overall = cls_ok and det_ok
    elif question_category == QuestionCategory.COMPARATIVE_REASONING:
        overall = comp_ok and det_ok
    else:  # EVIDENCE_EXPLANATION
        overall = det_ok and (exp_score >= 0.2)

    return {
        "detection_correct": det_ok,
        "classification_correct": cls_ok,
        "component_correct": comp_ok,
        "localization_iou": iou,
        "localization_correct": loc_ok,
        "explanation_score": exp_score,
        "overall_correct": overall,
    }


def aggregate_metrics(results: List[EvaluationResult]) -> Dict[str, Any]:
    total = len(results)
    succeeded = [r for r in results if r.success]
    failed = [r for r in results if not r.success]
    correct = [r for r in succeeded if r.overall_correct]

    def _rate(items: List[Optional[bool]]) -> Optional[float]:
        valid = [x for x in items if x is not None]
        if not valid:
            return None
        return round(sum(1 for x in valid if x) / len(valid), 4)

    ious = [r.localization_iou for r in succeeded if r.localization_iou is not None]
    latencies = [r.latency_ms for r in succeeded if r.latency_ms > 0]

    # Binary defect-detection confusion matrix (only for succeeded live evaluations)
    tp = fp = tn = fn = 0
    for r in succeeded:
        gt_defect = r.defect_type != DefectType.NONE
        pred_defect = (
            r.normalized_prediction.defect_present
            if r.normalized_prediction is not None
            else None
        )
        if pred_defect is None:
            # If prediction did not yield a clear boolean, infer from detection_correct
            if r.detection_correct is True:
                pred_defect = gt_defect
            elif r.detection_correct is False:
                pred_defect = not gt_defect
            else:
                continue

        if gt_defect and pred_defect:
            tp += 1
        elif (not gt_defect) and pred_defect:
            fp += 1
        elif (not gt_defect) and (not pred_defect):
            tn += 1
        else:
            fn += 1

    precision = round(tp / (tp + fp), 4) if (tp + fp) > 0 else None
    recall = round(tp / (tp + fn), 4) if (tp + fn) > 0 else None
    f1_score = (
        round(2 * precision * recall / (precision + recall), 4)
        if (precision is not None and recall is not None and (precision + recall) > 0)
        else None
    )
    false_positive_rate = round(fp / (fp + tn), 4) if (fp + tn) > 0 else None
    false_negative_rate = round(fn / (fn + tp), 4) if (fn + tp) > 0 else None

    by_difficulty: Dict[str, Dict[str, Any]] = {}
    for diff in ("easy", "medium", "hard"):
        sub = [r for r in succeeded if r.difficulty.value == diff]
        if sub:
            by_difficulty[diff] = {
                "count": len(sub),
                "correct": sum(1 for r in sub if r.overall_correct),
                "accuracy": round(sum(1 for r in sub if r.overall_correct) / len(sub), 4),
            }

    by_defect: Dict[str, Dict[str, Any]] = {}
    for dtype in DefectType:
        sub = [r for r in succeeded if r.defect_type == dtype]
        if sub:
            by_defect[dtype.value] = {
                "count": len(sub),
                "correct": sum(1 for r in sub if r.overall_correct),
                "accuracy": round(sum(1 for r in sub if r.overall_correct) / len(sub), 4),
            }

    return {
        "total_tasks": total,
        "evaluated_tasks": len(succeeded),
        "api_failures": len(failed),
        "correct_predictions": len(correct),
        "incorrect_predictions": len(succeeded) - len(correct),
        "overall_accuracy": round(len(correct) / len(succeeded), 4) if succeeded else None,
        "detection_accuracy": _rate([r.detection_correct for r in succeeded]),
        "classification_accuracy": _rate([r.classification_correct for r in succeeded]),
        "component_accuracy": _rate([r.component_correct for r in succeeded]),
        "localization_accuracy": _rate([r.localization_correct for r in succeeded]),
        "mean_localization_iou": round(sum(ious) / len(ious), 4) if ious else None,
        "avg_latency_ms": round(sum(latencies) / len(latencies), 2) if latencies else None,
        "confusion_matrix": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
        "precision": precision,
        "recall": recall,
        "f1_score": f1_score,
        "false_positive_rate": false_positive_rate,
        "false_negative_rate": false_negative_rate,
        "by_difficulty": by_difficulty,
        "by_defect_type": by_defect,
    }
