"""Challenge Explorer page with authorized ground-truth inspection view."""

from __future__ import annotations

from PIL import Image, ImageDraw
import streamlit as st
from config.settings import Settings
from dashboard.theme import render_page_header
from engine.schemas import VisualTask


def render_challenge_explorer(settings: Settings, tasks: list[VisualTask]) -> None:
    render_page_header(
        "Challenge Explorer",
        "Inspect generated synthetic scenes, visual reasoning questions, and authorized ground-truth annotations",
    )

    if not tasks:
        st.info("No challenges available. Go to 'Generate Challenges' first.")
        return

    task_map = {t.task_id: t for t in tasks}
    selected_id = st.selectbox("Select Challenge Task", options=list(task_map.keys()))
    task = task_map[selected_id]

    authorized_view = st.toggle(
        "Authorized Ground-Truth Inspection View",
        value=False,
        help="Ground truth is hidden by default to mirror blind benchmark evaluation.",
    )

    col_img, col_meta = st.columns([1.3, 1.0])
    img_path = settings.data_dir / task.image

    with col_img:
        if img_path.exists():
            im = Image.open(img_path).convert("RGB")
            if authorized_view and task.bounding_box is not None:
                draw = ImageDraw.Draw(im)
                b = task.bounding_box
                draw.rectangle([b.x, b.y, b.x2, b.y2], outline=(59, 130, 246), width=3)
                draw.text((b.x + 4, max(4, b.y - 14)), f"{task.defect_type.value}", fill=(96, 165, 250))
            st.image(im, caption=f"{task.task_id} ({task.image})", use_container_width=True)
        else:
            st.error(f"Image file not found: {img_path}")

    with col_meta:
        st.subheader("Challenge Prompt")
        st.markdown(f"**Question Category:** `{task.question_category.value}`")
        st.markdown(f"**Difficulty:** `{task.difficulty.value}` | **Seed:** `{task.random_seed}`")
        st.info(task.question)
        st.markdown(f"**Validation Status:** `{task.validation_status}`")

        if authorized_view:
            st.subheader("Independent Ground Truth")
            st.json(
                {
                    "defect_present": task.ground_truth.defect_present,
                    "defect_category": task.ground_truth.defect_category.value,
                    "defect_type": task.ground_truth.defect_type.value,
                    "component": task.ground_truth.component,
                    "location": task.ground_truth.location,
                    "expected_answer": task.ground_truth.answer,
                    "bounding_box": task.bounding_box.model_dump() if task.bounding_box else None,
                    "visual_evidence": task.ground_truth.visual_evidence,
                }
            )
            if task.defect_metadata:
                with st.expander("Defect Injection Metadata"):
                    st.json(task.defect_metadata.model_dump())
        else:
            st.caption("Enable 'Authorized Ground-Truth Inspection View' above to reveal expected answers and bounding boxes.")
