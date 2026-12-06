"""Tests for VLM answer normalization."""

from engine.answer_normalizer import AnswerNormalizer
from engine.schemas import DefectType


def test_normalize_defective_response_with_bbox() -> None:
    norm = AnswerNormalizer()
    raw = (
        "Yes, there is a cracked belt on the right side (upper_right). "
        "Bounding box: [540, 160, 110, 180]. Visible jagged cracks on the drive belt."
    )
    pred = norm.normalize(raw)
    assert pred.defect_present is True
    assert pred.defect_type == DefectType.CRACKED_BELT.value
    assert pred.component == "drive belt"
    assert pred.location_label == "upper_right"
    assert pred.predicted_bbox is not None
    assert pred.predicted_bbox.x == 540
    assert pred.predicted_bbox.width == 110


def test_normalize_normal_response() -> None:
    norm = AnswerNormalizer()
    pred = norm.normalize("No visible defect is present. All components appear normal and intact.")
    assert pred.defect_present is False
    assert pred.defect_type == DefectType.NONE.value
