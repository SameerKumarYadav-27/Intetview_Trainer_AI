"""
ui_components.py – Reusable Streamlit UI components for Interview Trainer AI.

All CSS lives in ui_theme.py. This module handles:
- inject_global_css()       : injects ui_theme
- render_sidebar()          : clean violet pill nav + status badge + spaced user card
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
- empty_state()             : clean borderless empty placeholder
"""

import os
import streamlit as st
from typing import Optional

from ui_theme import inject_theme
from utils import clean_ai_response

_HERE = os.path.dirname(os.path.abspath(__file__))
_LOGO_PATH = os.path.join(_HERE, "assets", "logo.svg")


def inject_global_css() -> None:
    """Inject the midnight-purple glassmorphic theme + responsive layout."""
    inject_theme()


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
    if os.path.isfile(_LOGO_PATH):
        st.logo(_LOGO_PATH, size="large")

    with st.sidebar:
        if not os.path.isfile(_LOGO_PATH):
            st.markdown(
                "<div style='text-align:center; padding:0.75rem 0 0.5rem;'>"
                "<span style='font-size:1.4rem; font-weight:800; color:#C4B5FD;'>🎯 Interview Trainer AI</span>"
                "</div>",
                unsafe_allow_html=True,
            )

        st.markdown(
            "<hr style='border:none; border-top:1px solid rgba(167,139,250,0.14); margin:0.4rem 0 0.6rem;'>",
            unsafe_allow_html=True,
        )

        selected = current_page
        for icon, label in PAGES:
            is_active = label == current_page
            key = f"nav_{label.replace(' ', '_')}"
            if st.button(
                f"{icon}  {label}",
                key=key,
                use_container_width=True,
                type="primary" if is_active else "secondary",
            ):
                selected = label
                st.session_state.current_page = selected
                st.rerun()

        st.markdown(
            "<hr style='border:none; border-top:1px solid rgba(167,139,250,0.14); margin:0.65rem 0;'>",
            unsafe_allow_html=True,
        )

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

        if st.session_state.get("user"):
            user = st.session_state.user
            st.markdown(
                f'<div style="padding:0.75rem 0.85rem; background:rgba(22,14,42,0.78); '
                f'border:1px solid rgba(167,139,250,0.20); border-radius:12px; margin:0.25rem 0 0.75rem 0;">'
                f'<div style="font-size:0.82rem; color:#C4B5FD; font-weight:600;">👤 {user.get("full_name", "User")}</div>'
                f'<div style="font-size:0.70rem; color:#7C729C; margin-top:3px; word-break:break-all;">{user.get("email", "")}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
            if st.button("🚪  Sign Out", use_container_width=True, type="secondary", key="sidebar_signout"):
                st.session_state.authenticated = False
                st.session_state.user = None
                st.session_state.current_page = "Dashboard"
                st.rerun()

    return selected


def page_header(title: str, subtitle: str = "", icon: str = "") -> None:
    full_title = f"{icon} {title}" if icon else title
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
        f'{emoji}  {message}'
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


def empty_state(icon: str, title: str, description: str) -> None:
    st.markdown(
        f'<div style="text-align:center; padding:2.25rem 1rem;">'
        f'<div style="font-size:2.4rem; margin-bottom:0.6rem;">{icon}</div>'
        f'<div style="font-size:0.96rem; font-weight:700; color:#C4B5FD; margin-bottom:0.35rem;">{title}</div>'
        f'<div style="font-size:0.82rem; color:#7C729C; max-width:420px; margin:0 auto;">{description}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
