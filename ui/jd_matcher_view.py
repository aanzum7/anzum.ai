# ──────────────────────────────────────────────────────────────────────────────
# file: ui/jd_matcher_view.py
# ──────────────────────────────────────────────────────────────────────────────
"""
FitCheck — Grounded Job Description vs. Profile Matcher UI for anzum.ai.

Two clean input tabs:
  1. Drop JD File   — single multi-type drag-and-drop uploader (PDF, PNG, JPG, WEBP, TXT)
  2. Paste Link / Text — smart auto-detecting job URL or pasted JD text input

Visual output:
  - SVG radial score gauge (0-100) + bento KPI strip
  - Tabbed breakdown: Matches & Gaps | Challenges & Critique | Fit Summary
"""
from __future__ import annotations

import html
import math
import re
from typing import Any, Dict, Optional, Tuple
import streamlit as st

from services.jd_matcher import JDFitAnalyzer
from services.rate_limiter import get_rate_limiter
from services.security import (
    MAX_JD_TEXT_CHARS,
    MAX_UPLOAD_BYTES,
    extract_text_from_pdf_bytes,
    fetch_jd_from_url,
    validate_jd_image_bytes,
)
from ui import icons
from ui.chat import _get_client_id

_URL_RE = re.compile(r"^(?:https?://|www\.)\S+$", re.IGNORECASE)


def _score_theme(score: int) -> Tuple[str, str, str]:
    """Return (accent_hex, pill_bg, pill_border) based on objective score tier."""
    if score >= 82:
        return "#10B981", "rgba(16, 185, 129, 0.14)", "rgba(16, 185, 129, 0.34)"
    if score >= 68:
        return "#6366F1", "rgba(99, 102, 241, 0.16)", "rgba(99, 102, 241, 0.36)"
    if score >= 48:
        return "#F59E0B", "rgba(245, 158, 11, 0.14)", "rgba(245, 158, 11, 0.34)"
    return "#F43F5E", "rgba(244, 63, 94, 0.14)", "rgba(244, 63, 94, 0.34)"


def _build_score_ring_svg(score: int, accent: str) -> str:
    """Build a crisp SVG radial progress ring for the FitCheck score (0–100)."""
    radius = 52
    circumference = 2.0 * math.pi * radius
    clamped = max(0, min(100, score))
    offset = circumference * (1.0 - clamped / 100.0)

    return (
        f'<svg width="132" height="132" viewBox="0 0 132 132" aria-label="Fit score {clamped} out of 100">'
        f'<circle cx="66" cy="66" r="{radius}" fill="none" stroke="rgba(255,255,255,0.08)" stroke-width="9" />'
        f'<circle cx="66" cy="66" r="{radius}" fill="none" stroke="{accent}" stroke-width="9" '
        f'stroke-linecap="round" stroke-dasharray="{circumference:.2f}" stroke-dashoffset="{offset:.2f}" '
        f'transform="rotate(-90 66 66)" />'
        f'<text x="66" y="64" text-anchor="middle" fill="#F8FAFC" '
        f'font-family="JetBrains Mono, monospace" font-size="30" font-weight="700">{clamped}</text>'
        f'<text x="66" y="84" text-anchor="middle" fill="#94A3B8" '
        f'font-family="JetBrains Mono, monospace" font-size="11" font-weight="500">OUT OF 100</text>'
        f"</svg>"
    )


def _detect_uploaded_kind(filename: str, mime_type: str) -> str:
    """Classify uploaded file into pdf, image, or text."""
    name = (filename or "").lower()
    mime = (mime_type or "").lower()
    if name.endswith(".pdf") or "pdf" in mime:
        return "pdf"
    if name.endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp")) or mime.startswith("image/"):
        return "image"
    return "text"


def _looks_like_url(raw_text: str) -> bool:
    """Return True when single-line input looks like a job posting URL."""
    stripped = (raw_text or "").strip()
    return bool(stripped and "\n" not in stripped and _URL_RE.match(stripped))


def _render_friendly_notice(title: str, body: str) -> None:
    """Render a clean, witty, non-breaking notice card (never raw error boxes)."""
    st.markdown(
        f"""
        <div class="friendly-notice">
            <div class="friendly-notice-title">{html.escape(title)}</div>
            <div class="friendly-notice-body">{html.escape(body)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_loader(slot: Any, title: str, step_label: str, subtitle: str, pct: int) -> None:
    """Render a modern animated processing card inside a Streamlit placeholder."""
    clamped = max(8, min(100, pct))
    slot.markdown(
        f"""
        <div class="agent-loader-card">
            <div class="agent-loader-top">
                <span class="agent-loader-title">
                    <span class="loader-pulse"></span>
                    <span>{html.escape(title)}</span>
                </span>
                <span class="agent-loader-step">{html.escape(step_label)}</span>
            </div>
            <div class="agent-loader-track">
                <div class="agent-loader-bar" style="width: {clamped}%;"></div>
            </div>
            <div class="agent-loader-sub">{html.escape(subtitle)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _execute_pipeline(
    analyzer: JDFitAnalyzer,
    *,
    uploaded_file: Any = None,
    link_or_text: Optional[str] = None,
) -> None:
    """Run rate-limited, grounded FitCheck pipeline with modern animated loader."""
    limiter = get_rate_limiter()
    client_id = _get_client_id()
    allowed, limit_msg = limiter.check_rate_limit(client_id)
    if not allowed and limit_msg:
        _render_friendly_notice("Quick breather", limit_msg)
        return

    jd_text: Optional[str] = None
    pdf_bytes: Optional[bytes] = None
    pil_image = None
    source_url: Optional[str] = None
    ingest_error: Optional[str] = None

    loader_slot = st.empty()
    try:
        if uploaded_file is not None:
            kind = _detect_uploaded_kind(uploaded_file.name, getattr(uploaded_file, "type", ""))
            raw_bytes = uploaded_file.getvalue()
            _render_loader(
                loader_slot,
                "Reading your job description",
                "Step 1 / 3",
                f"Parsing {uploaded_file.name} ({kind.upper()})...",
                30,
            )

            if len(raw_bytes) > MAX_UPLOAD_BYTES:
                ingest_error = "Whoa, that file is over 8 MB! Trim it slightly or paste the JD text in the second tab."
            elif kind == "pdf":
                jd_text, ingest_error = extract_text_from_pdf_bytes(raw_bytes)
                if not ingest_error:
                    pdf_bytes = raw_bytes
            elif kind == "image":
                pil_image, ingest_error = validate_jd_image_bytes(raw_bytes)
            else:
                decoded = raw_bytes.decode("utf-8", errors="replace").strip()
                if len(decoded) < 50:
                    ingest_error = "That text file is super short — drop a full job description so I can score it fairly."
                else:
                    jd_text = decoded[:MAX_JD_TEXT_CHARS]
        else:
            raw_input = (link_or_text or "").strip()
            if not raw_input:
                ingest_error = "Nothing pasted yet! Drop a public job URL or paste the job description text."
            elif _looks_like_url(raw_input):
                source_url = raw_input
                _render_loader(
                    loader_slot,
                    "Fetching job posting",
                    "Step 1 / 3",
                    "Opening the career page and extracting role requirements...",
                    28,
                )
                jd_text, pdf_bytes, ingest_error = fetch_jd_from_url(raw_input)
            elif len(raw_input) < 50:
                ingest_error = "That looks a little short for a JD! Paste a full job URL or at least a paragraph of requirements."
            else:
                _render_loader(
                    loader_slot,
                    "Parsing job description",
                    "Step 1 / 3",
                    "Structuring key skills, tools, and responsibilities...",
                    32,
                )
                jd_text = raw_input[:MAX_JD_TEXT_CHARS]

        if ingest_error:
            loader_slot.empty()
            st.session_state.jd_fit_result = None
            _render_friendly_notice("Let's try another angle", ingest_error)
            return

        _render_loader(
            loader_slot,
            "Matching against Tanvir's profile",
            "Step 2 / 3",
            "Checking verified skills, projects, gaps, and realistic mitigations...",
            68,
        )
        result = analyzer.analyze(
            jd_text=jd_text,
            pdf_bytes=pdf_bytes,
            image=pil_image,
            source_url=source_url,
        )

        _render_loader(
            loader_slot,
            "Finalizing honest scorecard",
            "Step 3 / 3",
            "Calibrating score out of 100 and summarizing fit, challenges, and gaps...",
            95,
        )
        loader_slot.empty()
        st.session_state.jd_fit_result = result

    except Exception:
        loader_slot.empty()
        st.session_state.jd_fit_result = {
            "is_valid_jd": False,
            "error": "FitCheck's gears briefly paused for a Hamburg espresso — give it one more click and we're rolling!",
        }


def _render_result(result: Dict[str, Any]) -> None:
    """Render visual SVG bento scorecard and tabbed breakdown."""
    if not result.get("is_valid_jd", False):
        _render_friendly_notice(
            "Couldn't score that one",
            result.get(
                "error",
                "That didn't quite read like a job description — drop a career PDF, screenshot, or paste the role text!",
            ),
        )
        return

    score = int(result.get("fit_score", 0))
    accent, pill_bg, pill_border = _score_theme(score)

    role_title = html.escape(result.get("role_title", "Role Analysis"))
    company = html.escape(result.get("company", "Not specified"))
    loc_type = html.escape(result.get("location_or_type", "Not specified"))
    verdict = html.escape(result.get("verdict", ""))
    summary = html.escape(result.get("executive_summary", ""))

    matches = result.get("exact_matches") or []
    gaps = result.get("non_matches") or []
    challenges = result.get("challenges") or []
    mitigable_count = sum(1 for c in challenges if c.get("can_overcome"))

    gauge_svg = _build_score_ring_svg(score, accent)

    # 1. Bento Score Header with SVG Radial Ring + 3 KPI Tiles
    st.markdown(
        f"""
        <div class="fit-bento-header">
            <div class="fit-gauge-wrap">
                {gauge_svg}
            </div>
            <div>
                <div class="fit-role-title">{role_title}</div>
                <div class="fit-role-meta">{company} · {loc_type}</div>
                <span class="fit-verdict-pill" style="color: {accent}; background: {pill_bg}; border: 1px solid {pill_border};">
                    {verdict}
                </span>
                <div class="fit-exec">{summary}</div>
                <div class="fit-kpi-strip">
                    <div class="fit-kpi">
                        <div class="fit-kpi-num" style="color: #10B981;">{len(matches)}</div>
                        <div class="fit-kpi-lbl">Exact Matches</div>
                    </div>
                    <div class="fit-kpi">
                        <div class="fit-kpi-num" style="color: #F43F5E;">{len(gaps)}</div>
                        <div class="fit-kpi-lbl">Missing / Gaps</div>
                    </div>
                    <div class="fit-kpi">
                        <div class="fit-kpi-num" style="color: #F59E0B;">{mitigable_count}/{len(challenges)}</div>
                        <div class="fit-kpi-lbl">Mitigable Risks</div>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 2. Modern Tabbed Breakdown
    res_tab_mg, res_tab_ch, res_tab_summary = st.tabs([
        f"Matches & Gaps ({len(matches)} / {len(gaps)})",
        f"Challenges & Critique ({len(challenges)})",
        "Fit Summary",
    ])

    with res_tab_mg:
        col_match, col_gap = st.columns(2, gap="medium")

        with col_match:
            st.markdown(
                f"<div class='section-eyebrow'>{icons.CHECK}<span>Verified Exact Matches</span></div>",
                unsafe_allow_html=True,
            )
            if not matches:
                st.markdown(
                    "<div class='fit-item'><div class='fit-item-body'>No direct requirement matches verified in profile.</div></div>",
                    unsafe_allow_html=True,
                )
            else:
                for item in matches:
                    req = html.escape(item.get("requirement", ""))
                    ev = html.escape(item.get("profile_evidence", ""))
                    prio = item.get("priority", "Must-Have")
                    prio_cls = "severity-low" if prio == "Must-Have" else "severity-moderate"
                    st.markdown(
                        f"""
                        <div class="fit-item match">
                            <div class="fit-item-head">
                                <span class="fit-item-title-wrap"><span style="color:#10B981;">{icons.CHECK}</span>{req}</span>
                                <span class="severity-tag {prio_cls}">{html.escape(prio)}</span>
                            </div>
                            <div class="fit-item-body">{ev}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

        with col_gap:
            st.markdown(
                f"<div class='section-eyebrow'>{icons.X_CIRCLE}<span>Non-Matches &amp; Gaps</span></div>",
                unsafe_allow_html=True,
            )
            if not gaps:
                st.markdown(
                    "<div class='fit-item match'><div class='fit-item-body'>No major requirement gaps flagged.</div></div>",
                    unsafe_allow_html=True,
                )
            else:
                for item in gaps:
                    req = html.escape(item.get("requirement", ""))
                    detail = html.escape(item.get("gap_detail", ""))
                    sev = item.get("severity", "Moderate")
                    req_type = item.get("requirement_type", "Must-Have")
                    sev_cls = f"severity-{sev.lower()}" if sev.lower() in {"high", "moderate", "low"} else "severity-moderate"
                    badge_lbl = f"{req_type} · {sev}" if req_type != "Must-Have" else sev
                    st.markdown(
                        f"""
                        <div class="fit-item gap">
                            <div class="fit-item-head">
                                <span class="fit-item-title-wrap"><span style="color:#F43F5E;">{icons.X_CIRCLE}</span>{req}</span>
                                <span class="severity-tag {sev_cls}">{html.escape(badge_lbl)}</span>
                            </div>
                            <div class="fit-item-body">{detail}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

    with res_tab_ch:
        if not challenges:
            st.markdown(
                "<div class='fit-item'><div class='fit-item-body'>No major screening challenges identified.</div></div>",
                unsafe_allow_html=True,
            )
        else:
            for ch in challenges:
                title = html.escape(ch.get("challenge", ""))
                critique = html.escape(ch.get("critique", ""))
                can_overcome = bool(ch.get("can_overcome", False))
                mitigation = html.escape(ch.get("profile_mitigation", ""))

                badge_text = "Can Mitigate" if can_overcome else "Genuine Gap"
                badge_cls = "severity-low" if can_overcome else "severity-high"
                mit_cls = "yes" if can_overcome else "no"
                mit_label = "Profile Mitigation" if can_overcome else "Honest Reality"

                st.markdown(
                    f"""
                    <div class="fit-item challenge">
                        <div class="fit-item-head">
                            <span class="fit-item-title-wrap"><span style="color:#F59E0B;">{icons.ALERT}</span>{title}</span>
                            <span class="severity-tag {badge_cls}">{badge_text}</span>
                        </div>
                        <div class="fit-item-body"><strong>Critique:</strong> {critique}</div>
                        <div class="fit-mitigation {mit_cls}">
                            <strong>{mit_label}:</strong> {mitigation}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    with res_tab_summary:
        # 5-Dimension Weighted Competency Breakdown (transparent math-backed scoring)
        rubric_rows = result.get("rubric_breakdown") or []
        if rubric_rows:
            bars_html = []
            for row in rubric_rows:
                r_score = int(row.get("score", 0))
                r_color, _, _ = _score_theme(r_score)
                r_label = html.escape(row.get("label", ""))
                r_wt = int(row.get("weight_pct", 0))
                r_note = html.escape(row.get("note", ""))
                note_div = f'<div class="rubric-note">{r_note}</div>' if r_note else ""
                bars_html.append(
                    f"""
                    <div class="rubric-row">
                        <div class="rubric-head">
                            <span class="rubric-label">{r_label} <span class="rubric-wt">({r_wt}%)</span></span>
                            <span class="rubric-val" style="color: {r_color};">{r_score}/100</span>
                        </div>
                        <div class="rubric-track">
                            <div class="rubric-fill" style="width: {r_score}%; background: {r_color};"></div>
                        </div>
                        {note_div}
                    </div>
                    """
                )
            st.markdown(
                f"""
                <div class="rubric-card">
                    <div class="critique-title">Weighted Competency Breakdown</div>
                    {''.join(bars_html)}
                </div>
                """,
                unsafe_allow_html=True,
            )

        where_fit = html.escape(result.get("where_fit") or "Verified matches are listed in the Matches & Gaps tab.")
        where_challenge = html.escape(result.get("where_challenge") or "No major challenges flagged.")
        where_not_fit = html.escape(result.get("where_not_fit") or "No major areas of mismatch identified.")

        st.markdown(
            f"""
            <div class="fit-item match">
                <div class="fit-item-head">
                    <span class="fit-item-title-wrap"><span style="color:#10B981;">{icons.CHECK}</span>Where It Fits</span>
                </div>
                <div class="fit-item-body">{where_fit}</div>
            </div>
            <div class="fit-item challenge">
                <div class="fit-item-head">
                    <span class="fit-item-title-wrap"><span style="color:#F59E0B;">{icons.ALERT}</span>Where the Challenges Are</span>
                </div>
                <div class="fit-item-body">{where_challenge}</div>
            </div>
            <div class="fit-item gap">
                <div class="fit-item-head">
                    <span class="fit-item-title-wrap"><span style="color:#F43F5E;">{icons.X_CIRCLE}</span>Where It Does Not Fit</span>
                </div>
                <div class="fit-item-body">{where_not_fit}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Subtle AI ranking disclaimer below scorecard
    st.markdown(
        f"""
        <div class="ai-disclaimer">
            <span class="ai-disclaimer-ico">{icons.ALERT}</span>
            <span><strong>AI-generated ranking:</strong> Scores and critiques are generated by AI and can occasionally be imperfect or miss context. Please review directly for final decisions.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_jd_matcher(analyzer: JDFitAnalyzer) -> None:
    """Render FitCheck with 2 clean tabs (Drop File vs. Paste Link / Text)."""
    if "jd_fit_result" not in st.session_state:
        st.session_state.jd_fit_result = None

    tab_link, tab_file = st.tabs([
        "Job Link or Text",
        "Upload JD (PDF / Image)",
    ])

    # ── Tab 1: Smart Link or Paste JD Input (Primary) ──
    with tab_link:
        link_or_text = st.text_area(
            "Paste job URL or job description text",
            placeholder="Paste a public job link (https://company.com/jobs/...) or paste the job description text...",
            height=135,
            max_chars=MAX_JD_TEXT_CHARS,
            key="fitcheck_link_or_text",
            label_visibility="collapsed",
        )

        hint_text = (
            "Link detected — will fetch and score the posting"
            if _looks_like_url(link_or_text)
            else "Supports public job links or direct pasted JD text"
        )
        st.markdown(
            f"<div style='display:flex; align-items:center; gap:6px; font-size:0.76rem; color:#94A3B8; margin: 2px 0 10px 2px;'>{icons.LINK_ICON}<span>{hint_text}</span></div>",
            unsafe_allow_html=True,
        )

        c3, c4 = st.columns([4, 1])
        with c3:
            run_link = st.button(
                "Run FitCheck",
                type="primary",
                use_container_width=True,
                key="btn_fitcheck_link",
            )
        with c4:
            if st.button("Reset", use_container_width=True, key="btn_reset_link"):
                st.session_state.jd_fit_result = None
                st.rerun()

        if run_link:
            _execute_pipeline(analyzer, link_or_text=link_or_text)

    # ── Tab 2: Single Multi-Type Drag & Drop Zone (PDF, Image, TXT) ──
    with tab_file:
        uploaded_file = st.file_uploader(
            "Drag and drop a JD PDF, screenshot image, or text file",
            type=["pdf", "png", "jpg", "jpeg", "webp", "txt"],
            key="fitcheck_multi_file",
            label_visibility="collapsed",
        )

        st.markdown(
            """
            <div class="fit-drop-hint">
                <div class="fit-format-pills">
                    <span class="fit-format-pill">PDF</span>
                    <span class="fit-format-pill">PNG</span>
                    <span class="fit-format-pill">JPG</span>
                    <span class="fit-format-pill">WEBP</span>
                    <span class="fit-format-pill">TXT</span>
                </div>
                <span style="font-size: 0.75rem; color: #94A3B8;">Up to 8 MB · PDFs, screenshots &amp; text supported</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if uploaded_file is not None:
            kind = _detect_uploaded_kind(uploaded_file.name, getattr(uploaded_file, "type", ""))
            size_kb = max(1, len(uploaded_file.getvalue()) // 1024)
            st.markdown(
                f"""
                <div class="fit-file-ready">
                    <span class="fit-file-left">{icons.FILE_TEXT}<strong>{html.escape(uploaded_file.name)}</strong> · {size_kb} KB</span>
                    <span class="fit-file-badge">{kind} ready</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        c1, c2 = st.columns([4, 1])
        with c1:
            run_file = st.button(
                "Run FitCheck on File",
                type="primary",
                use_container_width=True,
                key="btn_fitcheck_file",
                disabled=(uploaded_file is None),
            )
        with c2:
            if st.button("Reset", use_container_width=True, key="btn_reset_file"):
                st.session_state.jd_fit_result = None
                st.rerun()

        if run_file and uploaded_file is not None:
            _execute_pipeline(analyzer, uploaded_file=uploaded_file)

    if st.session_state.jd_fit_result:
        _render_result(st.session_state.jd_fit_result)
