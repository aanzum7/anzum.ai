from __future__ import annotations

import streamlit as st

from config.settings import APP_ICON, APP_TITLE
from services.app_factory import build_app
from services.config import ConfigError
from services.logger import get_logger
from ui.chat import render_chat
from ui.faq_view import render_faq_multitabs
from ui.hero import render_crash_fallback, render_hero_banner, render_startup_fallback
from ui.jd_matcher_view import render_jd_matcher
from ui.sidebar import render_sidebar
from ui.styles import inject_styles

logger = get_logger(__name__)


def main() -> None:
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon=APP_ICON,
        layout="wide",
        initial_sidebar_state="auto",
    )

    inject_styles()

    try:
        _, agent, jd_analyzer, faq_data, personal_context = build_app()
    except (ConfigError, Exception):
        logger.exception("Startup issue encountered.")
        render_startup_fallback()
        st.stop()

    render_sidebar(personal_context=personal_context)
    render_hero_banner()

    tab_chat, tab_fit, tab_faq = st.tabs([
        ":material/chat: AI Twin Chat",
        ":material/fact_check: Job FitCheck",
        ":material/quiz: Profile FAQ",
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
        render_crash_fallback()
