# ──────────────────────────────────────────────────────────────────────────────
# file: ui/styles.py
# ──────────────────────────────────────────────────────────────────────────────
"""
Modern Agentic Design System for anzum.ai.
Rich dark-slate glass depth inspired by the original aesthetic, paired with
crisp SVG iconography, segmented tab-rail navigation, and zero emoji slop.
"""

GLOBAL_CSS = """
<style>
/* ─── Fonts ─── */
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@500;600;700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
    --font-heading: 'Outfit', 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;

    --bg-canvas: #0A0E17;
    --bg-surface: rgba(19, 28, 46, 0.72);
    --bg-surface-solid: #111827;
    --bg-elevated: rgba(30, 41, 59, 0.68);
    --bg-hover: rgba(51, 65, 85, 0.62);

    --border-subtle: rgba(255, 255, 255, 0.08);
    --border-strong: rgba(255, 255, 255, 0.16);
    --border-accent: rgba(99, 102, 241, 0.45);

    --accent: #6366F1;
    --accent-hover: #4F46E5;
    --accent-soft: rgba(99, 102, 241, 0.15);
    --accent-text: #A5B4FC;

    --emerald: #10B981;
    --emerald-soft: rgba(16, 185, 129, 0.13);
    --amber: #F59E0B;
    --amber-soft: rgba(245, 158, 11, 0.13);
    --rose: #F43F5E;
    --rose-soft: rgba(244, 63, 94, 0.13);

    --text-primary: #F8FAFC;
    --text-secondary: #94A3B8;
    --text-muted: #64748B;
}

/* ─── Base Surface ─── */
html, body, [class*="css"] {
    font-family: var(--font-sans);
    color: var(--text-primary);
    -webkit-font-smoothing: antialiased;
}

h1, h2, h3, h4, h5, h6 {
    font-family: var(--font-heading) !important;
    letter-spacing: -0.02em;
    color: var(--text-primary);
}

header[data-testid="stHeader"] {
    background: transparent !important;
}

.stApp {
    background:
        radial-gradient(circle at 82% 14%, rgba(99, 102, 241, 0.11) 0%, transparent 42%),
        radial-gradient(circle at 12% 84%, rgba(6, 182, 212, 0.06) 0%, transparent 42%),
        #0A0E17 !important;
}

.block-container {
    padding-top: 1.8rem !important;
    padding-bottom: 2.5rem !important;
    max-width: 1120px !important;
}

.ui-ico {
    display: inline-block;
    vertical-align: -2px;
    flex-shrink: 0;
}

/* ─── Adaptive Visual Hero Banner ─── */
.hero-bar {
    display: flex;
    flex-direction: column;
    gap: 12px;
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.72) 0%, rgba(15, 23, 42, 0.88) 100%);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid var(--border-subtle);
    border-radius: 18px;
    padding: 16px 22px;
    margin-bottom: 18px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 10px 30px -14px rgba(0, 0, 0, 0.65);
}

.hero-bar::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, #6366F1, #8B5CF6, #06B6D4, transparent);
}

.hero-top-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    width: 100%;
}

.hero-identity {
    display: flex;
    align-items: center;
    gap: 15px;
    min-width: 0;
}

.hero-avatar-ring {
    padding: 2.5px;
    border-radius: 50%;
    background: linear-gradient(135deg, #6366F1, #06B6D4);
    box-shadow: 0 0 18px rgba(99, 102, 241, 0.28);
    flex-shrink: 0;
    display: flex;
}

.hero-avatar {
    width: 58px;
    height: 58px;
    border-radius: 50%;
    object-fit: cover;
    background: #0F172A;
    display: block;
}

.hero-avatar-fallback {
    width: 58px;
    height: 58px;
    border-radius: 50%;
    background: #0F172A;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: var(--font-heading);
    font-weight: 700;
    font-size: 1.15rem;
    color: var(--text-primary);
}

.hero-meta {
    display: flex;
    flex-direction: column;
    gap: 3px;
    min-width: 0;
}

.hero-name-row {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
}

.hero-name {
    font-family: var(--font-heading);
    font-size: 1.36rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--text-primary);
    line-height: 1.2;
}

.hero-handle {
    font-family: var(--font-mono);
    font-size: 0.74rem;
    color: var(--accent-text);
    background: var(--accent-soft);
    border: 1px solid rgba(99, 102, 241, 0.28);
    padding: 2px 8px;
    border-radius: 6px;
}

.hero-role {
    font-size: 0.88rem;
    color: var(--text-secondary);
    font-weight: 500;
}

.hero-tags {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 8px;
    padding-top: 11px;
    border-top: 1px solid rgba(255, 255, 255, 0.06);
}

.hero-tag {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    font-size: 0.76rem;
    font-weight: 500;
    color: #CBD5E1;
    background: rgba(15, 23, 42, 0.62);
    border: 1px solid var(--border-subtle);
    padding: 6px 10px;
    border-radius: 9px;
    white-space: nowrap;
    transition: border-color 0.2s ease, background 0.2s ease;
}

.hero-tag:hover {
    border-color: rgba(99, 102, 241, 0.35);
    background: rgba(30, 41, 59, 0.75);
}

.hero-tag .ui-ico {
    color: #818CF8;
}

.hero-tag.active-goal {
    color: #34D399;
    background: var(--emerald-soft);
    border-color: rgba(16, 185, 129, 0.28);
}

.hero-tag.active-goal .ui-ico {
    color: #34D399;
}

.agent-status-pill {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 6px 13px;
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.28);
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
    color: #34D399;
    white-space: nowrap;
    flex-shrink: 0;
}

.status-label-short {
    display: none;
}

.status-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--emerald);
    display: inline-block;
    box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.2);
}

/* ─── Unified Modern Equal-Width Grid Tab Dock (Streamlit 1.63 React-Aria + 1.46 BaseWeb) ─── */
.stTabs,
.stTabs > div,
[data-testid="stTabs"],
[data-testid="stTabs"] > div,
[data-baseweb="tabs"] {
    width: 100% !important;
    max-width: 100% !important;
    box-sizing: border-box !important;
}

.stTabs [role="tablist"],
[data-testid="stTabs"] [role="tablist"],
[data-baseweb="tabs"] [role="tablist"] {
    display: grid !important;
    grid-auto-flow: column !important;
    grid-auto-columns: minmax(0, 1fr) !important;
    align-items: stretch !important;
    width: 100% !important;
    max-width: 100% !important;
    gap: 10px !important;
    background: rgba(12, 18, 32, 0.92) !important;
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    padding: 7px !important;
    border-radius: 14px !important;
    border: 1px solid rgba(148, 163, 184, 0.16) !important;
    margin: 10px 0 20px 0 !important;
    overflow: visible !important;
    box-sizing: border-box !important;
    box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, 0.05),
        0 10px 26px -16px rgba(0, 0, 0, 0.78) !important;
}

/* Remove default Streamlit 1.63 bottom rail line, selection bar, and scroll chevrons */
[data-testid="stTabs"] [role="tablist"]::after,
.stTabs [role="tablist"]::after,
[data-testid="stTab"] .react-aria-SelectionIndicator,
[role="tab"] .react-aria-SelectionIndicator,
[data-testid="stTabsScrollLeft"],
[data-testid="stTabsScrollRight"],
[data-baseweb="tab-highlight"],
[data-baseweb="tab-border"] {
    display: none !important;
}

/* Match BOTH Streamlit 1.63 (<div role="tab" data-testid="stTab">) and 1.46 (<button role="tab">) */
[data-testid="stTabs"] [role="tab"],
[data-testid="stTabs"] [data-testid="stTab"],
.stTabs [role="tab"] {
    width: 100% !important;
    min-width: 0 !important;
    max-width: 100% !important;
    height: auto !important;
    min-height: 44px !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    text-align: center !important;
    margin: 0 !important;
    padding: 11px 14px !important;
    border-radius: 10px !important;
    font-family: var(--font-heading) !important;
    font-weight: 600 !important;
    font-size: 0.91rem !important;
    letter-spacing: -0.01em !important;
    color: #94A3B8 !important;
    border: 1px solid rgba(255, 255, 255, 0.06) !important;
    background: rgba(30, 41, 59, 0.36) !important;
    white-space: normal !important;
    box-sizing: border-box !important;
    cursor: pointer !important;
    transition:
        background 0.25s cubic-bezier(0.22, 1, 0.36, 1),
        background-color 0.25s cubic-bezier(0.22, 1, 0.36, 1),
        color 0.22s ease,
        border-color 0.24s ease,
        box-shadow 0.26s ease,
        transform 0.18s ease !important;
}

[data-testid="stTabs"] [role="tab"] > div,
[data-testid="stTab"] > div {
    width: 100% !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
}

[data-testid="stTabs"] [role="tab"] p,
[data-testid="stTab"] p {
    margin: 0 !important;
    width: 100% !important;
    text-align: center !important;
    font-size: inherit !important;
    font-weight: inherit !important;
    color: inherit !important;
    line-height: 1.25 !important;
    white-space: normal !important;
    overflow: visible !important;
}

[data-testid="stTabs"] [role="tab"]:hover,
[data-testid="stTab"]:hover {
    color: #F8FAFC !important;
    background: rgba(99, 102, 241, 0.18) !important;
    border-color: rgba(129, 140, 248, 0.42) !important;
    transform: translateY(-1px);
}

[data-testid="stTabs"] [role="tab"][aria-selected="true"],
[data-testid="stTab"][aria-selected="true"],
[data-testid="stTab"][data-selected="true"],
[data-testid="stTab"][data-selected] {
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.44) 0%, rgba(79, 70, 229, 0.32) 60%, rgba(6, 182, 212, 0.22) 100%) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(129, 140, 248, 0.68) !important;
    box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, 0.2),
        0 6px 20px -6px rgba(99, 102, 241, 0.58) !important;
    transform: translateY(0);
}

/* Nested Sub-Tabs: exact same unified grid-dock aesthetic */
[data-testid="stTabs"] [data-testid="stTabs"] [role="tablist"],
.stTabs .stTabs [role="tablist"] {
    margin: 4px 0 18px 0 !important;
    padding: 6px !important;
    gap: 8px !important;
}

[data-testid="stTabs"] [data-testid="stTabs"] [role="tab"],
[data-testid="stTabs"] [data-testid="stTabs"] [data-testid="stTab"] {
    padding: 9px 10px !important;
    min-height: 40px !important;
    font-size: 0.85rem !important;
}

/* ─── Modern Agentic Loading & Friendly Unbreakable Notice Cards ─── */
.agent-loader-card {
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.72) 0%, rgba(15, 23, 42, 0.88) 100%);
    backdrop-filter: blur(14px);
    border: 1px solid rgba(99, 102, 241, 0.36);
    border-radius: 14px;
    padding: 16px 18px;
    margin: 14px 0;
    box-shadow: 0 10px 28px -12px rgba(99, 102, 241, 0.28);
}

.agent-loader-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 10px;
}

.agent-loader-title {
    display: inline-flex;
    align-items: center;
    gap: 9px;
    font-family: var(--font-heading);
    font-size: 0.92rem;
    font-weight: 600;
    color: #F8FAFC;
}

.loader-pulse {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: #818CF8;
    box-shadow: 0 0 0 0 rgba(129, 140, 248, 0.7);
    animation: loader-ping 1.4s cubic-bezier(0, 0, 0.2, 1) infinite;
}

@keyframes loader-ping {
    0% { box-shadow: 0 0 0 0 rgba(129, 140, 248, 0.7); }
    75% { box-shadow: 0 0 0 8px rgba(129, 140, 248, 0); }
    100% { box-shadow: 0 0 0 0 rgba(129, 140, 248, 0); }
}

.agent-loader-step {
    font-family: var(--font-mono);
    font-size: 0.72rem;
    color: #A5B4FC;
    background: rgba(99, 102, 241, 0.14);
    border: 1px solid rgba(99, 102, 241, 0.28);
    padding: 2px 8px;
    border-radius: 999px;
}

.agent-loader-track {
    width: 100%;
    height: 5px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.07);
    overflow: hidden;
    position: relative;
}

.agent-loader-bar {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #6366F1, #818CF8, #06B6D4);
    background-size: 200% 100%;
    animation: loader-shimmer 1.5s linear infinite;
    transition: width 0.35s ease;
}

@keyframes loader-shimmer {
    0% { background-position: 200% 0; }
    100% { background-position: -200% 0; }
}

.agent-loader-sub {
    font-size: 0.8rem;
    color: #94A3B8;
    margin-top: 8px;
}

/* Sleek Chat Typing Wave Indicator */
.chat-thinking {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 4px 2px;
    font-size: 0.84rem;
    color: #94A3B8;
}

.thinking-dots {
    display: inline-flex;
    gap: 4px;
    align-items: center;
}

.thinking-dots span {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #818CF8;
    display: inline-block;
    animation: dot-bounce 1.2s infinite ease-in-out;
}

.thinking-dots span:nth-child(2) { animation-delay: 0.16s; }
.thinking-dots span:nth-child(3) { animation-delay: 0.32s; }

@keyframes dot-bounce {
    0%, 80%, 100% { transform: scale(0.65); opacity: 0.45; }
    40% { transform: scale(1.05); opacity: 1; }
}

/* Friendly Witty Unbreakable Notice Card */
.friendly-notice {
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.72) 0%, rgba(15, 23, 42, 0.88) 100%);
    border: 1px solid rgba(129, 140, 248, 0.32);
    border-left: 3px solid #818CF8;
    border-radius: 13px;
    padding: 14px 16px;
    margin: 12px 0;
}

.friendly-notice-title {
    font-family: var(--font-heading);
    font-size: 0.94rem;
    font-weight: 600;
    color: #F8FAFC;
    margin-bottom: 4px;
}

.friendly-notice-body {
    font-size: 0.85rem;
    color: #CBD5E1;
    line-height: 1.55;
}

.friendly-notice-body a {
    color: #A5B4FC !important;
    text-decoration: underline;
}

/* Style native Streamlit spinners/status cleanly */
[data-testid="stSpinner"] > div {
    border-color: #818CF8 transparent transparent transparent !important;
}

/* ─── Sidebar (Clean Glass Depth & Brand Logos) ─── */
[data-testid="stSidebar"] {
    background: #0D1322 !important;
    border-right: 1px solid var(--border-subtle) !important;
}

.sb-profile {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 6px 0 14px 0;
}

.sb-avatar-ring {
    padding: 2px;
    border-radius: 50%;
    background: linear-gradient(135deg, #6366F1, #06B6D4);
    flex-shrink: 0;
    display: flex;
}

.sb-avatar {
    width: 46px;
    height: 46px;
    border-radius: 50%;
    object-fit: cover;
    display: block;
    background: #0F172A;
}

.sb-name {
    font-family: var(--font-heading);
    font-size: 1.05rem;
    font-weight: 700;
    color: var(--text-primary);
    line-height: 1.2;
}

.sb-sub {
    font-size: 0.78rem;
    color: var(--text-secondary);
    margin-top: 2px;
}

.sb-section {
    background: rgba(30, 41, 59, 0.45);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 12px 13px;
    margin-bottom: 10px;
}

.sb-label {
    font-family: var(--font-mono);
    font-size: 0.67rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #A5B4FC;
    margin-bottom: 8px;
}

.sb-row {
    display: flex;
    align-items: flex-start;
    gap: 9px;
    margin-bottom: 9px;
}
.sb-row:last-child {
    margin-bottom: 0;
}

.sb-row-ico {
    width: 26px;
    height: 26px;
    border-radius: 7px;
    background: rgba(99, 102, 241, 0.14);
    border: 1px solid rgba(99, 102, 241, 0.25);
    color: #A5B4FC;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    margin-top: 1px;
}

.sb-row-ico.emerald {
    background: rgba(16, 185, 129, 0.14);
    border-color: rgba(16, 185, 129, 0.26);
    color: #34D399;
}

.sb-row-title {
    font-size: 0.84rem;
    font-weight: 600;
    color: var(--text-primary);
    line-height: 1.3;
}

.sb-row-meta {
    font-size: 0.75rem;
    color: var(--text-secondary);
}

.sb-link-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 7px;
}

.sb-link {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    padding: 8px 8px;
    background: rgba(15, 23, 42, 0.65);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 8px;
    font-size: 0.78rem;
    font-weight: 600;
    color: #E2E8F0 !important;
    text-decoration: none !important;
    transition: all 0.16s ease;
}

.sb-link:hover {
    border-color: var(--border-accent);
    background: rgba(99, 102, 241, 0.18);
    color: #FFFFFF !important;
    transform: translateY(-1px);
}

/* Sleek Sidebar Contact Reveal Popover Trigger */
[data-testid="stSidebar"] [data-testid="stPopover"] > button {
    width: 100% !important;
    justify-content: space-between !important;
    padding: 10px 13px !important;
    border-radius: 11px !important;
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.18) 0%, rgba(15, 23, 42, 0.85) 100%) !important;
    border: 1px solid rgba(99, 102, 241, 0.38) !important;
    color: #E0E7FF !important;
    font-family: var(--font-mono) !important;
    font-size: 0.76rem !important;
    font-weight: 500 !important;
    transition: all 0.16s ease !important;
}

[data-testid="stSidebar"] [data-testid="stPopover"] > button:hover {
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.28) 0%, rgba(30, 41, 59, 0.9) 100%) !important;
    border-color: rgba(129, 140, 248, 0.65) !important;
    color: #FFFFFF !important;
    transform: translateY(-1px);
}

.email-reveal-card {
    background: #0F172A;
    border: 1px solid var(--border-subtle);
    border-radius: 11px;
    padding: 12px 14px;
    margin-bottom: 6px;
}

.email-reveal-tag {
    display: flex;
    align-items: center;
    gap: 6px;
    font-family: var(--font-mono);
    font-size: 0.67rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #34D399;
    font-weight: 600;
    margin-bottom: 8px;
}

.email-reveal-address {
    display: flex;
    align-items: center;
    gap: 8px;
    font-family: var(--font-mono);
    font-size: 0.82rem;
    font-weight: 600;
    color: #F8FAFC !important;
    text-decoration: none !important;
    padding: 9px 10px;
    background: rgba(30, 41, 59, 0.75);
    border: 1px solid var(--border-strong);
    border-radius: 8px;
    margin-bottom: 10px;
    word-break: break-all;
}

.email-reveal-address:hover {
    border-color: var(--border-accent);
}

.email-reveal-actions {
    display: flex;
    gap: 7px;
}

.email-action-btn {
    flex: 1;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    padding: 8px 10px;
    border-radius: 8px;
    font-size: 0.77rem;
    font-weight: 600;
    text-decoration: none !important;
    transition: all 0.15s ease;
}

.email-action-btn.primary {
    background: var(--accent);
    color: #FFFFFF !important;
}

.email-action-btn.primary:hover {
    background: var(--accent-hover);
}

.email-action-btn.secondary {
    background: rgba(30, 41, 59, 0.8);
    border: 1px solid var(--border-subtle);
    color: #E2E8F0 !important;
}

.email-action-btn.secondary:hover {
    border-color: var(--border-accent);
}

.email-action-btn.whatsapp {
    background: rgba(16, 185, 129, 0.14);
    border: 1px solid rgba(16, 185, 129, 0.34);
    color: #34D399 !important;
}

.email-action-btn.whatsapp:hover {
    background: rgba(16, 185, 129, 0.24);
    border-color: rgba(52, 211, 153, 0.6);
    color: #ECFDF5 !important;
}

/* ─── Modern Drag & Drop Uploader (FitCheck) ─── */
[data-testid="stFileUploaderDropzone"] {
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.55) 0%, rgba(15, 23, 42, 0.78) 100%) !important;
    border: 1.5px dashed rgba(99, 102, 241, 0.45) !important;
    border-radius: 14px !important;
    padding: 24px 20px !important;
    transition: border-color 0.18s ease, background 0.18s ease !important;
}

[data-testid="stFileUploaderDropzone"]:hover {
    border-color: rgba(129, 140, 248, 0.8) !important;
    background: rgba(99, 102, 241, 0.08) !important;
}

[data-testid="stFileUploaderDropzone"] button {
    border-radius: 8px !important;
    border: 1px solid var(--border-strong) !important;
    background: rgba(30, 41, 59, 0.85) !important;
    color: var(--text-primary) !important;
    font-size: 0.8rem !important;
    font-weight: 600 !important;
}

.fit-drop-hint {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 8px;
    margin-bottom: 12px;
}

.fit-format-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
}

.fit-format-pill {
    font-family: var(--font-mono);
    font-size: 0.7rem;
    color: #CBD5E1;
    background: rgba(15, 23, 42, 0.7);
    border: 1px solid var(--border-subtle);
    padding: 2px 8px;
    border-radius: 6px;
}

.fit-file-ready {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    background: rgba(16, 185, 129, 0.09);
    border: 1px solid rgba(16, 185, 129, 0.3);
    border-radius: 10px;
    padding: 9px 13px;
    margin-top: 8px;
    margin-bottom: 10px;
    font-size: 0.82rem;
    color: #D1FAE5;
}

.fit-file-left {
    display: inline-flex;
    align-items: center;
    gap: 8px;
}

.fit-file-badge {
    font-family: var(--font-mono);
    font-size: 0.7rem;
    font-weight: 600;
    color: #34D399;
    background: rgba(16, 185, 129, 0.16);
    padding: 2px 8px;
    border-radius: 5px;
    text-transform: uppercase;
}

/* ─── FitCheck Visual Bento Scorecard & SVG Gauge ─── */
.fit-bento-header {
    display: grid;
    grid-template-columns: 148px 1fr;
    gap: 22px;
    align-items: center;
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.65) 0%, rgba(15, 23, 42, 0.84) 100%);
    backdrop-filter: blur(14px);
    border: 1px solid var(--border-subtle);
    border-radius: 16px;
    padding: 20px 24px;
    margin-top: 16px;
    margin-bottom: 16px;
}

.fit-gauge-wrap {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
}

.fit-role-title {
    font-family: var(--font-heading);
    font-size: 1.24rem;
    font-weight: 700;
    color: var(--text-primary);
    line-height: 1.25;
}

.fit-role-meta {
    font-size: 0.83rem;
    color: var(--text-secondary);
    margin-top: 3px;
}

.fit-verdict-pill {
    display: inline-block;
    font-family: var(--font-mono);
    font-size: 0.72rem;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 999px;
    margin-top: 8px;
}

.fit-exec {
    font-size: 0.9rem;
    color: #CBD5E1;
    line-height: 1.6;
    margin-top: 10px;
}

.fit-kpi-strip {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
    margin-top: 14px;
}

.fit-kpi {
    background: rgba(15, 23, 42, 0.65);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 9px 12px;
}

.fit-kpi-num {
    font-family: var(--font-mono);
    font-size: 1.15rem;
    font-weight: 700;
    line-height: 1.2;
}

.fit-kpi-lbl {
    font-size: 0.72rem;
    color: var(--text-secondary);
    margin-top: 2px;
}

.fit-item {
    background: rgba(19, 28, 46, 0.62);
    border: 1px solid var(--border-subtle);
    border-left: 3px solid var(--border-strong);
    border-radius: 11px;
    padding: 13px 15px;
    margin-bottom: 9px;
}

.fit-item.match {
    border-left-color: var(--emerald);
}

.fit-item.gap {
    border-left-color: var(--rose);
}

.fit-item.challenge {
    border-left-color: var(--amber);
}

.fit-item-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    font-size: 0.89rem;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 5px;
}

.fit-item-title-wrap {
    display: inline-flex;
    align-items: center;
    gap: 7px;
}

.fit-item-body {
    font-size: 0.84rem;
    color: #CBD5E1;
    line-height: 1.54;
}

.fit-mitigation {
    margin-top: 8px;
    padding: 8px 11px;
    border-radius: 8px;
    font-size: 0.81rem;
    line-height: 1.48;
}

.fit-mitigation.yes {
    background: var(--emerald-soft);
    border: 1px solid rgba(16, 185, 129, 0.26);
    color: #A7F3D0;
}

.fit-mitigation.no {
    background: var(--rose-soft);
    border: 1px solid rgba(244, 63, 94, 0.26);
    color: #FECDD3;
}

.severity-tag {
    font-family: var(--font-mono);
    font-size: 0.67rem;
    font-weight: 600;
    padding: 2px 7px;
    border-radius: 5px;
    text-transform: uppercase;
    white-space: nowrap;
}

.severity-high {
    background: var(--rose-soft);
    color: #FDA4AF;
    border: 1px solid rgba(244, 63, 94, 0.28);
}

.severity-moderate {
    background: var(--amber-soft);
    color: #FCD34D;
    border: 1px solid rgba(245, 158, 11, 0.28);
}

.severity-low {
    background: var(--emerald-soft);
    color: #6EE7B7;
    border: 1px solid rgba(16, 185, 129, 0.28);
}

.critique-box {
    background: rgba(19, 28, 46, 0.68);
    border: 1px solid var(--border-accent);
    border-radius: 14px;
    padding: 18px 20px;
}

.critique-title {
    font-family: var(--font-mono);
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--accent-text);
    font-weight: 600;
    margin-bottom: 8px;
}

.critique-text {
    font-size: 0.92rem;
    color: var(--text-primary);
    line-height: 1.65;
}

.critique-rec {
    margin-top: 12px;
    padding-top: 12px;
    border-top: 1px solid var(--border-subtle);
    font-size: 0.87rem;
    color: #CBD5E1;
}

.ai-disclaimer {
    display: flex;
    align-items: flex-start;
    gap: 8px;
    margin-top: 14px;
    padding: 10px 13px;
    background: rgba(245, 158, 11, 0.06);
    border: 1px solid rgba(245, 158, 11, 0.22);
    border-radius: 10px;
    font-size: 0.77rem;
    color: #CBD5E1;
    line-height: 1.5;
}

.ai-disclaimer-ico {
    color: #F59E0B;
    flex-shrink: 0;
    margin-top: 1px;
}

.ai-disclaimer strong {
    color: #FCD34D;
    font-weight: 600;
}

/* ─── Chat & FAQ Shared ─── */
.section-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-family: var(--font-mono);
    font-size: 0.71rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--text-secondary);
    margin-bottom: 8px;
}

.stChatMessage {
    background: rgba(19, 28, 46, 0.56) !important;
    backdrop-filter: blur(10px);
    border: 1px solid var(--border-subtle) !important;
    border-radius: 14px !important;
    padding: 14px 18px !important;
    margin-bottom: 10px !important;
}

[data-testid="stChatMessageContent"] {
    font-size: 0.95rem;
    line-height: 1.64;
    color: var(--text-primary);
}

[data-testid="stChatInput"] {
    border-radius: 12px !important;
    border: 1px solid var(--border-accent) !important;
    background: rgba(19, 28, 46, 0.85) !important;
}

[data-testid="stChatInput"]:focus-within {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.22) !important;
}

.faq-card {
    background: rgba(19, 28, 46, 0.58);
    backdrop-filter: blur(12px);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 18px 20px;
    margin-bottom: 10px;
}

.faq-q {
    display: flex;
    align-items: center;
    gap: 9px;
    font-family: var(--font-heading);
    font-size: 1.02rem;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 8px;
}

.faq-q .ui-ico {
    color: #818CF8;
}

.faq-a {
    font-size: 0.91rem;
    color: #CBD5E1;
    line-height: 1.62;
}

.tag-row {
    display: flex;
    flex-wrap: wrap;
    gap: 7px;
    margin-top: 12px;
}

.meta-chip {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-family: var(--font-mono);
    font-size: 0.72rem;
    color: #CBD5E1;
    background: rgba(99, 102, 241, 0.11);
    border: 1px solid rgba(99, 102, 241, 0.24);
    padding: 4px 9px;
    border-radius: 7px;
}

/* ─── Controls & Buttons ─── */
.stButton > button {
    border-radius: 9px !important;
    font-family: var(--font-heading) !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    border: 1px solid var(--border-subtle) !important;
    background: rgba(30, 41, 59, 0.65) !important;
    color: var(--text-primary) !important;
    transition: all 0.15s ease !important;
}

.stButton > button:hover {
    border-color: var(--border-accent) !important;
    background: rgba(51, 65, 85, 0.72) !important;
}

.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #6366F1 0%, #4F46E5 100%) !important;
    border-color: rgba(129, 140, 248, 0.5) !important;
    color: #FFFFFF !important;
}

.stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #4F46E5 0%, #4338CA 100%) !important;
}

div[data-testid="stHorizontalBlock"] {
    align-items: stretch !important;
}

/* Force all button columns (Streamlit 1.63 stColumn + 1.46 column) to stretch to tallest sibling height */
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"],
div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {
    display: flex !important;
    flex-direction: column !important;
    align-items: stretch !important;
}

div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div,
div[data-testid="stHorizontalBlock"] > div[data-testid="column"] > div,
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] [data-testid="stVerticalBlock"],
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] [data-testid="stElementContainer"],
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] .stButton,
div[data-testid="stHorizontalBlock"] > div[data-testid="column"] .stButton {
    display: flex !important;
    flex-direction: column !important;
    flex: 1 1 auto !important;
    height: 100% !important;
    width: 100% !important;
}

div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] .stButton > button,
div[data-testid="stHorizontalBlock"] > div[data-testid="column"] .stButton > button {
    min-height: 54px !important;
    height: 100% !important;
    width: 100% !important;
    flex: 1 1 auto !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    text-align: center !important;
    white-space: normal !important;
    line-height: 1.28 !important;
    padding: 9px 10px !important;
}

/* 5-button Quick Prompts bar: exact equal width & equal height matching the largest box */
div[data-testid="stHorizontalBlock"]:has(> div:nth-child(5)) {
    display: grid !important;
    grid-template-columns: repeat(5, minmax(0, 1fr)) !important;
    grid-auto-rows: 1fr !important;
    align-items: stretch !important;
    gap: 8px !important;
}

div[data-testid="stHorizontalBlock"]:has(> div:nth-child(5)) > div {
    width: 100% !important;
    min-width: 0 !important;
    height: 100% !important;
}

.stTextInput > div > div > input,
.stTextArea textarea {
    border-radius: 10px !important;
    border: 1px solid var(--border-subtle) !important;
    background: rgba(15, 23, 42, 0.78) !important;
    color: var(--text-primary) !important;
    font-family: var(--font-sans) !important;
}

.stTextInput > div > div > input:focus,
.stTextArea textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.22) !important;
}

/* ─── Scrollbars ─── */
::-webkit-scrollbar {
    width: 6px;
    height: 6px;
}
::-webkit-scrollbar-track {
    background: transparent;
}
::-webkit-scrollbar-thumb {
    background: rgba(255, 255, 255, 0.12);
    border-radius: 4px;
}
::-webkit-scrollbar-thumb:hover {
    background: rgba(255, 255, 255, 0.24);
}

/* ═══════════════════════════════════════════════════════════════════════════
   DEDICATED TABLET LAYOUT (641px – 1024px)
   Optimized for iPad / Android tablets & split-screen panes
   ═══════════════════════════════════════════════════════════════════════════ */
@media (min-width: 641px) and (max-width: 1024px) {
    .block-container {
        padding-top: 1.35rem !important;
        padding-left: 1.25rem !important;
        padding-right: 1.25rem !important;
        padding-bottom: 2rem !important;
        max-width: 100% !important;
    }

    .hero-bar {
        padding: 15px 18px;
        gap: 12px;
        border-radius: 16px;
    }

    .hero-avatar,
    .hero-avatar-fallback {
        width: 54px;
        height: 54px;
    }

    .hero-name {
        font-size: 1.26rem;
    }

    .hero-tags {
        gap: 6px;
    }

    .hero-tag {
        font-size: 0.73rem;
        padding: 3px 8px;
    }

    /* Unified equal-width grid tabs with comfortable touch targets on tablet */
    [data-testid="stTabs"] [role="tablist"] {
        gap: 8px !important;
        padding: 6px !important;
        margin: 8px 0 18px 0 !important;
    }

    [data-testid="stTabs"] [role="tab"],
    [data-testid="stTab"] {
        width: 100% !important;
        padding: 10px 10px !important;
        font-size: 0.86rem !important;
        min-height: 42px !important;
    }

    [data-testid="stTabs"] [data-testid="stTabs"] [role="tab"],
    [data-testid="stTabs"] [data-testid="stTabs"] [data-testid="stTab"] {
        padding: 9px 8px !important;
        font-size: 0.81rem !important;
    }

    /* 5-chip quick-prompt row becomes a clean 3-column tablet grid */
    div[data-testid="stHorizontalBlock"]:has(> div:nth-child(5)) {
        display: grid !important;
        grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
        gap: 8px !important;
    }

    div[data-testid="stHorizontalBlock"]:has(> div:nth-child(5)) > div {
        width: 100% !important;
        min-width: 0 !important;
    }

    /* FitCheck Bento tuned for tablet width */
    .fit-bento-header {
        grid-template-columns: 132px 1fr;
        gap: 18px;
        padding: 18px 20px;
    }

    .fit-kpi-strip {
        gap: 8px;
    }

    .fit-kpi {
        padding: 8px 10px;
    }

    .stChatMessage {
        padding: 13px 16px !important;
    }
}

/* ═══════════════════════════════════════════════════════════════════════════
   DEDICATED MOBILE LAYOUT (<= 640px)
   Native smartphone experience — zero horizontal overflow, clean thumb reach
   ═══════════════════════════════════════════════════════════════════════════ */
@media (max-width: 640px) {
    .block-container {
        padding-top: 0.9rem !important;
        padding-left: 0.8rem !important;
        padding-right: 0.8rem !important;
        padding-bottom: 1.8rem !important;
        max-width: 100% !important;
    }

    /* Dedicated Mobile Hero Card: crisp app-header top row + symmetrical 2x2 bento grid */
    .hero-bar {
        padding: 13px 13px;
        gap: 11px;
        border-radius: 15px;
        margin-bottom: 14px;
        background: linear-gradient(165deg, rgba(30, 41, 59, 0.82) 0%, rgba(13, 19, 34, 0.96) 100%);
    }

    .hero-top-row {
        align-items: center;
        gap: 10px;
    }

    .hero-identity {
        gap: 10px;
        align-items: center;
        flex: 1 1 auto;
    }

    .hero-avatar-ring {
        padding: 2px;
    }

    .hero-avatar,
    .hero-avatar-fallback {
        width: 44px;
        height: 44px;
    }

    .hero-name-row {
        gap: 6px;
    }

    .hero-name {
        font-size: 1.06rem;
    }

    .hero-handle {
        display: none;
    }

    .hero-role {
        font-size: 0.77rem;
        line-height: 1.25;
    }

    .agent-status-pill {
        padding: 4px 9px;
        font-size: 0.69rem;
        gap: 5px;
    }

    .status-label-full {
        display: none;
    }

    .status-label-short {
        display: inline;
    }

    .hero-tags {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 6px;
        padding-top: 10px;
        border-top: 1px solid rgba(255, 255, 255, 0.07);
    }

    .hero-tag {
        width: 100%;
        justify-content: center;
        font-size: 0.71rem;
        padding: 6px 6px;
        border-radius: 8px;
    }

    /* Unified Equal-Width Mobile Tab Dock (Primary & Sub-Tabs Same Style, Zero Cut-Off) */
    [data-testid="stTabs"] [role="tablist"] {
        gap: 6px !important;
        padding: 5px !important;
        border-radius: 12px !important;
        margin: 6px 0 15px 0 !important;
        width: 100% !important;
    }

    [data-testid="stTabs"] [role="tab"],
    [data-testid="stTab"] {
        width: 100% !important;
        min-width: 0 !important;
        padding: 9px 6px !important;
        font-size: 0.78rem !important;
        min-height: 40px !important;
        border-radius: 9px !important;
    }

    [data-testid="stTabs"] [data-testid="stTabs"] [role="tablist"] {
        gap: 6px !important;
        padding: 5px !important;
        margin: 4px 0 14px 0 !important;
        border-radius: 12px !important;
    }

    [data-testid="stTabs"] [data-testid="stTabs"] [role="tab"],
    [data-testid="stTabs"] [data-testid="stTabs"] [data-testid="stTab"] {
        font-size: 0.75rem !important;
        padding: 8px 6px !important;
        min-height: 38px !important;
        border-radius: 8px !important;
    }

    [data-testid="stTabs"] [role="tab"] p,
    [data-testid="stTab"] p {
        white-space: normal !important;
        line-height: 1.2 !important;
        text-align: center !important;
    }

    /* Mobile Quick Prompts (5 buttons): compact 2-column touch grid */
    div[data-testid="stHorizontalBlock"]:has(> div:nth-child(5)) {
        display: grid !important;
        grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
        gap: 7px !important;
    }

    div[data-testid="stHorizontalBlock"]:has(> div:nth-child(5)) > div {
        width: 100% !important;
        min-width: 0 !important;
    }

    div[data-testid="stHorizontalBlock"]:has(> div:nth-child(5)) > div:last-child {
        grid-column: 1 / -1;
    }

    /* Mobile Chat Footer (3 action buttons): stay in one clean 3-up row */
    div[data-testid="stHorizontalBlock"]:has(> div:nth-child(3)):not(:has(> div:nth-child(4))) {
        display: grid !important;
        grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
        gap: 6px !important;
    }

    div[data-testid="stHorizontalBlock"]:has(> div:nth-child(3)):not(:has(> div:nth-child(4))) > div {
        width: 100% !important;
        min-width: 0 !important;
    }

    div[data-testid="stHorizontalBlock"] .stButton > button {
        min-height: 40px !important;
        font-size: 0.79rem !important;
        padding: 6px 8px !important;
    }

    /* Prevent iOS Safari zoom on input focus */
    .stTextInput > div > div > input,
    .stTextArea textarea,
    [data-testid="stChatInput"] textarea {
        font-size: 16px !important;
    }

    /* Mobile Drag & Drop Zone */
    [data-testid="stFileUploaderDropzone"] {
        padding: 16px 12px !important;
        border-radius: 12px !important;
    }

    .fit-drop-hint {
        flex-direction: column;
        align-items: flex-start;
        gap: 6px;
    }

    .fit-file-ready {
        flex-direction: column;
        align-items: flex-start;
        gap: 6px;
        font-size: 0.79rem;
    }

    /* Mobile FitCheck Bento Scorecard */
    .fit-bento-header {
        grid-template-columns: 1fr;
        gap: 14px;
        padding: 16px 14px;
        border-radius: 14px;
        margin-top: 12px;
        margin-bottom: 12px;
        text-align: left;
        justify-items: stretch;
    }

    .fit-gauge-wrap {
        align-items: center;
    }

    .fit-gauge-wrap svg {
        width: 116px;
        height: 116px;
    }

    .fit-role-title {
        font-size: 1.08rem;
        text-align: center;
    }

    .fit-role-meta {
        font-size: 0.78rem;
        text-align: center;
    }

    .fit-verdict-pill {
        display: table;
        margin: 8px auto 0 auto;
    }

    .fit-exec {
        font-size: 0.85rem;
        line-height: 1.55;
    }

    .fit-kpi-strip {
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 6px;
        margin-top: 12px;
    }

    .fit-kpi {
        padding: 8px 6px;
        text-align: center;
        border-radius: 9px;
    }

    .fit-kpi-num {
        font-size: 1rem;
    }

    .fit-kpi-lbl {
        font-size: 0.66rem;
    }

    .fit-item {
        padding: 11px 12px;
        border-radius: 10px;
    }

    .fit-item-head {
        flex-wrap: wrap;
        font-size: 0.84rem;
    }

    .fit-item-body {
        font-size: 0.81rem;
    }

    .critique-box {
        padding: 14px 14px;
        border-radius: 12px;
    }

    .critique-text {
        font-size: 0.86rem;
    }

    /* Mobile Chat & FAQ Cards */
    .stChatMessage {
        padding: 11px 13px !important;
        border-radius: 12px !important;
    }

    [data-testid="stChatMessageContent"] {
        font-size: 0.9rem;
        line-height: 1.58;
    }

    .faq-card {
        padding: 14px 14px;
        border-radius: 12px;
    }

    .faq-q {
        font-size: 0.94rem;
    }

    .faq-a {
        font-size: 0.85rem;
    }

    .meta-chip {
        font-size: 0.68rem;
        padding: 3px 7px;
    }
}

/* ═══════════════════════════════════════════════════════════════════════════
   SCREEN-WISE MULTI-LINE 4-TAB GRID (FAQ & Any 4+ Option Tab Bar)
   Desktop (> 900px): 1 clean row (4 equal columns)
   Tablet & Mobile (<= 900px): 2 clean lines (2x2 equal grid) — zero cut-off
   Ultra-narrow (<= 340px): 4 stacked full-width lines
   ═══════════════════════════════════════════════════════════════════════════ */
@media (max-width: 900px) {
    [data-testid="stTabs"] [role="tablist"]:has([role="tab"]:nth-child(4)),
    [data-testid="stTabs"] [role="tablist"]:has([data-testid="stTab"]:nth-child(4)),
    [data-testid="stElementContainer"]:has(.faq-4tabs-marker) + [data-testid="stElementContainer"] [role="tablist"] {
        display: grid !important;
        grid-auto-flow: row !important;
        grid-auto-columns: unset !important;
        grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
        gap: 7px !important;
        overflow: visible !important;
    }

    [data-testid="stTabs"] [role="tablist"]:has([role="tab"]:nth-child(4)) [role="tab"],
    [data-testid="stTabs"] [role="tablist"]:has([data-testid="stTab"]:nth-child(4)) [data-testid="stTab"],
    [data-testid="stElementContainer"]:has(.faq-4tabs-marker) + [data-testid="stElementContainer"] [role="tablist"] [role="tab"] {
        width: 100% !important;
        min-height: 42px !important;
        padding: 9px 8px !important;
    }
}

@media (max-width: 340px) {
    [data-testid="stTabs"] [role="tablist"]:has([role="tab"]:nth-child(4)),
    [data-testid="stTabs"] [role="tablist"]:has([data-testid="stTab"]:nth-child(4)),
    [data-testid="stElementContainer"]:has(.faq-4tabs-marker) + [data-testid="stElementContainer"] [role="tablist"] {
        grid-template-columns: 1fr !important;
    }
}
</style>
"""


def inject_styles():
    """Inject the global design system into the Streamlit app."""
    import streamlit as st

    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
