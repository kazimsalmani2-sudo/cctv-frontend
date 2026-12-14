"""Page 1: Room Intelligence Overview — Enterprise Bento-Grid Command Dashboard."""

from __future__ import annotations

from pathlib import Path

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from frontend.api import (
    analytics,
    data_manager,
    notification_manager,
    video_processor,
    video_validator,
)
from frontend.api import media
from frontend import components, navigation


def _ingest_upload(uploaded_file, source_key: str) -> None:
    if uploaded_file is None:
        return
    token = f"{source_key}_{uploaded_file.name}_{uploaded_file.size}"
    if st.session_state.get(f"last_{source_key}_token") == token:
        return
    st.session_state[f"last_{source_key}_token"] = token
    result = video_validator.ingest_uploaded_video(uploaded_file.name, uploaded_file.getvalue())
    if result["ok"]:
        st.session_state["selected_video_id"] = result["video"]["video_id"]
        st.toast(result["message"])
        st.rerun()
    else:
        st.error(result["message"])


def render() -> None:
    """Render the reconstructed Room Intelligence Overview dashboard."""
    # Page Header
    h_left, h_right = st.columns([2.2, 1.45], vertical_alignment="center")
    with h_left:
        st.markdown(
            '<div class="vp-page-animate">'
            '<h1 class="vp-main-title">Room Intelligence Overview</h1>'
            '<p class="vp-page-subtitle">Monitor, process and understand your CCTV footage.</p>'
            '</div>',
            unsafe_allow_html=True,
        )
    with h_right:
        a1, a2, a3 = st.columns([1.15, 0.9, 1.05], gap="small", vertical_alignment="center")
        with a1:
            with st.popover("Upload Video", icon=":material/upload:", type="primary", use_container_width=True):
                st.caption("Supported: MP4, AVI, MOV, MKV • Max 500 MB")
                q_up = st.file_uploader(
                    "Choose CCTV video",
                    type=["mp4", "avi", "mov", "mkv"],
                    key="ov_header_uploader",
                )
                if q_up is not None:
                    _ingest_upload(q_up, "ov_hdr")
        with a2:
            if st.button("Refresh", icon=":material/refresh:", key="ov_refresh_btn", use_container_width=True):
                st.rerun()
        with a3:
            st.markdown(
                '<div style="display:flex;justify-content:flex-end;">'
                '<span class="vp-pill vp-pill-success"><span class="vp-status-dot"></span>System Online</span>'
                '</div>',
                unsafe_allow_html=True,
            )

    st.markdown('<div style="border-bottom:1px solid #292929;margin:12px 0 20px 0;"></div>', unsafe_allow_html=True)

    # Six Equal-Height Statistics Cards
    kpis = analytics.get_overview_kpis()
    all_notifs = notification_manager.get_notifications()
    unread_notifs = sum(1 for n in all_notifs if not n.get("read", False))

    kpi_cards = [
        {
            "label": "Total Videos",
            "value": str(kpis["total_videos"]),
            "subtitle": "Local video archive",
            "icon": "video",
            "highlight_gold": True,
        },
        {
            "label": "Processed Videos",
            "value": str(kpis["processed_videos"]),
            "subtitle": f"{kpis['total_motion_events']} motion events",
            "icon": "check",
        },
        {
            "label": "Frames Analyzed",
            "value": f"{kpis['total_frames_analyzed']:,}",
            "subtitle": f"Luminance {kpis['avg_brightness']:.0f}/255",
            "icon": "frames",
        },
        {
            "label": "Motion Intensity",
            "value": f"{kpis['avg_motion_percent']:.1f}%",
            "subtitle": f"Peak {kpis['max_motion_percent']:.1f}%",
            "icon": "activity",
        },
        {
            "label": "People Occupancy",
            "value": "—",
            "subtitle": "AI integration pending",
            "icon": "people",
            "pending_ai": True,
        },
        {
            "label": "Alerts",
            "value": str(len(all_notifs)),
            "subtitle": f"{unread_notifs} unread",
            "icon": "alert",
        },
    ]
    components.render_kpi_grid(kpi_cards, columns=6)

    # Two-Column Dashboard Layout: 65% CCTV Monitoring Workspace / 35% Intelligence Panel
    videos_df = data_manager.list_videos()
    left_col, right_col = st.columns([0.65, 0.35], gap="medium")

    with left_col:
        with st.container(border=True, key="vp_cctv_workspace"):
            top_l, top_r = st.columns([2.1, 1.0], vertical_alignment="center")
            with top_l:
                st.markdown('<div class="vp-section-title" style="margin:0;">CCTV Monitoring Workspace</div>', unsafe_allow_html=True)
            with top_r:
                if st.button(
                    "Open Monitoring",
                    icon=":material/videocam:",
                    key="ov_open_monitoring",
                    use_container_width=True,
                ):
                    navigation.set_page("CCTV Monitoring")
                    st.rerun()

            if videos_df.empty:
                components.render_cctv_empty_viewport(
                    title="No Footage Available",
                    subtitle="Upload an MP4, AVI, MOV, or MKV CCTV clip to start OpenCV motion analysis.",
                )
                up_l, up_r = st.columns([2.2, 1.0], vertical_alignment="center")
                with up_l:
                    empty_up = st.file_uploader(
                        "Drag and drop or browse CCTV footage (MP4, AVI, MOV, MKV • Max 500 MB)",
                        type=["mp4", "avi", "mov", "mkv"],
                        key="ov_empty_uploader",
                    )
                    if empty_up is not None:
                        _ingest_upload(empty_up, "ov_empty")
                with up_r:
                    if st.button(
                        "Upload Video",
                        icon=":material/upload:",
                        type="primary",
                        use_container_width=True,
                        key="ov_empty_goto_upload",
                    ):
                        navigation.set_page("CCTV Monitoring")
                        st.rerun()
            else:
                video_options = {
                    f"{row['original_filename']} ({row['status']})": str(row["video_id"])
                    for _, row in videos_df.iterrows()
                }
                sel_col, proc_col = st.columns([2.25, 1.0], vertical_alignment="center")
                with sel_col:
                    chosen_label = st.selectbox(
                        "Active Camera Feed",
                        list(video_options.keys()),
                        label_visibility="collapsed",
                        key="ov_preview_select",
                    )
                selected_id = video_options[chosen_label]
                st.session_state["selected_video_id"] = selected_id
                video = data_manager.get_video(selected_id) or {}

                with proc_col:
                    run_now = st.button(
                        "Process Clip",
                        icon=":material/play_circle:",
                        type="primary",
                        use_container_width=True,
                        key="ov_quick_process",
                    )

                if run_now:
                    prog = st.progress(0.0, text="Starting OpenCV motion detection...")
                    res = video_processor.process_video(
                        selected_id,
                        progress_callback=lambda pct, c, t, msg: prog.progress(max(0.0, min(1.0, pct)), text=msg),
                    )
                    if res.get("ok"):
                        st.toast(res["message"])
                        st.rerun()
                    else:
                        st.error(res.get("message", "Processing failed"))

                tab_orig, tab_proc = st.tabs(["Original Video", "Processed Video"])
                orig_path = Path(str(video.get("file_path", "")))
                proc_path = Path(str(video.get("processed_path", "")))

                with tab_orig:
                    if (clip := media(video, "original")):
                        st.video(clip)
                    else:
                        components.render_cctv_empty_viewport("Original file missing", "Re-upload footage in CCTV Monitoring.")

                with tab_proc:
                    if (clip := media(video, "processed")):
                        fmt = "video/webm" if proc_path.suffix.lower() == ".webm" else "video/mp4"
                        st.video(clip, format=fmt)
                    else:
                        components.render_cctv_empty_viewport(
                            "Processed Stream Standby",
                            "Click 'Process Clip' above to run OpenCV motion detection.",
                        )

                st.markdown(
                    f'<div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;padding-top:10px;border-top:1px solid #292929;">'
                    f'<span class="vp-mono" style="font-size:12px;color:#A3A3A3;">CLIP: <strong style="color:#F5F5F5;">{components.esc(video.get("original_filename", ""))}</strong></span>'
                    f'<span class="vp-mono" style="font-size:12px;color:#A3A3A3;">RES: <strong style="color:#F5F5F5;">{components.esc(video.get("resolution", "N/A"))}</strong></span>'
                    f'<span class="vp-mono" style="font-size:12px;color:#A3A3A3;">FPS: <strong style="color:#F5F5F5;">{components.esc(video.get("fps", 0))}</strong></span>'
                    f'<span class="vp-mono" style="font-size:12px;color:#A3A3A3;">DURATION: <strong style="color:#F5F5F5;">{components.esc(video.get("duration_sec", 0))}s</strong></span>'
                    f'<span class="vp-mono" style="font-size:12px;color:#A3A3A3;">STATUS: <strong style="color:#F2D477;">{components.esc(video.get("status", "Uploaded"))}</strong></span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

    with right_col:
        last_run = kpis.get("last_run")
        components.render_processing_summary_card(last_run)

        with st.container(border=True, key="vp_pipeline_card"):
            st.markdown(
                '<div class="vp-card-header" style="margin-bottom:8px;padding-bottom:6px;">'
                '<span class="vp-card-title">Pipeline Status</span>'
                '<span class="vp-pill vp-pill-success"><span class="vp-status-dot"></span>Ready</span>'
                '</div>'
                '<div style="font-size:12.5px;color:#A3A3A3;margin-bottom:6px;">OpenCV Motion Engine online • AI models staged for Phase 3</div>',
                unsafe_allow_html=True,
            )
            progress_val = 1.0 if (last_run and str(last_run.get("status")) == "Completed") else 0.0
            st.progress(progress_val, text="OpenCV Pipeline Progress")

        logs_df = analytics.get_activity_timeline().head(4)
        components.render_recent_activity_card(logs_df)
        components.render_notifications_panel_card(all_notifs[:2], unread_notifs)

    st.markdown('<div style="height: 12px;"></div>', unsafe_allow_html=True)

    # Analytics Section (2x2 Plotly Grid)
    st.markdown('<div class="vp-section-title">Interactive Analytics</div>', unsafe_allow_html=True)
    active_vid_id = st.session_state.get("selected_video_id") or None
    motion_df = analytics.get_motion_over_time(active_vid_id)
    bright_df = analytics.get_brightness_analysis(active_vid_id)
    proc_df = analytics.get_processing_history()
    dist_df = analytics.get_motion_event_distribution(active_vid_id)

    r1_c1, r1_c2 = st.columns(2, gap="medium")
    with r1_c1:
        if motion_df.empty:
            components.render_empty_state(
                title="Motion Intensity Over Time",
                description="Process an uploaded video to plot frame-by-frame motion percentages.",
                badge="No Telemetry",
            )
        else:
            fig_m = go.Figure(
                go.Scatter(
                    x=motion_df["timestamp_sec"],
                    y=motion_df["motion_percent"],
                    mode="lines",
                    name="Motion %",
                    line=dict(color="#D4AF37", width=2.2, shape="spline"),
                    fill="tozeroy",
                    fillcolor="rgba(212, 175, 55, 0.12)",
                )
            )
            fig_m.update_layout(xaxis_title="Time (s)", yaxis_title="Motion (%)")
            components.apply_visionpulse_plotly_theme(fig_m, title="Motion Intensity Over Time", height=275)
            st.plotly_chart(fig_m, use_container_width=True)

    with r1_c2:
        if bright_df.empty:
            components.render_empty_state(
                title="Frame Brightness",
                description="Frame luminance metrics populate automatically once OpenCV analysis finishes.",
                badge="No Luminance",
            )
        else:
            fig_b = go.Figure(
                go.Scatter(
                    x=bright_df["timestamp_sec"],
                    y=bright_df["avg_brightness"],
                    mode="lines",
                    name="Mean Luminance",
                    line=dict(color="#F2D477", width=2.2, shape="spline"),
                )
            )
            fig_b.update_layout(xaxis_title="Time (s)", yaxis_title="Luminance (0-255)")
            components.apply_visionpulse_plotly_theme(fig_b, title="Frame Brightness", height=275)
            st.plotly_chart(fig_b, use_container_width=True)

    r2_c1, r2_c2 = st.columns(2, gap="medium")
    with r2_c1:
        if proc_df.empty:
            components.render_empty_state(
                title="Processing History",
                description="Execution timings and sampled frame metrics appear after processing runs.",
                badge="No Runs",
            )
        else:
            fig_p = px.bar(
                proc_df.head(10),
                x="filename",
                y="processing_duration_sec",
                color="status",
                color_discrete_map={"Completed": "#D4AF37", "Failed": "#EF4444"},
                labels={"filename": "Clip", "processing_duration_sec": "Duration (s)"},
            )
            components.apply_visionpulse_plotly_theme(fig_p, title="Processing History", height=275)
            st.plotly_chart(fig_p, use_container_width=True)

    with r2_c2:
        if dist_df.empty:
            components.render_empty_state(
                title="Motion Event Distribution",
                description="Severity distribution populates when motion bursts exceed threshold.",
                badge="No Events",
            )
        else:
            fig_d = px.pie(
                dist_df,
                names="severity",
                values="event_count",
                hole=0.52,
                color="severity",
                color_discrete_map={"Low": "#22C55E", "Moderate": "#D4AF37", "High": "#F59E0B", "Critical": "#EF4444"},
            )
            components.apply_visionpulse_plotly_theme(fig_d, title="Motion Event Distribution", height=275)
            st.plotly_chart(fig_d, use_container_width=True)

    if not proc_df.empty:
        st.markdown('<div style="height: 8px;"></div>', unsafe_allow_html=True)
        st.markdown('<div class="vp-section-title">Recent Processing History</div>', unsafe_allow_html=True)
        st.dataframe(
            proc_df[
                [
                    "filename",
                    "status",
                    "processing_duration_sec",
                    "frames_total",
                    "frames_sampled",
                    "output_codec",
                    "avg_motion_percent",
                    "motion_events_detected",
                    "started_at",
                ]
            ].head(6),
            use_container_width=True,
            hide_index=True,
        )
