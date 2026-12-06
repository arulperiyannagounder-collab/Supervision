"""Premium dark charcoal + electric blue Streamlit theme helpers."""

from __future__ import annotations

import streamlit as st

CUSTOM_CSS = """
<style>
    .stApp {
        background-color: #0E1117;
        color: #E6EDF3;
    }
    section[data-testid="stSidebar"] {
        background-color: #131720;
        border-right: 1px solid #222936;
    }
    .autosight-header {
        padding: 0.75rem 1.1rem;
        background: #141923;
        border: 1px solid #232B3A;
        border-left: 4px solid #3B82F6;
        border-radius: 6px;
        margin-bottom: 1rem;
    }
    .autosight-header h1 {
        margin: 0;
        font-size: 1.55rem;
        font-weight: 600;
        color: #F0F6FC;
        letter-spacing: -0.01em;
    }
    .autosight-header p {
        margin: 0.25rem 0 0 0;
        font-size: 0.9rem;
        color: #9BA7B4;
    }
    .metric-card {
        background: #141923;
        border: 1px solid #232B3A;
        border-radius: 6px;
        padding: 0.9rem 1rem;
    }
    .metric-label {
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #8B949E;
    }
    .metric-value {
        font-size: 1.55rem;
        font-weight: 600;
        color: #F0F6FC;
        margin-top: 0.2rem;
    }
    .status-pill-ok {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 12px;
        background: rgba(34, 197, 94, 0.15);
        color: #4ADE80;
        border: 1px solid rgba(34, 197, 94, 0.35);
        font-size: 0.8rem;
    }
    .status-pill-warn {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 12px;
        background: rgba(59, 130, 246, 0.15);
        color: #60A5FA;
        border: 1px solid rgba(59, 130, 246, 0.35);
        font-size: 0.8rem;
    }
    div.stButton > button[kind="primary"] {
        background-color: #2563EB;
        border-color: #3B82F6;
        color: #FFFFFF;
    }
</style>
"""


def apply_theme() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_page_header(title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="autosight-header">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_metric_card(label: str, value: str) -> None:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
