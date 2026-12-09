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
    --bg-card:        rgba(22, 14, 42, 0.84);
    --bg-input:       #130C24;
    --bg-sidebar:     #0E091C;

    --violet:         #7C3AED;
    --violet-light:   #9333EA;
    --indigo:         #6366F1;
    --violet-muted:   rgba(124, 58, 237, 0.20);
    --border-card:    rgba(167, 139, 250, 0.22);
    --border-input:   rgba(167, 139, 250, 0.24);
    --border-sidebar: rgba(167, 139, 250, 0.14);

    --text-primary:   #F3F0FF;
    --text-muted:     #9D92BD;
    --text-faint:     #5C5478;

    --success:        #10B981;
    --warning:        #F59E0B;
    --error:          #EF4444;
    --cyan:           #22D3EE;
    --magenta:        #EC4899;

    --radius-card:    18px;
    --radius-btn:     14px;
    --shadow-card:    0 10px 34px rgba(10, 5, 24, 0.48);
}

/* ═══════════════════════════════════════════════════════
   HIDE STREAMLIT CHROME & PREVENT HORIZONTAL OVERFLOW
═══════════════════════════════════════════════════════ */
[data-testid="stSidebarNav"] { display: none !important; }
#MainMenu, footer { visibility: hidden !important; }

html, body, .stApp, [data-testid="stAppViewContainer"] {
    overflow-x: hidden !important;
}

/* ═══════════════════════════════════════════════════════
   CANVAS BACKGROUND & MAIN CONTAINER ALIGNMENT
═══════════════════════════════════════════════════════ */
.stApp {
    background-color: var(--bg-canvas) !important;
    background-image: radial-gradient(
        circle at 50% 0%,
        rgba(124, 58, 237, 0.24) 0%,
        rgba(11, 7, 20, 0) 62%
    ) !important;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    color: var(--text-primary);
}

.stApp .block-container {
    max-width: 1120px !important;
    margin: 0 auto !important;
    padding: 2.25rem 2rem 3rem !important;
}

.stApp [data-testid="stHorizontalBlock"] {
    align-items: stretch !important;
    gap: 1rem !important;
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
   GLASSMORPHIC CARDS & FORMS — zero fixed height
═══════════════════════════════════════════════════════ */
[data-testid="stVerticalBlockBorderWrapper"] {
    background:      var(--bg-card) !important;
    border:          1px solid var(--border-card) !important;
    border-radius:   var(--radius-card) !important;
    box-shadow:      var(--shadow-card) !important;
    backdrop-filter: blur(14px);
}

[data-testid="stForm"] {
    background:      linear-gradient(160deg, rgba(28, 18, 52, 0.92), rgba(16, 10, 32, 0.96)) !important;
    border:          1px solid rgba(167, 139, 250, 0.26) !important;
    border-radius:   22px !important;
    padding:         1.85rem 1.85rem 1.65rem !important;
    box-shadow:      0 20px 50px rgba(6, 3, 18, 0.65) !important;
    backdrop-filter: blur(18px);
}

/* ═══════════════════════════════════════════════════════
   UNIVERSAL ROUNDED BUTTONS (ALL PAGES, FORMS & DOWNLOADS)
═══════════════════════════════════════════════════════ */
.stApp .stButton button,
.stApp .stDownloadButton button,
.stApp [data-testid="stFormSubmitButton"] button,
.stApp [data-testid^="stBaseButton-"],
.stApp [data-testid^="baseButton-"] {
    display:         inline-flex !important;
    align-items:     center !important;
    justify-content: center !important;
    gap:             0.45rem !important;
    background:      linear-gradient(135deg, #7C3AED 0%, #9333EA 55%, #6366F1 100%) !important;
    color:           #FFFFFF !important;
    border:          1px solid rgba(196, 181, 253, 0.28) !important;
    border-radius:   var(--radius-btn) !important;
    font-weight:     700 !important;
    font-size:       0.9rem !important;
    line-height:     1.25 !important;
    padding:         0.62rem 1.35rem !important;
    min-height:      2.75rem !important;
    transition:      all 0.2s ease !important;
    box-shadow:      0 4px 16px rgba(124, 58, 237, 0.34) !important;
}

.stApp .stButton button:hover,
.stApp .stDownloadButton button:hover,
.stApp [data-testid="stFormSubmitButton"] button:hover,
.stApp [data-testid^="stBaseButton-"]:hover,
.stApp [data-testid^="baseButton-"]:hover {
    box-shadow: 0 8px 24px rgba(124, 58, 237, 0.55) !important;
    transform:  translateY(-1px) !important;
}

.stApp .stButton button[kind="secondary"],
.stApp .stDownloadButton button,
.stApp [data-testid="stBaseButton-secondary"],
.stApp [data-testid="baseButton-secondary"] {
    background:    rgba(28, 19, 52, 0.85) !important;
    border:        1px solid rgba(167, 139, 250, 0.28) !important;
    color:         #E9D5FF !important;
    box-shadow:    none !important;
}

.stApp .stButton button[kind="secondary"]:hover,
.stApp .stDownloadButton button:hover,
.stApp [data-testid="stBaseButton-secondary"]:hover,
.stApp [data-testid="baseButton-secondary"]:hover {
    background:   rgba(124, 58, 237, 0.20) !important;
    border-color: rgba(167, 139, 250, 0.55) !important;
    color:        #FFFFFF !important;
    box-shadow:   none !important;
}

/* ═══════════════════════════════════════════════════════
   INPUTS / SELECTBOX / TEXTAREA
═══════════════════════════════════════════════════════ */
.stTextInput input,
.stTextArea textarea,
.stNumberInput input,
div[data-baseweb="input"],
div[data-baseweb="base-input"],
div[data-baseweb="select"] > div {
    background:    var(--bg-input) !important;
    border:        1px solid var(--border-input) !important;
    border-radius: 12px !important;
    color:         var(--text-primary) !important;
}
.stTextInput input:focus,
.stTextArea textarea:focus,
div[data-baseweb="input"]:focus-within,
div[data-baseweb="base-input"]:focus-within {
    border-color: var(--violet) !important;
    box-shadow:   0 0 0 3px rgba(124, 58, 237, 0.26) !important;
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
    color:                   var(--text-primary) !important;
    -webkit-text-fill-color: unset !important;
    background-clip:         unset !important;
    -webkit-background-clip: unset !important;
    background-image:        none !important;
    filter:                  none !important;
}

/* ═══════════════════════════════════════════════════════
   SEGMENTED PILL TABS — clean spacing & rounded active pill
═══════════════════════════════════════════════════════ */
.stApp .stTabs [data-baseweb="tab-list"],
.stApp [data-baseweb="tab-list"] {
    display:       flex !important;
    align-items:   center !important;
    background:    rgba(20, 13, 38, 0.90) !important;
    border:        1px solid rgba(167, 139, 250, 0.22) !important;
    border-radius: 14px !important;
    padding:       0.35rem !important;
    gap:           0.4rem !important;
    margin-bottom: 1.15rem !important;
    width:         fit-content !important;
    max-width:     100% !important;
    overflow:      hidden !important;
}

.stApp .stTabs button[data-baseweb="tab"],
.stApp button[data-baseweb="tab"],
.stApp button[role="tab"] {
    display:         inline-flex !important;
    align-items:     center !important;
    justify-content: center !important;
    gap:             0.45rem !important;
    color:           #A79EC2 !important;
    background:      transparent !important;
    border:          none !important;
    border-radius:   10px !important;
    padding:         0.55rem 1.2rem !important;
    margin:          0 !important;
    min-height:      2.45rem !important;
    font-weight:     600 !important;
    font-size:       0.88rem !important;
    line-height:     1.3 !important;
    white-space:     nowrap !important;
    box-shadow:      none !important;
    transition:      all 0.2s ease !important;
}

.stApp button[data-baseweb="tab"] p,
.stApp button[data-baseweb="tab"] span,
.stApp button[role="tab"] p,
.stApp button[role="tab"] span {
    margin:      0 !important;
    padding:     0 !important;
    line-height: 1.3 !important;
    white-space: nowrap !important;
}

.stApp .stTabs button[aria-selected="true"],
.stApp button[data-baseweb="tab"][aria-selected="true"],
.stApp button[role="tab"][aria-selected="true"] {
    background: linear-gradient(135deg, #7C3AED 0%, #6366F1 100%) !important;
    color:      #FFFFFF !important;
    box-shadow: 0 4px 14px rgba(124, 58, 237, 0.45) !important;
}

.stApp [data-baseweb="tab-highlight"],
.stApp [data-baseweb="tab-border"] {
    display: none !important;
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
[data-testid="stMetricDelta"] { font-size: 0.75rem !important; }

/* ═══════════════════════════════════════════════════════
   EXPANDER
═══════════════════════════════════════════════════════ */
[data-testid="stExpander"],
.streamlit-expanderHeader {
    background:    rgba(22, 14, 42, 0.75) !important;
    border:        1px solid var(--border-card) !important;
    border-radius: 14px !important;
    color:         var(--text-primary) !important;
}

/* ═══════════════════════════════════════════════════════
   PROGRESS BAR
═══════════════════════════════════════════════════════ */
.stProgress > div > div {
    background:    linear-gradient(90deg, #7C3AED, #EC4899) !important;
    border-radius: 6px;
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
    width:           100%;
    table-layout:    fixed;
    word-wrap:       break-word;
    border-collapse: collapse;
    font-size:       0.85rem;
}
[data-testid="stMarkdownContainer"] th {
    background: rgba(124, 58, 237, 0.20);
    color:      #E9D5FF;
    padding:    0.5rem 0.75rem;
    text-align: left;
}
[data-testid="stMarkdownContainer"] td {
    padding:        0.45rem 0.75rem;
    border-bottom:  1px solid rgba(167, 139, 250, 0.10);
    color:          #D8D0F0;
    vertical-align: top;
}
[data-testid="stMarkdownContainer"] tr:hover td {
    background: rgba(124, 58, 237, 0.08);
}

/* ═══════════════════════════════════════════════════════
   AI RESPONSE CONTAINER — no fixed height
═══════════════════════════════════════════════════════ */
.it-ai-response {
    background:    rgba(22, 14, 42, 0.75);
    border:        1px solid rgba(167, 139, 250, 0.22);
    border-left:   3px solid #7C3AED;
    border-radius: 14px;
    padding:       1.1rem 1.25rem;
    color:         #D8D0F0;
    line-height:   1.80;
    font-size:     0.9rem;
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
    background: transparent !important;
    color:      #A79EC2 !important;
    border:     none !important;
    box-shadow: none !important;
    text-align: left !important;
}
.it-nav-inactive > button:hover {
    background: rgba(124, 58, 237, 0.15) !important;
    color:      #F3F0FF !important;
}

/* ═══════════════════════════════════════════════════════
   STATUS BADGE (sidebar)
═══════════════════════════════════════════════════════ */
.it-status-badge {
    display:       flex;
    align-items:   center;
    gap:           7px;
    padding:       0.4rem 0.9rem;
    border-radius: 20px;
    background:    rgba(124, 58, 237, 0.15);
    border:        1px solid rgba(167, 139, 250, 0.25);
    font-size:     0.72rem;
    font-weight:   600;
    color:         #C4B5FD;
    margin-bottom: 0.6rem;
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

/* ═══════════════════════════════════════════════════════
   MOBILE & TABLET RESPONSIVE LAYOUT (ALL PAGES)
═══════════════════════════════════════════════════════ */
@media (max-width: 768px) {
    .stApp .block-container {
        padding:   2.75rem 0.9rem 2rem !important;
        max-width: 100% !important;
    }
    [data-testid="stForm"] {
        padding:       1.25rem 1rem 1.15rem !important;
        border-radius: 18px !important;
    }
    h1 {
        font-size:   1.35rem !important;
        line-height: 1.25 !important;
        word-wrap:   break-word !important;
    }
    h2, h3 {
        font-size: 1.08rem !important;
    }
    .stApp [data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
        gap:            0.7rem !important;
    }
    .stApp [data-testid="column"] {
        width:     100% !important;
        flex:      1 1 100% !important;
        min-width: 100% !important;
    }
    .stApp [data-baseweb="tab-list"] {
        width:                      100% !important;
        overflow-x:                 auto !important;
        flex-wrap:                  nowrap !important;
        -webkit-overflow-scrolling: touch !important;
        scrollbar-width:            none !important;
    }
    .stApp [data-baseweb="tab-list"]::-webkit-scrollbar {
        display: none !important;
    }
    .stApp button[data-baseweb="tab"],
    .stApp button[role="tab"] {
        flex:      1 0 auto !important;
        padding:   0.5rem 0.85rem !important;
        font-size: 0.82rem !important;
    }
    .stApp .stButton button,
    .stApp .stDownloadButton button,
    .stApp [data-testid="stFormSubmitButton"] button,
    .stApp [data-testid^="stBaseButton-"],
    .stApp [data-testid^="baseButton-"] {
        width: 100% !important;
    }
    .it-ai-response, pre, code {
        max-width:  100% !important;
        overflow-x: auto !important;
        word-wrap:  break-word !important;
    }
    section[data-testid="stSidebar"] {
        max-width: 82vw !important;
    }
}
</style>
"""


def inject_theme() -> None:
    """Inject the global midnight-purple glassmorphic CSS theme."""
    st.markdown(THEME_CSS, unsafe_allow_html=True)
