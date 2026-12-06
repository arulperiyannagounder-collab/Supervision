"""Tests for evaluation scoring, localization IoU, offline mode, and API failure handling."""

from pathlib import Path
import pytest
from config.settings import Settings
from engine.answer_normalizer import AnswerNormalizer
from engine.evaluator import BenchmarkEvaluator
from engine.factory import VisualTaskFactory
from engine.metrics import score_localization
from engine.nvidia_client import NvidiaVisionClient, is_vision_capable_model
from engine.schemas import BoundingBox, DefectType, EvaluationMode, GroundTruth


def test_localization_requires_bbox_not_vague_text() -> None:
    norm = AnswerNormalizer()
    gt = GroundTruth(
        answer="upper_right",
        defect_present=True,
        bounding_box=BoundingBox(x=500, y=100, width=80, height=80),
    )
    vague_pred = norm.normalize("The defect is in the upper_right area.")
    iou, ok = score_localization(vague_pred, gt)
    assert iou == 0.0
    assert ok is False

    exact_pred = norm.normalize("Defect at upper_right [505, 105, 75, 75].")
    iou2, ok2 = score_localization(exact_pred, gt)
    assert iou2 is not None and iou2 > 0.7
    assert ok2 is True


def test_text_only_model_rejected() -> None:
    ok, msg = is_vision_capable_model("meta/llama-3.1-70b-instruct")
    assert ok is False
    assert "text-only" in msg.lower()

    ok_v, _ = is_vision_capable_model("meta/llama-3.2-90b-vision-instruct")
    assert ok_v is True

    ok_default, _ = is_vision_capable_model("nvidia/nemotron-3.5-super-vl-120b-a12b")
    assert ok_default is True

    ok_unreviewed, message = is_vision_capable_model("vendor/model-with-vision-in-the-name")
    assert ok_unreviewed is False
    assert "not treated as proof" in message


def test_offline_validation_and_missing_key_handling(tmp_path: Path) -> None:
    settings = Settings(data_dir=tmp_path, nvidia_api_key="")
    factory = VisualTaskFactory(settings)
    tasks = factory.generate_batch(count=2, defect_types=[DefectType.OIL_STAIN], normal_ratio=0.0)

    evaluator = BenchmarkEvaluator(settings)
    results = evaluator.evaluate_tasks(tasks, mode=EvaluationMode.OFFLINE_VALIDATION)
    assert len(results) == 2
    assert all(r.mode == EvaluationMode.OFFLINE_VALIDATION for r in results)
    assert all(r.success is False for r in results)
    assert all(r.overall_correct is False for r in results)


def test_missing_image_in_nvidia_client(tmp_path: Path) -> None:
    settings = Settings(data_dir=tmp_path, nvidia_api_key="dummy-test-key")
    client = NvidiaVisionClient(settings)
    resp = client.query_vision(tmp_path / "does_not_exist.png", "Inspect?")
    assert resp.success is False
    assert resp.error_message and "Image not found" in resp.error_message


def test_export_prefix_cannot_escape_results_directory(tmp_path: Path) -> None:
    settings = Settings(data_dir=tmp_path)
    evaluator = BenchmarkEvaluator(settings)

    with pytest.raises(ValueError, match="Export prefix"):
        evaluator.export_results([], prefix="../outside")

    assert list(tmp_path.rglob("outside_*.json")) == []


@pytest.mark.parametrize(
    ("field", "value"),
    [("timeout_seconds", 0), ("timeout_seconds", 301), ("max_retries", -1), ("max_retries", 6)],
)
def test_runtime_network_settings_are_bounded(field: str, value: int) -> None:
    with pytest.raises(ValueError):
        Settings(**{field: value})
