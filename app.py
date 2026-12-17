"""VisionPulse — AI-Powered CCTV Intelligence System (Phase 1 & Phase 2 Entry Point)."""

from __future__ import annotations

from frontend.auth import require_login, profile_page, logout
import streamlit as st
from frontend.intro import show_intro
from frontend.api import check_connection
from frontend.ui import layout
from frontend.features import analysis
from requests import RequestException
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
    
    require_login()
    
    with st.sidebar:
        user = st.session_state["vp_user"]

        st.caption("SIGNED IN AS")
        st.write(user["name"])

        if st.button(
            "My profile",
            use_container_width=True,
            key="open_operator_profile"
        ):
            st.session_state["vp_profile_open"] = True
            st.rerun()

        if st.button(
            "Log out",
            use_container_width=True,
            key="operator_logout"
        ):
            logout()
            
    if show_intro():
        return

    try:
        check_connection()
    except ConnectionError as error:
        st.error(str(error))
        if st.button("Retry connection", type="primary"):
            st.rerun()
        st.stop()
    layout.inject_theme_assets()
    if st.session_state.get("vp_profile_open"):
        profile_page()
        return
    active_page = layout.render_sidebar()
    layout.render_top_bar(active_page)

    renderer = PAGE_REGISTRY.get(active_page, overview.render)
    analysis.panel()
    renderer()


if __name__ == "__main__":
    try:
        main()
    except RequestException:
        st.error("The local service could not complete this request. Check the backend and saved settings.")
    except RuntimeError as error:
        st.warning(str(error))
