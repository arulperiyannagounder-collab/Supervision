"""AI Benchmark Evaluation page."""

from __future__ import annotations

import pandas as pd
import streamlit as st
from config.settings import Settings
from dashboard.theme import render_page_header
from engine.evaluator import BenchmarkEvaluator
from engine.metrics import aggregate_metrics
from engine.nvidia_client import NvidiaVisionClient
from engine.schemas import EvaluationMode, VisualTask


def render_benchmark_eval(settings: Settings, tasks: list[VisualTask]) -> None:
    render_page_header(
        "AI Benchmark Evaluation",
        "Submit synthetic visual challenges to NVIDIA Vision-Language Models or run offline pipeline validation",
    )

    if not tasks:
        st.info("No challenges available. Generate tasks first.")
        return

    client = NvidiaVisionClient(settings)
    ready, msg = client.check_readiness()
    if ready:
        st.success(f"Vision model configured; live endpoint not yet verified: `{settings.nvidia_model}`")
    else:
        st.warning(f"Live NVIDIA Evaluation Unavailable: {msg}")

    task_ids = [t.task_id for t in tasks]
    selected_ids = st.multiselect("Select tasks to evaluate", options=task_ids, default=task_ids[: min(6, len(task_ids))])

    mode_options = (
        [EvaluationMode.LIVE_NVIDIA, EvaluationMode.OFFLINE_VALIDATION]
        if ready
        else [EvaluationMode.OFFLINE_VALIDATION]
    )
    selected_mode = st.radio(
        "Evaluation Mode",
        options=mode_options,
        format_func=lambda m: "Actual NVIDIA VLM Evaluation" if m == EvaluationMode.LIVE_NVIDIA else "Offline Pipeline Validation (No Fake Predictions)",
        horizontal=True,
    )

    if st.button("Run Evaluation", type="primary"):
        chosen = [t for t in tasks if t.task_id in selected_ids]
        if not chosen:
            st.error("Select at least one task.")
            return
        with st.spinner("Running evaluation..."):
            evaluator = BenchmarkEvaluator(settings)
            results = evaluator.evaluate_tasks(chosen, mode=selected_mode)
            st.session_state["eval_results"] = results
            json_p, csv_p = evaluator.export_results(results)
            st.success(f"Completed {len(results)} tasks. Saved to `{json_p.name}` and `{csv_p.name}`.")

    results = st.session_state.get("eval_results", [])
    if results:
        summary = aggregate_metrics(results)
        st.subheader("Run Summary")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Tasks", summary["total_tasks"])
        c2.metric("Evaluated (API OK)", summary["evaluated_tasks"])
        c3.metric("API Failures / Offline", summary["api_failures"])
        acc = f"{summary['overall_accuracy'] * 100:.1f}%" if summary["overall_accuracy"] is not None else "N/A"
        c4.metric("Overall Accuracy", acc)

        rows = []
        for r in results:
            rows.append(
                {
                    "Task ID": r.task_id,
                    "Mode": r.mode.value,
                    "API OK": r.success,
                    "Overall Correct": r.overall_correct,
                    "Detection": r.detection_correct,
                    "Classification": r.classification_correct,
                    "Component": r.component_correct,
                    "Loc IoU": r.localization_iou,
                    "Latency (ms)": r.latency_ms,
                    "Model Output / Error": (r.raw_response[:100] if r.success else (r.error_message or "")),
                }
            )
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
