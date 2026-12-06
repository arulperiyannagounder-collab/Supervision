"""Tests for deterministic synthetic automotive scene generation."""

import numpy as np
from engine.image_renderer import ImageRenderer
from engine.scene_generator import SceneGenerator
from engine.schemas import ComponentType


def test_scene_reproducibility() -> None:
    gen = SceneGenerator()
    s1 = gen.generate_scene("SCENE_1", random_seed=42)
    s2 = gen.generate_scene("SCENE_1", random_seed=42)
    assert s1.model_dump() == s2.model_dump()


def test_scene_diversity_across_seeds() -> None:
    gen = SceneGenerator()
    renderer = ImageRenderer()
    s1 = gen.generate_scene("SCENE_A", random_seed=101)
    s2 = gen.generate_scene("SCENE_B", random_seed=999)
    assert s1.model_dump() != s2.model_dump()

    im1 = np.array(renderer.render(s1))
    im2 = np.array(renderer.render(s2))
    assert not np.array_equal(im1, im2)


def test_all_component_types_and_bounds() -> None:
    gen = SceneGenerator(width=800, height=600)
    scene = gen.generate_scene("SCENE_FULL", random_seed=77)
    present_types = {c.component_type for c in scene.components}
    assert present_types == set(ComponentType)
    for comp in scene.components:
        assert comp.bbox.within_bounds(800, 600)
