"""Challenge Generator page."""

from __future__ import annotations

import streamlit as st
from config.settings import Settings
from dashboard.theme import render_page_header
from engine.factory import VisualTaskFactory
from engine.schemas import DefectType, DifficultyLevel


def render_challenge_generator(settings: Settings) -> None:
    render_page_header(
        "Generate Synthetic Visual Challenges",
        "Deterministic engine-bay scene synthesis, controlled defect injection, and independent ground-truth validation",
    )

    col1, col2 = st.columns(2)
    with col1:
        count = st.slider("Number of tasks to generate", min_value=1, max_value=50, value=12)
        normal_ratio = st.slider("Normal (negative) sample ratio", min_value=0.0, max_value=0.6, value=0.25, step=0.05)
        base_seed = st.number_input("Base random seed", min_value=1, max_value=999999, value=2026)

    with col2:
        all_defects = [d for d in DefectType if d != DefectType.NONE]
        selected_defects = st.multiselect(
            "Defect types to include",
            options=all_defects,
            default=all_defects,
            format_func=lambda d: d.value.replace("_", " ").title(),
        )
        selected_diffs = st.multiselect(
            "Difficulty levels",
            options=list(DifficultyLevel),
            default=list(DifficultyLevel),
            format_func=lambda d: d.value.title(),
        )

    if st.button("Generate & Validate Challenge Package", type="primary"):
        if not selected_diffs:
            st.error("Select at least one difficulty level.")
            return
        with st.spinner("Generating synthetic engine scenes, injecting defects, and validating ground truth..."):
            factory = VisualTaskFactory(settings)
            new_tasks = factory.generate_batch(
                count=count,
                defect_types=selected_defects,
                difficulties=selected_diffs,
                normal_ratio=normal_ratio,
                base_seed=int(base_seed),
            )
            passed = sum(1 for t in new_tasks if t.validation_status == "passed")
            st.success(f"Generated {len(new_tasks)} tasks. Validation passed: {passed}/{len(new_tasks)}.")
            st.rerun()
