"""VisionPulse — AI-Powered CCTV Intelligence System (Phase 1 & Phase 2 Entry Point)."""

from __future__ import annotations

import streamlit as st
import requests
from frontend.intro import show_intro
from frontend.api import check_connection
from frontend.ui import layout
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

    # === Intro animation (show only once) ===
    if show_intro():
        return

    # === Authentication Check ===
    # If user is not logged in, show login form and stop
    if "vp_user" not in st.session_state:
        st.markdown(
            """
            <div style="
                max-width: 480px;
                margin: 100px auto;
                padding: 40px 32px;
                background: #0f0f23;
                border-radius: 16px;
                box-shadow: 0 20px 50px rgba(0,0,0,0.5);
                border: 1px solid #263549;
                text-align: center;
            ">
                <div style="width: 64px; height: 64px; background: linear-gradient(135deg, #e4b94f, #ffe398);
                            border-radius: 50%; margin: 0 auto 24px; display: inline-flex; align-items: center; justify-content: center;">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                        <polygon points="12 2 15 22 27 8 2 8 12 2"/>
                        <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
                        <polyline points="22 4 12 14.01 9 11.01"/>
                    </svg>
                </div>
                <h2 style="color: #F5F5F5; font-size: 24px; font-weight: 600; margin-bottom: 8px;">VisionPulse</h2>
                <p style="color: #6a7a8c; font-size: 14px; margin-bottom: 32px;">Institute Management Dashboard</p>
                <!-- Login form will appear below -->
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Render login form using Streamlit components
        st.markdown("---")

        with st.form("login_form", border=False):
            col1, col2 = st.columns(2)

            with col1:
                email = st.text_input(
                    "Email address",
                    placeholder="you@institute.edu",
                    pattern="[a-z0-9._%+-]+@[a-z0-9.-]+\\.[a-z]{2,}",
                    help="Enter your registered email",
                    key="login_email",
                    label_visibility="collapsed",
                )

            with col2:
                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password",
                    help="Enter your password",
                    key="login_password",
                    label_visibility="collapsed",
                )

            st.markdown("<div style='padding-top: 16px;'>", unsafe_allow_html=True)
            submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

            if submitted:
                if not email or not password:
                    st.error("Please enter both email and password")
                else:
                    try:
                        # Direct POST to backend auth endpoint
                        resp = requests.post(
                            "http://127.0.0.1:8765/auth.login",
                            json={"email": email, "password": password},
                            headers={"X-VisionPulse": "1"},
                            timeout=5,
                        )
                        data = resp.json()
                        
                        if data.get("success"):
                            st.session_state["vp_user"] = {
                                "email": data.get("email"),
                                "authenticated": True,
                            }
                            st.session_state["vp_intro_complete"] = True
                            st.rerun()
                        else:
                            st.error(data.get("error", "Authentication failed. Please try again."))
                    except requests.exceptions.ConnectionError:
                        st.error("Could not connect to backend. Is the backend running?")
                    except Exception as e:
                        st.error(f"Authentication error: {str(e)}")

        st.stop()

    # User is authenticated — proceed with dashboard
    # Ensure intro doesn't show again on subsequent loads
    st.session_state["vp_intro_complete"] = True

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

    # Render top bar with logout button
    layout.render_top_bar(active_page)

    # Render the selected page
    renderer = PAGE_REGISTRY.get(active_page, overview.render)
    renderer()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        st.error(f"An unexpected error occurred: {error}")
    except RuntimeError as error:
        st.warning(str(error))
