"""Deterministic answer normalization for VLM responses."""

from __future__ import annotations

import json
import re
from typing import Dict, List, Optional
from engine.component_library import COMPONENT_ALIASES, COMPONENT_DISPLAY_NAMES
from engine.schemas import BoundingBox, DefectType, NormalizedPrediction

DEFECT_SYNONYMS: Dict[DefectType, List[str]] = {
    DefectType.MISSING_BOLT: ["missing bolt", "missing fastener", "empty bolt hole", "absent bolt"],
    DefectType.MISSING_CAP: ["missing cap", "missing filler cap", "open filler neck", "no cap"],
    DefectType.MISSING_CLAMP: ["missing clamp", "missing hose clamp", "unclamped hose", "no clamp"],
    DefectType.DISPLACED_HOSE: ["displaced hose", "misaligned hose", "detached hose", "shifted hose"],
    DefectType.MISPLACED_CONNECTOR: ["misplaced connector", "unplugged connector", "disconnected connector", "offset connector"],
    DefectType.CRACKED_BELT: ["cracked belt", "belt crack", "frayed belt", "damaged belt"],
    DefectType.DAMAGED_HOSE: ["damaged hose", "torn hose", "split hose", "hose tear", "abraded hose"],
    DefectType.OIL_STAIN: ["oil stain", "oil leak", "oil spill", "dark stain", "grease stain"],
    DefectType.CORRODED_TERMINAL: ["corroded terminal", "corrosion", "battery corrosion", "oxidized terminal", "corroded"],
}

QUADRANTS = ["upper_left", "upper_right", "lower_left", "lower_right", "center"]


def _extract_bbox(text: str) -> Optional[BoundingBox]:
    # Try JSON or bracketed [x, y, w, h]
    match = re.search(r"\[\s*(\d{1,4})\s*,\s*(\d{1,4})\s*,\s*(\d{1,4})\s*,\s*(\d{1,4})\s*\]", text)
    if match:
        x, y, w, h = (int(match.group(i)) for i in range(1, 5))
        if w > 0 and h > 0:
            return BoundingBox(x=x, y=y, width=w, height=h)

    # Try key-value pattern x=120, y=80, width=40, height=40
    kv = re.search(
        r"x\s*[:=]\s*(\d{1,4}).*?y\s*[:=]\s*(\d{1,4}).*?(?:w|width)\s*[:=]\s*(\d{1,4}).*?(?:h|height)\s*[:=]\s*(\d{1,4})",
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if kv:
        x, y, w, h = (int(kv.group(i)) for i in range(1, 5))
        if w > 0 and h > 0:
            return BoundingBox(x=x, y=y, width=w, height=h)
    return None


class AnswerNormalizer:
    """Extracts structured fields from free-form or JSON VLM responses."""

    def normalize(self, raw_text: str) -> NormalizedPrediction:
        text = (raw_text or "").strip()
        lower = text.lower()

        # Optional JSON payload extraction
        parsed_json = None
        if "{" in text and "}" in text:
            try:
                j_start = text.index("{")
                j_end = text.rindex("}") + 1
                parsed_json = json.loads(text[j_start:j_end])
            except Exception:
                parsed_json = None

        # 1. Defect presence
        defect_present: Optional[bool] = None
        if parsed_json and isinstance(parsed_json.get("defect_present"), bool):
            defect_present = parsed_json["defect_present"]
        else:
            if re.search(r"\b(no visible defect|no defect|no abnormality|all normal|appears normal|^no\b)\b", lower):
                defect_present = False
            elif re.search(r"\b(yes|defect present|abnormal|missing|cracked|damaged|corroded|displaced|misplaced|stain)\b", lower):
                defect_present = True

        # 2. Defect type
        detected_defect: Optional[str] = None
        if defect_present is False:
            detected_defect = DefectType.NONE.value
        else:
            for dtype, syns in DEFECT_SYNONYMS.items():
                if any(s in lower for s in syns):
                    detected_defect = dtype.value
                    break

        # 3. Component
        detected_comp: Optional[str] = None
        for ctype, aliases in COMPONENT_ALIASES.items():
            if any(re.search(rf"\b{re.escape(a)}\b", lower) for a in aliases):
                detected_comp = COMPONENT_DISPLAY_NAMES[ctype]
                break

        # 4. Quadrant
        detected_quad: Optional[str] = None
        norm_quad_text = lower.replace(" ", "_")
        for q in QUADRANTS:
            if q in norm_quad_text:
                detected_quad = q
                break

        # 5. Bounding box
        bbox = _extract_bbox(text)

        # 6. Short answer
        first_line = text.splitlines()[0].strip() if text else ""
        short_answer = first_line[:120]

        return NormalizedPrediction(
            raw_text=text,
            defect_present=defect_present,
            defect_type=detected_defect,
            component=detected_comp,
            location_label=detected_quad,
            predicted_bbox=bbox,
            explanation=text,
            short_answer=short_answer,
        )
