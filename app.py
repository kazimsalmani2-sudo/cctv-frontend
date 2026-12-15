"""VisionPulse — AI-Powered CCTV Intelligence System (Phase 1 & Phase 2 Entry Point)."""

from __future__ import annotations

import streamlit as st
from frontend.intro import show_intro
from frontend.api import check_connection
from frontend import layout
from frontend.pages import (
    activity_recognition,
    activity_timeline,
    ai_reports,
    alerts,
    ask_ai,
    cctv_monitoring,
    object_monitoring,
    overview,
    people_detection,
    room_analytics,
    settings,
)

PAGE_REGISTRY = {
    "Overview": overview.render,
    "CCTV Monitoring": cctv_monitoring.render,
    "People Detection": people_detection.render,
    "Activity Recognition": activity_recognition.render,
    "Object Monitoring": object_monitoring.render,
    "Activity Timeline": activity_timeline.render,
    "Room Analytics": room_analytics.render,
    "AI Reports": ai_reports.render,
    "Ask AI": ask_ai.render,
    "Alerts & Notifications": alerts.render,
    "Settings": settings.render,
}


def main() -> None:
    """Configure Streamlit and dispatch the active VisionPulse page."""
    st.set_page_config(
        page_title="VisionPulse — See. Analyze. Act.",
        page_icon=":material/visibility:",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    if show_intro():
        return

    try:
        check_connection()
    except ConnectionError:
        st.error("VisionPulse backend unavailable. Start python -m backend.api in cctv-backend.")
        st.stop()
    layout.inject_theme_assets()
    active_page = layout.render_sidebar()
    layout.render_top_bar(active_page)

    renderer = PAGE_REGISTRY.get(active_page, overview.render)
    renderer()


if __name__ == "__main__":
    main()
