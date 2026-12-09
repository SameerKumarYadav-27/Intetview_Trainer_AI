"""
pages/auth.py – Login and Sign-Up page for Interview Trainer AI.

Security notes:
- Passwords are hashed with SHA-256 + per-user salt before storage.
- This is a local SQLite authentication system suitable for development
  and small-scale deployments. For production, consider a managed
  identity provider (e.g. IBM App ID, Auth0, Cognito).
- Session state is used to track authenticated users within the browser
  session only; it does not persist across server restarts.
"""

import re
from pathlib import Path

import streamlit as st

import database as db
from ui_components import inject_global_css, alert, section_divider

# Resolve logo path relative to this file — works from any working directory
_LOGO_PATH = Path(__file__).resolve().parent.parent / "assets" / "logo.svg"

# Inline violet SVG emblem used as fallback when logo.svg cannot be loaded
_FALLBACK_LOGO_SVG = """
<div style="display:flex;justify-content:center;margin-bottom:0.5rem;">
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 60" width="64" height="64">
    <defs>
      <radialGradient id="ag" cx="50%" cy="50%" r="50%">
        <stop offset="0%" style="stop-color:#7C3AED;stop-opacity:0.45"/>
        <stop offset="100%" style="stop-color:#7C3AED;stop-opacity:0"/>
      </radialGradient>
      <linearGradient id="cg" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style="stop-color:#7C3AED"/>
        <stop offset="100%" style="stop-color:#9333EA"/>
      </linearGradient>
    </defs>
    <circle cx="30" cy="30" r="28" fill="url(#ag)"/>
    <circle cx="30" cy="30" r="22" fill="url(#cg)" opacity="0.95"/>
    <circle cx="30" cy="30" r="14" fill="none" stroke="rgba(255,255,255,0.22)" stroke-width="1.2"/>
    <circle cx="30" cy="30" r="8"  fill="none" stroke="rgba(255,255,255,0.40)" stroke-width="1.2"/>
    <circle cx="30" cy="30" r="3"  fill="#fff" opacity="0.9"/>
    <line x1="30" y1="8"  x2="30" y2="14" stroke="#C4B5FD" stroke-width="1.8" stroke-linecap="round"/>
    <line x1="30" y1="46" x2="30" y2="52" stroke="#C4B5FD" stroke-width="1.8" stroke-linecap="round"/>
    <line x1="8"  y1="30" x2="14" y2="30" stroke="#C4B5FD" stroke-width="1.8" stroke-linecap="round"/>
    <line x1="46" y1="30" x2="52" y2="30" stroke="#C4B5FD" stroke-width="1.8" stroke-linecap="round"/>
  </svg>
</div>
"""


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

_EMAIL_RE = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")


def _valid_email(email: str) -> bool:
    return bool(_EMAIL_RE.match(email.strip()))


def _valid_password(password: str) -> tuple[bool, str]:
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if not any(c.isupper() for c in password):
        return False, "Password must contain at least one uppercase letter."
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one digit."
    return True, ""


# ---------------------------------------------------------------------------
# Auth page renderer
# ---------------------------------------------------------------------------

def _render_auth_logo() -> None:
    """
    Display the brand logo centred above the sign-in heading.
    Tries st.image() with the resolved SVG path; falls back to the
    inline violet SVG emblem if the file is missing or unreadable.
    """
    try:
        if _LOGO_PATH.is_file():
            # Centre via columns trick
            _, img_col, _ = st.columns([1, 1, 1])
            with img_col:
                st.image(str(_LOGO_PATH), use_container_width=True)
            return
    except Exception:
        pass
    # Fallback: inline SVG
    st.markdown(_FALLBACK_LOGO_SVG, unsafe_allow_html=True)


def render_auth_page() -> None:
    inject_global_css()

    # Brand header with logo
    _render_auth_logo()
    st.markdown(
        "<div style='text-align:center;padding:0.5rem 0 1.25rem;'>"
        "<div style='font-size:2rem;font-weight:900;color:#F3F0FF;line-height:1.2;'>"
        "Interview Trainer AI</div>"
        "<div style='font-size:0.9rem;color:#9D92BD;margin-top:0.35rem;'>"
        "Your AI-powered career preparation companion<br>"
        "<span style='color:#7C3AED;font-size:0.82rem;'>Powered by IBM watsonx Orchestrate</span>"
        "</div></div>",
        unsafe_allow_html=True,
    )

    # Tabs: Login | Sign Up
    _, col, _ = st.columns([1, 2, 1])
    with col:
        tab_login, tab_signup = st.tabs(["🔐  Sign In", "✨  Create Account"])

        # ---- Login ----
        with tab_login:
            _render_login_form()

        # ---- Sign Up ----
        with tab_signup:
            _render_signup_form()

    # Feature highlights
    st.write("")
    section_divider("What you'll get")
    cols = st.columns(3)
    features = [
        ("💼", "Technical Interview Prep", "Role-specific questions with AI-powered model answers"),
        ("📝", "Resume Builder & Analyzer", "ATS-friendly resume creation and instant scoring"),
        ("🗺️", "Personalised Roadmap", "Custom learning plans tailored to your career goals"),
        ("🧠", "Aptitude Training", "Quantitative, logical, and verbal practice tests"),
        ("📊", "Interview Evaluation", "AI scoring with strengths & weakness analysis"),
        ("📈", "Performance Tracking", "Persistent history and progress charts"),
    ]
    for i, (icon, title, desc) in enumerate(features):
        with cols[i % 3]:
            with st.container(border=True):
                st.markdown(
                    f"<div style='text-align:center;'>"
                    f"<div style='font-size:1.5rem; margin-bottom:0.4rem;'>{icon}</div>"
                    f"<div style='font-size:0.875rem; font-weight:700; color:#e2e8f0; margin-bottom:0.2rem;'>{title}</div>"
                    f"<div style='font-size:0.75rem; color:#64748b;'>{desc}</div>"
                    f"</div>",
                    unsafe_allow_html=True,
                )

    st.caption(
        "⚠️ This application uses local SQLite authentication for demonstration purposes. "
        "For production deployments, integrate a managed identity provider."
    )


def _render_login_form() -> None:
    with st.form("login_form", clear_on_submit=False):
        email = st.text_input("Email Address", placeholder="you@example.com", key="login_email")
        password = st.text_input("Password", type="password", placeholder="••••••••", key="login_password")
        submitted = st.form_submit_button("Sign In  →", use_container_width=True, type="primary")

        if submitted:
            if not email or not password:
                alert("Please enter your email and password.", "warning")
            elif not _valid_email(email):
                alert("Please enter a valid email address.", "warning")
            else:
                user = db.authenticate_user(email, password)
                if user:
                    st.session_state.authenticated = True
                    st.session_state.user = user
                    st.session_state.current_page = "Dashboard"
                    st.rerun()
                else:
                    alert("Invalid email or password. Please try again.", "error")

    st.markdown(
        """
        <div style="text-align:center; margin-top:0.75rem; font-size:0.8rem; color:#475569;">
            Don't have an account? Switch to the <strong style="color:#3b82f6;">Create Account</strong> tab.
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_signup_form() -> None:
    with st.form("signup_form", clear_on_submit=False):
        full_name = st.text_input("Full Name", placeholder="Jane Smith", key="signup_name")
        email = st.text_input("Email Address", placeholder="you@example.com", key="signup_email")
        password = st.text_input(
            "Password",
            type="password",
            placeholder="Min. 8 chars, 1 uppercase, 1 digit",
            key="signup_password",
            help="Minimum 8 characters, at least one uppercase letter and one digit.",
        )
        confirm = st.text_input("Confirm Password", type="password", placeholder="••••••••", key="signup_confirm")
        submitted = st.form_submit_button("Create Account  →", use_container_width=True, type="primary")

        if submitted:
            errors = []
            if not full_name.strip():
                errors.append("Full name is required.")
            if not _valid_email(email):
                errors.append("Please enter a valid email address.")
            pw_ok, pw_msg = _valid_password(password)
            if not pw_ok:
                errors.append(pw_msg)
            if password != confirm:
                errors.append("Passwords do not match.")

            if errors:
                for err in errors:
                    alert(err, "error")
            else:
                user_id = db.create_user(email, password, full_name)
                if user_id is None:
                    alert("An account with that email already exists. Please sign in.", "warning")
                else:
                    # Auto-login after registration
                    user = db.authenticate_user(email, password)
                    if user:
                        st.session_state.authenticated = True
                        st.session_state.user = user
                        st.session_state.current_page = "Dashboard"
                        alert("Account created successfully! Welcome! 🎉", "success")
                        st.rerun()
