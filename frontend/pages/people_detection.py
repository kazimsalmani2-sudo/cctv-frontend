"""Page 3: People Detection (Prepared for Phase 3 YOLO + ByteTrack integration)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from frontend.api import data_manager
from frontend.api import media
from frontend import components, layout


def render() -> None:
    """Render the People Detection interface prepared for Phase 3 AI models."""
    layout.render_page_header(
        title="People Detection",
        subtitle="Occupancy monitoring, line-crossing counters, and person tracking interface (Phase 3 AI pending).",
        status_label="AI Model Integration Pending",
        status_type="gold",
    )

    components.render_kpi_grid(
        [
            {"label": "Detected People", "value": "—", "subtitle": "AI integration pending", "icon": "people", "pending_ai": True, "highlight_gold": True},
            {"label": "Room Occupancy", "value": "—", "subtitle": "AI integration pending", "icon": "shield", "pending_ai": True},
            {"label": "Entries Logged", "value": "—", "subtitle": "AI integration pending", "icon": "check", "pending_ai": True},
            {"label": "Exits Logged", "value": "—", "subtitle": "AI integration pending", "icon": "clock", "pending_ai": True},
        ],
        columns=4,
    )

    videos_df = data_manager.list_videos()
    prev_col, table_col = st.columns([1.15, 1.35], gap="medium")

    with prev_col:
        st.markdown('<div class="vp-section-title">Detection Preview</div>', unsafe_allow_html=True)
        if videos_df.empty:
            components.render_cctv_empty_viewport(
                title="No Footage Available",
                subtitle="Upload footage on CCTV Monitoring to inspect reference frames.",
            )
        else:
            options = {str(row["original_filename"]): str(row["video_id"]) for _, row in videos_df.iterrows()}
            chosen = st.selectbox("Reference Clip", list(options.keys()), label_visibility="collapsed", key="people_ref_video")
            video = data_manager.get_video(options[chosen]) or {}
            frame_bytes = media(video, "preview")
            if frame_bytes:
                st.image(frame_bytes, caption=f"{chosen} — Raw frame (YOLO overlays pending Phase 3)", use_container_width=True)
            else:
                st.warning("Unable to decode a preview frame from the selected video.")

    with table_col:
        st.markdown('<div class="vp-section-title">People Detection Results</div>', unsafe_allow_html=True)
        components.render_empty_state(
            title="YOLO + ByteTrack Engine Pending",
            description="No simulated detections are displayed. Verified person bounding boxes and track IDs will populate below once Phase 3 AI models are enabled.",
            badge="Phase 3 Reserved",
        )
        st.markdown('<div style="height: 10px;"></div>', unsafe_allow_html=True)
        schema_df = pd.DataFrame(
            columns=["track_id", "class", "confidence", "zone", "bbox_xyxy", "timestamp", "status"]
        )
        st.dataframe(schema_df, use_container_width=True, hide_index=True)
