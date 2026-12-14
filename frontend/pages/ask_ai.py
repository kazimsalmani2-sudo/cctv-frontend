"""Page 9: Ask AI — Modern chat interface with rule-based telemetry Q&A."""

from __future__ import annotations

import streamlit as st

from frontend.api import data_manager, report_generator
from frontend import components, layout

SUGGESTED_QUESTIONS = [
    "What is the duration and resolution of this video?",
    "How many frames and FPS does this video have?",
    "Summarize the motion statistics and brightness.",
    "How many people are detected in this video?",
]


def _append_qa(question: str, video_id: str | None) -> None:
    history = st.session_state.setdefault("ask_ai_history", [])
    history.append({"role": "user", "content": question})
    answer = report_generator.answer_rule_based_question(question, video_id=video_id)
    history.append({"role": "assistant", "content": answer})


def render() -> None:
    """Render the Ask AI conversational telemetry page."""
    layout.render_page_header(
        title="Ask AI",
        subtitle="Query uploaded video duration, resolution, FPS, and motion telemetry.",
        status_label="Rule-Based Q&A • LLM Pending",
        status_type="gold",
    )

    st.info(
        "**Generative AI (Gemini / OpenAI) integration is pending Phase 3.** "
        "Answers below are produced deterministically from local OpenCV & Pandas telemetry."
    )

    videos_df = data_manager.list_videos()
    selected_vid_id: str | None = None
    top1, top2 = st.columns([2.3, 0.7], vertical_alignment="bottom")
    with top1:
        if not videos_df.empty:
            vid_map = {f"{r['original_filename']} ({r['status']})": str(r["video_id"]) for _, r in videos_df.iterrows()}
            chosen = st.selectbox("Context Video", list(vid_map.keys()), key="ask_ai_video_ctx")
            selected_vid_id = vid_map[chosen]
        else:
            st.caption("No videos uploaded yet — upload a clip in CCTV Monitoring for live telemetry Q&A.")
    with top2:
        if st.button("Clear Chat", icon=":material/delete_sweep:", use_container_width=True, key="ask_ai_clear_btn"):
            st.session_state["ask_ai_history"] = []
            st.rerun()

    st.markdown('<div class="vp-section-title">Suggested Questions</div>', unsafe_allow_html=True)
    q_cols = st.columns(2)
    for idx, q_text in enumerate(SUGGESTED_QUESTIONS):
        with q_cols[idx % 2]:
            if st.button(q_text, icon=":material/chat_bubble_outline:", key=f"suggest_q_{idx}", use_container_width=True):
                _append_qa(q_text, selected_vid_id)
                st.rerun()

    st.markdown('<div style="height: 8px;"></div>', unsafe_allow_html=True)

    history = st.session_state.setdefault("ask_ai_history", [])
    if not history:
        components.render_empty_state(
            title="Telemetry Assistant Ready",
            description="Select a suggested question or type below to inspect video duration, resolution, FPS, or motion statistics.",
            badge="Rule-Based Engine",
        )
    else:
        for msg in history:
            components.render_chat_bubble(
                role=str(msg.get("role", "assistant")),
                text=str(msg.get("content", "")),
            )

    prompt = st.chat_input("Ask about duration, resolution, FPS, or motion stats...")
    if prompt:
        _append_qa(prompt, selected_vid_id)
        st.rerun()
