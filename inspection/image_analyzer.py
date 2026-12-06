"""Visual inspection analyzer for uploaded automotive engine photographs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from config.settings import Settings
from engine.nvidia_client import NvidiaVisionClient

INSPECTION_DISCLAIMER = (
    "AutoSight AI provides preliminary visual observations, not a confirmed mechanical diagnosis. "
    "Internal engine faults cannot be reliably determined from an image alone. "
    "Consult a qualified automotive technician for physical inspection and diagnostic testing."
)


class InspectionObservation(BaseModel):
    success: bool
    model_name: str
    latency_ms: float = 0.0
    observed_components: List[str] = Field(default_factory=list)
    suspected_abnormalities: List[str] = Field(default_factory=list)
    approximate_location: str = "Not specified"
    visual_evidence: str = ""
    confidence_note: str = "Visual observation only; physical verification required."
    recommended_followup: List[str] = Field(default_factory=list)
    raw_response: str = ""
    error_message: Optional[str] = None
    disclaimer: str = INSPECTION_DISCLAIMER


class EngineImageAnalyzer:
    """Analyses uploaded real-world engine bay images via NVIDIA VLM."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = NvidiaVisionClient(settings)

    def analyze(self, image_path: Path, user_notes: str = "") -> InspectionObservation:
        ready, msg = self.client.check_readiness()
        if not ready:
            return InspectionObservation(
                success=False,
                model_name=self.settings.nvidia_model,
                error_message=msg,
            )

        sys_prompt = (
            "You are an automotive visual inspection assistant. Examine ONLY what is directly visible in the photograph. "
            "Do NOT claim to measure oil pressure, compression, temperature, or internal mechanical faults. "
            "Return a JSON object with keys: "
            "observed_components (list of strings), suspected_abnormalities (list of strings), "
            "approximate_location (string), visual_evidence (string), "
            "confidence_note (string), recommended_followup (list of strings)."
        )
        question = "Perform a preliminary visual inspection of this engine bay image."
        if user_notes.strip():
            question += f" User notes: {user_notes.strip()}"

        resp = self.client.query_vision(image_path=image_path, question=question, system_prompt=sys_prompt)
        if not resp.success:
            return InspectionObservation(
                success=False,
                model_name=resp.model_name,
                latency_ms=resp.latency_ms,
                error_message=resp.error_message,
            )

        parsed = self._parse_json_safe(resp.text)
        if parsed:
            return InspectionObservation(
                success=True,
                model_name=resp.model_name,
                latency_ms=resp.latency_ms,
                observed_components=parsed.get("observed_components", []),
                suspected_abnormalities=parsed.get("suspected_abnormalities", []),
                approximate_location=str(parsed.get("approximate_location", "See visual evidence")),
                visual_evidence=str(parsed.get("visual_evidence", resp.text)),
                confidence_note=str(
                    parsed.get("confidence_note", "Preliminary visual observation; physical inspection required.")
                ),
                recommended_followup=parsed.get("recommended_followup", [
                    "Perform a hands-on physical inspection with a qualified automotive technician."
                ]),
                raw_response=resp.text,
            )

        return InspectionObservation(
            success=True,
            model_name=resp.model_name,
            latency_ms=resp.latency_ms,
            observed_components=["See raw visual assessment"],
            suspected_abnormalities=["See raw visual assessment"],
            approximate_location="See visual evidence",
            visual_evidence=resp.text,
            recommended_followup=[
                "Consult a qualified automotive technician for physical inspection and diagnostic testing."
            ],
            raw_response=resp.text,
        )

    @staticmethod
    def _parse_json_safe(text: str) -> Optional[Dict[str, Any]]:
        if "{" not in text or "}" not in text:
            return None
        try:
            start = text.index("{")
            end = text.rindex("}") + 1
            data = json.loads(text[start:end])
            return data if isinstance(data, dict) else None
        except Exception:
            return None
