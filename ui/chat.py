# ──────────────────────────────────────────────────────────────────────────────
# file: ui/chat.py
# ──────────────────────────────────────────────────────────────────────────────
from __future__ import annotations

from datetime import datetime
import html
from typing import Any, Optional
import uuid
import streamlit as st

from config.settings import AVATAR_PATH, SUGGESTION_CHIPS
from services.agentic_ai import AgenticAI
from services.logger import get_logger
from services.rate_limiter import get_funky_glitch_response, get_rate_limiter
from services.security import MAX_CHAT_INPUT_CHARS

logger = get_logger(__name__)


def _get_client_id() -> str:
    """
    Generate or retrieve a unique, persistent client device/session identifier.
    Uses reverse proxy client IP if present, falling back to a session UUID.
    """
    if "_client_device_id" not in st.session_state:
        st.session_state._client_device_id = str(uuid.uuid4())

    try:
        ctx = getattr(st, "context", None)
        if ctx and hasattr(ctx, "headers"):
            headers = ctx.headers
            fwd = headers.get("x-forwarded-for") or headers.get("remote-addr")
            if fwd:
                return fwd.split(",")[0].strip()
    except Exception:
        pass

    return st.session_state._client_device_id


def _ensure_session_state() -> None:
    """Initialize necessary session state variables."""
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "queued_prompt" not in st.session_state:
        st.session_state.queued_prompt = None


def _render_message_header(sender: str, timestamp: str, color: str) -> None:
    """Render compact sender label and monospace timestamp header."""
    if not timestamp:
        return
    st.markdown(
        f"<div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;'>"
        f"<span style='font-weight:600; font-size:12.5px; color:{color};'>{html.escape(sender)}</span>"
        f"<span style='font-size:11px; color:#71717A; font-family:var(--font-mono);'>{html.escape(timestamp)}</span>"
        f"</div>",
        unsafe_allow_html=True,
    )


def _render_turn_divider() -> None:
    """Render subtle visual separator between descending Q&A turns."""
    st.markdown(
        "<hr style='margin: 10px 0 14px 0; border: none; border-top: 1px solid rgba(255, 255, 255, 0.06);'>",
        unsafe_allow_html=True,
    )


def render_chat(agent: AgenticAI, faq_handler: Optional[Any] = None) -> None:
    """
    Render conversational AI Twin Chat interface in strict descending order.
    AI responses appear above user prompts since they arrive chronologically later.
    """
    _ensure_session_state()
    limiter = get_rate_limiter()
    client_id = _get_client_id()

    # 1. Quick prompt chips
    st.markdown("<div class='section-eyebrow'>Quick Prompts</div>", unsafe_allow_html=True)

    chip_icons = [
        ":material/school:",
        ":material/work_history:",
        ":material/terminal:",
        ":material/menu_book:",
        ":material/alternate_email:",
    ]
    chip_cols = st.columns(len(SUGGESTION_CHIPS))
    for i, (label, prompt_text) in enumerate(SUGGESTION_CHIPS):
        with chip_cols[i]:
            chip_icon = chip_icons[i] if i < len(chip_icons) else ":material/chat:"
            if st.button(label, key=f"chip_{i}", icon=chip_icon, use_container_width=True):
                st.session_state.queued_prompt = prompt_text
                st.rerun()

    st.markdown("<div style='margin-bottom: 12px;'></div>", unsafe_allow_html=True)

    # 2. User input (direct or queued chip)
    user_query = st.chat_input(
        "Ask about Tanvir's projects, experience, stack, or TUHH studies...",
        max_chars=MAX_CHAT_INPUT_CHARS,
    )

    if st.session_state.queued_prompt:
        user_query = st.session_state.queued_prompt
        st.session_state.queued_prompt = None

    # 3. Timeline header
    if st.session_state.chat_history or user_query:
        st.markdown(
            "<div style='display: flex; justify-content: space-between; align-items: center; margin: 12px 0 10px 0;'>"
            "<span class='section-eyebrow' style='margin:0;'>Conversation</span>"
            "<span style='font-size: 10.5px; font-family: var(--font-mono); color: #A1A1AA; background: #18181B; border: 1px solid rgba(255,255,255,0.08); padding: 2px 8px; border-radius: 5px;'>↓ Latest Answer First</span>"
            "</div>",
            unsafe_allow_html=True,
        )

    # 4. Active turn slot (AI answer on top, user question directly below)
    active_turn_slot = st.container()
    new_turn_added = False

    if user_query:
        user_time = datetime.now().strftime("%I:%M %p")
        with active_turn_slot:
            assistant_slot = st.container()
            user_slot = st.container()

            with user_slot:
                with st.chat_message("user", avatar="👤"):
                    _render_message_header("You", user_time, "#E4E4E7")
                    st.markdown(user_query)

            is_allowed, limit_msg = limiter.check_rate_limit(client_id)
            bot_time = datetime.now().strftime("%I:%M %p")

            if not is_allowed and limit_msg:
                with assistant_slot:
                    with st.chat_message("assistant", avatar=str(AVATAR_PATH)):
                        _render_message_header("Tanvir · AI Twin", bot_time, "#A5B4FC")
                        st.markdown(limit_msg)
                st.session_state.chat_history.insert(
                    0,
                    {
                        "user_query": user_query,
                        "bot_response": limit_msg,
                        "user_time": user_time,
                        "bot_time": bot_time,
                        "time": bot_time,
                    },
                )
            else:
                with assistant_slot:
                    with st.chat_message("assistant", avatar=str(AVATAR_PATH)):
                        _render_message_header("Tanvir · AI Twin", bot_time, "#A5B4FC")
                        thinking_slot = st.empty()
                        thinking_slot.markdown(
                            """
                            <div class="chat-thinking">
                                <span class="thinking-dots"><span></span><span></span><span></span></span>
                                <span>Thinking...</span>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        try:
                            stream = agent.stream_response(user_query)

                            def _stream_with_clear():
                                cleared = False
                                for chunk in stream:
                                    if not cleared:
                                        thinking_slot.empty()
                                        cleared = True
                                    yield chunk
                                if not cleared:
                                    thinking_slot.empty()

                            response_text = st.write_stream(_stream_with_clear())
                            if not response_text or not str(response_text).strip():
                                response_text = get_funky_glitch_response()
                                st.markdown(response_text)
                        except Exception as e:
                            thinking_slot.empty()
                            logger.error(f"Background chat stream exception: {e}")
                            fallback = get_funky_glitch_response()
                            st.markdown(fallback)
                            response_text = fallback

                st.session_state.chat_history.insert(
                    0,
                    {
                        "user_query": user_query,
                        "bot_response": response_text,
                        "user_time": user_time,
                        "bot_time": bot_time,
                        "time": bot_time,
                    },
                )
        new_turn_added = True

    # 5. Prior turns in strict descending order (AI answer ↑, user question ↓)
    past_messages = st.session_state.chat_history[1:] if new_turn_added else st.session_state.chat_history

    if new_turn_added and past_messages:
        _render_turn_divider()

    for idx, chat in enumerate(past_messages):
        fallback_t = chat.get("time", "")
        bot_t = chat.get("bot_time", fallback_t)
        user_t = chat.get("user_time", fallback_t)

        with st.chat_message("assistant", avatar=str(AVATAR_PATH)):
            _render_message_header("Tanvir · AI Twin", bot_t, "#A5B4FC")
            st.markdown(chat["bot_response"])

        with st.chat_message("user", avatar="👤"):
            _render_message_header("You", user_t, "#E4E4E7")
            st.markdown(chat["user_query"])

        if idx < len(past_messages) - 1:
            _render_turn_divider()

    # 6. Footer controls (native Material icons)
    if st.session_state.chat_history:
        st.markdown("<div style='margin-top: 16px;'></div>", unsafe_allow_html=True)
        col_like, col_dislike, col_clear = st.columns([1, 1, 1])
        with col_like:
            if st.button("Helpful", key="btn_chat_like", icon=":material/favorite:", use_container_width=True):
                st.toast("Thanks for the love!")
        with col_dislike:
            if st.button("Needs Work", key="btn_chat_dislike", icon=":material/thumb_down:", use_container_width=True):
                st.toast("Feedback noted.")
        with col_clear:
            if st.button("Clear Chat", key="btn_clear_chat_full", icon=":material/restart_alt:", use_container_width=True):
                limiter.reset_client(client_id)
                st.session_state.chat_history = []
                st.session_state.queued_prompt = None
                agent.reset()
                st.rerun()
