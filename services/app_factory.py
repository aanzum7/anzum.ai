# ──────────────────────────────────────────────────────────────────────────────
# file: services/app_factory.py
# ──────────────────────────────────────────────────────────────────────────────
"""Application dependency wiring with Streamlit session persistence."""
from __future__ import annotations

from typing import Any, Dict, List, Tuple
import streamlit as st

from services.agentic_ai import AgenticAI
from services.config import load_configuration
from services.faq import FAQHandler
from services.jd_matcher import JDFitAnalyzer
from services.mcp_server import create_mcp_server


def build_app() -> Tuple[FAQHandler, AgenticAI, JDFitAnalyzer, List[Dict[str, Any]], Dict[str, Any]]:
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
