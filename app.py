"""AutoSight AI — Main Streamlit Application Entrypoint."""

from __future__ import annotations

import streamlit as st
from config.settings import get_settings
from dashboard.benchmark_eval import render_benchmark_eval
from dashboard.challenge_explorer import render_challenge_explorer
from dashboard.challenge_generator import render_challenge_generator
from dashboard.inspection_page import render_inspection_page
from dashboard.overview import render_overview
from dashboard.results_reports import render_results_reports
from dashboard.theme import apply_theme
from engine.factory import VisualTaskFactory


def main() -> None:
    st.set_page_config(
        page_title="AutoSight AI — Visual Task Factory",
        page_icon="🔧",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    apply_theme()

    settings = get_settings()
    factory = VisualTaskFactory(settings)
    tasks = factory.load_all_tasks()
    results = st.session_state.get("eval_results", [])

    with st.sidebar:
        st.markdown("## AutoSight AI")
        st.caption("See the Fault. Verify the Intelligence.")
        st.divider()
        page = st.radio(
            "Navigation",
            options=[
                "Dashboard Overview",
                "Generate Challenges",
                "Challenge Explorer",
                "AI Benchmark Evaluation",
                "Automotive Inspection",
                "Results and Reports",
            ],
            label_visibility="collapsed",
        )
        st.divider()
        st.caption(f"Tasks loaded: {len(tasks)}")
        st.caption(f"Model: `{settings.nvidia_model}`")

    if page == "Dashboard Overview":
        render_overview(settings, tasks, results)
    elif page == "Generate Challenges":
        render_challenge_generator(settings)
    elif page == "Challenge Explorer":
        render_challenge_explorer(settings, tasks)
    elif page == "AI Benchmark Evaluation":
        render_benchmark_eval(settings, tasks)
    elif page == "Automotive Inspection":
        render_inspection_page(settings)
    elif page == "Results and Reports":
        render_results_reports(settings, results)


if __name__ == "__main__":
    main()
