"""
ui_components.py – Reusable Streamlit UI components for Interview Trainer AI.

All CSS lives in ui_theme.py + high-specificity global overrides here. This module handles:
- inject_global_css()       : injects ui_theme + universal rounded buttons, tabs & mobile layout
- render_sidebar()          : violet pill nav + status badge + st.logo()
- page_header()             : native h1 + st.caption (no emoji clip)
- section_title()           : sub-section heading
- section_subtitle()        : muted caption
- metric_card()             : equal-height glassmorphic KPI card
- badge()                   : coloured inline badge
- alert()                   : info/success/warning/error banners
- section_divider()         : gradient divider line
- ai_not_configured_banner(): warning banner when Orchestrate is unconfigured
- score_gauge()             : circular score gauge (no fixed height)
- ai_response_box()         : renders cleaned AI output via st.markdown
- timeline_item()           : activity feed entry
- empty_state()             : empty placeholder
"""

import os
import streamlit as st
from typing import Optional

from ui_theme import inject_theme
from utils import clean_ai_response

# ──────────────────────────────────────────────────────────────────────────────
# Logo path (resolved relative to this file so cwd doesn't matter)
# ──────────────────────────────────────────────────────────────────────────────
_HERE = os.path.dirname(os.path.abspath(__file__))
_LOGO_PATH = os.path.join(_HERE, "assets", "logo.svg")


# ──────────────────────────────────────────────────────────────────────────────
# Theme & global polished alignment injection (applies to ALL pages & sections)
# ──────────────────────────────────────────────────────────────────────────────

def inject_global_css() -> None:
    """Inject the midnight-purple glassmorphic theme + universal button, tab & mobile overrides."""
    inject_theme()
    st.markdown(
        """<style>
        /* ---- Global Container & Typography Alignment ---- */
        html, body, .stApp, [data-testid="stAppViewContainer"] {
            overflow-x: hidden !important;
        }
        html body .stApp .block-container {
            max-width: 1120px !important;
            margin: 0 auto !important;
            padding: 2.25rem 2rem 3rem !important;
        }
        html body .stApp [data-testid="stHorizontalBlock"] {
            align-items: stretch !important;
            gap: 1rem !important;
        }

        /* ---- Modern Glassmorphic Form & Auth Card (All Forms Across App) ---- */
        html body .stApp [data-testid="stForm"] {
            background: linear-gradient(160deg, rgba(28, 18, 52, 0.92), rgba(16, 10, 32, 0.96)) !important;
            border: 1px solid rgba(167, 139, 250, 0.26) !important;
            border-radius: 22px !important;
            padding: 1.85rem 1.85rem 1.65rem !important;
            box-shadow: 0 20px 50px rgba(6, 3, 18, 0.65), inset 0 1px 0 rgba(255, 255, 255, 0.07) !important;
            backdrop-filter: blur(18px) !important;
        }

        /* ---- Segmented Pill Tabs Across All Sections (Fixes Overlap & Sharp Edges) ---- */
        html body .stApp [data-baseweb="tab-list"] {
            display: flex !important;
            align-items: center !important;
            background: rgba(20, 13, 38, 0.92) !important;
            border: 1px solid rgba(167, 139, 250, 0.22) !important;
            border-radius: 14px !important;
            padding: 0.35rem !important;
            gap: 0.4rem !important;
            margin-bottom: 1.15rem !important;
            width: fit-content !important;
            max-width: 100% !important;
        }
        html body .stApp button[data-baseweb="tab"] {
            display: inline-flex !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 0.45rem !important;
            border-radius: 10px !important;
            padding: 0.55rem 1.15rem !important;
            margin: 0 !important;
            min-height: 2.4rem !important;
            font-weight: 600 !important;
            font-size: 0.88rem !important;
            line-height: 1.25 !important;
            letter-spacing: 0.01em !important;
            color: #A69BC4 !important;
            background: transparent !important;
            background-image: none !important;
            border: none !important;
            box-shadow: none !important;
            white-space: nowrap !important;
            transition: all 0.2s ease !important;
        }
        html body .stApp button[data-baseweb="tab"]::before,
        html body .stApp button[data-baseweb="tab"]::after {
            display: none !important;
            content: none !important;
        }
        html body .stApp button[data-baseweb="tab"]:hover {
            color: #F3F0FF !important;
            background: rgba(167, 139, 250, 0.14) !important;
        }
        html body .stApp button[data-baseweb="tab"][aria-selected="true"] {
            background: linear-gradient(135deg, #8B5CF6 0%, #6D28D9 100%) !important;
            color: #FFFFFF !important;
            box-shadow: 0 4px 14px rgba(124, 58, 237, 0.45) !important;
        }
        html body .stApp button[data-baseweb="tab"] p,
        html body .stApp button[data-baseweb="tab"] span {
            margin: 0 !important;
            padding: 0 !important;
            line-height: 1.25 !important;
            white-space: nowrap !important;
        }
        html body .stApp [data-baseweb="tab-highlight"],
        html body .stApp [data-baseweb="tab-border"] {
            display: none !important;
        }

        /* ---- Rounded Inputs, Textareas & Selectboxes Across All Sections ---- */
        html body .stApp [data-baseweb="input"],
        html body .stApp [data-baseweb="base-input"],
        html body .stApp [data-baseweb="textarea"],
        html body .stApp [data-baseweb="select"] > div {
            background-color: rgba(15, 10, 30, 0.88) !important;
            border: 1px solid rgba(167, 139, 250, 0.24) !important;
            border-radius: 12px !important;
            transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
        }
        html body .stApp [data-baseweb="input"]:focus-within,
        html body .stApp [data-baseweb="base-input"]:focus-within,
        html body .stApp [data-baseweb="textarea"]:focus-within,
        html body .stApp [data-baseweb="select"] > div:focus-within {
            border-color: #8B5CF6 !important;
            box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.22) !important;
        }
        html body .stApp .stTextInput label,
        html body .stApp .stTextArea label,
        html body .stApp .stSelectbox label,
        html body .stApp .stNumberInput label {
            font-size: 0.78rem !important;
            font-weight: 600 !important;
            letter-spacing: 0.04em !important;
            color: #C4B5FD !important;
            margin-bottom: 0.3rem !important;
        }

        /* ---- Universal Rounded Buttons Across ALL Pages, Forms & Sections ---- */
        html body .stApp .stButton > button,
        html body .stApp .stDownloadButton > button,
        html body .stApp [data-testid="stFormSubmitButton"] > button,
        html body .stApp [data-testid="baseButton-primary"],
        html body .stApp [data-testid="baseButton-secondary"] {
            display: inline-flex !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 0.45rem !important;
            border-radius: 14px !important;
            font-weight: 600 !important;
            font-size: 0.9rem !important;
            line-height: 1.25 !important;
            letter-spacing: 0.01em !important;
            padding: 0.62rem 1.3rem !important;
            min-height: 2.7rem !important;
            transition: transform 0.15s ease, box-shadow 0.2s ease, background 0.2s ease, border-color 0.2s ease !important;
        }
        html body .stApp .stButton > button[kind="primary"],
        html body .stApp [data-testid="stFormSubmitButton"] > button,
        html body .stApp [data-testid="baseButton-primary"] {
            background: linear-gradient(135deg, #8B5CF6 0%, #6D28D9 100%) !important;
            border: 1px solid rgba(196, 181, 253, 0.32) !important;
            color: #FFFFFF !important;
            box-shadow: 0 6px 20px rgba(109, 40, 217, 0.38) !important;
        }
        html body .stApp .stButton > button[kind="primary"]:hover,
        html body .stApp [data-testid="stFormSubmitButton"] > button:hover,
        html body .stApp [data-testid="baseButton-primary"]:hover {
            transform: translateY(-1px) !important;
            box-shadow: 0 10px 26px rgba(124, 58, 237, 0.52) !important;
        }
        html body .stApp .stButton > button[kind="secondary"],
        html body .stApp .stDownloadButton > button,
        html body .stApp [data-testid="baseButton-secondary"] {
            background: rgba(28, 19, 52, 0.85) !important;
            border: 1px solid rgba(167, 139, 250, 0.26) !important;
            color: #E9D5FF !important;
        }
        html body .stApp .stButton > button[kind="secondary"]:hover,
        html body .stApp .stDownloadButton > button:hover,
        html body .stApp [data-testid="baseButton-secondary"]:hover {
            border-color: rgba(167, 139, 250, 0.55) !important;
            background: rgba(44, 30, 80, 0.92) !important;
        }

        /* ---- Sidebar Navigation Pill Alignment ---- */
        html body .stApp [data-testid="stSidebar"] .stButton > button {
            justify-content: flex-start !important;
            border-radius: 12px !important;
            padding: 0.55rem 0.9rem !important;
            min-height: 2.5rem !important;
            margin-bottom: 0.15rem !important;
        }

        /* ---- Expanders, Borders & AI Response Containers ---- */
        html body .stApp [data-testid="stExpander"] {
            background: rgba(22, 14, 42, 0.78) !important;
            border: 1px solid rgba(167, 139, 250, 0.22) !important;
            border-radius: 16px !important;
            overflow: hidden !important;
        }
        html body .stApp [data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 18px !important;
            border-color: rgba(167, 139, 250, 0.22) !important;
        }
        html body .stApp .it-ai-response {
            border-radius: 14px !important;
            padding: 1.15rem 1.25rem !important;
        }

        /* ---- Mobile & Tablet Responsive Alignment (All Pages) ---- */
        @media (max-width: 768px) {
            html body .stApp .block-container {
                padding: 2.75rem 0.9rem 2rem !important;
                max-width: 100% !important;
            }
            html body .stApp [data-testid="stForm"] {
                padding: 1.25rem 1rem 1.15rem !important;
                border-radius: 18px !important;
            }
            html body .stApp h1 {
                font-size: 1.35rem !important;
                line-height: 1.25 !important;
                word-wrap: break-word !important;
            }
            html body .stApp h2,
            html body .stApp h3 {
                font-size: 1.08rem !important;
            }
            html body .stApp [data-testid="stHorizontalBlock"] {
                flex-direction: column !important;
                gap: 0.7rem !important;
            }
            html body .stApp [data-testid="column"] {
                width: 100% !important;
                flex: 1 1 100% !important;
                min-width: 100% !important;
            }
            html body .stApp [data-baseweb="tab-list"] {
                width: 100% !important;
                overflow-x: auto !important;
                flex-wrap: nowrap !important;
                -webkit-overflow-scrolling: touch !important;
                scrollbar-width: none !important;
            }
            html body .stApp [data-baseweb="tab-list"]::-webkit-scrollbar {
                display: none !important;
            }
            html body .stApp button[data-baseweb="tab"] {
                flex: 1 0 auto !important;
                padding: 0.5rem 0.85rem !important;
                font-size: 0.82rem !important;
            }
            html body .stApp .stButton > button,
            html body .stApp .stDownloadButton > button,
            html body .stApp [data-testid="stFormSubmitButton"] > button {
                width: 100% !important;
            }
            html body .stApp .it-ai-response,
            html body .stApp pre,
            html body .stApp code {
                max-width: 100% !important;
                overflow-x: auto !important;
                word-wrap: break-word !important;
            }
            html body .stApp section[data-testid="stSidebar"] {
                max-width: 82vw !important;
            }
        }
        </style>""",
        unsafe_allow_html=True,
    )


# ──────────────────────────────────────────────────────────────────────────────
# Sidebar navigation
# ──────────────────────────────────────────────────────────────────────────────

PAGES = [
    ("🏠", "Dashboard"),
    ("💼", "Technical Interview"),
    ("🗺️", "Career Roadmap"),
    ("🧠", "Aptitude Training"),
    ("📊", "Interview Evaluation"),
    ("📝", "Resume Builder"),
    ("🔍", "Resume Analyzer"),
    ("📈", "Performance History"),
]


def render_sidebar(current_page: str) -> str:
    """
    Render violet-pill sidebar navigation with logo, status badge, and user card.
    Returns the name of the page the user selected.
    """
    # st.logo() must be called outside the sidebar context manager
    if os.path.isfile(_LOGO_PATH):
        st.logo(_LOGO_PATH, size="large")

    with st.sidebar:
        # Fallback brand when SVG unavailable
        if not os.path.isfile(_LOGO_PATH):
            st.markdown(
                "<div style='text-align:center; padding:0.75rem 0 0.5rem;'>"
                "<span style='font-size:1.4rem; font-weight:800; color:#C4B5FD;'>🎯 Interview Trainer AI</span>"
                "</div>",
                unsafe_allow_html=True,
            )

        st.markdown(
            "<hr style='border:none; border-top:1px solid rgba(167,139,250,0.14); margin:0.5rem 0;'>",
            unsafe_allow_html=True,
        )

        selected = current_page
        for icon, label in PAGES:
            is_active = label == current_page
            key = f"nav_{label.replace(' ', '_')}"
            # Wrap in a div to apply pill CSS via class
            nav_class = "it-nav-active" if is_active else "it-nav-inactive"
            st.markdown(f'<div class="{nav_class}">', unsafe_allow_html=True)
            if st.button(
                f"{icon}  {label}",
                key=key,
                use_container_width=True,
                type="primary" if is_active else "secondary",
            ):
                selected = label
                st.session_state.current_page = selected
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown(
            "<hr style='border:none; border-top:1px solid rgba(167,139,250,0.14); margin:0.5rem 0;'>",
            unsafe_allow_html=True,
        )

        # watsonx Orchestrate status badge
        from watsonx_client import is_configured as wxc_configured
        if wxc_configured():
            dot_color, label_text = "#10B981", "watsonx Orchestrate • Live"
        else:
            dot_color, label_text = "#F59E0B", "watsonx Orchestrate • Not Connected"

        st.markdown(
            f'<div class="it-status-badge">'
            f'<div class="it-status-dot" style="background:{dot_color}; box-shadow:0 0 6px {dot_color};"></div>'
            f'{label_text}'
            f'</div>',
            unsafe_allow_html=True,
        )

        # User card + sign-out
        if st.session_state.get("user"):
            user = st.session_state.user
            st.markdown(
                f'<div style="padding:0.65rem 0.75rem; background:rgba(22,14,42,0.70); '
                f'border:1px solid rgba(167,139,250,0.18); border-radius:12px; margin-bottom:0.5rem;">'
                f'<div style="font-size:0.8rem; color:#C4B5FD; font-weight:600;">👤 {user.get("full_name", "User")}</div>'
                f'<div style="font-size:0.68rem; color:#5C5478; margin-top:2px; word-break:break-all;">{user.get("email", "")}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
            if st.button("🚪  Sign Out", use_container_width=True, type="secondary", key="sidebar_signout"):
                st.session_state.authenticated = False
                st.session_state.user = None
                st.session_state.current_page = "Dashboard"
                st.rerun()

    return selected


# ──────────────────────────────────────────────────────────────────────────────
# Page header — native widgets; NO -webkit-background-clip so emojis show color
# ──────────────────────────────────────────────────────────────────────────────

def page_header(title: str, subtitle: str = "", icon: str = "") -> None:
    full_title = f"{icon} {title}" if icon else title
    # Plain color heading — emoji colors render natively
    st.markdown(
        f"<h1 style='font-size:1.75rem; font-weight:800; color:#F3F0FF; margin-bottom:0.15rem;'>{full_title}</h1>",
        unsafe_allow_html=True,
    )
    if subtitle:
        st.caption(subtitle)
    st.markdown(
        "<hr style='border:none; border-top:1px solid rgba(167,139,250,0.18); margin:0.45rem 0 1.2rem;'>",
        unsafe_allow_html=True,
    )


def section_title(text: str) -> None:
    """Sub-section heading rendered as native markdown."""
    st.markdown(
        f"<p style='font-size:1.0rem; font-weight:700; color:#E9D5FF; margin:0.65rem 0 0.35rem;'>{text}</p>",
        unsafe_allow_html=True,
    )


def section_subtitle(text: str) -> None:
    st.caption(text)


# ──────────────────────────────────────────────────────────────────────────────
# Metric card
# ──────────────────────────────────────────────────────────────────────────────

def metric_card(label: str, value: str, delta: Optional[str] = None, icon: str = "") -> None:
    delta_html = ""
    if delta:
        colour = "#10B981" if not delta.startswith("-") else "#EF4444"
        delta_html = f'<div style="font-size:0.72rem; color:{colour}; margin-top:4px; font-weight:600;">{delta}</div>'
    st.markdown(
        f'<div style="height:100%; display:flex; flex-direction:column; align-items:center; justify-content:center; '
        f'background:linear-gradient(160deg, rgba(28,18,52,0.86), rgba(18,11,36,0.92)); '
        f'border:1px solid rgba(167,139,250,0.22); border-radius:18px; padding:1.15rem 1rem; text-align:center; '
        f'box-shadow:0 10px 30px rgba(10,5,24,0.45);">'
        f'<div style="font-size:1.5rem; margin-bottom:0.35rem;">{icon}</div>'
        f'<div style="font-size:1.75rem; font-weight:800; color:#A78BFA; line-height:1.15; margin-bottom:0.2rem;">{value}</div>'
        f'<div style="font-size:0.72rem; color:#9D92BD; font-weight:600; text-transform:uppercase; letter-spacing:0.06em;">{label}</div>'
        f'{delta_html}'
        f'</div>',
        unsafe_allow_html=True,
    )


# ──────────────────────────────────────────────────────────────────────────────
# Badge, alert, divider
# ──────────────────────────────────────────────────────────────────────────────

def badge(text: str, colour: str = "violet") -> str:
    """Return HTML badge string. colour: violet | blue | green | orange | red | cyan"""
    return f'<span class="it-badge it-badge-{colour}">{text}</span>'


def alert(message: str, kind: str = "info") -> None:
    """Styled alert. kind: info | success | warning | error. Never renders if message is empty."""
    if not message:
        return
    cfg = {
        "info":    ("#4338CA", "rgba(67,56,202,0.15)", "#A5B4FC", "ℹ️"),
        "success": ("#059669", "rgba(5,150,105,0.15)",  "#6EE7B7", "✅"),
        "warning": ("#D97706", "rgba(217,119,6,0.15)",  "#FCD34D", "⚠️"),
        "error":   ("#DC2626", "rgba(220,38,38,0.15)",  "#FCA5A5", "❌"),
    }
    bc, bg, tc, emoji = cfg.get(kind, cfg["info"])
    st.markdown(
        f'<div style="background:{bg}; border:1px solid {bc}; border-left:4px solid {bc}; '
        f'border-radius:12px; padding:0.75rem 1rem; color:{tc}; '
        f'font-size:0.875rem; margin-bottom:0.65rem;">'
        f'{emoji}&nbsp; {message}'
        f'</div>',
        unsafe_allow_html=True,
    )


def section_divider(title: str = "") -> None:
    if title:
        st.markdown(
            f'<div style="display:flex; align-items:center; gap:10px; margin:1.25rem 0 0.7rem;">'
            f'<div style="flex:1; height:1px; background:linear-gradient(90deg,transparent,rgba(167,139,250,0.28),transparent);"></div>'
            f'<div style="font-size:0.68rem; color:#7C729C; font-weight:700; text-transform:uppercase; letter-spacing:0.1em; white-space:nowrap;">{title}</div>'
            f'<div style="flex:1; height:1px; background:linear-gradient(90deg,rgba(167,139,250,0.28),transparent);"></div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown('<hr class="it-divider">', unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# AI not configured banner
# ──────────────────────────────────────────────────────────────────────────────

def ai_not_configured_banner() -> None:
    st.markdown(
        '<div style="background:rgba(217,119,6,0.12); border:1px solid rgba(245,158,11,0.30); '
        'border-left:4px solid #F59E0B; border-radius:14px; '
        'padding:0.95rem 1.15rem; margin-bottom:0.85rem;">'
        '<div style="font-size:0.9rem; font-weight:700; color:#FCD34D; margin-bottom:0.35rem;">'
        '⚠️ IBM watsonx Orchestrate Not Configured'
        '</div>'
        '<div style="font-size:0.82rem; color:#FBB724; line-height:1.6;">'
        'Set <code style="background:rgba(0,0,0,0.3); padding:1px 5px; border-radius:3px;">WATSONX_ORCHESTRATE_API_KEY</code>, '
        '<code style="background:rgba(0,0,0,0.3); padding:1px 5px; border-radius:3px;">IBM_CLOUD_API_KEY</code>, and '
        '<code style="background:rgba(0,0,0,0.3); padding:1px 5px; border-radius:3px;">IBM_CLOUD_PROJECT_ID</code> '
        'in your <code>.env</code> file. See <strong>README.md</strong>.'
        '</div>'
        '</div>',
        unsafe_allow_html=True,
    )


# ──────────────────────────────────────────────────────────────────────────────
# Score gauge — no fixed outer height
# ──────────────────────────────────────────────────────────────────────────────

def score_gauge(score: float, label: str = "Score") -> None:
    """Circular conic-gradient score gauge. Content-hugging — no fixed height."""
    color = "#10B981" if score >= 70 else "#F59E0B" if score >= 40 else "#EF4444"
    pct = score / 100
    st.markdown(
        f'<div class="it-gauge-wrap" style="text-align:center; padding:0.5rem 0;">'
        f'<div style="width:110px; height:110px; border-radius:50%; '
        f'background:conic-gradient({color} 0% {pct*100:.0f}%, rgba(255,255,255,0.07) {pct*100:.0f}%); '
        f'display:flex; align-items:center; justify-content:center; '
        f'margin:0 auto; box-shadow:0 0 28px {color}44;">'
        f'<div style="width:84px; height:84px; border-radius:50%; background:#0E091C; '
        f'display:flex; flex-direction:column; align-items:center; justify-content:center;">'
        f'<div style="font-size:1.35rem; font-weight:800; color:{color};">{score:.0f}%</div>'
        f'</div>'
        f'</div>'
        f'<div class="it-gauge-label" style="margin-top:0.5rem;">{label}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


# ──────────────────────────────────────────────────────────────────────────────
# AI response box — native st.markdown, no fixed height
# ──────────────────────────────────────────────────────────────────────────────

def ai_response_box(text: str) -> None:
    """
    Render cleaned AI output with st.markdown().

    The .it-ai-response wrapper provides left-border styling.
    Content determines height — no fixed dimensions.
    """
    if not text:
        return
    cleaned = clean_ai_response(text)
    st.markdown('<div class="it-ai-response">', unsafe_allow_html=True)
    st.markdown(cleaned)
    st.markdown("</div>", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# Timeline item
# ──────────────────────────────────────────────────────────────────────────────

def timeline_item(title: str, timestamp: str, icon: str = "📌") -> None:
    st.markdown(
        f'<div class="it-timeline-item">'
        f'<div class="it-timeline-dot"></div>'
        f'<div>'
        f'<div class="it-timeline-title">{icon} {title}</div>'
        f'<div class="it-timeline-time">{timestamp}</div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


# ──────────────────────────────────────────────────────────────────────────────
# Empty state
# ──────────────────────────────────────────────────────────────────────────────

def empty_state(icon: str, title: str, description: str) -> None:
    st.markdown(
        f'<div style="background:rgba(22,14,42,0.55); border:1px dashed rgba(167,139,250,0.22); '
        f'border-radius:18px; text-align:center; padding:2.5rem 1.25rem; margin:0.5rem 0;">'
        f'<div style="font-size:2.5rem; margin-bottom:0.65rem;">{icon}</div>'
        f'<div style="font-size:0.98rem; font-weight:700; color:#C4B5FD; margin-bottom:0.35rem;">{title}</div>'
        f'<div style="font-size:0.82rem; color:#7C729C; max-width:420px; margin:0 auto;">{description}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
