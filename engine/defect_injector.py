"""Controlled defect injection engine for synthetic automotive scenes."""

from __future__ import annotations

import copy
import random
from typing import Dict, Optional, Tuple
from engine.schemas import (
    BoundingBox,
    ComponentSpec,
    ComponentType,
    DefectCategory,
    DefectMetadata,
    DefectType,
    DifficultyLevel,
    SceneMetadata,
    SeverityLabel,
)

DEFECT_TO_CATEGORY: Dict[DefectType, DefectCategory] = {
    DefectType.NONE: DefectCategory.NONE,
    DefectType.MISSING_BOLT: DefectCategory.MISSING_COMPONENT,
    DefectType.MISSING_CAP: DefectCategory.MISSING_COMPONENT,
    DefectType.MISSING_CLAMP: DefectCategory.MISSING_COMPONENT,
    DefectType.DISPLACED_HOSE: DefectCategory.MISPLACED_COMPONENT,
    DefectType.MISPLACED_CONNECTOR: DefectCategory.MISPLACED_COMPONENT,
    DefectType.CRACKED_BELT: DefectCategory.VISIBLE_DAMAGE,
    DefectType.DAMAGED_HOSE: DefectCategory.VISIBLE_DAMAGE,
    DefectType.OIL_STAIN: DefectCategory.ABNORMAL_APPEARANCE,
    DefectType.CORRODED_TERMINAL: DefectCategory.ABNORMAL_APPEARANCE,
}

DIFFICULTY_TO_SEVERITY: Dict[DifficultyLevel, SeverityLabel] = {
    DifficultyLevel.EASY: SeverityLabel.HIGH,
    DifficultyLevel.MEDIUM: SeverityLabel.MEDIUM,
    DifficultyLevel.HARD: SeverityLabel.LOW,
}


def _find_component(scene: SceneMetadata, comp_type: ComponentType, rng: random.Random) -> ComponentSpec:
    matches = [c for c in scene.components if c.component_type == comp_type]
    if not matches:
        raise ValueError(f"Scene {scene.scene_id} has no component of type {comp_type.value}")
    return rng.choice(matches)


def _clamp_box(x: int, y: int, w: int, h: int, img_w: int, img_h: int) -> BoundingBox:
    w = max(12, min(w, img_w - 4))
    h = max(12, min(h, img_h - 4))
    x = max(2, min(x, img_w - w - 2))
    y = max(2, min(y, img_h - h - 2))
    return BoundingBox(x=x, y=y, width=w, height=h)


class DefectInjector:
    """Injects controlled, deterministic visual defects into a SceneMetadata."""

    def inject(
        self,
        scene: SceneMetadata,
        defect_type: DefectType,
        difficulty: DifficultyLevel,
        image_filename: str,
        random_seed: int,
    ) -> Tuple[SceneMetadata, Optional[DefectMetadata]]:
        """Return a deep-copied modified scene and its DefectMetadata (or None for normal)."""
        modified = copy.deepcopy(scene)
        if defect_type == DefectType.NONE:
            return modified, None

        rng = random.Random(random_seed + 101)
        category = DEFECT_TO_CATEGORY[defect_type]
        severity = DIFFICULTY_TO_SEVERITY[difficulty]
        defect_id = f"DEF_{modified.scene_id}_{defect_type.value}"

        if defect_type == DefectType.MISSING_BOLT:
            comp = _find_component(modified, ComponentType.BOLT, rng)
            orig = copy.deepcopy(comp.bbox)
            comp.present = False
            comp.attributes["show_empty_hole"] = True
            comp.attributes["difficulty"] = difficulty.value
            return modified, DefectMetadata(
                defect_id=defect_id,
                defect_category=category,
                defect_type=defect_type,
                component_id=comp.component_id,
                component_type=comp.component_type,
                original_coordinates=orig,
                modified_coordinates=None,
                bounding_box=orig,
                severity=severity,
                description="A mounting bolt is missing from the engine block flange, leaving an empty threaded hole.",
                visual_evidence="Empty dark circular mounting hole where a hexagonal flange bolt should be seated.",
                image_filename=image_filename,
                random_seed=random_seed,
            )

        if defect_type == DefectType.MISSING_CAP:
            comp = _find_component(modified, ComponentType.CAP, rng)
            orig = copy.deepcopy(comp.bbox)
            comp.present = False
            comp.attributes["show_open_neck"] = True
            comp.attributes["difficulty"] = difficulty.value
            return modified, DefectMetadata(
                defect_id=defect_id,
                defect_category=category,
                defect_type=defect_type,
                component_id=comp.component_id,
                component_type=comp.component_type,
                original_coordinates=orig,
                modified_coordinates=None,
                bounding_box=orig,
                severity=severity,
                description="The filler cap is missing from the engine cover, exposing the open filler neck.",
                visual_evidence="Uncovered circular dark filler opening without its protective cap.",
                image_filename=image_filename,
                random_seed=random_seed,
            )

        if defect_type == DefectType.MISSING_CLAMP:
            comp = _find_component(modified, ComponentType.CLAMP, rng)
            orig = copy.deepcopy(comp.bbox)
            comp.present = False
            comp.attributes["show_bare_hose"] = True
            comp.attributes["difficulty"] = difficulty.value
            return modified, DefectMetadata(
                defect_id=defect_id,
                defect_category=category,
                defect_type=defect_type,
                component_id=comp.component_id,
                component_type=comp.component_type,
                original_coordinates=orig,
                modified_coordinates=None,
                bounding_box=orig,
                severity=severity,
                description="The metallic hose clamp is missing from the coolant hose section.",
                visual_evidence="Unclamped rubber hose segment showing a faint compression ring without the metal band clamp.",
                image_filename=image_filename,
                random_seed=random_seed,
            )

        if defect_type == DefectType.DISPLACED_HOSE:
            comp = _find_component(modified, ComponentType.HOSE, rng)
            orig = copy.deepcopy(comp.bbox)
            shift_y = {DifficultyLevel.EASY: 42, DifficultyLevel.MEDIUM: 28, DifficultyLevel.HARD: 18}[difficulty]
            shift_x = {DifficultyLevel.EASY: 35, DifficultyLevel.MEDIUM: 22, DifficultyLevel.HARD: 12}[difficulty]
            direction = -1 if orig.y + orig.height + shift_y >= modified.height - 10 else 1
            new_bbox = _clamp_box(
                orig.x + shift_x,
                orig.y + direction * shift_y,
                orig.width,
                orig.height,
                modified.width,
                modified.height,
            )
            comp.bbox = new_bbox
            comp.attributes["displaced"] = True
            comp.attributes["original_bbox"] = orig.model_dump()
            return modified, DefectMetadata(
                defect_id=defect_id,
                defect_category=category,
                defect_type=defect_type,
                component_id=comp.component_id,
                component_type=comp.component_type,
                original_coordinates=orig,
                modified_coordinates=new_bbox,
                bounding_box=new_bbox,
                severity=severity,
                description="The coolant hose is displaced from its expected alignment and detached from the clamp.",
                visual_evidence="Hose body is shifted out of alignment with the hose clamp and mounting path.",
                image_filename=image_filename,
                random_seed=random_seed,
            )

        if defect_type == DefectType.MISPLACED_CONNECTOR:
            comp = _find_component(modified, ComponentType.CONNECTOR, rng)
            orig = copy.deepcopy(comp.bbox)
            shift_x = {DifficultyLevel.EASY: 44, DifficultyLevel.MEDIUM: 28, DifficultyLevel.HARD: 18}[difficulty]
            shift_y = {DifficultyLevel.EASY: -32, DifficultyLevel.MEDIUM: -22, DifficultyLevel.HARD: -12}[difficulty]
            new_bbox = _clamp_box(
                orig.x + shift_x,
                orig.y + shift_y,
                orig.width,
                orig.height,
                modified.width,
                modified.height,
            )
            comp.bbox = new_bbox
            comp.attributes["displaced"] = True
            comp.attributes["original_bbox"] = orig.model_dump()
            return modified, DefectMetadata(
                defect_id=defect_id,
                defect_category=category,
                defect_type=defect_type,
                component_id=comp.component_id,
                component_type=comp.component_type,
                original_coordinates=orig,
                modified_coordinates=new_bbox,
                bounding_box=new_bbox,
                severity=severity,
                description="The electrical connector is unplugged and misplaced from its mating socket.",
                visual_evidence="Connector housing sits offset from its harness socket with exposed pins.",
                image_filename=image_filename,
                random_seed=random_seed,
            )

        if defect_type == DefectType.CRACKED_BELT:
            comp = _find_component(modified, ComponentType.BELT, rng)
            comp.attributes["cracked"] = True
            comp.attributes["difficulty"] = difficulty.value
            return modified, DefectMetadata(
                defect_id=defect_id,
                defect_category=category,
                defect_type=defect_type,
                component_id=comp.component_id,
                component_type=comp.component_type,
                original_coordinates=comp.bbox,
                modified_coordinates=comp.bbox,
                bounding_box=comp.bbox,
                severity=severity,
                description="The drive belt exhibits visible surface cracks and fraying along its outer rib.",
                visual_evidence="Jagged pale-gray fracture lines and notched edges visible across the dark rubber belt.",
                image_filename=image_filename,
                random_seed=random_seed,
            )

        if defect_type == DefectType.DAMAGED_HOSE:
            comp = _find_component(modified, ComponentType.HOSE, rng)
            comp.attributes["damaged"] = True
            comp.attributes["difficulty"] = difficulty.value
            return modified, DefectMetadata(
                defect_id=defect_id,
                defect_category=category,
                defect_type=defect_type,
                component_id=comp.component_id,
                component_type=comp.component_type,
                original_coordinates=comp.bbox,
                modified_coordinates=comp.bbox,
                bounding_box=comp.bbox,
                severity=severity,
                description="The coolant hose has visible surface damage, tearing, and abrasion.",
                visual_evidence="Irregular split and frayed pale-gray gash along the curved hose wall.",
                image_filename=image_filename,
                random_seed=random_seed,
            )

        if defect_type == DefectType.OIL_STAIN:
            eb = _find_component(modified, ComponentType.ENGINE_BLOCK, rng)
            stain_size = {DifficultyLevel.EASY: 76, DifficultyLevel.MEDIUM: 54, DifficultyLevel.HARD: 36}[difficulty]
            sx = eb.bbox.x + rng.randint(24, max(25, eb.bbox.width - stain_size - 20))
            sy = eb.bbox.y + rng.randint(35, max(36, eb.bbox.height - stain_size - 20))
            stain_bbox = _clamp_box(sx, sy, stain_size, int(stain_size * 0.8), modified.width, modified.height)
            eb.attributes["oil_stain_bbox"] = stain_bbox.model_dump()
            eb.attributes["oil_stain_difficulty"] = difficulty.value
            return modified, DefectMetadata(
                defect_id=defect_id,
                defect_category=category,
                defect_type=defect_type,
                component_id=eb.component_id,
                component_type=eb.component_type,
                original_coordinates=eb.bbox,
                modified_coordinates=stain_bbox,
                bounding_box=stain_bbox,
                severity=severity,
                description="A dark glossy oil-like stain is visible on the engine block surface.",
                visual_evidence="Irregular dark-brown/black sheen patch contrasting against the metallic engine block.",
                image_filename=image_filename,
                random_seed=random_seed,
            )

        if defect_type == DefectType.CORRODED_TERMINAL:
            comp = _find_component(modified, ComponentType.BATTERY_TERMINAL, rng)
            comp.attributes["corroded"] = True
            comp.attributes["difficulty"] = difficulty.value
            pad = 8
            corr_bbox = _clamp_box(
                comp.bbox.x - pad,
                comp.bbox.y - pad,
                comp.bbox.width + 2 * pad,
                comp.bbox.height + 2 * pad,
                modified.width,
                modified.height,
            )
            return modified, DefectMetadata(
                defect_id=defect_id,
                defect_category=category,
                defect_type=defect_type,
                component_id=comp.component_id,
                component_type=comp.component_type,
                original_coordinates=comp.bbox,
                modified_coordinates=corr_bbox,
                bounding_box=corr_bbox,
                severity=severity,
                description="The battery terminal shows crusty greenish-white corrosion deposits.",
                visual_evidence="Granular cyan-white and rust-tinted buildup encrusting the battery terminal post.",
                image_filename=image_filename,
                random_seed=random_seed,
            )

        raise ValueError(f"Unsupported defect type: {defect_type}")
