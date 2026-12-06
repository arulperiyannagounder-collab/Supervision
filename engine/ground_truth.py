"""Independent deterministic ground-truth engine.

Calculates expected answers strictly from synthetic scene and defect metadata.
Never calls any AI/VLM model.
"""

from __future__ import annotations

from typing import List, Optional, Tuple
from engine.component_library import COMPONENT_ALIASES, COMPONENT_DISPLAY_NAMES
from engine.schemas import (
    ComponentType,
    DefectCategory,
    DefectMetadata,
    DefectType,
    GroundTruth,
    QuestionCategory,
    SceneMetadata,
    VisualTask,
)


class GroundTruthEngine:
    """Computes independent ground-truth answers from generation metadata."""

    def compute(
        self,
        scene: SceneMetadata,
        defect: Optional[DefectMetadata],
        question_category: QuestionCategory,
    ) -> GroundTruth:
        if defect is None:
            if question_category == QuestionCategory.DEFECT_PRESENCE:
                answer = "no"
                aliases = ["no", "none", "normal", "no defect", "no abnormality"]
            elif question_category == QuestionCategory.NORMAL_VS_ABNORMAL:
                answer = "normal"
                aliases = ["normal", "intact", "no corrosion", "healthy"]
            elif question_category in (
                QuestionCategory.COMPONENT_IDENTIFICATION,
                QuestionCategory.DEFECT_IDENTIFICATION,
                QuestionCategory.COMPARATIVE_REASONING,
            ):
                answer = "none"
                aliases = ["none", "normal", "no defect", "all normal"]
            elif question_category == QuestionCategory.LOCALIZATION:
                answer = "none"
                aliases = ["none", "no defect"]
            else:
                answer = "All visible components appear intact, aligned, and free of stains or corrosion."
                aliases = ["normal", "intact", "no defect"]

            return GroundTruth(
                answer=answer,
                accepted_aliases=aliases,
                defect_present=False,
                defect_category=DefectCategory.NONE,
                defect_type=DefectType.NONE,
                component="none",
                location="none",
                bounding_box=None,
                visual_evidence="All visible components appear intact and properly positioned.",
            )

        # Defective scene
        matching_comps = [c for c in scene.components if c.component_id == defect.component_id]
        if not matching_comps:
            raise ValueError(
                f"Contradictory metadata: defect '{defect.defect_id}' references unknown "
                f"component_id '{defect.component_id}' in scene '{scene.scene_id}'."
            )
        if defect.component_type is not None and matching_comps[0].component_type != defect.component_type:
            raise ValueError(
                f"Contradictory metadata: defect '{defect.defect_id}' component_type "
                f"'{defect.component_type.value}' does not match scene component type "
                f"'{matching_comps[0].component_type.value}'."
            )

        comp_type = defect.component_type or matching_comps[0].component_type
        comp_name = COMPONENT_DISPLAY_NAMES.get(comp_type, comp_type.value)
        comp_aliases = list(COMPONENT_ALIASES.get(comp_type, [comp_name]))
        if defect.defect_type == DefectType.OIL_STAIN:
            comp_name = "engine block"
            comp_aliases = list(COMPONENT_ALIASES[ComponentType.ENGINE_BLOCK]) + ["oil stain"]

        location = (
            defect.bounding_box.quadrant_label(scene.width, scene.height)
            if defect.bounding_box
            else "unknown"
        )

        defect_label = defect.defect_type.value.replace("_", " ")
        defect_aliases: List[str] = [defect_label, defect.defect_type.value, defect.defect_category.value.replace("_", " ")]

        if question_category == QuestionCategory.DEFECT_PRESENCE:
            answer = "yes"
            aliases = ["yes", "abnormal", "defect present", defect_label]
        elif question_category == QuestionCategory.DEFECT_IDENTIFICATION:
            answer = defect_label
            aliases = defect_aliases
        elif question_category == QuestionCategory.LOCALIZATION:
            answer = location
            aliases = [location, location.replace("_", " ")]
        elif question_category == QuestionCategory.COMPONENT_IDENTIFICATION:
            answer = comp_name
            aliases = comp_aliases
        elif question_category == QuestionCategory.COMPARATIVE_REASONING:
            answer = f"{comp_name} ({defect_label})"
            aliases = comp_aliases + defect_aliases
        elif question_category == QuestionCategory.EVIDENCE_EXPLANATION:
            answer = defect.visual_evidence
            aliases = defect_aliases + comp_aliases
        else:  # NORMAL_VS_ABNORMAL
            if defect.defect_type == DefectType.CORRODED_TERMINAL:
                answer = "corroded"
                aliases = ["corroded", "corrosion", "abnormal"]
            elif defect.defect_type == DefectType.CRACKED_BELT:
                answer = "cracked"
                aliases = ["cracked", "damaged", "abnormal"]
            else:
                answer = "abnormal"
                aliases = ["abnormal", defect_label, "damaged", "defective"]

        return GroundTruth(
            answer=answer,
            accepted_aliases=aliases,
            defect_present=True,
            defect_category=defect.defect_category,
            defect_type=defect.defect_type,
            component=comp_name,
            location=location,
            bounding_box=defect.bounding_box,
            visual_evidence=defect.visual_evidence,
        )

    def verify_task_ground_truth(self, task: VisualTask) -> Tuple[bool, List[str]]:
        """Recompute ground truth from metadata alone and verify consistency with task.ground_truth."""
        errors: List[str] = []
        try:
            expected = self.compute(
                scene=task.scene_metadata,
                defect=task.defect_metadata,
                question_category=task.question_category,
            )
        except Exception as exc:
            return False, [f"Ground-truth recomputation failed: {exc}"]

        gt = task.ground_truth
        if gt.defect_present != expected.defect_present:
            errors.append(
                f"ground_truth.defect_present ({gt.defect_present}) != expected ({expected.defect_present})."
            )
        if gt.defect_type != expected.defect_type:
            errors.append(
                f"ground_truth.defect_type ({gt.defect_type}) != expected ({expected.defect_type})."
            )
        if gt.defect_category != expected.defect_category:
            errors.append(
                f"ground_truth.defect_category ({gt.defect_category}) != expected ({expected.defect_category})."
            )
        if gt.component != expected.component:
            errors.append(
                f"ground_truth.component ({gt.component}) != expected ({expected.component})."
            )
        if gt.location != expected.location:
            errors.append(
                f"ground_truth.location ({gt.location}) != expected ({expected.location})."
            )
        if gt.bounding_box != expected.bounding_box:
            errors.append("ground_truth.bounding_box does not match expected metadata bounding box.")
        if gt.answer != expected.answer:
            errors.append(
                f"ground_truth.answer ({gt.answer!r}) != expected ({expected.answer!r})."
            )
        return len(errors) == 0, errors
