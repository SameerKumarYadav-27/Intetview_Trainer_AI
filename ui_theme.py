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
   HIDE DEFAULT NAV & PREVENT HORIZONTAL OVERFLOW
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

.stMain .block-container {
    max-width: 1120px !important;
    margin: 0 auto !important;
    padding: 2.25rem 2rem 3rem !important;
}

.stMain [data-testid="stHorizontalBlock"] {
    align-items: stretch !important;
    gap: 1rem !important;
}

/* ═══════════════════════════════════════════════════════
   SIDEBAR BASE
═══════════════════════════════════════════════════════ */
[data-testid="stSidebar"] {
    background: var(--bg-sidebar) !important;
    border-right: 1px solid var(--border-sidebar) !important;
}
[data-testid="stSidebar"] .stMarkdown,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span { color: #B8AFD4 !important; }
[data-testid="stSidebar"] hr { border-color: rgba(167,139,250,0.14); }

/* ═══════════════════════════════════════════════════════
   SIDEBAR NAVIGATION BUTTONS & BOTTOM CARD SPACING
═══════════════════════════════════════════════════════ */
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.45rem !important;
}

[data-testid="stSidebar"] .stButton > button {
    width:           100% !important;
    display:         flex !important;
    align-items:     center !important;
    justify-content: flex-start !important;
    text-align:      left !important;
    gap:             0.55rem !important;
    padding:         0.58rem 0.95rem !important;
    min-height:      2.5rem !important;
    border-radius:   12px !important;
    font-size:       0.88rem !important;
    font-weight:     600 !important;
    transition:      all 0.18s ease !important;
}

[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #7C3AED 0%, #6D28D9 100%) !important;
    color:      #FFFFFF !important;
    border:     1px solid rgba(196, 181, 253, 0.35) !important;
    box-shadow: 0 4px 14px rgba(124, 58, 237, 0.40) !important;
}

[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
    background: transparent !important;
    color:      #B8AFD4 !important;
    border:     1px solid transparent !important;
    box-shadow: none !important;
}

[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
    background: rgba(124, 58, 237, 0.16) !important;
    color:      #F3F0FF !important;
    border:     1px solid rgba(167, 139, 250, 0.24) !important;
}

[data-testid="stSidebar"] .stButton:last-of-type > button {
    justify-content: center !important;
    text-align:      center !important;
    background:      rgba(28, 19, 52, 0.85) !important;
    border:          1px solid rgba(167, 139, 250, 0.26) !important;
    color:           #E9D5FF !important;
}

[data-testid="stSidebar"] .stButton:last-of-type > button:hover {
    background:   rgba(239, 68, 68, 0.16) !important;
    border-color: rgba(239, 68, 68, 0.45) !important;
    color:        #FCA5A5 !important;
}

/* ═══════════════════════════════════════════════════════
   GLASSMORPHIC CARDS & FORMS — single clean border
═══════════════════════════════════════════════════════ */
.stMain [data-testid="stVerticalBlockBorderWrapper"] {
    background:      var(--bg-card) !important;
    border:          1px solid var(--border-card) !important;
    border-radius:   var(--radius-card) !important;
    box-shadow:      var(--shadow-card) !important;
    backdrop-filter: blur(14px);
}

.stMain [data-testid="stForm"] {
    background:      linear-gradient(160deg, rgba(28, 18, 52, 0.92), rgba(16, 10, 32, 0.96)) !important;
    border:          1px solid rgba(167, 139, 250, 0.26) !important;
    border-radius:   22px !important;
    padding:         1.85rem 1.85rem 1.65rem !important;
    box-shadow:      0 20px 50px rgba(6, 3, 18, 0.65) !important;
    backdrop-filter: blur(18px);
}

/* ═══════════════════════════════════════════════════════
   UNIFIED ROUNDED BUTTONS (MAIN CONTENT ONLY)
═══════════════════════════════════════════════════════ */
.stMain .stButton > button,
.stMain .stDownloadButton > button,
.stMain [data-testid="stFormSubmitButton"] > button {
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
    min-height:      2.7rem !important;
    transition:      all 0.2s ease !important;
    box-shadow:      0 4px 16px rgba(124, 58, 237, 0.34) !important;
}

.stMain .stButton > button:hover,
.stMain .stDownloadButton > button:hover,
.stMain [data-testid="stFormSubmitButton"] > button:hover {
    box-shadow: 0 8px 24px rgba(124, 58, 237, 0.55) !important;
    transform:  translateY(-1px) !important;
}

.stMain .stButton > button[kind="secondary"],
.stMain .stDownloadButton > button {
    background:    rgba(28, 19, 52, 0.85) !important;
    border:        1px solid rgba(167, 139, 250, 0.28) !important;
    color:         #E9D5FF !important;
    box-shadow:    none !important;
}

.stMain .stButton > button[kind="secondary"]:hover,
.stMain .stDownloadButton > button:hover {
    background:   rgba(124, 58, 237, 0.20) !important;
    border-color: rgba(167, 139, 250, 0.55) !important;
    color:        #FFFFFF !important;
    box-shadow:   none !important;
}

/* ═══════════════════════════════════════════════════════
   INPUTS / SELECTBOX / TEXTAREA
═══════════════════════════════════════════════════════ */
.stMain .stTextInput input,
.stMain .stTextArea textarea,
.stMain .stNumberInput input,
.stMain div[data-baseweb="input"],
.stMain div[data-baseweb="base-input"],
.stMain div[data-baseweb="select"] > div {
    background:    var(--bg-input) !important;
    border:        1px solid var(--border-input) !important;
    border-radius: 12px !important;
    color:         var(--text-primary) !important;
}
.stMain .stTextInput input:focus,
.stMain .stTextArea textarea:focus,
.stMain div[data-baseweb="input"]:focus-within,
.stMain div[data-baseweb="base-input"]:focus-within {
    border-color: var(--violet) !important;
    box-shadow:   0 0 0 3px rgba(124, 58, 237, 0.26) !important;
    outline:      none !important;
}

/* ═══════════════════════════════════════════════════════
   LABELS
═══════════════════════════════════════════════════════ */
.stMain label, .stMain .stLabel {
    color:          var(--text-muted) !important;
    font-size:      0.78rem !important;
    font-weight:    600 !important;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

/* ═══════════════════════════════════════════════════════
   HEADINGS — full-color emojis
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
   SEGMENTED PILL TABS
═══════════════════════════════════════════════════════ */
.stMain [data-baseweb="tab-list"] {
    display:       inline-flex !important;
    flex-wrap:     nowrap !important;
    align-items:   center !important;
    background:    rgba(20, 13, 38, 0.90) !important;
    border:        1px solid rgba(167, 139, 250, 0.22) !important;
    border-radius: 14px !important;
    padding:       4px !important;
    gap:           4px !important;
    margin-bottom: 1.1rem !important;
    max-width:     100% !important;
}

.stMain button[data-baseweb="tab"] {
    display:         inline-flex !important;
    align-items:     center !important;
    justify-content: center !important;
    gap:             0.4rem !important;
    color:           #A79EC2 !important;
    background:      transparent !important;
    border:          none !important;
    border-radius:   10px !important;
    padding:         0.5rem 1.1rem !important;
    margin:          0 !important;
    min-height:      2.35rem !important;
    font-weight:     600 !important;
    font-size:       0.86rem !important;
    line-height:     1.3 !important;
    white-space:     nowrap !important;
    box-shadow:      none !important;
    transform:       none !important;
    transition:      all 0.2s ease !important;
}

.stMain button[data-baseweb="tab"] p,
.stMain button[data-baseweb="tab"] span {
    margin:      0 !important;
    padding:     0 !important;
    line-height: 1.3 !important;
    white-space: nowrap !important;
}

.stMain button[data-baseweb="tab"]:hover {
    color:      #F3F0FF !important;
    background: rgba(167, 139, 250, 0.14) !important;
}

.stMain button[data-baseweb="tab"][aria-selected="true"] {
    background: linear-gradient(135deg, #7C3AED 0%, #6366F1 100%) !important;
    color:      #FFFFFF !important;
    box-shadow: 0 3px 12px rgba(124, 58, 237, 0.42) !important;
}

.stMain [data-baseweb="tab-highlight"],
.stMain [data-baseweb="tab-border"] {
    display: none !important;
}

/* ═══════════════════════════════════════════════════════
   FILE UPLOADER — single clean dropzone
═══════════════════════════════════════════════════════ */
[data-testid="stFileUploader"] {
    border:     none !important;
    background: transparent !important;
    padding:    0 !important;
}
[data-testid="stFileUploaderDropzone"] {
    background:    rgba(15, 10, 30, 0.72) !important;
    border:        1.5px dashed rgba(167, 139, 250, 0.35) !important;
    border-radius: 14px !important;
    padding:       1.15rem 1.25rem !important;
    transition:    border-color 0.2s ease, background 0.2s ease !important;
}
[data-testid="stFileUploaderDropzone"]:hover {
    border-color: #8B5CF6 !important;
    background:   rgba(124, 58, 237, 0.08) !important;
}
[data-testid="stFileUploaderDropzone"] button {
    border-radius: 10px !important;
    padding:       0.45rem 1rem !important;
    min-height:    2.25rem !important;
    font-size:     0.85rem !important;
}

/* ═══════════════════════════════════════════════════════
   METRIC CARDS, EXPANDER & PROGRESS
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

[data-testid="stExpander"],
.streamlit-expanderHeader {
    background:    rgba(22, 14, 42, 0.75) !important;
    border:        1px solid var(--border-card) !important;
    border-radius: 14px !important;
    color:         var(--text-primary) !important;
}

.stProgress > div > div {
    background:    linear-gradient(90deg, #7C3AED, #EC4899) !important;
    border-radius: 6px;
}

/* ═══════════════════════════════════════════════════════
   MARKDOWN TABLES
═══════════════════════════════════════════════════════ */
[data-testid="stMarkdownContainer"] { overflow-x: auto; }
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
   AI RESPONSE, BADGES & STATUS BADGE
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

.it-status-badge {
    display:       flex;
    align-items:   center;
    gap:           8px;
    padding:       0.5rem 0.9rem;
    border-radius: 12px;
    background:    rgba(124, 58, 237, 0.15);
    border:        1px solid rgba(167, 139, 250, 0.25);
    font-size:     0.74rem;
    font-weight:   600;
    color:         #C4B5FD;
    margin:        0.25rem 0 0.55rem 0;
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
   TIMELINE, SCROLLBAR, DIVIDER & GAUGE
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

::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: #0B0714; }
::-webkit-scrollbar-thumb { background: #7C3AED; border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: #9333EA; }

.it-divider {
    height:     1px;
    background: linear-gradient(90deg, transparent, rgba(167,139,250,0.25), transparent);
    margin:     1rem 0;
    border:     none;
}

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
   CLICKABLE EXPANDERS
═══════════════════════════════════════════════════════ */
[data-testid="stExpander"]::before,
[data-testid="stExpander"]::after,
[data-testid="stVerticalBlockBorderWrapper"]::before,
[data-testid="stVerticalBlockBorderWrapper"]::after { pointer-events: none !important; }
[data-testid="stExpander"] summary { pointer-events: auto !important; cursor: pointer !important; position: relative; z-index: 2; }
[data-testid="stExpanderDetails"] { max-height: none !important; overflow: visible !important; }

/* ═══════════════════════════════════════════════════════
   MOBILE & TABLET RESPONSIVE LAYOUT
═══════════════════════════════════════════════════════ */
@media (max-width: 768px) {
    .stMain .block-container {
        padding:   2.75rem 0.9rem 2rem !important;
        max-width: 100% !important;
    }
    .stMain [data-testid="stForm"] {
        padding:       1.25rem 1rem 1.15rem !important;
        border-radius: 18px !important;
    }
    h1 {
        font-size:   1.35rem !important;
        line-height: 1.25 !important;
        word-wrap:   break-word !important;
    }
    h2, h3 { font-size: 1.08rem !important; }
    .stMain [data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
        gap:            0.7rem !important;
    }
    .stMain [data-testid="column"] {
        width:     100% !important;
        flex:      1 1 100% !important;
        min-width: 100% !important;
    }
    .stMain [data-baseweb="tab-list"] {
        display:                    flex !important;
        width:                      100% !important;
        overflow-x:                 auto !important;
        flex-wrap:                  nowrap !important;
        -webkit-overflow-scrolling: touch !important;
        scrollbar-width:            none !important;
    }
    .stMain [data-baseweb="tab-list"]::-webkit-scrollbar { display: none !important; }
    .stMain button[data-baseweb="tab"] {
        flex:      1 0 auto !important;
        padding:   0.5rem 0.85rem !important;
        font-size: 0.82rem !important;
    }
    .stMain .stButton > button,
    .stMain .stDownloadButton > button,
    .stMain [data-testid="stFormSubmitButton"] > button {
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
