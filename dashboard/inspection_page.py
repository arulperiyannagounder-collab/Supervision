"""Product A: Automotive Visual Inspection Assistant page."""

from __future__ import annotations

from pathlib import Path
import tempfile
import streamlit as st
from config.settings import Settings
from dashboard.theme import render_page_header
from inspection.image_analyzer import INSPECTION_DISCLAIMER, EngineImageAnalyzer
from inspection.report_generator import generate_markdown_report


def render_inspection_page(settings: Settings) -> None:
    render_page_header(
        "Automotive Visual Inspection Assistant (Product A)",
        "Upload a real engine-bay photograph for preliminary NVIDIA vision-language inspection",
    )

    st.warning(INSPECTION_DISCLAIMER)

    uploaded = st.file_uploader("Upload engine bay image (PNG, JPG, JPEG)", type=["png", "jpg", "jpeg"])
    notes = st.text_input("Optional technician / owner notes", placeholder="e.g., Check battery terminals and coolant hose")

    if uploaded is not None:
        st.image(uploaded, caption=uploaded.name, width=520)

        if st.button("Analyze Engine Image", type="primary"):
            suffix = Path(uploaded.name).suffix or ".png"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(uploaded.getvalue())
                tmp_path = Path(tmp.name)

            try:
                with st.spinner("Analyzing image with NVIDIA Vision Model..."):
                    analyzer = EngineImageAnalyzer(settings)
                    obs = analyzer.analyze(tmp_path, user_notes=notes)
            finally:
                tmp_path.unlink(missing_ok=True)

            if not obs.success:
                st.error(f"Inspection unavailable: {obs.error_message}")
                return

            st.subheader("Preliminary Visual Assessment")
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Observed Components**")
                for item in obs.observed_components:
                    st.write(f"- {item}")
                st.markdown("**Approximate Visual Location**")
                st.write(obs.approximate_location)
            with c2:
                st.markdown("**Suspected Visible Abnormalities**")
                for item in obs.suspected_abnormalities:
                    st.write(f"- {item}")
                st.markdown("**Recommended Follow-Up**")
                for item in obs.recommended_followup:
                    st.write(f"- {item}")

            st.markdown("**Visual Evidence & Confidence**")
            st.info(f"{obs.visual_evidence}\n\n*Note: {obs.confidence_note}*")

            report_md = generate_markdown_report(obs, uploaded.name)
            st.download_button(
                "Download Inspection Report (Markdown)",
                data=report_md,
                file_name=f"inspection_report_{Path(uploaded.name).stem}.md",
                mime="text/markdown",
            )
