# ──────────────────────────────────────────────────────────────────────────────
# file: ui/faq_view.py
# ──────────────────────────────────────────────────────────────────────────────
from __future__ import annotations

import html
from typing import Dict, List, Optional
import streamlit as st

from ui import icons


def _render_card(icon_svg: str, question: str, answer: str, tags: List[str]) -> None:
    """Render a clean, XSS-safe FAQ card with vector icon and metadata chips."""
    chips_html = "".join(
        f'<span class="meta-chip">{html.escape(tag)}</span>' for tag in tags
    )
    st.markdown(
        f"""
        <div class="faq-card">
            <div class="faq-q">{icon_svg}<span>{html.escape(question)}</span></div>
            <div class="faq-a">{html.escape(answer)}</div>
            <div class="tag-row">{chips_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_faq_multitabs(faq_data: List[Dict], personal_context: Optional[Dict] = None):
    """Render verified FAQ reference cards organized by category."""
    if not faq_data:
        st.info("No FAQs currently available.")
        return

    faq_map = {f.get("category", ""): f for f in faq_data}

    st.markdown('<div class="faq-4tabs-marker" style="display:none;"></div>', unsafe_allow_html=True)
    subtabs = st.tabs([
        ":material/school: Role & TUHH",
        ":material/work: Experience",
        ":material/memory: Skills & Stack",
        ":material/menu_book: Education & Research",
    ])

    with subtabs[0]:
        q_obj = faq_map.get("Role", {})
        _render_card(
            icon_svg=icons.GRAD_CAP,
            question=q_obj.get(
                "question",
                "What is your current background and what opportunities are you seeking?",
            ),
            answer=q_obj.get(
                "answer",
                "I have 5 years of experience in data analytics, data engineering, and applied ML. Currently pursuing a Master's degree in Information and Communication Systems at Hamburg University of Technology (TUHH) since October 2026, actively seeking a Werkstudent opportunity in Data Analytics, BI, Data Engineering, or Applied AI in Hamburg.",
            ),
            tags=[
                "Hamburg, Germany",
                "M.Sc. Info & Comm Systems @ TUHH",
                "Seeking Werkstudent",
            ],
        )

    with subtabs[1]:
        q_obj = faq_map.get("Experience", {})
        _render_card(
            icon_svg=icons.BRIEFCASE,
            question=q_obj.get(
                "question",
                "What did you achieve at Prothom Alo and Brain Station 23?",
            ),
            answer=q_obj.get(
                "answer",
                "At Prothom Alo (Google News Initiative), I built a collaborative filtering & Word2Vec recommender (cutting memory by ~50% and runtime from 90 to 15 mins) and a Gemini AI tag generator (~75% accuracy vs. human SEO). At Brain Station 23, I built Streamlit EDA & ML readiness dashboards and worked on churn and LTV modeling.",
            ),
            tags=[
                "~50% Memory Cut",
                "90m -> 15m Runtime",
                "Word2Vec & Collaborative Filtering",
                "Churn & LTV Modeling",
            ],
        )

    with subtabs[2]:
        q_obj = faq_map.get("Expertise", {})
        _render_card(
            icon_svg=icons.CPU,
            question=q_obj.get(
                "question",
                "What are your core technical skills and tools?",
            ),
            answer=q_obj.get(
                "answer",
                "Python, SQL (MariaDB, MySQL, BigQuery), recommendation systems, Streamlit ML dashboards, Looker Studio, GA4, GCP, and Generative AI (Gemini for automated tagging and summarization).",
            ),
            tags=[
                "Python & SQL",
                "Streamlit & Looker Studio",
                "Gemini & RecSys",
                "GCP, BigQuery & GA4",
            ],
        )

    with subtabs[3]:
        q_obj = faq_map.get("Education", {})
        _render_card(
            icon_svg=icons.BOOK_OPEN,
            question=q_obj.get(
                "question",
                "What is your educational background and research publications?",
            ),
            answer=q_obj.get(
                "answer",
                "Currently pursuing a Master's in Information and Communication Systems at TUHH (Hamburg, since October 2026), BSc in CSE from DIU (3.89/4.00), and ACMP 4.0 from IBA (Dhaka University). I authored published research on traffic sign recognition and loan fraud prediction.",
            ),
            tags=[
                "TUHH M.Sc. (Since Oct 2026)",
                "DIU BSc CSE · 3.89/4.00",
                "IEEE & Springer Publications",
            ],
        )
