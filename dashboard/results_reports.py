"""Benchmark Results & Reports page."""

from __future__ import annotations

import pandas as pd
import streamlit as st
from config.settings import Settings
from dashboard.theme import render_page_header
from engine.metrics import aggregate_metrics
from engine.schemas import EvaluationMode, EvaluationResult


def render_results_reports(settings: Settings, results: list[EvaluationResult]) -> None:
    render_page_header(
        "Benchmark Results & Analytics",
        "Inspect model performance across defect categories, difficulty levels, and localization IoU",
    )

    if not results:
        st.info("No evaluation results in this session yet. Run an evaluation in 'AI Benchmark Evaluation'.")
        return

    live = [r for r in results if r.mode == EvaluationMode.LIVE_NVIDIA]
    if not live:
        st.warning(
            "Current session results are from Offline Pipeline Validation only. "
            "Configure NVIDIA_API_KEY and run Live Evaluation to view model accuracy analytics."
        )
    else:
        summary = aggregate_metrics(live)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Detection Acc", f"{(summary['detection_accuracy'] or 0) * 100:.1f}%")
        c2.metric("Classification Acc", f"{(summary['classification_accuracy'] or 0) * 100:.1f}%")
        c3.metric("Component Acc", f"{(summary['component_accuracy'] or 0) * 100:.1f}%")
        c4.metric("Mean Loc IoU", f"{summary['mean_localization_iou'] or 0:.3f}")

        col_a, col_b = st.columns(2)
        with col_a:
            st.subheader("Accuracy by Difficulty")
            if summary["by_difficulty"]:
                df_diff = pd.DataFrame.from_dict(summary["by_difficulty"], orient="index")
                st.bar_chart(df_diff["accuracy"])
        with col_b:
            st.subheader("Accuracy by Defect Type")
            if summary["by_defect_type"]:
                df_def = pd.DataFrame.from_dict(summary["by_defect_type"], orient="index")
                st.bar_chart(df_def["accuracy"])

    st.subheader("Saved Export Files")
    files = sorted(settings.results_dir.glob("benchmark_*"), reverse=True)
    if files:
        for f in files[:10]:
            st.download_button(
                label=f"Download {f.name}",
                data=f.read_bytes(),
                file_name=f.name,
                mime="application/json" if f.suffix == ".json" else "text/csv",
                key=f"dl_{f.name}",
            )
    else:
        st.caption("No exported benchmark files found in data/results/.")
