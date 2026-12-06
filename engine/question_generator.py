"""Automated visual reasoning question generator."""

from __future__ import annotations

import random
from typing import Optional
from engine.schemas import (
    DefectMetadata,
    DefectType,
    DifficultyLevel,
    QuestionCategory,
    SceneMetadata,
)


class QuestionGenerator:
    """Generates varied, image-grounded visual reasoning questions."""

    def generate(
        self,
        scene: SceneMetadata,
        defect: Optional[DefectMetadata],
        difficulty: DifficultyLevel,
        random_seed: int,
        category: Optional[QuestionCategory] = None,
    ) -> tuple[QuestionCategory, str]:
        rng = random.Random(random_seed + 303)

        if category is None:
            if defect is None:
                pool = [
                    QuestionCategory.DEFECT_PRESENCE,
                    QuestionCategory.NORMAL_VS_ABNORMAL,
                    QuestionCategory.COMPARATIVE_REASONING,
                    QuestionCategory.EVIDENCE_EXPLANATION,
                ]
            else:
                pool = list(QuestionCategory)
            category = rng.choice(pool)

        if category == QuestionCategory.DEFECT_PRESENCE:
            prompts = {
                DifficultyLevel.EASY: "Does this engine image contain a visible abnormality? Answer yes or no and briefly explain.",
                DifficultyLevel.MEDIUM: "Inspect the engine bay carefully. Does this image show any visible defect or abnormality?",
                DifficultyLevel.HARD: "Examine all fasteners, hoses, belts, caps, and terminals. Is any visible abnormality present?",
            }
            return category, prompts[difficulty]

        if category == QuestionCategory.DEFECT_IDENTIFICATION:
            return category, "What visible defect can you identify in this engine bay image?"

        if category == QuestionCategory.LOCALIZATION:
            return (
                category,
                "Where is the suspected defect located? Specify the image quadrant (e.g., upper_left, upper_right, lower_left, lower_right, center) and approximate bounding box [x, y, width, height].",
            )

        if category == QuestionCategory.COMPONENT_IDENTIFICATION:
            return category, "Which engine component appears abnormal, damaged, misplaced, or missing?"

        if category == QuestionCategory.COMPARATIVE_REASONING:
            return (
                category,
                "Which component differs from its expected normal condition or alignment, or confirm if all components appear normal?",
            )

        if category == QuestionCategory.EVIDENCE_EXPLANATION:
            return category, "What visual evidence in the engine bay supports whether a defect is present or absent?"

        # NORMAL_VS_ABNORMAL
        if defect is not None and defect.defect_type == DefectType.CORRODED_TERMINAL:
            return category, "Is the battery terminal visually normal or corroded?"
        if defect is not None and defect.defect_type == DefectType.CRACKED_BELT:
            return category, "Is the drive belt visually normal or cracked?"
        if defect is not None and defect.defect_type in (DefectType.DAMAGED_HOSE, DefectType.DISPLACED_HOSE):
            return category, "Is the coolant hose visually normal or abnormal?"
        return category, "Is the battery terminal visually normal or corroded?"
