# ──────────────────────────────────────────────────────────────────────────────
# file: aanzum.py
# ──────────────────────────────────────────────────────────────────────────────
from __future__ import annotations

import base64
import html
import os
from typing import Optional
import streamlit as st

from config.settings import APP_ICON, APP_SUBTITLE, APP_TITLE, AUTHOR, AVATAR_PATH
from services.agentic_ai import AgenticAI
from services.config import ConfigError, load_configuration
from services.faq import FAQHandler
from services.jd_matcher import JDFitAnalyzer
from services.logger import get_logger
from services.mcp_server import create_mcp_server
from ui import icons
from ui.chat import render_chat
from ui.faq_view import render_faq_multitabs
from ui.jd_matcher_view import render_jd_matcher
from ui.sidebar import render_sidebar
from ui.styles import inject_styles

logger = get_logger(__name__)


@st.cache_data(show_spinner=False)
def _load_avatar_data_uri(filepath: str) -> Optional[str]:
    """Load local portrait once as a base64 data URI."""
    if os.path.exists(filepath):
        try:
            with open(filepath, "rb") as f:
                encoded = base64.b64encode(f.read()).decode("utf-8")
                return f"data:image/png;base64,{encoded}"
        except Exception:
            return None
    return None


def build_app():
    """Create and wire up app dependencies with session persistence."""
    faq_data, personal_context, api_key = load_configuration()
    faq_handler = FAQHandler(faq_data)
    mcp_server = create_mcp_server(personal_context=personal_context, faq_data=faq_data)

    if "agent" not in st.session_state:
        st.session_state.agent = AgenticAI(
            api_key=api_key,
            context={"faq": faq_data, "personal": personal_context},
            mcp_server=mcp_server,
        )

    if "jd_analyzer" not in st.session_state:
        st.session_state.jd_analyzer = JDFitAnalyzer(
            api_key=api_key,
            personal_context=personal_context,
            faq_data=faq_data,
        )

    return faq_handler, st.session_state.agent, st.session_state.jd_analyzer, faq_data, personal_context


def render_hero_banner():
    """Render adaptive visual header: sleek bar on desktop/tablet, 2x2 bento card on mobile."""
    avatar_uri = _load_avatar_data_uri(str(AVATAR_PATH))
    if avatar_uri:
        avatar_inner = f'<img src="{avatar_uri}" alt="{html.escape(AUTHOR)}" class="hero-avatar">'
    else:
        avatar_inner = '<div class="hero-avatar-fallback">TA</div>'

    safe_author = html.escape(AUTHOR)
    safe_sub = html.escape(APP_SUBTITLE)

    st.markdown(
        f"""
        <div class="hero-bar">
            <div class="hero-top-row">
                <div class="hero-identity">
                    <div class="hero-avatar-ring">{avatar_inner}</div>
                    <div class="hero-meta">
                        <div class="hero-name-row">
                            <span class="hero-name">{safe_author}</span>
                            <span class="hero-handle">anzum.ai</span>
                        </div>
                        <div class="hero-role">{safe_sub}</div>
                    </div>
                </div>
                <div class="agent-status-pill">
                    <span class="status-dot"></span>
                    <span class="status-label-full">AI Twin Online</span>
                    <span class="status-label-short">Online</span>
                </div>
            </div>
            <div class="hero-tags">
                <span class="hero-tag">{icons.GRAD_CAP}<span>M.Sc. TUHH</span></span>
                <span class="hero-tag">{icons.MAP_PIN}<span>Hamburg</span></span>
                <span class="hero-tag">{icons.BRIEFCASE}<span>5 Yrs Data &amp; ML</span></span>
                <span class="hero-tag active-goal">{icons.CHECK}<span>Werkstudent</span></span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main():
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon=APP_ICON,
        layout="wide",
        initial_sidebar_state="auto",
    )

    inject_styles()

    try:
        faq_handler, agent, jd_analyzer, faq_data, personal_context = build_app()
    except (ConfigError, Exception):
        logger.exception("Startup issue encountered.")
        st.markdown(
            """
            <div class="friendly-notice">
                <div class="friendly-notice-title">Quick pit stop in Hamburg</div>
                <div class="friendly-notice-body">
                    Tanvir's AI Twin is warming up its coffee right now and couldn't load on this pass.
                    Give the page a quick refresh in a moment — or connect directly on
                    <a href="https://www.linkedin.com/in/aanzum/" target="_blank" rel="noopener noreferrer">LinkedIn</a>.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.stop()

    render_sidebar(personal_context=personal_context)
    render_hero_banner()

    tab_chat, tab_fit, tab_faq = st.tabs([
        "AI Twin Chat",
        "Job FitCheck",
        "Profile FAQ",
    ])

    with tab_chat:
        render_chat(agent=agent)

    with tab_fit:
        render_jd_matcher(analyzer=jd_analyzer)

    with tab_faq:
        render_faq_multitabs(faq_data=faq_data, personal_context=personal_context)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        logger.exception("Application crashed.")
        st.markdown(
            """
            <div class="friendly-notice">
                <div class="friendly-notice-title">Minor plot twist</div>
                <div class="friendly-notice-body">
                    Something blinked behind the scenes — nothing you did! Hit refresh and we'll pick right back up.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
