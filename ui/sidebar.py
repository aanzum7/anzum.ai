# ──────────────────────────────────────────────────────────────────────────────
# file: ui/sidebar.py
# ──────────────────────────────────────────────────────────────────────────────
from __future__ import annotations

import html
from typing import Any, Dict, Optional
import streamlit as st

from config.settings import APP_SUBTITLE, AUTHOR, AVATAR_PATH
from services.config import get_whatsapp_url
from services.security import mask_email
from ui import icons
from ui.hero import load_avatar_data_uri


def render_sidebar(
    personal_context: Optional[Dict[str, Any]] = None,
    active_model_label: Optional[str] = None,
):
    """Render clean profile sidebar with brand logos and privacy-protected email reveal."""
    _ = active_model_label
    data = personal_context or {}
    avatar_b64 = load_avatar_data_uri(str(AVATAR_PATH))

    prof_links = data.get("professional_links", {})
    social_links = data.get("social_links", {})
    contact = data.get("contact", {})

    email = str(contact.get("email", "tanviranzum70@gmail.com")).strip()
    masked_email = mask_email(email)
    linkedin_url = prof_links.get("linkedin", "https://www.linkedin.com/in/aanzum/")
    github_url = prof_links.get("github", "https://github.com/aanzum7")
    rg_url = prof_links.get("researchgate", "https://www.researchgate.net/profile/Tanvir-Anzum")
    portfolio_url = social_links.get("personal_site", "https://sites.google.com/view/anzum7")

    with st.sidebar:
        avatar_inner = (
            f'<img src="{avatar_b64}" alt="{html.escape(AUTHOR)}" class="sb-avatar">'
            if avatar_b64
            else '<div class="hero-avatar-fallback" style="width:46px;height:46px;font-size:0.9rem;">TA</div>'
        )
        st.markdown(
            f"""
            <div class="sb-profile">
                <div class="sb-avatar-ring">{avatar_inner}</div>
                <div>
                    <div class="sb-name">{html.escape(AUTHOR)}</div>
                    <div class="sb-sub">{html.escape(APP_SUBTITLE)}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Current Focus
        st.markdown(
            f"""
            <div class="sb-section">
                <div class="sb-label">Current Focus</div>
                <div class="sb-row">
                    <div class="sb-row-ico">{icons.GRAD_CAP}</div>
                    <div>
                        <div class="sb-row-title">M.Sc. Student @ TUHH</div>
                        <div class="sb-row-meta">Info &amp; Comm Systems · Hamburg</div>
                    </div>
                </div>
                <div class="sb-row">
                    <div class="sb-row-ico emerald">{icons.BRIEFCASE}</div>
                    <div>
                        <div class="sb-row-title">Werkstudent &amp; Open Roles</div>
                        <div class="sb-row-meta">Remote · Full-Time · Relocation · US PhD</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Verified Professional Links with real monochrome brand SVG logos
        st.markdown(
            f"""
            <div class="sb-section">
                <div class="sb-label">Profiles</div>
                <div class="sb-link-grid">
                    <a href="{html.escape(linkedin_url)}" target="_blank" rel="noopener noreferrer" class="sb-link">
                        {icons.LINKEDIN}<span>LinkedIn</span>
                    </a>
                    <a href="{html.escape(github_url)}" target="_blank" rel="noopener noreferrer" class="sb-link">
                        {icons.GITHUB}<span>GitHub</span>
                    </a>
                    <a href="{html.escape(rg_url)}" target="_blank" rel="noopener noreferrer" class="sb-link">
                        {icons.RESEARCHGATE}<span>ResearchGate</span>
                    </a>
                    <a href="{html.escape(portfolio_url)}" target="_blank" rel="noopener noreferrer" class="sb-link">
                        {icons.GLOBE}<span>Portfolio</span>
                    </a>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Sleek on-demand contact reveal (Email + secrets-backed WhatsApp inside popover only)
        st.markdown("<div class='sb-label' style='margin: 6px 0 6px 2px;'>Let's Talk</div>", unsafe_allow_html=True)
        whatsapp_url = get_whatsapp_url()
        with st.popover(f"Unlock Contact · {masked_email}", icon=":material/lock_open:", use_container_width=True):
            safe_email = html.escape(email)
            secondary_btn = (
                f'<a href="{html.escape(whatsapp_url)}" target="_blank" rel="noopener noreferrer" class="email-action-btn whatsapp">'
                f'{icons.WHATSAPP}<span>WhatsApp</span></a>'
                if whatsapp_url
                else f'<a href="{html.escape(linkedin_url)}" target="_blank" rel="noopener noreferrer" class="email-action-btn secondary">'
                f'{icons.LINKEDIN}<span>LinkedIn</span></a>'
            )
            st.markdown(
                f"""
                <div class="email-reveal-card">
                    <div class="email-reveal-tag">{icons.LOCK}<span>Direct Inbox</span></div>
                    <div style="font-size: 0.76rem; color: #94A3B8; margin-bottom: 9px; line-height: 1.45;">
                        Hiring, collaborating, or talking Data &amp; AI? Drop a line anytime.
                    </div>
                    <a href="mailto:{safe_email}" class="email-reveal-address">
                        {icons.MAIL}<span>{safe_email}</span>
                    </a>
                    <div class="email-reveal-actions">
                        <a href="mailto:{safe_email}" class="email-action-btn primary">
                            {icons.MAIL}<span>Write an Email</span>
                        </a>
                        {secondary_btn}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
