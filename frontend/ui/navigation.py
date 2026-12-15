"""Persistent sidebar navigation registry for VisionPulse's 11 pages."""

from __future__ import annotations

import streamlit as st

PAGES: list[dict[str, str]] = [
    {"name": "Overview", "icon": ":material/dashboard:", "group": "COMMAND CENTER"},
    {"name": "CCTV Monitoring", "icon": ":material/videocam:", "group": "COMMAND CENTER"},
    {"name": "People Detection", "icon": ":material/group:", "group": "AI INTELLIGENCE"},
    {"name": "Activity Recognition", "icon": ":material/directions_run:", "group": "AI INTELLIGENCE"},
    {"name": "Object Monitoring", "icon": ":material/inventory_2:", "group": "AI INTELLIGENCE"},
    {"name": "Activity Timeline", "icon": ":material/timeline:", "group": "ANALYTICS"},
    {"name": "Room Analytics", "icon": ":material/analytics:", "group": "ANALYTICS"},
    {"name": "AI Reports", "icon": ":material/description:", "group": "INTELLIGENCE"},
    {"name": "Ask AI", "icon": ":material/auto_awesome:", "group": "INTELLIGENCE"},
    {"name": "Alerts & Notifications", "icon": ":material/notifications:", "group": "SYSTEM"},
    {"name": "Settings", "icon": ":material/settings:", "group": "SYSTEM"},
]

PAGE_NAMES: list[str] = [p["name"] for p in PAGES]
PAGE_GROUP_MAP: dict[str, str] = {p["name"]: p["group"] for p in PAGES}


def init_navigation_state() -> str:
    """Initialize and return the active page name in Streamlit session state."""
    if "current_page" not in st.session_state or st.session_state["current_page"] not in PAGE_NAMES:
        st.session_state["current_page"] = "Overview"
    return str(st.session_state["current_page"])


def set_page(page_name: str) -> None:
    """Navigate to a valid VisionPulse page."""
    if page_name in PAGE_NAMES:
        st.session_state["current_page"] = page_name


def get_page_group(page_name: str) -> str:
    """Return the sidebar group heading for a page."""
    return PAGE_GROUP_MAP.get(page_name, "COMMAND CENTER")
