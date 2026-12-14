"""Reusable, self-contained HTML/CSS/Plotly UI components for VisionPulse."""

from __future__ import annotations

import html
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

SVG_ICONS: dict[str, str] = {
    "video": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="23 7 16 12 23 17 23 7"/><rect x="1" y="5" width="15" height="14" rx="2"/></svg>',
    "camera_lg": '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M23 7l-7 5 7 5V7z"/><rect x="1" y="5" width="15" height="14" rx="2" ry="2"/></svg>',
    "check": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>',
    "frames": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="2" width="20" height="20" rx="2.18"/><line x1="7" y1="2" x2="7" y2="22"/><line x1="17" y1="2" x2="17" y2="22"/><line x1="2" y1="12" x2="22" y2="12"/></svg>',
    "activity": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>',
    "people": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "alert": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>',
    "clock": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
    "box": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/></svg>',
    "shield": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
}


def esc(value: Any) -> str:
    """Safely HTML-escape text rendered inside custom HTML elements."""
    return html.escape(str(value if value is not None else ""))


def render_kpi_grid(cards: list[dict[str, Any]], columns: int = 6) -> None:
    """Render equal-height KPI cards in a responsive CSS Grid."""
    grid_cls = {6: "vp-kpi-grid-6", 4: "vp-kpi-grid-4", 3: "vp-kpi-grid-3"}.get(columns, "vp-kpi-grid-4")
    parts: list[str] = []
    for idx, card in enumerate(cards):
        stagger = (idx % 6) + 1
        icon_svg = SVG_ICONS.get(str(card.get("icon", "activity")), SVG_ICONS["activity"])
        pending_ai = bool(card.get("pending_ai", False))
        focused = bool(card.get("highlight_gold", False))
        cls_extra = " vp-kpi-card-gold" if focused else ""
        val_cls = "vp-kpi-value vp-kpi-value-pending" if pending_ai else "vp-kpi-value"
        parts.append(
            f'<div class="vp-kpi-card vp-card-stagger vp-stagger-{stagger}{cls_extra}">'
            f'<div class="vp-kpi-top">'
            f'<span class="vp-kpi-label">{esc(card.get("label", ""))}</span>'
            f'<span class="vp-kpi-icon">{icon_svg}</span>'
            f'</div>'
            f'<div class="{val_cls}">{esc(card.get("value", "0"))}</div>'
            f'<div class="vp-kpi-caption">{esc(card.get("subtitle", ""))}</div>'
            f'</div>'
        )
    st.markdown(f'<div class="{grid_cls}">{"".join(parts)}</div>', unsafe_allow_html=True)


def render_cctv_empty_viewport(
    title: str = "No Footage Available",
    subtitle: str = "Upload an MP4, AVI, MOV, or MKV CCTV clip to start OpenCV motion analysis.",
) -> None:
    """Render a true 16:9 black CCTV empty viewport in one self-contained block."""
    st.markdown(
        f'<div class="vp-cctv-empty-16x9 vp-page-animate">'
        f'<div class="vp-cctv-cam-icon">{SVG_ICONS["camera_lg"]}</div>'
        f'<div style="font-family:var(--vp-font-heading);font-size:18px;font-weight:600;color:#F5F5F5;">{esc(title)}</div>'
        f'<div style="font-size:13px;color:#A3A3A3;margin-top:6px;max-width:380px;">{esc(subtitle)}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_processing_summary_card(last_run: dict[str, Any] | None) -> None:
    """Render self-contained Processing Summary card."""
    if last_run:
        status = str(last_run.get("status", "Idle"))
        pill = "vp-pill-success" if status == "Completed" else "vp-pill-error"
        body = (
            f'<div style="font-size:14px;font-weight:600;color:#F5F5F5;">{esc(last_run.get("filename", ""))}</div>'
            f'<div class="vp-mono" style="font-size:12px;color:#A3A3A3;margin-top:6px;">'
            f'Duration: {esc(last_run.get("processing_duration_sec", 0))}s  •  '
            f'Frames: {esc(last_run.get("frames_sampled", 0))}/{esc(last_run.get("frames_total", 0))}  •  '
            f'Codec: {esc(last_run.get("output_codec", "N/A"))}'
            f'</div>'
        )
        badge = f'<span class="vp-pill {pill}">{esc(status)}</span>'
    else:
        body = '<div style="font-size:13px;color:#A3A3A3;">No processing runs recorded yet. Upload and process footage to view summary metrics.</div>'
        badge = '<span class="vp-pill vp-pill-gold">Standby</span>'

    st.markdown(
        f'<div class="vp-card vp-page-animate">'
        f'<div class="vp-card-header"><span class="vp-card-title">Processing Summary</span>{badge}</div>'
        f'{body}'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_recent_activity_card(logs_df: pd.DataFrame) -> None:
    """Render self-contained Recent Activity vertical timeline card."""
    if logs_df.empty:
        body = '<div style="font-size:13px;color:#A3A3A3;">No activity recorded yet. System events appear chronologically here.</div>'
        count_label = "0 events"
    else:
        items: list[str] = []
        for _, row in logs_df.iterrows():
            items.append(
                f'<div class="vp-vtimeline-item">'
                f'<span class="vp-vtimeline-dot"></span>'
                f'<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">'
                f'<span style="font-size:12.5px;font-weight:600;color:#F2D477;">{esc(row.get("event_type", "Event"))}</span>'
                f'<span class="vp-mono" style="font-size:11px;color:#737373;">{esc(str(row.get("timestamp", ""))[:19])}</span>'
                f'</div>'
                f'<div style="font-size:12.5px;color:#F5F5F5;margin-top:2px;">{esc(row.get("message", ""))}</div>'
                f'</div>'
            )
        body = f'<div class="vp-vtimeline">{"".join(items)}</div>'
        count_label = f"{len(logs_df)} latest"

    st.markdown(
        f'<div class="vp-card vp-page-animate">'
        f'<div class="vp-card-header"><span class="vp-card-title">Recent Activity</span>'
        f'<span class="vp-mono" style="font-size:11px;color:#A3A3A3;">{esc(count_label)}</span></div>'
        f'{body}'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_notifications_panel_card(notifications: list[dict[str, Any]], unread_count: int) -> None:
    """Render self-contained System Notifications card without split HTML tags."""
    if not notifications:
        body = '<div style="font-size:13px;color:#A3A3A3;">All clear — upload, processing, and motion alerts appear here.</div>'
    else:
        rows: list[str] = []
        for item in notifications:
            level = str(item.get("level", "info")).lower()
            if level not in ("success", "warning", "error", "info"):
                level = "info"
            rows.append(
                f'<div class="vp-notif-row vp-notif-{level} vp-notif-animate">'
                f'<div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">'
                f'<span style="font-size:12.5px;font-weight:600;color:#F5F5F5;">{esc(item.get("title", "Alert"))}</span>'
                f'<span class="vp-mono" style="font-size:11px;color:#737373;">{esc(str(item.get("timestamp", ""))[:19])}</span>'
                f'</div>'
                f'<div style="font-size:12px;color:#A3A3A3;margin-top:2px;">{esc(item.get("message", ""))}</div>'
                f'</div>'
            )
        body = "".join(rows)

    st.markdown(
        f'<div class="vp-card vp-page-animate">'
        f'<div class="vp-card-header"><span class="vp-card-title">System Notifications</span>'
        f'<span class="vp-pill vp-pill-gold" style="padding:2px 8px;font-size:11px;">{unread_count} unread</span></div>'
        f'{body}'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_empty_state(title: str, description: str, badge: str = "Awaiting Data") -> None:
    """Render a compact empty or AI-pending state panel."""
    st.markdown(
        f'<div class="vp-empty-box vp-page-animate">'
        f'<span class="vp-pill vp-pill-gold">{esc(badge)}</span>'
        f'<div class="vp-empty-title">{esc(title)}</div>'
        f'<div class="vp-empty-desc">{esc(description)}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_skeleton_loader(rows: int = 3) -> None:
    """Render an animated loading skeleton block during active loading."""
    bars = "".join(
        f'<div class="vp-skeleton" style="width:{94 - (i * 11) % 32}%;margin-bottom:8px;"></div>'
        for i in range(rows)
    )
    st.markdown(f'<div class="vp-card">{bars}</div>', unsafe_allow_html=True)


def render_notification_card(item: dict[str, Any]) -> None:
    """Render a notification item card for the Alerts & Notifications page."""
    level = str(item.get("level", "info")).lower()
    if level not in ("success", "warning", "error", "info"):
        level = "info"
    unread_badge = (
        '<span class="vp-pill vp-pill-gold" style="padding:2px 8px;font-size:10.5px;">UNREAD</span>'
        if not item.get("read", False)
        else '<span class="vp-pill" style="padding:2px 8px;font-size:10.5px;color:#737373;">READ</span>'
    )
    st.markdown(
        f'<div class="vp-notif-row vp-notif-{level} vp-notif-animate">'
        f'<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">'
        f'<span style="font-size:13.5px;font-weight:600;color:#F5F5F5;">{esc(item.get("title", "Notification"))}</span>'
        f'<span style="display:flex;align-items:center;gap:8px;">{unread_badge}'
        f'<span class="vp-mono" style="font-size:11.5px;color:#A3A3A3;">{esc(str(item.get("timestamp", ""))[:19])}</span></span>'
        f'</div>'
        f'<div style="font-size:13px;color:#A3A3A3;margin-top:4px;">{esc(item.get("message", ""))}</div>'
        f'<div class="vp-mono" style="font-size:11px;color:#737373;margin-top:4px;">Category: {esc(item.get("category", "System"))}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_chat_bubble(role: str, text: str) -> None:
    """Render a complete, self-contained animated chat message bubble."""
    is_user = role == "user"
    cls = "vp-chat-msg vp-chat-user vp-chat-animate" if is_user else "vp-chat-msg vp-chat-animate"
    label = "Operator" if is_user else "VisionPulse Telemetry"
    color = "#F2D477" if is_user else "#D4AF37"
    formatted = esc(text).replace("\n", "<br>")
    st.markdown(
        f'<div class="{cls}">'
        f'<div class="vp-mono" style="font-size:11px;color:{color};margin-bottom:6px;">{label}</div>'
        f'<div style="font-size:14px;color:#F5F5F5;line-height:1.55;">{formatted}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def apply_visionpulse_plotly_theme(fig: go.Figure, title: str = "", height: int = 290) -> go.Figure:
    """Apply dark enterprise black-and-gold theme and smooth transitions to Plotly charts."""
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(family="Manrope, sans-serif", size=14, color="#F5F5F5"),
            x=0.01,
        )
        if title
        else None,
        height=height,
        paper_bgcolor="#151515",
        plot_bgcolor="#101010",
        font=dict(family="Geist, sans-serif", color="#F5F5F5", size=12),
        margin=dict(l=40, r=16, t=42 if title else 18, b=34),
        legend=dict(
            bgcolor="rgba(16,16,16,0.85)",
            bordercolor="#292929",
            borderwidth=1,
            font=dict(size=11, color="#A3A3A3"),
        ),
        xaxis=dict(
            gridcolor="#222222",
            zerolinecolor="#292929",
            tickfont=dict(family="Geist Mono, monospace", size=11, color="#A3A3A3"),
        ),
        yaxis=dict(
            gridcolor="#222222",
            zerolinecolor="#292929",
            tickfont=dict(family="Geist Mono, monospace", size=11, color="#A3A3A3"),
        ),
        hoverlabel=dict(
            bgcolor="#151515",
            bordercolor="#D4AF37",
            font=dict(family="Geist Mono, monospace", size=11, color="#F5F5F5"),
        ),
        transition=dict(duration=400, easing="cubic-in-out"),
    )
    return fig


def format_file_size(num_bytes: int | float) -> str:
    """Human-readable file size formatter."""
    size = float(num_bytes or 0)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024.0:
            return f"{size:.2f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024.0
    return f"{size:.2f} TB"
