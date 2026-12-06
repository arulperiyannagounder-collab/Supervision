"""Deterministic task package, counterfactual pair, and defect-pixel validator."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, List, Optional, Set, Tuple
import numpy as np
from PIL import Image

from engine.ground_truth import GroundTruthEngine
from engine.schemas import (
    BoundingBox,
    CounterfactualPair,
    CounterfactualRole,
    DefectCategory,
    DefectType,
    VisualTask,
    VisualValidationResult,
)


def _load_rgb_array(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB"), dtype=np.float32)


def _luma(arr: np.ndarray) -> np.ndarray:
    return 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]


def _roi_stats(
    normal_arr: np.ndarray,
    faulty_arr: np.ndarray,
    box: BoundingBox,
) -> Tuple[float, float, float, int]:
    """Return (mean_abs_diff, changed_fraction, mean_luma_delta, bright_pixel_count) inside box."""
    n_roi = normal_arr[box.y : box.y2, box.x : box.x2]
    f_roi = faulty_arr[box.y : box.y2, box.x : box.x2]
    if n_roi.size == 0 or f_roi.size == 0:
        return 0.0, 0.0, 0.0, 0

    abs_diff = np.abs(f_roi - n_roi).mean(axis=2)
    changed_fraction = float((abs_diff > 4.0).mean())
    mean_abs_diff = float(abs_diff.mean())

    n_luma = _luma(n_roi)
    f_luma = _luma(f_roi)
    luma_delta = f_luma - n_luma
    mean_luma_delta = float(luma_delta.mean())
    bright_pixels = int((luma_delta >= 20.0).sum())
    return mean_abs_diff, changed_fraction, mean_luma_delta, bright_pixels


class TaskValidator:
    """Validates generated visual tasks, ground truth, counterfactual pairs, and rendered defects."""

    def __init__(self) -> None:
        self.gt_engine = GroundTruthEngine()

    def validate_task(
        self,
        task: VisualTask,
        data_root: Path,
        seen_task_ids: Optional[Set[str]] = None,
    ) -> Tuple[bool, List[str]]:
        errors: List[str] = []

        if not task.task_id.strip():
            errors.append("task_id is empty.")
        if seen_task_ids is not None:
            if task.task_id in seen_task_ids:
                errors.append(f"Duplicate task_id: {task.task_id}")
            seen_task_ids.add(task.task_id)

        if not task.question.strip():
            errors.append("Question is empty.")

        if not task.ground_truth.answer.strip():
            errors.append("Ground truth answer is empty.")

        # Image existence and dimension check
        img_path = data_root / task.image
        if not img_path.exists():
            errors.append(f"Image file missing: {img_path}")
        else:
            try:
                with Image.open(img_path) as im:
                    w, h = im.size
                    im.verify()
                if w != task.scene_metadata.width or h != task.scene_metadata.height:
                    errors.append(
                        f"Image dimensions ({w}x{h}) do not match scene_metadata "
                        f"({task.scene_metadata.width}x{task.scene_metadata.height})."
                    )
            except Exception as exc:
                errors.append(f"Failed to read image {img_path}: {exc}")

        # Component bounding box bounds check
        img_w = task.scene_metadata.width
        img_h = task.scene_metadata.height
        for comp in task.scene_metadata.components:
            if not comp.bbox.within_bounds(img_w, img_h):
                errors.append(f"Component {comp.component_id} bbox out of bounds: {comp.bbox}")

        if task.bounding_box is not None and not task.bounding_box.within_bounds(img_w, img_h):
            errors.append(f"Task bounding_box out of bounds: {task.bounding_box}")

        # Normal vs defective consistency
        if not task.defect_present:
            if task.defect_type != DefectType.NONE:
                errors.append(f"Normal task has non-none defect_type: {task.defect_type}")
            if task.defect_category != DefectCategory.NONE:
                errors.append(f"Normal task has non-none defect_category: {task.defect_category}")
            if task.defect_metadata is not None:
                errors.append("Normal task must not contain defect_metadata.")
            if task.ground_truth.defect_present:
                errors.append("Normal task ground_truth.defect_present must be False.")
        else:
            if task.defect_metadata is None:
                errors.append("Defective task is missing defect_metadata.")
            else:
                if task.defect_metadata.defect_type != task.defect_type:
                    errors.append("Task defect_type does not match defect_metadata.defect_type.")
                if task.defect_metadata.defect_category != task.defect_category:
                    errors.append("Task defect_category does not match defect_metadata.defect_category.")
                if task.bounding_box != task.defect_metadata.bounding_box:
                    errors.append("Task bounding_box does not match defect_metadata.bounding_box.")
            if not task.ground_truth.defect_present:
                errors.append("Defective task ground_truth.defect_present must be True.")

        # Independent ground-truth consistency check
        gt_ok, gt_errs = self.gt_engine.verify_task_ground_truth(task)
        if not gt_ok:
            errors.extend(gt_errs)

        is_valid = len(errors) == 0
        task.validation_status = "passed" if is_valid else "failed"
        task.validation_errors = errors
        return is_valid, errors

    def validate_visual_defect(
        self,
        faulty_task: VisualTask,
        normal_task: VisualTask,
        data_root: Path,
    ) -> VisualValidationResult:
        """Verify pixel-level defect rendering against the paired normal counterfactual image."""
        errors: List[str] = []
        if not faulty_task.defect_present or faulty_task.defect_metadata is None:
            return VisualValidationResult(
                valid=False,
                task_id=faulty_task.task_id,
                pair_id=faulty_task.pair_id,
                defect_type=faulty_task.defect_type,
                structural_checks_passed=False,
                pixel_checks_passed=False,
                errors=["Faulty task has no defect_metadata to validate."],
            )

        normal_img_path = data_root / normal_task.image
        faulty_img_path = data_root / faulty_task.image
        try:
            normal_arr = _load_rgb_array(normal_img_path)
            faulty_arr = _load_rgb_array(faulty_img_path)
        except Exception as exc:
            return VisualValidationResult(
                valid=False,
                task_id=faulty_task.task_id,
                pair_id=faulty_task.pair_id,
                defect_type=faulty_task.defect_type,
                structural_checks_passed=False,
                pixel_checks_passed=False,
                errors=[f"Unable to load counterfactual images: {exc}"],
            )

        if normal_arr.shape != faulty_arr.shape:
            return VisualValidationResult(
                valid=False,
                task_id=faulty_task.task_id,
                pair_id=faulty_task.pair_id,
                defect_type=faulty_task.defect_type,
                structural_checks_passed=False,
                pixel_checks_passed=False,
                errors=[f"Image shape mismatch: normal={normal_arr.shape}, faulty={faulty_arr.shape}."],
            )

        dmeta = faulty_task.defect_metadata
        bbox = faulty_task.bounding_box or dmeta.bounding_box
        if bbox is None:
            return VisualValidationResult(
                valid=False,
                task_id=faulty_task.task_id,
                pair_id=faulty_task.pair_id,
                defect_type=faulty_task.defect_type,
                structural_checks_passed=False,
                pixel_checks_passed=False,
                errors=["Missing defect bounding_box for pixel validation."],
            )

        mean_delta, changed_frac, luma_delta, bright_px = _roi_stats(normal_arr, faulty_arr, bbox)

        # Isolation check outside defect region (+32px margin)
        h, w = normal_arr.shape[:2]
        outside_mask = np.ones((h, w), dtype=bool)
        boxes = [bbox]
        if dmeta.original_coordinates is not None:
            boxes.append(dmeta.original_coordinates)
        if dmeta.modified_coordinates is not None:
            boxes.append(dmeta.modified_coordinates)
        for b in boxes:
            y1 = max(0, b.y - 32)
            y2 = min(h, b.y2 + 32)
            x1 = max(0, b.x - 32)
            x2 = min(w, b.x2 + 32)
            outside_mask[y1:y2, x1:x2] = False

        full_abs_diff = np.abs(faulty_arr - normal_arr).mean(axis=2)
        outside_changed_frac = (
            float((full_abs_diff[outside_mask] > 4.0).mean()) if outside_mask.any() else 0.0
        )
        if outside_changed_frac > 0.005:
            errors.append(
                f"Unexpected pixel differences outside target defect region (fraction={outside_changed_frac:.4f})."
            )

        # Defect-specific deterministic visual checks
        dtype = faulty_task.defect_type
        evidence_parts: List[str] = [
            f"roi_mean_delta={mean_delta:.2f}",
            f"roi_changed_frac={changed_frac:.3f}",
            f"luma_delta={luma_delta:.2f}",
        ]

        if changed_frac < 0.01 or mean_delta < 1.0:
            errors.append(
                f"Defect '{dtype.value}' is visually invisible or negligible in target bbox "
                f"(changed_fraction={changed_frac:.4f}, mean_delta={mean_delta:.2f})."
            )
        elif dtype == DefectType.OIL_STAIN:
            if luma_delta > -3.5 or changed_frac < 0.06:
                errors.append(
                    f"Oil stain check failed: expected darkened patch (luma_delta={luma_delta:.2f}, "
                    f"changed_frac={changed_frac:.3f})."
                )
        elif dtype == DefectType.CORRODED_TERMINAL:
            n_roi = normal_arr[bbox.y : bbox.y2, bbox.x : bbox.x2]
            f_roi = faulty_arr[bbox.y : bbox.y2, bbox.x : bbox.x2]
            green_delta = float((f_roi[:, :, 1] - n_roi[:, :, 1]).mean())
            std_delta = float(_luma(f_roi).std() - _luma(n_roi).std())
            evidence_parts.append(f"green_delta={green_delta:.2f}")
            evidence_parts.append(f"std_delta={std_delta:.2f}")
            if (green_delta < 1.0 and std_delta < 2.5) or changed_frac < 0.03:
                errors.append(
                    f"Corrosion check failed: expected cyan/granular buildup "
                    f"(green_delta={green_delta:.2f}, std_delta={std_delta:.2f}, changed_frac={changed_frac:.3f})."
                )
        elif dtype in (DefectType.DISPLACED_HOSE, DefectType.MISPLACED_CONNECTOR):
            orig = dmeta.original_coordinates
            mod = dmeta.modified_coordinates
            if orig is None or mod is None or orig == mod:
                errors.append(f"{dtype.value} requires distinct original_coordinates and modified_coordinates.")
            else:
                _, orig_changed, _, _ = _roi_stats(normal_arr, faulty_arr, orig)
                _, mod_changed, _, _ = _roi_stats(normal_arr, faulty_arr, mod)
                evidence_parts.append(f"orig_changed={orig_changed:.3f}")
                evidence_parts.append(f"mod_changed={mod_changed:.3f}")
                if orig_changed < 0.04 or mod_changed < 0.04:
                    errors.append(
                        f"{dtype.value} check failed: expected changes at both original ({orig_changed:.3f}) "
                        f"and modified ({mod_changed:.3f}) positions."
                    )
        elif dtype in (DefectType.CRACKED_BELT, DefectType.DAMAGED_HOSE):
            evidence_parts.append(f"bright_diff_px={bright_px}")
            if bright_px < 8:
                errors.append(
                    f"{dtype.value} check failed: expected pale fracture/tear pixels (bright_px={bright_px})."
                )
        elif dtype in (DefectType.MISSING_BOLT, DefectType.MISSING_CAP, DefectType.MISSING_CLAMP):
            target_comps = [
                c for c in faulty_task.scene_metadata.components if c.component_id == dmeta.component_id
            ]
            if not target_comps or target_comps[0].present:
                errors.append(f"{dtype.value} component '{dmeta.component_id}' is still marked present=True.")
            if changed_frac < 0.06 or mean_delta < 4.0:
                errors.append(
                    f"{dtype.value} removal check failed: insufficient pixel change at vacated seat "
                    f"(changed_frac={changed_frac:.3f}, mean_delta={mean_delta:.2f})."
                )

        pixel_ok = len(errors) == 0
        return VisualValidationResult(
            valid=pixel_ok,
            task_id=faulty_task.task_id,
            pair_id=faulty_task.pair_id,
            defect_type=dtype,
            structural_checks_passed=True,
            pixel_checks_passed=pixel_ok,
            ground_truth_checks_passed=True,
            roi_mean_delta=round(mean_delta, 3),
            roi_changed_fraction=round(changed_frac, 4),
            outside_changed_fraction=round(outside_changed_frac, 6),
            evidence=", ".join(evidence_parts),
            errors=errors,
        )

    def validate_counterfactual_pair(
        self,
        pair: CounterfactualPair,
        data_root: Path,
    ) -> VisualValidationResult:
        """Validate pair metadata consistency, ground truth independence, and visual fault rendering."""
        errors: List[str] = []
        nt = pair.normal_task
        ft = pair.faulty_task

        n_ok, n_errs = self.validate_task(nt, data_root)
        f_ok, f_errs = self.validate_task(ft, data_root)
        if not n_ok:
            errors.extend([f"[normal:{nt.task_id}] {e}" for e in n_errs])
        if not f_ok:
            errors.extend([f"[faulty:{ft.task_id}] {e}" for e in f_errs])

        # Pair linkage checks
        if nt.task_id != pair.normal_task_id or ft.task_id != pair.faulty_task_id:
            errors.append("Pair task IDs do not match embedded normal_task / faulty_task IDs.")
        if nt.pair_id != pair.pair_id or ft.pair_id != pair.pair_id:
            errors.append("Task pair_id fields do not match CounterfactualPair.pair_id.")
        if nt.counterfactual_role != CounterfactualRole.NORMAL:
            errors.append("normal_task must have counterfactual_role='normal'.")
        if ft.counterfactual_role != CounterfactualRole.FAULTY:
            errors.append("faulty_task must have counterfactual_role='faulty'.")
        if nt.defect_present or nt.defect_type != DefectType.NONE:
            errors.append("Normal pair member must not contain a defect.")
        if not ft.defect_present or ft.defect_type != pair.defect_type:
            errors.append("Faulty pair member defect_type does not match pair.defect_type.")

        # Shared base-scene consistency
        ns = nt.scene_metadata
        fs = ft.scene_metadata
        if nt.random_seed != ft.random_seed or nt.random_seed != pair.random_seed:
            errors.append("Pair tasks do not share the same random_seed.")
        for field in (
            "background_style",
            "lighting_mode",
            "lighting_brightness",
            "camera_offset_x",
            "camera_offset_y",
            "scale_factor",
        ):
            if getattr(ns, field) != getattr(fs, field):
                errors.append(f"Pair scene mismatch on '{field}'.")

        if len(ns.components) != len(fs.components):
            errors.append("Pair tasks have differing component counts.")
        else:
            target_comp_id = ft.defect_metadata.component_id if ft.defect_metadata else None
            for nc, fc in zip(ns.components, fs.components):
                if nc.component_id != fc.component_id or nc.component_type != fc.component_type:
                    errors.append(f"Component mismatch: {nc.component_id} vs {fc.component_id}.")
                elif nc.component_id != target_comp_id and nc.bbox != fc.bbox:
                    errors.append(
                        f"Unrelated component '{nc.component_id}' shifted between normal and faulty pair."
                    )

        pixel_res = self.validate_visual_defect(ft, nt, data_root)
        if not pixel_res.valid:
            errors.extend(pixel_res.errors)

        gt_ok = (
            self.gt_engine.verify_task_ground_truth(nt)[0]
            and self.gt_engine.verify_task_ground_truth(ft)[0]
        )

        return VisualValidationResult(
            valid=len(errors) == 0,
            task_id=ft.task_id,
            pair_id=pair.pair_id,
            defect_type=pair.defect_type,
            structural_checks_passed=(n_ok and f_ok),
            pixel_checks_passed=pixel_res.pixel_checks_passed,
            pair_checks_passed=(len(errors) == 0),
            ground_truth_checks_passed=gt_ok,
            roi_mean_delta=pixel_res.roi_mean_delta,
            roi_changed_fraction=pixel_res.roi_changed_fraction,
            outside_changed_fraction=pixel_res.outside_changed_fraction,
            evidence=pixel_res.evidence,
            errors=errors,
        )

    def validate_batch(self, tasks: Iterable[VisualTask], data_root: Path) -> dict:
        seen: Set[str] = set()
        total = 0
        passed = 0
        failed_details = []
        for t in tasks:
            total += 1
            ok, errs = self.validate_task(t, data_root, seen_task_ids=seen)
            if ok:
                passed += 1
            else:
                failed_details.append({"task_id": t.task_id, "errors": errs})
        return {
            "total": total,
            "passed": passed,
            "failed": total - passed,
            "failures": failed_details,
        }
