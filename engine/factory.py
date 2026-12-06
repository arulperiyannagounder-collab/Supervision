"""High-level Visual Task Factory orchestrator."""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import List, Optional
from config.settings import Settings
from engine.defect_injector import DefectInjector
from engine.ground_truth import GroundTruthEngine
from engine.image_renderer import ImageRenderer
from engine.question_generator import QuestionGenerator
from engine.scene_generator import SceneGenerator
from engine.schemas import (
    CounterfactualPair,
    CounterfactualRole,
    DefectType,
    DifficultyLevel,
    QuestionCategory,
    SceneMetadata,
    VisualTask,
)
from engine.task_validator import TaskValidator


class VisualTaskFactory:
    """Generates, renders, annotates, validates, and persists synthetic visual tasks."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.scene_gen = SceneGenerator()
        self.defect_injector = DefectInjector()
        self.renderer = ImageRenderer()
        self.question_gen = QuestionGenerator()
        self.gt_engine = GroundTruthEngine()
        self.validator = TaskValidator()

    def _build_and_persist_task(
        self,
        *,
        task_id: str,
        base_scene: SceneMetadata,
        defect_type: DefectType,
        difficulty: DifficultyLevel,
        seed: int,
        question_category: Optional[QuestionCategory] = None,
        pair_id: Optional[str] = None,
        counterfactual_role: Optional[CounterfactualRole] = None,
        normal_task_id: Optional[str] = None,
        faulty_task_id: Optional[str] = None,
    ) -> VisualTask:
        rel_image_path = f"generated_images/{task_id}.png"
        abs_image_path = self.settings.data_dir / rel_image_path

        mod_scene, defect_meta = self.defect_injector.inject(
            scene=base_scene,
            defect_type=defect_type,
            difficulty=difficulty,
            image_filename=rel_image_path,
            random_seed=seed,
        )

        self.renderer.render(mod_scene, output_path=abs_image_path)
        q_cat, q_text = self.question_gen.generate(
            scene=mod_scene,
            defect=defect_meta,
            difficulty=difficulty,
            random_seed=seed,
            category=question_category,
        )
        gt = self.gt_engine.compute(
            scene=mod_scene,
            defect=defect_meta,
            question_category=q_cat,
        )

        task = VisualTask(
            task_id=task_id,
            image=rel_image_path,
            defect_present=(defect_meta is not None),
            defect_category=gt.defect_category,
            defect_type=gt.defect_type,
            component=gt.component,
            bounding_box=gt.bounding_box,
            question=q_text,
            question_category=q_cat,
            difficulty=difficulty,
            random_seed=seed,
            ground_truth=gt,
            scene_metadata=mod_scene,
            defect_metadata=defect_meta,
            pair_id=pair_id,
            counterfactual_role=counterfactual_role,
            normal_task_id=normal_task_id,
            faulty_task_id=faulty_task_id,
        )

        self.validator.validate_task(task, self.settings.data_dir)
        task_path = self.settings.tasks_dir / f"{task_id}.json"
        task_path.write_text(task.model_dump_json(indent=2), encoding="utf-8")
        return task

    def generate_batch(
        self,
        count: int = 10,
        defect_types: Optional[List[DefectType]] = None,
        difficulties: Optional[List[DifficultyLevel]] = None,
        normal_ratio: float = 0.25,
        base_seed: int = 1000,
        question_category: Optional[QuestionCategory] = None,
    ) -> List[VisualTask]:
        self.settings.ensure_directories()
        rng = random.Random(base_seed)

        available_defects = [
            d for d in (defect_types or list(DefectType)) if d != DefectType.NONE
        ]
        available_diffs = difficulties or list(DifficultyLevel)

        existing = sorted(self.settings.tasks_dir.glob("AUTO_*.json"))
        start_idx = len(existing) + 1

        tasks: List[VisualTask] = []
        for i in range(count):
            idx = start_idx + i
            task_id = f"AUTO_{idx:04d}"
            seed = base_seed + idx * 17 + rng.randint(1, 999)

            is_normal = (rng.random() < normal_ratio) or (not available_defects)
            chosen_defect = DefectType.NONE if is_normal else rng.choice(available_defects)
            chosen_diff = rng.choice(available_diffs)

            base_scene = self.scene_gen.generate_scene(scene_id=task_id, random_seed=seed)
            task = self._build_and_persist_task(
                task_id=task_id,
                base_scene=base_scene,
                defect_type=chosen_defect,
                difficulty=chosen_diff,
                seed=seed,
                question_category=question_category,
            )
            tasks.append(task)

        return tasks

    def generate_counterfactual_pairs(
        self,
        pair_count: int = 5,
        defect_types: Optional[List[DefectType]] = None,
        difficulties: Optional[List[DifficultyLevel]] = None,
        base_seed: int = 1000,
        question_category: Optional[QuestionCategory] = None,
    ) -> List[CounterfactualPair]:
        """Generate reproducible normal/faulty counterfactual pairs from identical base scenes."""
        self.settings.ensure_directories()
        rng = random.Random(base_seed)

        available_defects = [
            d for d in (defect_types or list(DefectType)) if d != DefectType.NONE
        ]
        if not available_defects:
            raise ValueError("At least one non-none DefectType is required for counterfactual pairs.")
        available_diffs = difficulties or list(DifficultyLevel)

        existing_tasks = sorted(self.settings.tasks_dir.glob("AUTO_*.json"))
        next_task_idx = len(existing_tasks) + 1
        existing_pairs = sorted(self.settings.pairs_dir.glob("PAIR_*.json"))
        start_pair_idx = len(existing_pairs) + 1

        pairs: List[CounterfactualPair] = []
        for i in range(pair_count):
            pair_idx = start_pair_idx + i
            pair_id = f"PAIR_{pair_idx:04d}"
            normal_task_id = f"AUTO_{next_task_idx:04d}"
            faulty_task_id = f"AUTO_{next_task_idx + 1:04d}"
            next_task_idx += 2

            seed = base_seed + pair_idx * 31 + rng.randint(1, 999)
            chosen_defect = rng.choice(available_defects)
            chosen_diff = rng.choice(available_diffs)

            base_scene = self.scene_gen.generate_scene(scene_id=pair_id, random_seed=seed)

            normal_task = self._build_and_persist_task(
                task_id=normal_task_id,
                base_scene=base_scene,
                defect_type=DefectType.NONE,
                difficulty=chosen_diff,
                seed=seed,
                question_category=question_category,
                pair_id=pair_id,
                counterfactual_role=CounterfactualRole.NORMAL,
                normal_task_id=normal_task_id,
                faulty_task_id=faulty_task_id,
            )
            faulty_task = self._build_and_persist_task(
                task_id=faulty_task_id,
                base_scene=base_scene,
                defect_type=chosen_defect,
                difficulty=chosen_diff,
                seed=seed,
                question_category=question_category,
                pair_id=pair_id,
                counterfactual_role=CounterfactualRole.FAULTY,
                normal_task_id=normal_task_id,
                faulty_task_id=faulty_task_id,
            )

            pair = CounterfactualPair(
                pair_id=pair_id,
                random_seed=seed,
                defect_type=chosen_defect,
                difficulty=chosen_diff,
                normal_task_id=normal_task_id,
                faulty_task_id=faulty_task_id,
                normal_task=normal_task,
                faulty_task=faulty_task,
            )
            pair_path = self.settings.pairs_dir / f"{pair_id}.json"
            pair_path.write_text(pair.model_dump_json(indent=2), encoding="utf-8")
            pairs.append(pair)

        return pairs

    def load_all_pairs(self) -> List[CounterfactualPair]:
        self.settings.ensure_directories()
        pairs: List[CounterfactualPair] = []
        for path in sorted(self.settings.pairs_dir.glob("PAIR_*.json")):
            try:
                pairs.append(CounterfactualPair.model_validate_json(path.read_text(encoding="utf-8")))
            except Exception:
                continue
        return pairs

    def load_all_tasks(self) -> List[VisualTask]:
        self.settings.ensure_directories()
        tasks: List[VisualTask] = []
        for path in sorted(self.settings.tasks_dir.glob("AUTO_*.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                tasks.append(VisualTask.model_validate(data))
            except Exception:
                continue
        return tasks
