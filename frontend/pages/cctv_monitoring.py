"""Page 2: CCTV Monitoring — Full 16:9 video workspace, upload, OpenCV processing, and downloads."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from frontend.api import config_manager, data_manager, video_processor, video_validator
from frontend.api import media
from frontend import components, layout


def _handle_upload(uploaded_file) -> None:
    if uploaded_file is None:
        return
    token = f"cctv_{uploaded_file.name}_{uploaded_file.size}"
    if st.session_state.get("last_cctv_upload_token") == token:
        return
    st.session_state["last_cctv_upload_token"] = token
    res = video_validator.ingest_uploaded_video(uploaded_file.name, uploaded_file.getvalue())
    st.session_state["last_cctv_upload_status"] = res
    if res["ok"]:
        st.session_state["selected_video_id"] = res["video"]["video_id"]
        st.toast(res["message"])
        st.rerun()


def render() -> None:
    """Render the reconstructed CCTV Monitoring workspace."""
    layout.render_page_header(
        title="CCTV Monitoring",
        subtitle="Upload surveillance footage, validate streams, run OpenCV motion analysis, and export outputs.",
        status_label="Local Storage Only",
        status_type="gold",
    )

    videos_df = data_manager.list_videos()

    up_col, sel_col = st.columns([1.1, 1.4], gap="medium")
    with up_col:
        with st.container(border=True, key="vp_upload_card"):
            st.markdown('<div class="vp-section-title" style="margin-bottom:8px;">Upload Footage</div>', unsafe_allow_html=True)
            uploaded = st.file_uploader(
                "Drag and drop CCTV video or browse files",
                type=["mp4", "avi", "mov", "mkv"],
                help="Supported formats: MP4, AVI, MOV, MKV • Max file size: 500 MB",
                key="cctv_video_uploader",
            )
            st.caption("Supported: `MP4`, `AVI`, `MOV`, `MKV`  •  Limit: `500 MB`")
            if uploaded is not None:
                _handle_upload(uploaded)

            last_status = st.session_state.get("last_cctv_upload_status")
            if isinstance(last_status, dict):
                pill = "vp-pill-success" if last_status.get("ok") else "vp-pill-error"
                st.markdown(
                    f'<div class="vp-card" style="padding:10px 12px;margin-top:8px;margin-bottom:0;">'
                    f'<span class="vp-pill {pill}" style="margin-bottom:4px;">'
                    f'{"Validated" if last_status.get("ok") else "Validation Failed"}</span>'
                    f'<div style="font-size:12.5px;color:#F5F5F5;">{components.esc(last_status.get("message", ""))}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

    with sel_col:
        with st.container(border=True, key="vp_cctv_workspace"):
            st.markdown('<div class="vp-section-title" style="margin-bottom:8px;">Active Camera Clip</div>', unsafe_allow_html=True)
            if videos_df.empty:
                components.render_cctv_empty_viewport(
                    title="No Footage Available",
                    subtitle="Upload an MP4, AVI, MOV, or MKV CCTV clip on the left to start OpenCV analysis.",
                )
                return

            video_map = {
                f"{row['original_filename']} • {row['status']} ({row['resolution']})": str(row["video_id"])
                for _, row in videos_df.iterrows()
            }
            labels = list(video_map.keys())
            default_idx = 0
            saved_id = st.session_state.get("selected_video_id") or config_manager.load_app_state().get("selected_video_id")
            for idx, lbl in enumerate(labels):
                if video_map[lbl] == saved_id:
                    default_idx = idx
                    break

            selected_label = st.selectbox(
                "Select Video",
                labels,
                index=default_idx,
                label_visibility="collapsed",
                key="cctv_video_selector",
            )
            video_id = video_map[selected_label]
            st.session_state["selected_video_id"] = video_id
            video = data_manager.get_video(video_id)
            if video is None:
                st.error("Selected video record could not be loaded.")
                return

            settings = config_manager.load_settings()
            act1, act2, act3 = st.columns([1.3, 1.2, 0.85], gap="small", vertical_alignment="center")
            with act1:
                process_clicked = st.button(
                    "Process Video",
                    icon=":material/play_circle:",
                    type="primary",
                    use_container_width=True,
                    key=f"process_btn_{video_id}",
                )
            with act2:
                proc_path = Path(str(video.get("processed_path", "")))
                if (clip := media(video, "processed")):
                    mime = "video/webm" if proc_path.suffix.lower() == ".webm" else "video/mp4"
                    st.download_button(
                        label=f"Download ({proc_path.suffix.upper().lstrip('.')})",
                        data=clip,
                        file_name=f"visionpulse_{Path(video['original_filename']).stem}{proc_path.suffix}",
                        mime=mime,
                        icon=":material/download:",
                        use_container_width=True,
                        key=f"dl_proc_{video_id}",
                    )
                else:
                    st.button(
                        "Download Output",
                        icon=":material/download:",
                        disabled=True,
                        use_container_width=True,
                    )
            with act3:
                if st.button(
                    "Remove",
                    icon=":material/delete:",
                    use_container_width=True,
                    key=f"remove_btn_{video_id}",
                ):
                    data_manager.delete_video(video_id)
                    st.session_state["selected_video_id"] = ""
                    st.toast(f"Removed '{video.get('original_filename', video_id)}'.")
                    st.rerun()

            st.markdown(
                f'<div style="margin-top:10px;padding-top:10px;border-top:1px solid #292929;">'
                f'<div style="display:flex;justify-content:space-between;align-items:center;">'
                f'<span style="font-size:14px;font-weight:600;color:#F5F5F5;">{components.esc(video.get("original_filename", ""))}</span>'
                f'<span class="vp-pill vp-pill-gold">{components.esc(video.get("status", "Uploaded"))}</span>'
                f'</div>'
                f'<div class="vp-mono" style="font-size:12px;color:#A3A3A3;margin-top:4px;">'
                f'ID: {components.esc(video_id)} • Codec: {components.esc(video.get("codec", "N/A"))} • '
                f'Uploaded: {components.esc(str(video.get("uploaded_at", ""))[:19])}'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    duration_sec = float(video.get("duration_sec") or 0.0)
    fps = float(video.get("fps") or 0.0)
    frame_count = int(float(video.get("frame_count") or 0))
    size_str = components.format_file_size(float(video.get("file_size_bytes") or 0))
    components.render_kpi_grid(
        [
            {"label": "Duration", "value": f"{duration_sec:.2f}s", "subtitle": "Clip length", "icon": "clock"},
            {"label": "Resolution", "value": str(video.get("resolution", "N/A")), "subtitle": f"Codec {video.get('codec', 'N/A')}", "icon": "video"},
            {"label": "Frame Rate", "value": f"{fps:.2f}", "subtitle": "Frames per second", "icon": "activity"},
            {"label": "Total Frames", "value": f"{frame_count:,}", "subtitle": f"Size {size_str}", "icon": "frames"},
        ],
        columns=4,
    )

    if process_clicked:
        progress_bar = st.progress(0.0, text="Initializing OpenCV video pipeline...")
        status_box = st.empty()
        status_box.info(
            f"Running {settings['motion_algorithm']} • Sample 1/{settings['frame_sampling_rate']} • {settings['processing_resolution']}"
        )

        def _on_progress(pct: float, curr: int, total: int, text: str) -> None:
            progress_bar.progress(max(0.0, min(1.0, pct)), text=text)

        result = video_processor.process_video(video_id, progress_callback=_on_progress)
        if result.get("ok"):
            status_box.success(result["message"])
            st.rerun()
        else:
            progress_bar.progress(0.0, text="Processing failed")
            status_box.error(f"Processing failed: {result.get('message', 'Unknown error')}")

    c_mode, c_seek = st.columns([1.2, 1.8], vertical_alignment="center")
    with c_mode:
        default_mode = settings.get("preview_default_mode", "Side-by-Side")
        mode_map = {"Side-by-Side": 0, "Original": 1, "Processed": 2}
        preview_mode = st.radio(
            "Player Layout",
            ["Side-by-Side", "Original Only", "Processed Only"],
            index=mode_map.get(default_mode, 0),
            horizontal=True,
            key="cctv_layout_mode",
        )
    with c_seek:
        max_seek = max(0, int(duration_sec))
        seek_sec = (
            st.slider("Playback Seek Start (seconds)", min_value=0, max_value=max_seek, value=0, key=f"seek_{video_id}")
            if max_seek > 0
            else 0
        )

    orig_path = Path(str(video.get("file_path", "")))
    proc_path = Path(str(video.get("processed_path", "")))
    autoplay = bool(settings.get("autoplay_preview", False))

    def _render_original() -> None:
        st.markdown('<div class="vp-section-title">Original Stream</div>', unsafe_allow_html=True)
        if (clip := media(video, "original")):
            st.video(clip, start_time=seek_sec, autoplay=autoplay)
            if orig_path.suffix.lower() in (".avi", ".mkv"):
                st.caption("AVI/MKV browser playback depends on client codecs; processed WebM plays natively.")
        else:
            components.render_cctv_empty_viewport("Original file missing", "Re-upload footage to preview.")

    def _render_processed() -> None:
        st.markdown('<div class="vp-section-title">Processed Stream</div>', unsafe_allow_html=True)
        if (clip := media(video, "processed")):
            fmt = "video/webm" if proc_path.suffix.lower() == ".webm" else "video/mp4"
            st.video(clip, format=fmt, start_time=seek_sec, autoplay=autoplay)
            summary = data_manager.load_processing_summary_json(video_id)
            if summary:
                st.caption(
                    f"Codec `{summary.get('output_codec', 'N/A')}`  •  "
                    f"Mean Motion `{summary.get('avg_motion_percent', 0)}%`  •  "
                    f"Events `{summary.get('motion_events_detected', 0)}`"
                )
        else:
            components.render_cctv_empty_viewport(
                title="Processed Stream Standby",
                subtitle="Click 'Process Video' above to generate OpenCV motion output.",
            )

    if preview_mode == "Side-by-Side":
        p_left, p_right = st.columns(2, gap="medium")
        with p_left:
            _render_original()
        with p_right:
            _render_processed()
    elif preview_mode == "Original Only":
        _render_original()
    else:
        _render_processed()
