"""Tests for independent ground-truth engine and question generator."""

import pytest
from engine.defect_injector import DefectInjector
from engine.ground_truth import GroundTruthEngine
from engine.question_generator import QuestionGenerator
from engine.scene_generator import SceneGenerator
from engine.schemas import DefectType, DifficultyLevel, QuestionCategory


@pytest.mark.parametrize("q_cat", list(QuestionCategory))
def test_ground_truth_for_all_question_categories(q_cat: QuestionCategory) -> None:
    gen = SceneGenerator()
    injector = DefectInjector()
    qgen = QuestionGenerator()
    gt_engine = GroundTruthEngine()

    base = gen.generate_scene("GT_TEST", random_seed=321)
    mod, meta = injector.inject(
        base, DefectType.CORRODED_TERMINAL, DifficultyLevel.MEDIUM, "generated_images/GT.png", 321
    )
    cat, q_text = qgen.generate(mod, meta, DifficultyLevel.MEDIUM, 321, category=q_cat)
    assert cat == q_cat
    assert len(q_text.strip()) > 10

    gt = gt_engine.compute(mod, meta, cat)
    assert gt.defect_present is True
    assert gt.answer
    assert gt.bounding_box is not None


def test_ground_truth_normal_scene() -> None:
    gen = SceneGenerator()
    gt_engine = GroundTruthEngine()
    base = gen.generate_scene("GT_NORM", random_seed=444)
    gt = gt_engine.compute(base, None, QuestionCategory.DEFECT_PRESENCE)
    assert gt.defect_present is False
    assert gt.answer == "no"
    assert gt.bounding_box is None
