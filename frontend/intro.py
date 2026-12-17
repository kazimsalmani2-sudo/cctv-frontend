from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components


INTRO_FOLDER = Path(__file__).resolve().parent / "assets" / "intro"

camera_intro = components.declare_component(
    "vp_lens_intro",
    path=str(INTRO_FOLDER),
)


def show_intro() -> bool:
    """Render the VisionPulse intro animation once, then proceed to login.

    Returns:
        True if the intro is still being displayed (keeps showing),
        False if the intro was completed, skipped, or failed so the
        app can proceed to authentication/dashboard.
    """
    if st.session_state.get("vp_intro_complete", False):
        return False

    if st.query_params.get("intro") == "0":
        st.session_state["vp_intro_complete"] = True
        return False

    # Attempt to render the WebGL intro component; gracefully fall back
    # if the component is not available or fails to load, treating it
    # as if the user skipped the intro so the app proceeds to login.
    try:
        with st.container(key="vp_intro_screen"):
            result = camera_intro(key="vp_camera_entry", default=None)
    except Exception:
        result = None

    if result == "finished" or result == "skipped":
        st.session_state["vp_intro_complete"] = True
        st.rerun()
        return False  # intro completed/skipped, proceed past it

    # If the component failed or produced no result, treat as skipped
    st.session_state["vp_intro_complete"] = True
    st.rerun()
    return False  # intro treated as skipped, proceed to authentication