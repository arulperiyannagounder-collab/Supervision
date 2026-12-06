"""Tests for deterministic task package validation."""

from pathlib import Path
from config.settings import Settings
from engine.factory import VisualTaskFactory
from engine.schemas import BoundingBox, DefectType, DifficultyLevel
from engine.task_validator import TaskValidator


def test_factory_generates_valid_tasks(tmp_path: Path) -> None:
    settings = Settings(data_dir=tmp_path)
    factory = VisualTaskFactory(settings)
    tasks = factory.generate_batch(count=4, base_seed=500)
    assert len(tasks) == 4
    for t in tasks:
        assert t.validation_status == "passed"
        assert (tmp_path / t.image).exists()


def test_validator_catches_missing_image_and_duplicate_id(tmp_path: Path) -> None:
    settings = Settings(data_dir=tmp_path)
    factory = VisualTaskFactory(settings)
    tasks = factory.generate_batch(count=1, defect_types=[DefectType.MISSING_BOLT], normal_ratio=0.0)
    task = tasks[0]
    validator = TaskValidator()

    # Delete image
    (tmp_path / task.image).unlink()
    ok, errs = validator.validate_task(task, tmp_path)
    assert not ok
    assert any("Image file missing" in e for e in errs)

    # Duplicate ID check
    seen = {task.task_id}
    ok2, errs2 = validator.validate_task(task, tmp_path, seen_task_ids=seen)
    assert not ok2
    assert any("Duplicate task_id" in e for e in errs2)


def test_validator_catches_out_of_bounds_bbox(tmp_path: Path) -> None:
    settings = Settings(data_dir=tmp_path)
    factory = VisualTaskFactory(settings)
    tasks = factory.generate_batch(
        count=1, defect_types=[DefectType.CRACKED_BELT], difficulties=[DifficultyLevel.EASY], normal_ratio=0.0
    )
    task = tasks[0]
    task.bounding_box = BoundingBox(x=790, y=590, width=50, height=50)
    validator = TaskValidator()
    ok, errs = validator.validate_task(task, tmp_path)
    assert not ok
    assert any("out of bounds" in e for e in errs)
