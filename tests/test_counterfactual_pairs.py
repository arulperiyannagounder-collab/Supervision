"""Tests for reproducible normal/faulty counterfactual pair generation."""

from __future__ import annotations

import json
import numpy as np
from PIL import Image
import pytest

from config.settings import Settings
from engine.factory import VisualTaskFactory
from engine.schemas import CounterfactualRole, DefectType, DifficultyLevel, VisualTask


def _load_rgb(path) -> np.ndarray:
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB"), dtype=np.int16)


def test_counterfactual_pair_consistency_and_metadata(tmp_path) -> None:
    settings = Settings(data_dir=tmp_path)
    factory = VisualTaskFactory(settings)

    pairs = factory.generate_counterfactual_pairs(
        pair_count=3,
        defect_types=[DefectType.OIL_STAIN, DefectType.CORRODED_TERMINAL, DefectType.CRACKED_BELT],
        difficulties=[DifficultyLevel.MEDIUM],
        base_seed=4242,
    )
    assert len(pairs) == 3

    for pair in pairs:
        nt = pair.normal_task
        ft = pair.faulty_task

        assert nt.pair_id == pair.pair_id
        assert ft.pair_id == pair.pair_id
        assert nt.counterfactual_role == CounterfactualRole.NORMAL
        assert ft.counterfactual_role == CounterfactualRole.FAULTY
        assert nt.normal_task_id == nt.task_id == pair.normal_task_id
        assert ft.faulty_task_id == ft.task_id == pair.faulty_task_id
        assert nt.random_seed == ft.random_seed == pair.random_seed

        # Identical scene environment & camera
        ns = nt.scene_metadata
        fs = ft.scene_metadata
        assert ns.background_style == fs.background_style
        assert ns.lighting_mode == fs.lighting_mode
        assert ns.lighting_brightness == fs.lighting_brightness
        assert ns.camera_offset_x == fs.camera_offset_x
        assert ns.camera_offset_y == fs.camera_offset_y
        assert ns.scale_factor == fs.scale_factor
        assert len(ns.components) == len(fs.components)

        # Normal has no defect; faulty has valid defect
        assert nt.defect_present is False
        assert nt.defect_metadata is None
        assert ft.defect_present is True
        assert ft.defect_metadata is not None
        assert ft.validation_status == "passed"
        assert nt.validation_status == "passed"


def test_counterfactual_pair_reproducibility(tmp_path) -> None:
    dir_a = tmp_path / "run_a"
    dir_b = tmp_path / "run_b"

    pairs_a = VisualTaskFactory(Settings(data_dir=dir_a)).generate_counterfactual_pairs(
        pair_count=2,
        defect_types=[DefectType.MISSING_CAP],
        difficulties=[DifficultyLevel.EASY],
        base_seed=777,
    )
    pairs_b = VisualTaskFactory(Settings(data_dir=dir_b)).generate_counterfactual_pairs(
        pair_count=2,
        defect_types=[DefectType.MISSING_CAP],
        difficulties=[DifficultyLevel.EASY],
        base_seed=777,
    )

    for pa, pb in zip(pairs_a, pairs_b):
        assert pa.pair_id == pb.pair_id
        assert pa.random_seed == pb.random_seed
        assert pa.normal_task.scene_metadata == pb.normal_task.scene_metadata
        assert pa.faulty_task.defect_metadata == pb.faulty_task.defect_metadata

        img_na = _load_rgb(dir_a / pa.normal_task.image)
        img_nb = _load_rgb(dir_b / pb.normal_task.image)
        img_fa = _load_rgb(dir_a / pa.faulty_task.image)
        img_fb = _load_rgb(dir_b / pb.faulty_task.image)
        assert np.array_equal(img_na, img_nb)
        assert np.array_equal(img_fa, img_fb)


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
def test_counterfactual_defect_isolation_in_rendered_pixels(tmp_path, defect_type: DefectType) -> None:
    settings = Settings(data_dir=tmp_path)
    factory = VisualTaskFactory(settings)

    pairs = factory.generate_counterfactual_pairs(
        pair_count=1,
        defect_types=[defect_type],
        difficulties=[DifficultyLevel.EASY],
        base_seed=1337,
    )
    pair = pairs[0]
    normal_arr = _load_rgb(settings.data_dir / pair.normal_task.image)
    faulty_arr = _load_rgb(settings.data_dir / pair.faulty_task.image)

    diff = np.abs(faulty_arr - normal_arr).sum(axis=2)
    bbox = pair.faulty_task.bounding_box
    assert bbox is not None

    # Pixels inside the defect bounding box must differ
    roi_diff = diff[bbox.y : bbox.y2, bbox.x : bbox.x2]
    assert int((roi_diff > 0).sum()) > 10, f"Expected visible pixel change inside bbox for {defect_type}"

    # Pixels well outside the defect region (original + modified + bbox, with 32px margin) must be identical
    h, w = diff.shape
    mask = np.ones((h, w), dtype=bool)
    boxes = [bbox]
    if pair.faulty_task.defect_metadata:
        if pair.faulty_task.defect_metadata.original_coordinates:
            boxes.append(pair.faulty_task.defect_metadata.original_coordinates)
        if pair.faulty_task.defect_metadata.modified_coordinates:
            boxes.append(pair.faulty_task.defect_metadata.modified_coordinates)
    for b in boxes:
        y1 = max(0, b.y - 32)
        y2 = min(h, b.y2 + 32)
        x1 = max(0, b.x - 32)
        x2 = min(w, b.x2 + 32)
        mask[y1:y2, x1:x2] = False
    assert int((diff[mask] > 0).sum()) == 0, f"Unexpected pixel changes outside defect region for {defect_type}"


def test_legacy_visual_task_json_backward_compatibility(tmp_path) -> None:
    settings = Settings(data_dir=tmp_path)
    factory = VisualTaskFactory(settings)
    tasks = factory.generate_batch(count=1, base_seed=55)

    task_path = settings.tasks_dir / f"{tasks[0].task_id}.json"
    raw = json.loads(task_path.read_text(encoding="utf-8"))
    for key in ("pair_id", "counterfactual_role", "normal_task_id", "faulty_task_id"):
        raw.pop(key, None)

    loaded = VisualTask.model_validate(raw)
    assert loaded.pair_id is None
    assert loaded.counterfactual_role is None
    assert loaded.task_id == tasks[0].task_id
