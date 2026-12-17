"""USB Mobile Camera (scrcpy + OBS Virtual Camera) live monitoring controls and viewports."""

from __future__ import annotations

import time
from typing import Any

import streamlit as st

from frontend.api import camera, live_url
from frontend.ui import components

RESOLUTION_PRESETS: dict[str, tuple[int, int]] = {
    "1280 x 720 (HD)": (1280, 720),
    "854 x 480 (SD)": (854, 480),
    "640 x 360 (Fast CPU)": (640, 360),
}


def _refresh_inventory() -> dict[str, Any]:
    inventory = camera.list_cameras()
    st.session_state["usb_camera_inventory"] = inventory
    return inventory


def _render_live_viewport(title: str, stream_url: str | None, empty_title: str, empty_subtitle: str) -> None:
    st.markdown(f'<div class="vp-section-title">{components.esc(title)}</div>', unsafe_allow_html=True)
    if stream_url:
        st.markdown(
            f'<div style="width:100%;aspect-ratio:16/9;background:#050505;border:1px solid #263549;'
            f'border-radius:10px;overflow:hidden;display:flex;align-items:center;justify-content:center;">'
            f'<img src="{components.esc(stream_url)}" alt="{components.esc(title)}" '
            f'style="width:100%;height:100%;object-fit:contain;display:block;" />'
            f'</div>',
            unsafe_allow_html=True,
        )
    else:
        components.render_cctv_empty_viewport(title=empty_title, subtitle=empty_subtitle)


def render_usb_mobile_camera() -> None:
    """Render USB Mobile Camera selection, controls, live feeds, and real-time YOLO/ByteTrack telemetry."""
    if "usb_camera_inventory" not in st.session_state:
        _refresh_inventory()

    inventory = st.session_state["usb_camera_inventory"]
    all_devices = inventory.get("cameras", [])
    selectable_devices = [d for d in all_devices if not d.get("is_integrated") and d.get("selectable", True)]
    blocked_devices = [d for d in all_devices if d.get("is_integrated")]
    obs_device = next((d for d in selectable_devices if d.get("is_obs_virtual")), None)

    live_status = camera.status()
    is_connected = bool(live_status.get("connected", False))

    ctrl_col, info_col = st.columns([1.35, 1.0], gap="medium")
    with ctrl_col:
        with st.container(border=True, key="vp_usb_camera_card"):
            hdr_l, hdr_r = st.columns([2.0, 1.0], vertical_alignment="center")
            with hdr_l:
                st.markdown('<div class="vp-section-title" style="margin:0;">USB Mobile Camera Bridge</div>', unsafe_allow_html=True)
            with hdr_r:
                if st.button("Refresh Cameras", icon=":material/refresh:", key="usb_cam_refresh_btn", use_container_width=True, disabled=is_connected):
                    inventory = _refresh_inventory()
                    st.rerun()

            if obs_device is not None:
                st.success(f"OBS Virtual Camera detected at DirectShow index {obs_device['index']}.")
            else:
                st.warning(
                    "OBS Virtual Camera was not detected. Do not use the laptop webcam; start scrcpy and OBS Virtual Camera first."
                )
                st.info(inventory.get("obs_guidance", ""))

            if blocked_devices:
                blocked_names = ", ".join(f"{d['name']} (index {d['index']})" for d in blocked_devices)
                st.caption(f"Built-in laptop webcam blocked by policy: {blocked_names}")

            selected_index: int | None = None
            if selectable_devices:
                device_labels: list[str] = []
                label_to_index: dict[str, int] = {}
                default_idx = 0
                for pos, dev in enumerate(selectable_devices):
                    tag = "OBS Virtual Camera" if dev.get("is_obs_virtual") else "External Device"
                    label = f"[{tag}] {dev['name']} (Index {dev['index']})"
                    device_labels.append(label)
                    label_to_index[label] = int(dev["index"])
                    if dev.get("is_obs_virtual"):
                        default_idx = pos

                if obs_device is None:
                    placeholder = "-- Select OBS Virtual Camera (Not Detected) --"
                    device_labels.insert(0, placeholder)
                    default_idx = 0

                chosen_label = st.selectbox(
                    "Camera Device",
                    device_labels,
                    index=default_idx,
                    key="usb_cam_device_select",
                    disabled=is_connected,
                )
                selected_index = label_to_index.get(chosen_label)
            else:
                st.selectbox(
                    "Camera Device",
                    ["No non-integrated camera devices detected"],
                    disabled=True,
                    key="usb_cam_device_empty",
                )

            cfg1, cfg2, cfg3 = st.columns(3)
            with cfg1:
                res_label = st.selectbox(
                    "Resolution",
                    list(RESOLUTION_PRESETS.keys()),
                    index=0,
                    key="usb_cam_resolution",
                    disabled=is_connected,
                )
            with cfg2:
                target_fps = st.selectbox(
                    "Target FPS",
                    [15, 30],
                    index=0,
                    key="usb_cam_fps",
                    disabled=is_connected,
                )
            with cfg3:
                backend_label = st.selectbox(
                    "OpenCV Backend",
                    ["DSHOW", "ANY"],
                    index=0,
                    key="usb_cam_backend",
                    disabled=is_connected,
                )

            include_pose = st.checkbox(
                "Include pose keypoints (slower on CPU)",
                value=False,
                key="usb_cam_pose",
                disabled=is_connected,
            )

            btn1, btn2 = st.columns(2, gap="small")
            with btn1:
                connect_disabled = is_connected or selected_index is None
                if st.button(
                    "Connect Camera",
                    icon=":material/link:",
                    type="primary",
                    use_container_width=True,
                    disabled=connect_disabled,
                    key="usb_cam_connect_btn",
                ):
                    width, height = RESOLUTION_PRESETS[res_label]
                    res = camera.connect(
                        selected_index,
                        width=width,
                        height=height,
                        fps=int(target_fps),
                        backend=backend_label,
                        include_pose=bool(include_pose),
                    )
                    if res.get("ok"):
                        st.session_state["usb_cam_connect_nonce"] = int(time.time() * 1000)
                        st.session_state.pop("usb_cam_last_error", None)
                        st.toast("Connected to USB mobile camera bridge.")
                    else:
                        st.session_state["usb_cam_last_error"] = {
                            "error": res.get("error", "Camera connection failed."),
                            "recovery": res.get("recovery", ""),
                        }
                    st.rerun()

            with btn2:
                if st.button(
                    "Disconnect Camera",
                    icon=":material/link_off:",
                    use_container_width=True,
                    disabled=not is_connected,
                    key="usb_cam_disconnect_btn",
                ):
                    camera.disconnect()
                    st.session_state.pop("usb_cam_last_error", None)
                    st.toast("Disconnected camera and released OpenCV resources.")
                    st.rerun()

    with info_col:
        with st.container(border=True, key="vp_usb_setup_card"):
            st.markdown('<div class="vp-section-title" style="margin-bottom:8px;">USB Phone Pipeline</div>', unsafe_allow_html=True)
            st.markdown(
                '<div style="font-size:13px;color:#cbd5e1;line-height:1.55;">'
                '<strong>Signal Chain:</strong> Android Rear Camera &rarr; USB &rarr; '
                '<code>scrcpy</code> &rarr; OBS Window Capture &rarr; OBS Virtual Camera &rarr; '
                'OpenCV (DirectShow) &rarr; YOLO11 (person, class 0) &rarr; ByteTrack'
                '</div>',
                unsafe_allow_html=True,
            )
            with st.expander("Phone / scrcpy / OBS Setup & Recovery Guide", expanded=not is_connected):
                st.markdown(
                    "1. On your Redmi/Xiaomi/POCO (Android 15+), enable **Developer options**, **USB debugging**, and **USB debugging (Security settings)**.\n"
                    "2. Connect via USB cable and accept **Allow USB debugging?**.\n"
                    "3. Start `scrcpy` (no Wi-Fi): `scrcpy --video-source=camera --camera-facing=back --camera-size=1280x720 --no-audio` "
                    "(or mirror the camera app via `scrcpy --no-audio`).\n"
                    "4. In **OBS Studio**, add **Window Capture** targeting `scrcpy` and click **Start Virtual Camera**.\n"
                    "5. Select **OBS Virtual Camera** on the left and click **Connect Camera**."
                )

    @st.fragment(run_every=1.0 if is_connected else None)
    def _live_telemetry_fragment() -> None:
        status = camera.status()
        connected_now = bool(status.get("connected", False))
        err_state = st.session_state.get("usb_cam_last_error") or {}
        err_msg = status.get("error") or err_state.get("error", "")
        rec_msg = status.get("recovery") or err_state.get("recovery", "")

        if err_msg:
            st.error(f"{err_msg}\n\nRecovery: {rec_msg}" if rec_msg else err_msg)

        res = status.get("resolution") or [0, 0]
        res_text = f"{res[0]}x{res[1]}" if res[0] and res[1] else "Standby"
        track_ids = status.get("track_ids") or []
        track_sub = (
            "IDs: " + ", ".join(f"#{tid}" for tid in track_ids[:6])
            if track_ids
            else "Real ByteTrack IDs"
        )
        conn_label = "Connected" if connected_now else ("Error" if err_msg else "Disconnected")

        components.render_kpi_grid(
            [
                {
                    "label": "Connection",
                    "value": conn_label,
                    "subtitle": status.get("camera_name") or "OBS Virtual Camera",
                    "icon": "video",
                    "highlight_gold": connected_now,
                },
                {
                    "label": "People Detected",
                    "value": str(status.get("detection_count", 0)),
                    "subtitle": f"YOLO COCO class 0 • {status.get('inference_ms', 0.0):.0f} ms",
                    "icon": "people",
                },
                {
                    "label": "Processing FPS",
                    "value": f"{status.get('processing_fps', 0.0):.1f}",
                    "subtitle": f"Capture {status.get('capture_fps', 0.0):.1f} FPS • {res_text}",
                    "icon": "activity",
                },
                {
                    "label": "Tracking Status",
                    "value": status.get("tracking_status", "Standby"),
                    "subtitle": track_sub,
                    "icon": "shield",
                },
            ],
            columns=4,
        )

        if is_connected and not connected_now:
            st.rerun()

    _live_telemetry_fragment()

    # Keep MJPEG <img> viewports outside the 1-second telemetry fragment so streams never flicker or reconnect.
    orig_stream = None
    proc_stream = None
    if is_connected:
        nonce = st.session_state.get("usb_cam_connect_nonce", 0)
        orig_ticket = live_url("original")
        proc_ticket = live_url("processed")
        orig_stream = f"{orig_ticket}?v={nonce}" if orig_ticket else None
        proc_stream = f"{proc_ticket}?v={nonce}" if proc_ticket else None

    p_left, p_right = st.columns(2, gap="medium")
    with p_left:
        _render_live_viewport(
            "Original Live Feed (USB Mobile Camera)",
            orig_stream,
            "Live Feed Standby",
            "Connect OBS Virtual Camera above to view the live Android phone stream.",
        )
    with p_right:
        _render_live_viewport(
            "Processed Live Feed (YOLO11 + ByteTrack)",
            proc_stream,
            "YOLO Detection Standby",
            "Real person bounding boxes, confidence scores, and ByteTrack IDs appear here once connected.",
        )
