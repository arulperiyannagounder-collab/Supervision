"""Dashboard Overview page."""

from __future__ import annotations

import pandas as pd
import streamlit as st
from config.settings import Settings
from dashboard.theme import render_metric_card, render_page_header
from engine.metrics import aggregate_metrics
from engine.nvidia_client import NvidiaVisionClient
from engine.schemas import EvaluationMode, EvaluationResult, VisualTask


def render_overview(
    settings: Settings,
    tasks: list[VisualTask],
    results: list[EvaluationResult],
) -> None:
    render_page_header(
        "AutoSight AI — Platform Overview",
        "Synthetic Visual Task Factory & Automotive Visual Fault Benchmarking",
    )

    client = NvidiaVisionClient(settings)
    ready, status_msg = client.check_readiness()
    if ready:
        st.markdown(f'<span class="status-pill-ok">Vision model configured: {settings.nvidia_model}</span>', unsafe_allow_html=True)
    else:
        st.markdown(f'<span class="status-pill-warn">Offline Validation Mode — {status_msg}</span>', unsafe_allow_html=True)

    st.write("")
    normal_count = sum(1 for t in tasks if not t.defect_present)
    defective_count = len(tasks) - normal_count

    live_results = [r for r in results if r.mode == EvaluationMode.LIVE_NVIDIA]
    summary = aggregate_metrics(live_results) if live_results else None

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        render_metric_card("Total Challenges", str(len(tasks)))
    with c2:
        render_metric_card("Normal / Defective", f"{normal_count} / {defective_count}")
    with c3:
        eval_cnt = summary["evaluated_tasks"] if summary else 0
        render_metric_card("NVIDIA Evaluated", str(eval_cnt))
    with c4:
        acc = f"{summary['overall_accuracy'] * 100:.1f}%" if (summary and summary["overall_accuracy"] is not None) else "N/A"
        render_metric_card("NVIDIA Accuracy", acc)
    with c5:
        fails = summary["api_failures"] if summary else 0
        render_metric_card("API Failures", str(fails))

    st.divider()
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("Defect Category Distribution")
        if tasks:
            df = pd.DataFrame([{"category": t.defect_category.value, "defect_type": t.defect_type.value} for t in tasks])
            counts = df["defect_type"].value_counts().reset_index()
            counts.columns = ["Defect Type", "Count"]
            st.bar_chart(counts.set_index("Defect Type"))
        else:
            st.info("No challenges generated yet. Visit 'Generate Challenges' to create a dataset.")

    with col_right:
        st.subheader("Difficulty & Validation Breakdown")
        if tasks:
            df_d = pd.DataFrame(
                [
                    {
                        "Difficulty": t.difficulty.value,
                        "Validation": t.validation_status,
                    }
                    for t in tasks
                ]
            )
            st.dataframe(
                df_d.groupby(["Difficulty", "Validation"]).size().reset_index(name="Tasks"),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("Generate tasks to view validation breakdown.")
