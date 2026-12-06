"""Stage 3 tests: defect-specific visual validation, pair integrity, and ground-truth independence."""

from __future__ import annotations

import shutil
import numpy as np
from PIL import Image
import pytest

from config.settings import Settings
from engine.answer_normalizer import AnswerNormalizer
from engine.factory import VisualTaskFactory
from engine.ground_truth import GroundTruthEngine
from engine.metrics import evaluate_prediction
from engine.schemas import BoundingBox, DefectType, DifficultyLevel
from engine.task_validator import TaskValidator


@pytest.mark.parametrize(
    "defect_type",
    [
        DefectType.OIL_STAIN,
        DefectType.CORRODED_TERMINAL,
        DefectType.DISPLACED_HOSE,
        DefectType.CRACKED_BELT,
        DefectType.MISPLACED_CONNECTOR,
        DefectType.MISSING_BOLT,
        DefectType.MISSING_CAP,
        DefectType.MISSING_CLAMP,
        DefectType.DAMAGED_HOSE,
    ],
)
def test_validate_counterfactual_pair_all_nine_defects(tmp_path, defect_type: DefectType) -> None:
    settings = Settings(data_dir=tmp_path)
    factory = VisualTaskFactory(settings)
    validator = TaskValidator()

    pairs = factory.generate_counterfactual_pairs(
        pair_count=1,
        defect_types=[defect_type],
        difficulties=[DifficultyLevel.EASY],
        base_seed=9001,
    )
    res = validator.validate_counterfactual_pair(pairs[0], settings.data_dir)
    assert res.valid is True, f"Expected valid pair for {defect_type}, got errors: {res.errors}"
    assert res.structural_checks_passed is True
    assert res.pixel_checks_passed is True
    assert res.pair_checks_passed is True
    assert res.ground_truth_checks_passed is True
    assert res.roi_changed_fraction is not None and res.roi_changed_fraction > 0


def test_validator_rejects_visually_invisible_defect(tmp_path) -> None:
    settings = Settings(data_dir=tmp_path)
    factory = VisualTaskFactory(settings)
    validator = TaskValidator()

    pair = factory.generate_counterfactual_pairs(
        pair_count=1,
        defect_types=[DefectType.OIL_STAIN],
        difficulties=[DifficultyLevel.MEDIUM],
        base_seed=101,
    )[0]

    # Overwrite faulty image with normal image -> defect becomes invisible
    shutil.copyfile(settings.data_dir / pair.normal_task.image, settings.data_dir / pair.faulty_task.image)
    res = validator.validate_visual_defect(pair.faulty_task, pair.normal_task, settings.data_dir)
    assert res.valid is False
    assert res.pixel_checks_passed is False
    assert any("invisible" in e.lower() or "negligible" in e.lower() for e in res.errors)


def test_validator_rejects_defect_outside_expected_region(tmp_path) -> None:
    settings = Settings(data_dir=tmp_path)
    factory = VisualTaskFactory(settings)
    validator = TaskValidator()

    pair = factory.generate_counterfactual_pairs(
        pair_count=1,
        defect_types=[DefectType.MISSING_CAP],
        difficulties=[DifficultyLevel.EASY],
        base_seed=202,
    )[0]

    # Paint a large bright block far outside the defect region
    faulty_path = settings.data_dir / pair.faulty_task.image
    with Image.open(faulty_path) as im:
        arr = np.asarray(im.convert("RGB"), dtype=np.uint8).copy()
    arr[5:65, 5:65] = [255, 0, 0]
    Image.fromarray(arr).save(faulty_path)

    res = validator.validate_visual_defect(pair.faulty_task, pair.normal_task, settings.data_dir)
    assert res.valid is False
    assert any("outside target defect region" in e.lower() for e in res.errors)


def test_validator_rejects_incorrect_defect_type(tmp_path) -> None:
    settings = Settings(data_dir=tmp_path)
    factory = VisualTaskFactory(settings)
    validator = TaskValidator()

    pair = factory.generate_counterfactual_pairs(
        pair_count=1,
        defect_types=[DefectType.OIL_STAIN],
        difficulties=[DifficultyLevel.EASY],
        base_seed=303,
    )[0]

    # Relabel the pair & faulty task as CRACKED_BELT while image is actually OIL_STAIN
    pair.defect_type = DefectType.CRACKED_BELT
    pair.faulty_task.defect_type = DefectType.CRACKED_BELT
    assert pair.faulty_task.defect_metadata is not None
    pair.faulty_task.defect_metadata.defect_type = DefectType.CRACKED_BELT

    res = validator.validate_counterfactual_pair(pair, settings.data_dir)
    assert res.valid is False
    assert any("cracked_belt" in e.lower() or "ground_truth" in e.lower() for e in res.errors)


def test_validator_rejects_incorrect_target_component(tmp_path) -> None:
    settings = Settings(data_dir=tmp_path)
    factory = VisualTaskFactory(settings)
    validator = TaskValidator()

    pair = factory.generate_counterfactual_pairs(
        pair_count=1,
        defect_types=[DefectType.MISSING_BOLT],
        difficulties=[DifficultyLevel.EASY],
        base_seed=404,
    )[0]

    assert pair.faulty_task.defect_metadata is not None
    pair.faulty_task.defect_metadata.component_id = "nonexistent_component_99"

    res = validator.validate_counterfactual_pair(pair, settings.data_dir)
    assert res.valid is False
    assert any("unknown component_id" in e.lower() or "nonexistent_component_99" in e.lower() for e in res.errors)


def test_validator_rejects_missing_or_corrupted_image(tmp_path) -> None:
    settings = Settings(data_dir=tmp_path)
    factory = VisualTaskFactory(settings)
    validator = TaskValidator()

    pair = factory.generate_counterfactual_pairs(
        pair_count=1,
        defect_types=[DefectType.DAMAGED_HOSE],
        difficulties=[DifficultyLevel.EASY],
        base_seed=505,
    )[0]

    # Corrupt faulty image bytes
    faulty_path = settings.data_dir / pair.faulty_task.image
    faulty_path.write_bytes(b"not-a-valid-png")

    res = validator.validate_counterfactual_pair(pair, settings.data_dir)
    assert res.valid is False
    assert any("unable to load" in e.lower() or "failed to read image" in e.lower() for e in res.errors)

    # Missing image
    faulty_path.unlink()
    res_missing = validator.validate_counterfactual_pair(pair, settings.data_dir)
    assert res_missing.valid is False


def test_validator_rejects_contradictory_pair_metadata(tmp_path) -> None:
    settings = Settings(data_dir=tmp_path)
    factory = VisualTaskFactory(settings)
    validator = TaskValidator()

    pair = factory.generate_counterfactual_pairs(
        pair_count=1,
        defect_types=[DefectType.CORRODED_TERMINAL],
        difficulties=[DifficultyLevel.MEDIUM],
        base_seed=606,
    )[0]

    # Tamper with unrelated component bbox & lighting mode in faulty scene
    pair.faulty_task.scene_metadata.lighting_mode = "ambient_dim"
    pair.faulty_task.scene_metadata.components[0].bbox = BoundingBox(x=10, y=10, width=50, height=50)

    res = validator.validate_counterfactual_pair(pair, settings.data_dir)
    assert res.valid is False
    assert any("lighting_mode" in e for e in res.errors)
    assert any("shifted between normal and faulty" in e for e in res.errors)


def test_ground_truth_independent_of_model_predictions(tmp_path) -> None:
    settings = Settings(data_dir=tmp_path)
    factory = VisualTaskFactory(settings)
    gt_engine = GroundTruthEngine()
    normalizer = AnswerNormalizer()

    pair = factory.generate_counterfactual_pairs(
        pair_count=1,
        defect_types=[DefectType.OIL_STAIN],
        difficulties=[DifficultyLevel.EASY],
        base_seed=707,
    )[0]

    ft = pair.faulty_task
    gt_before = gt_engine.compute(ft.scene_metadata, ft.defect_metadata, ft.question_category)

    # Simulate wildly wrong / adversarial VLM predictions
    pred_wrong_1 = normalizer.normalize("No defect present. Everything is completely normal.")
    pred_wrong_2 = normalizer.normalize("Cracked belt at [10, 10, 40, 40].")
    _ = evaluate_prediction(pred_wrong_1, ft.ground_truth, ft.question_category)
    _ = evaluate_prediction(pred_wrong_2, ft.ground_truth, ft.question_category)

    gt_after = gt_engine.compute(ft.scene_metadata, ft.defect_metadata, ft.question_category)
    assert gt_before == gt_after
    assert ft.ground_truth == gt_before
