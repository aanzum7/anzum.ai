# ──────────────────────────────────────────────────────────────────────────────
# file: ui/hero.py
# ──────────────────────────────────────────────────────────────────────────────
"""Hero header banner, avatar loader, and friendly fallback notices for anzum.ai."""
from __future__ import annotations

import base64
import html
import os
from typing import Optional
import streamlit as st

from config.settings import APP_SUBTITLE, AUTHOR, AVATAR_PATH
from ui import icons


@st.cache_data(show_spinner=False)
def load_avatar_data_uri(filepath: str) -> Optional[str]:
    """Load local portrait once as a base64 data URI."""
    if os.path.exists(filepath):
        try:
            with open(filepath, "rb") as f:
                encoded = base64.b64encode(f.read()).decode("utf-8")
                return f"data:image/png;base64,{encoded}"
        except Exception:
            return None
    return None


def render_hero_banner() -> None:
    """Render adaptive visual header: sleek bar on desktop/tablet, 2x2 bento card on mobile."""
    avatar_uri = load_avatar_data_uri(str(AVATAR_PATH))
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


def render_startup_fallback() -> None:
    """Render friendly non-breaking fallback if app initialization hits a snag."""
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


def render_crash_fallback() -> None:
    """Render friendly non-breaking fallback for unexpected runtime exceptions."""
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
