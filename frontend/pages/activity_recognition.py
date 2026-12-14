"""Page 4: Activity Recognition (AI Classes Pending + Real OpenCV Motion Analysis Charts)."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from frontend.api import analytics, data_manager
from frontend import components, layout

ACTIVITY_CLASSES = [
    ("Walking", "Locomotion & trajectory speed classification."),
    ("Sitting", "Posture aspect-ratio & chair-proximity inference."),
    ("Standing", "Stationary upright posture tracking."),
    ("Group Gathering", "Multi-person spatial clustering & dwell time."),
    ("Inactivity", "Zero-displacement alert threshold tracking."),
    ("Possible Fall Events", "Rapid vertical collapse & persistence detection."),
]


def render() -> None:
    """Render the Activity Recognition page with pending AI classes and real OpenCV motion charts."""
    layout.render_page_header(
        title="Activity Recognition",
        subtitle="Behavioral AI classifiers staged for Phase 3 alongside real OpenCV motion measurements.",
        status_label="OpenCV Motion Active • AI Pending",
        status_type="gold",
    )

    st.markdown('<div class="vp-section-title">Activity Categories (Phase 3 AI Pending)</div>', unsafe_allow_html=True)
    cards_html: list[str] = []
    for idx, (title, desc) in enumerate(ACTIVITY_CLASSES):
        cards_html.append(
            f'<div class="vp-kpi-card vp-card-stagger vp-stagger-{(idx % 6) + 1}">'
            f'<div class="vp-kpi-top">'
            f'<span class="vp-kpi-label" style="color:#F5F5F5;font-size:14px;">{components.esc(title)}</span>'
            f'<span class="vp-pill vp-pill-gold" style="padding:2px 8px;font-size:10px;">PENDING</span>'
            f'</div>'
            f'<div style="font-size:12.5px;color:#A3A3A3;margin:6px 0;">{components.esc(desc)}</div>'
            f'<div style="font-size:11.5px;color:#D4AF37;">AI integration pending</div>'
            f'</div>'
        )
    st.markdown(f'<div class="vp-kpi-grid-3">{"".join(cards_html)}</div>', unsafe_allow_html=True)

    st.markdown('<div class="vp-section-title">Actual OpenCV Motion Analysis</div>', unsafe_allow_html=True)
    videos_df = data_manager.list_videos()
    if videos_df.empty:
        components.render_empty_state(
            title="No OpenCV Motion Data",
            description="Upload and process a CCTV clip to inspect measured motion intensity and contour events.",
            badge="Awaiting Video",
        )
        return

    video_map = {str(row["original_filename"]): str(row["video_id"]) for _, row in videos_df.iterrows()}
    selected_name = st.selectbox("Video Clip", list(video_map.keys()), label_visibility="collapsed", key="act_motion_vid")
    video_id = video_map[selected_name]
    motion_df = analytics.get_motion_over_time(video_id)

    if motion_df.empty:
        components.render_empty_state(
            title="Video Not Yet Processed",
            description="Run 'Process Video' on CCTV Monitoring to populate real OpenCV motion telemetry.",
            badge="Unprocessed",
        )
        return

    avg_m = round(float(motion_df["motion_percent"].mean()), 2)
    max_m = round(float(motion_df["motion_percent"].max()), 2)
    total_contours = int(motion_df["contour_count"].sum())
    high_frames = int((motion_df["motion_level"].isin(["High", "Critical"])).sum())

    components.render_kpi_grid(
        [
            {"label": "Mean Motion", "value": f"{avg_m:.1f}%", "subtitle": "Pixel-delta baseline", "icon": "activity"},
            {"label": "Peak Motion", "value": f"{max_m:.1f}%", "subtitle": "Highest sampled frame", "icon": "alert"},
            {"label": "Motion Regions", "value": f"{total_contours:,}", "subtitle": "Detected contours", "icon": "box"},
            {"label": "High-Activity Frames", "value": str(high_frames), "subtitle": "Above threshold", "icon": "frames"},
        ],
        columns=4,
    )

    c_chart, c_tbl = st.columns([1.2, 1], gap="medium")
    with c_chart:
        fig = px.area(
            motion_df,
            x="timestamp_sec",
            y="motion_percent",
            labels={"timestamp_sec": "Time (s)", "motion_percent": "Motion (%)"},
            color_discrete_sequence=["#D4AF37"],
        )
        components.apply_visionpulse_plotly_theme(fig, title="Measured Motion Over Time", height=275)
        st.plotly_chart(fig, use_container_width=True)

    with c_tbl:
        events_df = data_manager.load_csv("motion_events")
        events_df = events_df[events_df["video_id"].astype(str) == str(video_id)] if not events_df.empty else pd.DataFrame()
        if events_df.empty:
            components.render_empty_state(
                title="No Motion Spike Events",
                description="No frames exceeded the moderate/high motion threshold in this recording.",
                badge="Calm Baseline",
            )
        else:
            st.dataframe(
                events_df[["timestamp_str", "motion_percent", "contour_count", "severity"]],
                use_container_width=True,
                hide_index=True,
                height=275,
            )
