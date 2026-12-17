"""Frontend AppTest integration checks for CCTV Monitoring USB Mobile Camera UI."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pandas as pd
from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _mock_backend(monkeypatch, *, obs_present: bool = True) -> dict:
    from frontend import api
    from frontend.features import analysis, usb_camera_ui
    from frontend.pages import cctv_monitoring
    from frontend.ui import layout

    state = {
        "connected": False,
        "camera_index": None,
        "camera_name": "",
        "backend": "",
        "resolution": [0, 0],
        "target_fps": 15,
        "capture_fps": 0.0,
        "processing_fps": 0.0,
        "inference_ms": 0.0,
        "detector": "yolo11n.pt",
        "device": "cpu",
        "include_pose": False,
        "frames_processed": 0,
        "detection_count": 0,
        "tracked_count": 0,
        "track_ids": [],
        "tracking_status": "Standby",
        "frame_seq": 0,
        "error": "",
        "recovery": "",
    }

    devices = [
        {"index": 0, "name": "TranScreen Camera", "is_obs_virtual": False, "is_integrated": False, "selectable": True},
        {"index": 1, "name": "Integrated Camera", "is_obs_virtual": False, "is_integrated": True, "selectable": False},
    ]
    if obs_present:
        devices.append(
            {"index": 2, "name": "OBS Virtual Camera", "is_obs_virtual": True, "is_integrated": False, "selectable": True}
        )

    def _list_cameras():
        return {
            "cameras": devices,
            "obs_detected": obs_present,
            "obs_index": 2 if obs_present else None,
            "obs_guidance": "Start scrcpy and OBS Studio -> Start Virtual Camera.",
        }

    def _connect(camera_index=None, **kwargs):
        state.update(
            {
                "connected": True,
                "camera_index": camera_index,
                "camera_name": "OBS Virtual Camera",
                "backend": kwargs.get("backend", "DSHOW"),
                "resolution": [kwargs.get("width", 1280), kwargs.get("height", 720)],
                "target_fps": kwargs.get("fps", 15),
                "capture_fps": 15.0,
                "processing_fps": 12.4,
                "inference_ms": 62.0,
                "detection_count": 1,
                "tracked_count": 1,
                "track_ids": [1],
                "tracking_status": "Tracking Active (ByteTrack)",
                "error": "",
                "recovery": "",
            }
        )
        return {"ok": True, "status": dict(state)}

    def _disconnect():
        state.update(
            {
                "connected": False,
                "camera_index": None,
                "camera_name": "",
                "resolution": [0, 0],
                "processing_fps": 0.0,
                "detection_count": 0,
                "tracked_count": 0,
                "track_ids": [],
                "tracking_status": "Standby",
            }
        )
        return {"ok": True, "status": dict(state)}

    cam_ns = SimpleNamespace(
        list_cameras=_list_cameras,
        connect=_connect,
        disconnect=_disconnect,
        status=lambda: dict(state),
    )
    cfg_ns = SimpleNamespace(
        load_settings=lambda: {"theme_accent": "Aurora", "reduced_motion": False},
        load_app_state=lambda: {},
    )
    data_ns = SimpleNamespace(list_videos=lambda: pd.DataFrame())
    notif_ns = SimpleNamespace(
        get_notifications=lambda: [],
        get_unread_count=lambda: 0,
    )

    monkeypatch.setattr(api, "check_connection", lambda: None)
    monkeypatch.setattr(api, "camera", cam_ns)
    monkeypatch.setattr(usb_camera_ui, "camera", cam_ns)
    monkeypatch.setattr(usb_camera_ui, "live_url", lambda kind, snapshot=False: f"http://127.0.0.1:8765/live/{kind}/999/mac")
    monkeypatch.setattr(api, "call", lambda op, *a, **kw: {"status": "Idle"} if op == "jobs.status" else {})
    monkeypatch.setattr(analysis, "call", lambda op, *a, **kw: {"status": "Idle"} if op == "jobs.status" else {})
    monkeypatch.setattr(layout, "config_manager", cfg_ns)
    monkeypatch.setattr(layout, "data_manager", data_ns)
    monkeypatch.setattr(layout, "notification_manager", notif_ns)
    monkeypatch.setattr(cctv_monitoring, "data_manager", data_ns)
    monkeypatch.setattr(
        api.analytics,
        "get_overview_kpis",
        lambda: {
            "total_videos": 0,
            "processed_videos": 0,
            "total_motion_events": 0,
            "total_frames_analyzed": 0,
            "avg_brightness": 0.0,
            "avg_motion_percent": 0.0,
            "max_motion_percent": 0.0,
        },
    )
    monkeypatch.setattr(api.analytics, "get_processing_history", lambda: pd.DataFrame())
    monkeypatch.setattr(api.analytics, "get_activity_timeline", lambda: pd.DataFrame())
    monkeypatch.setattr(api.notification_manager, "get_notifications", lambda: [])
    return state


def test_usb_mobile_camera_ui_connect_disconnect_and_obs_default(monkeypatch) -> None:
    state = _mock_backend(monkeypatch, obs_present=True)
    at = AppTest.from_file(str(PROJECT_ROOT / "app.py"), default_timeout=20)
    at.query_params["intro"] = "0"
    at.run()

    at.sidebar.button(key="nav_CCTV Monitoring").click().run()
    assert not at.exception
    assert at.radio(key="cctv_input_source").value == "Uploaded Video"

    # Switch to USB Mobile Camera
    at.radio(key="cctv_input_source").set_value("USB Mobile Camera").run()
    assert not at.exception and not at.error

    # Integrated Camera must never appear in the selectable camera list; OBS Virtual Camera is default.
    options = at.selectbox(key="usb_cam_device_select").options
    assert all("Integrated Camera" not in opt for opt in options)
    assert "OBS Virtual Camera" in at.selectbox(key="usb_cam_device_select").value

    # Connect
    at.button(key="usb_cam_connect_btn").click().run()
    assert not at.exception and not at.error
    assert state["connected"] is True
    assert state["camera_index"] == 2

    # Disconnect
    at.button(key="usb_cam_disconnect_btn").click().run()
    assert not at.exception and not at.error
    assert state["connected"] is False


def test_usb_mobile_camera_ui_warns_when_obs_unavailable(monkeypatch) -> None:
    _mock_backend(monkeypatch, obs_present=False)
    at = AppTest.from_file(str(PROJECT_ROOT / "app.py"), default_timeout=20)
    at.query_params["intro"] = "0"
    at.run()

    at.sidebar.button(key="nav_CCTV Monitoring").click().run()
    at.radio(key="cctv_input_source").set_value("USB Mobile Camera").run()
    assert not at.exception
    # Placeholder is selected, not TranScreen Camera or Integrated Camera, so Connect stays disabled.
    assert at.button(key="usb_cam_connect_btn").disabled is True
    assert any("OBS Virtual Camera was not detected" in w.value for w in at.warning)
