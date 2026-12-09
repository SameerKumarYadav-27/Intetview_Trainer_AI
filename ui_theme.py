"""
ui_theme.py – Complete midnight-purple glassmorphic CSS theme for Interview Trainer AI.

Import inject_theme() and call it once per page render (called by ui_components.inject_global_css).
"""

import streamlit as st

THEME_CSS = """
<style>
/* ═══════════════════════════════════════════════════════
   ROOT VARIABLES
═══════════════════════════════════════════════════════ */
:root {
    --bg-canvas:      #0B0714;
    --bg-surface:     #140D26;
    --bg-card:        rgba(22, 14, 42, 0.82);
    --bg-input:       #130C24;
    --bg-sidebar:     #0E091C;

    --violet:         #7C3AED;
    --violet-light:   #9333EA;
    --indigo:         #6366F1;
    --violet-muted:   rgba(124, 58, 237, 0.20);
    --border-card:    rgba(167, 139, 250, 0.20);
    --border-input:   rgba(167, 139, 250, 0.22);
    --border-sidebar: rgba(167, 139, 250, 0.14);

    --text-primary:   #F3F0FF;
    --text-muted:     #9D92BD;
    --text-faint:     #5C5478;

    --success:        #10B981;
    --warning:        #F59E0B;
    --error:          #EF4444;
    --cyan:           #22D3EE;
    --magenta:        #EC4899;

    --radius-card:    16px;
    --radius-btn:     12px;
    --shadow-card:    0 8px 32px rgba(10, 5, 24, 0.45);
}

/* ═══════════════════════════════════════════════════════
   HIDE STREAMLIT AUTO-GENERATED SIDEBAR PAGE LIST
═══════════════════════════════════════════════════════ */
[data-testid="stSidebarNav"] { display: none !important; }
#MainMenu, footer { visibility: hidden !important; }

/* ═══════════════════════════════════════════════════════
   CANVAS BACKGROUND — deep obsidian-violet + ambient glow
═══════════════════════════════════════════════════════ */
.stApp {
    background-color: var(--bg-canvas) !important;
    background-image: radial-gradient(
        circle at 50% 0%,
        rgba(124, 58, 237, 0.22) 0%,
        rgba(11, 7, 20, 0) 60%
    ) !important;
    font-family: 'Segoe UI', system-ui, sans-serif;
    color: var(--text-primary);
}

/* ═══════════════════════════════════════════════════════
   SIDEBAR
═══════════════════════════════════════════════════════ */
[data-testid="stSidebar"] {
    background: var(--bg-sidebar) !important;
    border-right: 1px solid var(--border-sidebar) !important;
}
[data-testid="stSidebar"] .stMarkdown,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span { color: #A79EC2 !important; }
[data-testid="stSidebar"] hr { border-color: rgba(167,139,250,0.14); }

/* ═══════════════════════════════════════════════════════
   GLASSMORPHIC CARDS — zero fixed height
═══════════════════════════════════════════════════════ */
[data-testid="stVerticalBlockBorderWrapper"] {
    background:    var(--bg-card) !important;
    border:        1px solid var(--border-card) !important;
    border-radius: var(--radius-card) !important;
    box-shadow:    var(--shadow-card) !important;
    backdrop-filter: blur(14px);
    /* NO height / min-height — cards hug content */
}

/* ═══════════════════════════════════════════════════════
   BUTTONS
═══════════════════════════════════════════════════════ */
.stButton > button {
    background:    linear-gradient(135deg, #7C3AED 0%, #9333EA 55%, #6366F1 100%) !important;
    color:         #FFFFFF !important;
    border:        none !important;
    border-radius: var(--radius-btn) !important;
    font-weight:   700 !important;
    font-size:     0.875rem !important;
    padding:       0.5rem 1.25rem !important;
    transition:    all 0.2s ease !important;
    box-shadow:    0 2px 10px rgba(124, 58, 237, 0.30) !important;
}
.stButton > button:hover {
    box-shadow: 0 0 18px rgba(124, 58, 237, 0.55) !important;
    transform:  translateY(-1px) !important;
}
.stButton > button[kind="secondary"] {
    background:    transparent !important;
    border:        1px solid rgba(124, 58, 237, 0.35) !important;
    color:         #A79EC2 !important;
    box-shadow:    none !important;
}
.stButton > button[kind="secondary"]:hover {
    background: rgba(124, 58, 237, 0.15) !important;
    color:      #F3F0FF !important;
    box-shadow: none !important;
}

/* ═══════════════════════════════════════════════════════
   INPUTS / SELECTBOX / TEXTAREA
═══════════════════════════════════════════════════════ */
.stTextInput input,
.stTextArea textarea,
.stNumberInput input,
div[data-baseweb="select"] > div {
    background:    var(--bg-input) !important;
    border:        1px solid var(--border-input) !important;
    border-radius: 10px !important;
    color:         var(--text-primary) !important;
}
.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: var(--violet) !important;
    box-shadow:   0 0 0 2px rgba(124, 58, 237, 0.30) !important;
    outline:      none !important;
}

/* ═══════════════════════════════════════════════════════
   LABELS
═══════════════════════════════════════════════════════ */
label, .stLabel {
    color:          var(--text-muted) !important;
    font-size:      0.78rem !important;
    font-weight:    600 !important;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

/* ═══════════════════════════════════════════════════════
   HEADINGS — full-color emojis (remove clip/fill overrides)
═══════════════════════════════════════════════════════ */
h1, h2, h3,
[data-testid="stHeading"],
[data-testid="stHeading"] * {
    color:                       var(--text-primary) !important;
    -webkit-text-fill-color:     unset !important;
    background-clip:             unset !important;
    -webkit-background-clip:     unset !important;
    background-image:            none !important;
    filter:                      none !important;
}

/* ═══════════════════════════════════════════════════════
   TABS
═══════════════════════════════════════════════════════ */
.stTabs [data-baseweb="tab-list"] {
    background:    rgba(20, 13, 38, 0.60) !important;
    border-radius: 12px;
    padding:       4px;
    gap:           4px;
}
.stTabs [data-baseweb="tab"] {
    color:         #A79EC2 !important;
    border-radius: 10px !important;
    font-weight:   500 !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #7C3AED, #6366F1) !important;
    color:      #FFFFFF !important;
}

/* ═══════════════════════════════════════════════════════
   METRIC CARDS
═══════════════════════════════════════════════════════ */
[data-testid="stMetric"] {
    background:    var(--bg-card) !important;
    border:        1px solid var(--border-card) !important;
    border-radius: var(--radius-card) !important;
    padding:       1rem !important;
}
[data-testid="stMetricValue"] { color: #A78BFA !important; font-weight: 800 !important; }
[data-testid="stMetricLabel"] { color: var(--text-muted) !important; }
[data-testid="stMetricDelta"]  { font-size: 0.75rem !important; }

/* ═══════════════════════════════════════════════════════
   EXPANDER
═══════════════════════════════════════════════════════ */
.streamlit-expanderHeader {
    background:    rgba(22, 14, 42, 0.60) !important;
    border:        1px solid var(--border-card) !important;
    border-radius: 10px !important;
    color:         var(--text-primary) !important;
}

/* ═══════════════════════════════════════════════════════
   PROGRESS BAR
═══════════════════════════════════════════════════════ */
.stProgress > div > div {
    background: linear-gradient(90deg, #7C3AED, #EC4899) !important;
    border-radius: 4px;
}

/* ═══════════════════════════════════════════════════════
   FILE UPLOADER
═══════════════════════════════════════════════════════ */
[data-testid="stFileUploader"] {
    border:        2px dashed rgba(124, 58, 237, 0.35) !important;
    border-radius: var(--radius-card) !important;
    background:    rgba(19, 12, 36, 0.50) !important;
}

/* ═══════════════════════════════════════════════════════
   MARKDOWN TABLES — prevent horizontal clipping
═══════════════════════════════════════════════════════ */
[data-testid="stMarkdownContainer"] {
    overflow-x: auto;
}
[data-testid="stMarkdownContainer"] table {
    width:        100%;
    table-layout: fixed;
    word-wrap:    break-word;
    border-collapse: collapse;
    font-size:    0.85rem;
}
[data-testid="stMarkdownContainer"] th {
    background: rgba(124, 58, 237, 0.20);
    color:      #E9D5FF;
    padding:    0.5rem 0.75rem;
    text-align: left;
}
[data-testid="stMarkdownContainer"] td {
    padding:       0.45rem 0.75rem;
    border-bottom: 1px solid rgba(167, 139, 250, 0.10);
    color:         #D8D0F0;
    vertical-align: top;
}
[data-testid="stMarkdownContainer"] tr:hover td {
    background: rgba(124, 58, 237, 0.08);
}

/* ═══════════════════════════════════════════════════════
   AI RESPONSE CONTAINER — no fixed height
═══════════════════════════════════════════════════════ */
.it-ai-response {
    background:   rgba(22, 14, 42, 0.70);
    border:       1px solid rgba(167, 139, 250, 0.20);
    border-left:  3px solid #7C3AED;
    border-radius: 0 12px 12px 0;
    padding:      1rem 1.25rem;
    color:        #D8D0F0;
    line-height:  1.80;
    font-size:    0.9rem;
    /* NO height / min-height */
}

/* ═══════════════════════════════════════════════════════
   BADGES
═══════════════════════════════════════════════════════ */
.it-badge {
    display:        inline-block;
    padding:        0.2rem 0.65rem;
    border-radius:  20px;
    font-size:      0.72rem;
    font-weight:    700;
    letter-spacing: 0.04em;
}
.it-badge-violet { background: rgba(124,58,237,0.20); color: #C4B5FD; border: 1px solid rgba(167,139,250,0.30); }
.it-badge-blue   { background: rgba(99,102,241,0.20); color: #A5B4FC; border: 1px solid rgba(99,102,241,0.30); }
.it-badge-green  { background: rgba(16,185,129,0.20); color: #6EE7B7; border: 1px solid rgba(16,185,129,0.30); }
.it-badge-orange { background: rgba(245,158,11,0.20); color: #FCD34D; border: 1px solid rgba(245,158,11,0.30); }
.it-badge-red    { background: rgba(239,68,68,0.20);  color: #FCA5A5; border: 1px solid rgba(239,68,68,0.30); }
.it-badge-cyan   { background: rgba(34,211,238,0.15); color: #67E8F9; border: 1px solid rgba(34,211,238,0.30); }

/* ═══════════════════════════════════════════════════════
   SIDEBAR NAV PILLS
═══════════════════════════════════════════════════════ */
.it-nav-active > button {
    background: linear-gradient(90deg, #7C3AED 0%, #6D28D9 100%) !important;
    color:      #FFFFFF !important;
    box-shadow: 0 0 12px rgba(124, 58, 237, 0.40) !important;
    border:     none !important;
    text-align: left !important;
}
.it-nav-inactive > button {
    background:    transparent !important;
    color:         #A79EC2 !important;
    border:        none !important;
    box-shadow:    none !important;
    text-align:    left !important;
}
.it-nav-inactive > button:hover {
    background: rgba(124, 58, 237, 0.15) !important;
    color:      #F3F0FF !important;
}

/* ═══════════════════════════════════════════════════════
   STATUS BADGE (sidebar)
═══════════════════════════════════════════════════════ */
.it-status-badge {
    display:        flex;
    align-items:    center;
    gap:            7px;
    padding:        0.4rem 0.9rem;
    border-radius:  20px;
    background:     rgba(124, 58, 237, 0.15);
    border:         1px solid rgba(167, 139, 250, 0.25);
    font-size:      0.72rem;
    font-weight:    600;
    color:          #C4B5FD;
    margin-bottom:  0.6rem;
}
.it-status-dot {
    width:         7px;
    height:        7px;
    border-radius: 50%;
    background:    #10B981;
    box-shadow:    0 0 6px #10B981;
    flex-shrink:   0;
}

/* ═══════════════════════════════════════════════════════
   TIMELINE
═══════════════════════════════════════════════════════ */
.it-timeline-item {
    display:       flex;
    gap:           12px;
    padding:       0.55rem 0;
    border-bottom: 1px solid rgba(167, 139, 250, 0.08);
}
.it-timeline-dot {
    width: 8px; height: 8px; border-radius: 50%;
    background: #7C3AED;
    box-shadow: 0 0 6px rgba(124, 58, 237, 0.60);
    margin-top: 6px; flex-shrink: 0;
}
.it-timeline-title { font-size: 0.85rem; color: #D8D0F0; font-weight: 500; }
.it-timeline-time  { font-size: 0.72rem; color: #5C5478; }

/* ═══════════════════════════════════════════════════════
   SCROLLBAR
═══════════════════════════════════════════════════════ */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: #0B0714; }
::-webkit-scrollbar-thumb { background: #7C3AED; border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: #9333EA; }

/* ═══════════════════════════════════════════════════════
   DIVIDER
═══════════════════════════════════════════════════════ */
.it-divider {
    height:     1px;
    background: linear-gradient(90deg, transparent, rgba(167,139,250,0.25), transparent);
    margin:     1rem 0;
    border:     none;
}

/* ═══════════════════════════════════════════════════════
   SCORE GAUGE CONTAINER
═══════════════════════════════════════════════════════ */
.it-gauge-wrap { text-align: center; padding: 0.75rem 0; }
.it-gauge-label {
    margin-top:     6px;
    font-size:      0.72rem;
    color:          var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-weight:    600;
}
/* ═══════════════════════════════════════════════════════
   COMPACT SIDEBAR SPACING
═══════════════════════════════════════════════════════ */
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 0.35rem !important; }
[data-testid="stSidebar"] .stButton,
[data-testid="stSidebar"] [data-testid="stElementContainer"] { margin-bottom: 0 !important; padding-bottom: 0 !important; }
[data-testid="stSidebar"] .stButton > button { justify-content: flex-start !important; padding: 0.55rem 0.9rem !important; min-height: 2.4rem !important; }

/* ═══════════════════════════════════════════════════════
   CLICKABLE EXPANDERS (prevent pseudo-element blocking)
═══════════════════════════════════════════════════════ */
[data-testid="stExpander"]::before,
[data-testid="stExpander"]::after,
[data-testid="stVerticalBlockBorderWrapper"]::before,
[data-testid="stVerticalBlockBorderWrapper"]::after { pointer-events: none !important; }
[data-testid="stExpander"] summary { pointer-events: auto !important; cursor: pointer !important; position: relative; z-index: 2; }
[data-testid="stExpanderDetails"] { max-height: none !important; overflow: visible !important; }
</style>
"""


def inject_theme() -> None:
    """Inject the global midnight-purple glassmorphic CSS theme."""
    st.markdown(THEME_CSS, unsafe_allow_html=True)
