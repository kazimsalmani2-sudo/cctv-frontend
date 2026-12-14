"""Page 8: AI Reports — Deterministic Rule-Based Report Generator with JSON/CSV Downloads."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from frontend.api import data_manager, report_generator
from frontend import components, layout


def render() -> None:
    """Render the Rule-Based Reports page prepared for Phase 3 LLM integration."""
    layout.render_page_header(
        title="AI Reports",
        subtitle="Deterministic rule-based analytical reports with JSON and CSV export (Generative AI pending).",
        status_label="Rule-Based Engine Active",
        status_type="gold",
    )

    st.info(
        "**Rule-Based Report Notice:** Reports below are generated deterministically from OpenCV & Pandas telemetry "
        "(**not AI-generated**). `BaseAIProvider` is staged for Phase 3 Gemini / OpenAI integration."
    )

    videos_df = data_manager.list_videos()
    scope_map: dict[str, str | None] = {"All Uploaded Videos": None}
    if not videos_df.empty:
        for _, row in videos_df.iterrows():
            scope_map[f"{row['original_filename']} ({row['status']})"] = str(row["video_id"])

    c1, c2 = st.columns([2.2, 1], vertical_alignment="bottom")
    with c1:
        scope_label = st.selectbox("Report Scope", list(scope_map.keys()), key="report_scope_select")
    with c2:
        generate_clicked = st.button(
            "Generate Report",
            icon=":material/summarize:",
            type="primary",
            use_container_width=True,
        )

    target_vid_id = scope_map[scope_label]
    if (
        generate_clicked
        or "latest_rule_report" not in st.session_state
        or st.session_state.get("latest_rule_report_scope") != scope_label
    ):
        st.session_state["latest_rule_report"] = report_generator.build_rule_based_report(target_vid_id)
        st.session_state["latest_rule_report_scope"] = scope_label

    report = st.session_state["latest_rule_report"]
    motion = report["motion_analysis"]
    proc = report["processing_statistics"]
    ev = report["event_summary"]

    components.render_kpi_grid(
        [
            {"label": "Report Mode", "value": "Rule-Based", "subtitle": "Not AI-generated", "icon": "shield", "highlight_gold": True},
            {"label": "Frames Analyzed", "value": f"{motion['frames_analyzed']:,}", "subtitle": f"Mean motion {motion['avg_motion_percent']}%", "icon": "frames"},
            {"label": "Processing Time", "value": f"{proc['total_processing_duration_sec']}s", "subtitle": f"Completed runs: {proc['completed_runs']}", "icon": "clock"},
            {"label": "Motion Events", "value": str(ev["total_motion_events"]), "subtitle": f"Peak at {motion['peak_timestamp']}", "icon": "alert"},
        ],
        columns=4,
    )

    obs_col, exp_col = st.columns([1.45, 1], gap="medium")
    with obs_col:
        st.markdown('<div class="vp-section-title">Report Preview & Observations</div>', unsafe_allow_html=True)
        obs_items = "".join(
            f'<div style="padding:8px 0;border-bottom:1px solid #222222;font-size:13.5px;color:#F5F5F5;">'
            f'<span style="color:#D4AF37;font-weight:700;margin-right:8px;">•</span>{components.esc(obs)}</div>'
            for obs in report.get("rule_based_observations", [])
        )
        st.markdown(f'<div class="vp-card">{obs_items}</div>', unsafe_allow_html=True)
        st.dataframe(pd.DataFrame([motion]), use_container_width=True, hide_index=True)

    with exp_col:
        st.markdown('<div class="vp-section-title">Export & Downloads</div>', unsafe_allow_html=True)
        with st.container(border=True, key="vp_upload_card"):
            st.markdown(
                '<div style="font-size:13px;font-weight:600;color:#F5F5F5;margin-bottom:4px;">Local Export Target</div>'
                '<div style="font-size:12px;color:#A3A3A3;margin-bottom:10px;">Saved to <code>data/exports/</code> and available for immediate download.</div>',
                unsafe_allow_html=True,
            )

            if st.button("Save JSON Report", icon=":material/data_object:", use_container_width=True, key="btn_prep_json"):
                path_j, text_j = report_generator.export_report_json(report)
                st.session_state["export_json_ready"] = (path_j, text_j)
                st.success(f"Saved `data/exports/{path_j}`")

            if "export_json_ready" in st.session_state:
                fname_j, content_j = st.session_state["export_json_ready"]
                st.download_button(
                    "Download JSON",
                    data=content_j.encode("utf-8"),
                    file_name=fname_j,
                    mime="application/json",
                    icon=":material/download:",
                    use_container_width=True,
                    key="dl_report_json",
                )

            if st.button("Save CSV Report", icon=":material/table_view:", use_container_width=True, key="btn_prep_csv"):
                path_c, text_c = report_generator.export_report_csv(report)
                st.session_state["export_csv_ready"] = (path_c, text_c)
                st.success(f"Saved `data/exports/{path_c}`")

            if "export_csv_ready" in st.session_state:
                fname_c, content_c = st.session_state["export_csv_ready"]
                st.download_button(
                    "Download CSV",
                    data=content_c.encode("utf-8"),
                    file_name=fname_c,
                    mime="text/csv",
                    icon=":material/download:",
                    use_container_width=True,
                    key="dl_report_csv",
                )

    st.markdown('<div class="vp-section-title" style="margin-top:12px;">Video Information Summary</div>', unsafe_allow_html=True)
    if report["video_information"]:
        vid_table = pd.DataFrame(report["video_information"])
        cols_to_show = [
            c
            for c in ["video_id", "original_filename", "resolution", "fps", "frame_count", "duration_sec", "status", "avg_motion_percent", "max_motion_percent"]
            if c in vid_table.columns
        ]
        st.dataframe(vid_table[cols_to_show], use_container_width=True, hide_index=True)
    else:
        st.info("No videos registered yet.")

    with st.expander("Phase 3 AI Integration Architecture (Gemini / OpenAI Ready)"):
        st.code(
            "backend.report_generator.BaseAIProvider -> GeminiProvider / OpenAIProvider (Phase 3)\n"
            f"Active Provider: {report['ai_provider_note']}",
            language="text",
        )
