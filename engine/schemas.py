"""Shared Pydantic schemas for AutoSight AI.

Defines the canonical data models for synthetic engine scenes, injected defects,
generated visual tasks, independent ground truth, validation results, and
benchmark evaluations.
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, model_validator


class ComponentType(str, Enum):
    ENGINE_BLOCK = "engine_block"
    BATTERY = "battery"
    BATTERY_TERMINAL = "battery_terminal"
    HOSE = "hose"
    BELT = "belt"
    CONNECTOR = "connector"
    CLAMP = "clamp"
    CAP = "cap"
    BOLT = "bolt"


class DefectCategory(str, Enum):
    NONE = "none"
    MISSING_COMPONENT = "missing_component"
    MISPLACED_COMPONENT = "misplaced_component"
    VISIBLE_DAMAGE = "visible_damage"
    ABNORMAL_APPEARANCE = "abnormal_appearance"


class DefectType(str, Enum):
    NONE = "none"
    MISSING_BOLT = "missing_bolt"
    MISSING_CAP = "missing_cap"
    MISSING_CLAMP = "missing_clamp"
    DISPLACED_HOSE = "displaced_hose"
    MISPLACED_CONNECTOR = "misplaced_connector"
    CRACKED_BELT = "cracked_belt"
    DAMAGED_HOSE = "damaged_hose"
    OIL_STAIN = "oil_stain"
    CORRODED_TERMINAL = "corroded_terminal"


class SeverityLabel(str, Enum):
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class QuestionCategory(str, Enum):
    DEFECT_PRESENCE = "defect_presence"
    DEFECT_IDENTIFICATION = "defect_identification"
    LOCALIZATION = "localization"
    COMPONENT_IDENTIFICATION = "component_identification"
    COMPARATIVE_REASONING = "comparative_reasoning"
    EVIDENCE_EXPLANATION = "evidence_explanation"
    NORMAL_VS_ABNORMAL = "normal_vs_abnormal"


class DifficultyLevel(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class EvaluationMode(str, Enum):
    LIVE_NVIDIA = "live_nvidia"
    OFFLINE_VALIDATION = "offline_validation"


class CounterfactualRole(str, Enum):
    NORMAL = "normal"
    FAULTY = "faulty"


class BoundingBox(BaseModel):
    """Axis-aligned bounding box in pixel coordinates."""

    x: int = Field(..., ge=0)
    y: int = Field(..., ge=0)
    width: int = Field(..., gt=0)
    height: int = Field(..., gt=0)

    @property
    def x2(self) -> int:
        return self.x + self.width

    @property
    def y2(self) -> int:
        return self.y + self.height

    @property
    def area(self) -> int:
        return self.width * self.height

    def center(self) -> tuple[float, float]:
        return (self.x + self.width / 2.0, self.y + self.height / 2.0)

    def within_bounds(self, img_width: int, img_height: int) -> bool:
        return (
            self.x >= 0
            and self.y >= 0
            and self.x2 <= img_width
            and self.y2 <= img_height
        )

    def quadrant_label(self, img_width: int, img_height: int) -> str:
        cx, cy = self.center()
        v = "upper" if cy < img_height / 2.0 else "lower"
        h = "left" if cx < img_width / 2.0 else "right"
        if abs(cx - img_width / 2.0) < img_width * 0.12 and abs(cy - img_height / 2.0) < img_height * 0.12:
            return "center"
        return f"{v}_{h}"

    def iou(self, other: "BoundingBox") -> float:
        inter_x1 = max(self.x, other.x)
        inter_y1 = max(self.y, other.y)
        inter_x2 = min(self.x2, other.x2)
        inter_y2 = min(self.y2, other.y2)

        if inter_x2 <= inter_x1 or inter_y2 <= inter_y1:
            return 0.0

        inter_area = (inter_x2 - inter_x1) * (inter_y2 - inter_y1)
        union_area = self.area + other.area - inter_area
        if union_area <= 0:
            return 0.0
        return round(inter_area / union_area, 4)


class ComponentSpec(BaseModel):
    """Represents a single automotive component in a synthetic scene."""

    component_id: str
    component_type: ComponentType
    label: str
    bbox: BoundingBox
    normal_state: str = "intact"
    present: bool = True
    attributes: Dict[str, Any] = Field(default_factory=dict)


class SceneMetadata(BaseModel):
    """Deterministic metadata describing a generated synthetic engine-bay scene."""

    scene_id: str
    random_seed: int
    width: int = 800
    height: int = 600
    background_style: str
    lighting_mode: str
    lighting_brightness: float
    camera_offset_x: int = 0
    camera_offset_y: int = 0
    scale_factor: float = 1.0
    components: List[ComponentSpec] = Field(default_factory=list)


class DefectMetadata(BaseModel):
    """Metadata for a single controlled visual defect injected into a scene."""

    defect_id: str
    defect_category: DefectCategory
    defect_type: DefectType
    component_id: str
    component_type: Optional[ComponentType] = None
    original_coordinates: Optional[BoundingBox] = None
    modified_coordinates: Optional[BoundingBox] = None
    bounding_box: Optional[BoundingBox] = None
    severity: SeverityLabel = SeverityLabel.MEDIUM
    description: str
    visual_evidence: str
    image_filename: str
    random_seed: int


class GroundTruth(BaseModel):
    """Independently computed ground truth derived strictly from generation metadata."""

    answer: str
    accepted_aliases: List[str] = Field(default_factory=list)
    defect_present: bool
    defect_category: DefectCategory = DefectCategory.NONE
    defect_type: DefectType = DefectType.NONE
    component: str = "none"
    location: str = "none"
    bounding_box: Optional[BoundingBox] = None
    visual_evidence: str = "All visible components appear intact and properly positioned."


class VisualTask(BaseModel):
    """Complete self-contained visual reasoning challenge package."""

    task_id: str
    image: str
    scene_type: str = "engine_bay"
    defect_present: bool
    defect_category: DefectCategory = DefectCategory.NONE
    defect_type: DefectType = DefectType.NONE
    component: str = "none"
    bounding_box: Optional[BoundingBox] = None
    question: str
    question_category: QuestionCategory
    difficulty: DifficultyLevel = DifficultyLevel.MEDIUM
    random_seed: int
    ground_truth: GroundTruth
    scene_metadata: SceneMetadata
    defect_metadata: Optional[DefectMetadata] = None
    validation_status: str = "pending"
    validation_errors: List[str] = Field(default_factory=list)
    pair_id: Optional[str] = None
    counterfactual_role: Optional[CounterfactualRole] = None
    normal_task_id: Optional[str] = None
    faulty_task_id: Optional[str] = None

    @model_validator(mode="after")
    def check_question_non_empty(self) -> "VisualTask":
        if not self.question.strip():
            raise ValueError("Task question must be non-empty.")
        return self


class CounterfactualPair(BaseModel):
    """Paired normal and faulty VisualTasks synthesized from the exact same base scene."""

    pair_id: str
    random_seed: int
    defect_type: DefectType
    difficulty: DifficultyLevel
    normal_task_id: str
    faulty_task_id: str
    normal_task: VisualTask
    faulty_task: VisualTask
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class VisualValidationResult(BaseModel):
    """Structured result from structural, ground-truth, and pixel-level defect validation."""

    valid: bool
    task_id: str
    pair_id: Optional[str] = None
    defect_type: DefectType = DefectType.NONE
    structural_checks_passed: bool = True
    pixel_checks_passed: Optional[bool] = None
    pair_checks_passed: Optional[bool] = None
    ground_truth_checks_passed: bool = True
    roi_mean_delta: Optional[float] = None
    roi_changed_fraction: Optional[float] = None
    outside_changed_fraction: Optional[float] = None
    evidence: str = ""
    errors: List[str] = Field(default_factory=list)
    limitations_note: str = (
        "Pixel-level verification confirms localized visual change consistent with synthetic "
        "rendering rules; it does not constitute semantic recognition or mechanical diagnosis."
    )


class NormalizedPrediction(BaseModel):
    """Structured prediction extracted from a VLM's free-form response."""

    raw_text: str
    defect_present: Optional[bool] = None
    defect_category: Optional[str] = None
    defect_type: Optional[str] = None
    component: Optional[str] = None
    location_label: Optional[str] = None
    predicted_bbox: Optional[BoundingBox] = None
    explanation: str = ""
    short_answer: str = ""


class EvaluationResult(BaseModel):
    """Evaluation record for a single task."""

    task_id: str
    mode: EvaluationMode
    model_name: str
    success: bool
    error_message: Optional[str] = None
    latency_ms: float = 0.0
    raw_response: str = ""
    normalized_prediction: Optional[NormalizedPrediction] = None
    detection_correct: Optional[bool] = None
    classification_correct: Optional[bool] = None
    component_correct: Optional[bool] = None
    localization_iou: Optional[float] = None
    localization_correct: Optional[bool] = None
    explanation_score: Optional[float] = None
    overall_correct: bool = False
    difficulty: DifficultyLevel = DifficultyLevel.MEDIUM
    defect_type: DefectType = DefectType.NONE
    question_category: QuestionCategory = QuestionCategory.DEFECT_PRESENCE
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
