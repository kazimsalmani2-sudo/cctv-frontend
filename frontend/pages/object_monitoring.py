"""Page 5: Object Monitoring (Prepared for Phase 3 Object Detection)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from frontend.api import data_manager
from frontend import components, layout

OBJECT_CATEGORIES = ["Laptops", "Chairs", "Tables", "Bags", "Unattended Objects"]


def render() -> None:
    """Render the Object Monitoring interface prepared for Phase 3."""
    layout.render_page_header(
        title="Object Monitoring",
        subtitle="Detect laptops, chairs, tables, bags, and unattended items once object detection is enabled.",
        status_label="Object Engine Pending",
        status_type="gold",
    )

    f1, f2, f3 = st.columns([1.4, 1, 1], vertical_alignment="bottom")
    with f1:
        selected_classes = st.multiselect(
            "Object Categories",
            OBJECT_CATEGORIES,
            default=OBJECT_CATEGORIES,
            key="obj_cat_filter",
        )
    with f2:
        st.slider("Confidence Threshold", 0.25, 0.95, 0.50, 0.05, key="obj_conf_slider")
    with f3:
        st.number_input("Unattended Dwell Alert (s)", min_value=10, max_value=600, value=60, key="obj_dwell_sec")

    cards_html = []
    for idx, cat in enumerate(OBJECT_CATEGORIES):
        status = "Active filter" if cat in selected_classes else "Muted"
        cards_html.append(
            f'<div class="vp-kpi-card vp-card-stagger vp-stagger-{(idx % 5) + 1}">'
            f'<div class="vp-kpi-top"><span class="vp-kpi-label">{components.esc(cat)}</span>'
            f'<span class="vp-kpi-icon">{components.SVG_ICONS["box"]}</span></div>'
            f'<div class="vp-kpi-value vp-kpi-value-pending">—</div>'
            f'<div class="vp-kpi-caption">{components.esc(status)} • AI pending</div>'
            f'</div>'
        )
    st.markdown(f'<div class="vp-kpi-grid-3">{"".join(cards_html)}</div>', unsafe_allow_html=True)

    p_col, r_col = st.columns([1, 1.35], gap="medium")
    with p_col:
        st.markdown('<div class="vp-section-title">Detection Preview</div>', unsafe_allow_html=True)
        videos_df = data_manager.list_videos()
        vid_note = (
            f"{len(videos_df)} uploaded video(s) staged for Phase 3 inference."
            if not videos_df.empty
            else "No videos uploaded yet."
        )
        components.render_empty_state(
            title="Object Detection Engine Pending",
            description=f"Asset and unattended-item detection will activate in Phase 3. {vid_note}",
            badge="Empty Results",
        )

    with r_col:
        st.markdown('<div class="vp-section-title">Object Results Table</div>', unsafe_allow_html=True)
        empty_results = pd.DataFrame(
            columns=["object_id", "category", "confidence", "dwell_seconds", "unattended_flag", "bbox", "timestamp"]
        )
        st.dataframe(empty_results, use_container_width=True, hide_index=True)
