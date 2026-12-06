"""Structured inspection report generator for Product A."""

from __future__ import annotations

from datetime import datetime, timezone
from inspection.image_analyzer import INSPECTION_DISCLAIMER, InspectionObservation


def generate_markdown_report(obs: InspectionObservation, image_name: str) -> str:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    comps = "\n".join(f"- {c}" for c in obs.observed_components) or "- None listed"
    abns = "\n".join(f"- {a}" for a in obs.suspected_abnormalities) or "- No obvious visible abnormalities reported"
    steps = "\n".join(f"- {s}" for s in obs.recommended_followup) or "- Consult a qualified automotive technician."

    return f"""# AutoSight AI — Preliminary Visual Inspection Report

- **Timestamp:** {ts}
- **Image:** `{image_name}`
- **Model:** `{obs.model_name}`
- **Latency:** {obs.latency_ms:.1f} ms

## Observed Components
{comps}

## Suspected Visible Abnormalities
{abns}

## Approximate Visual Location
{obs.approximate_location}

## Visual Evidence
{obs.visual_evidence}

## Confidence & Limitations
{obs.confidence_note}

## Recommended Follow-Up Inspection Steps
{steps}

---
> **Disclaimer:** {INSPECTION_DISCLAIMER}
"""
