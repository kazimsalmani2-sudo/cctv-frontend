"""Streamlit client for the local VisionPulse service."""
import json
import os
from functools import partial
from types import SimpleNamespace
from urllib.parse import quote

import pandas as pd
import requests


def post(operation, **options):
    port = int(os.getenv("VISIONPULSE_PORT", "8765"))
    headers = {"X-VisionPulse": "1", **options.pop("headers", {})}
    return requests.post(f"http://127.0.0.1:{port}/{operation}", headers=headers,
                         timeout=(5, 3600), stream=True, **options)


def receive(response, callback=None):
    with response:
        response.raise_for_status()
        for line in response.iter_lines(chunk_size=None if callback is None else 128):
            event = json.loads(line)
            if "progress" in event:
                if callback:
                    callback(*event["progress"])
            elif "table" in event:
                return pd.DataFrame(**event["table"])
            elif "result" in event:
                return event["result"]
            else:
                raise RuntimeError(f"Backend operation failed: {event['error']}")
    raise ConnectionError("Backend closed without a result")


def call(operation, *args, progress_callback=None, **kwargs):
    return receive(post(operation, json=[args, kwargs]), progress_callback)


def check_connection():
    try:
        call("health")
    except requests.RequestException as exc:
        raise ConnectionError from exc


def upload(filename, payload):
    return receive(post("upload", data=payload, headers={"X-Filename": quote(filename)}))


def media(video, kind):
    with post("media", json=[[video["video_id"], kind], {}]) as response:
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return response.content or None



analytics = SimpleNamespace(
    get_activity_timeline=partial(call, "analytics.get_activity_timeline"),
    get_brightness_analysis=partial(call, "analytics.get_brightness_analysis"),
    get_motion_event_distribution=partial(call, "analytics.get_motion_event_distribution"),
    get_motion_over_time=partial(call, "analytics.get_motion_over_time"),
    get_overview_kpis=partial(call, "analytics.get_overview_kpis"),
    get_processing_history=partial(call, "analytics.get_processing_history"),
    get_processing_statistics=partial(call, "analytics.get_processing_statistics"),
    get_video_duration_comparison=partial(call, "analytics.get_video_duration_comparison"),
)

config_manager = SimpleNamespace(
    clear_storage_directories=partial(call, "config_manager.clear_storage_directories"),
    load_app_state=partial(call, "config_manager.load_app_state"),
    load_settings=partial(call, "config_manager.load_settings"),
    reset_settings=partial(call, "config_manager.reset_settings"),
    resolutions=partial(call, "config_manager.resolutions"),
    save_app_state=partial(call, "config_manager.save_app_state"),
    save_settings=partial(call, "config_manager.save_settings"),
    utc_now_iso=partial(call, "config_manager.utc_now_iso"),
)

data_manager = SimpleNamespace(
    delete_video=partial(call, "data_manager.delete_video"),
    get_video=partial(call, "data_manager.get_video"),
    list_videos=partial(call, "data_manager.list_videos"),
    load_csv=partial(call, "data_manager.load_csv"),
    load_processing_summary_json=partial(call, "data_manager.load_processing_summary_json"),
    reset_all_csvs=partial(call, "data_manager.reset_all_csvs"),
)

notification_manager = SimpleNamespace(
    add_notification=partial(call, "notification_manager.add_notification"),
    categories=partial(call, "notification_manager.categories"),
    clear_notifications=partial(call, "notification_manager.clear_notifications"),
    get_notifications=partial(call, "notification_manager.get_notifications"),
    get_unread_count=partial(call, "notification_manager.get_unread_count"),
    mark_all_as_read=partial(call, "notification_manager.mark_all_as_read"),
    mark_as_read=partial(call, "notification_manager.mark_as_read"),
)

report_generator = SimpleNamespace(
    answer_rule_based_question=partial(call, "report_generator.answer_rule_based_question"),
    build_rule_based_report=partial(call, "report_generator.build_rule_based_report"),
    export_report_csv=partial(call, "report_generator.export_report_csv"),
    export_report_json=partial(call, "report_generator.export_report_json"),
)

video_processor = SimpleNamespace(
    process_video=partial(call, "video_processor.process_video"),
)

video_validator = SimpleNamespace(
    ingest_uploaded_video=upload,
)
