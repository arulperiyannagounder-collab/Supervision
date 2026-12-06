"""Tests for controlled defect injection engine."""

import pytest
from engine.defect_injector import DefectInjector
from engine.scene_generator import SceneGenerator
from engine.schemas import DefectType, DifficultyLevel


@pytest.mark.parametrize("defect_type", [d for d in DefectType if d != DefectType.NONE])
def test_all_defect_types_inject_valid_metadata(defect_type: DefectType) -> None:
    gen = SceneGenerator()
    injector = DefectInjector()
    base = gen.generate_scene("BASE", random_seed=123)
    mod, meta = injector.inject(
        scene=base,
        defect_type=defect_type,
        difficulty=DifficultyLevel.MEDIUM,
        image_filename="generated_images/TEST.png",
        random_seed=123,
    )
    assert meta is not None
    assert meta.defect_type == defect_type
    assert meta.bounding_box is not None
    assert meta.bounding_box.within_bounds(mod.width, mod.height)
    assert meta.image_filename == "generated_images/TEST.png"


def test_normal_scene_has_no_defect_metadata() -> None:
    gen = SceneGenerator()
    injector = DefectInjector()
    base = gen.generate_scene("NORM", random_seed=555)
    mod, meta = injector.inject(
        scene=base,
        defect_type=DefectType.NONE,
        difficulty=DifficultyLevel.EASY,
        image_filename="generated_images/NORM.png",
        random_seed=555,
    )
    assert meta is None
    assert all(c.present for c in mod.components)
