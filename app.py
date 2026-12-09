"""
app.py – Main entry point for Interview Trainer AI.

Run with:  streamlit run app.py

Application flow:
  1. Initialise database schema on startup.
  2. If the user is not authenticated, show the auth page.
  3. After login, render the sidebar navigation and the selected page.
"""

import logging
import sys
import streamlit as st

# ---------------------------------------------------------------------------
# Logging configuration (must be first)
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Streamlit page config (must be before any other st calls)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Interview Trainer AI",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": None,
        "Report a bug": None,
        "About": "Interview Trainer AI – Powered by IBM watsonx Orchestrate",
    },
)

# ---------------------------------------------------------------------------
# Local imports (after set_page_config)
# ---------------------------------------------------------------------------
import database as db
from ui_components import inject_global_css, render_sidebar

# Page modules
from pages.auth import render_auth_page
from pages.dashboard import render_dashboard
from pages.technical_interview import render_technical_interview
from pages.career_roadmap import render_career_roadmap
from pages.aptitude_training import render_aptitude_training
from pages.interview_evaluation import render_interview_evaluation
from pages.resume_builder import render_resume_builder
from pages.resume_analyzer import render_resume_analyzer
from pages.performance_history import render_performance_history


# ---------------------------------------------------------------------------
# DB initialisation – runs once per process
# ---------------------------------------------------------------------------
@st.cache_resource
def _init_database() -> bool:
    try:
        db.init_db()
        logger.info("Database ready.")
        return True
    except Exception as exc:
        logger.error("Database initialisation failed: %s", exc)
        return False


# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------
def _init_session_state() -> None:
    defaults = {
        "authenticated": False,
        "user": None,
        "current_page": "Dashboard",
    }
    for key, default in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default


# ---------------------------------------------------------------------------
# Page routing
# ---------------------------------------------------------------------------
PAGE_RENDERERS = {
    "Dashboard":             render_dashboard,
    "Technical Interview":   render_technical_interview,
    "Career Roadmap":        render_career_roadmap,
    "Aptitude Training":     render_aptitude_training,
    "Interview Evaluation":  render_interview_evaluation,
    "Resume Builder":        render_resume_builder,
    "Resume Analyzer":       render_resume_analyzer,
    "Performance History":   render_performance_history,
}


def _render_app() -> None:
    """Main application shell: sidebar + page content."""
    inject_global_css()

    # Sidebar returns the user-selected page name
    selected_page = render_sidebar(st.session_state.current_page)
    if selected_page != st.session_state.current_page:
        st.session_state.current_page = selected_page

    current = st.session_state.current_page
    user = st.session_state.user

    renderer = PAGE_RENDERERS.get(current, render_dashboard)
    try:
        renderer(user)
    except Exception as exc:
        logger.exception("Unhandled error rendering page '%s'", current)
        st.error(
            f"⚠️ An unexpected error occurred on this page: `{exc}`\n\n"
            "Please check the logs or try navigating to a different page."
        )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main() -> None:
    _init_session_state()

    db_ok = _init_database()
    if not db_ok:
        inject_global_css()
        st.error(
            "⚠️ **Database initialisation failed.** "
            "The application cannot start without a working database. "
            "Check file permissions and disk space, then restart the application."
        )
        return

    if not st.session_state.authenticated:
        inject_global_css()
        render_auth_page()
    else:
        _render_app()


if __name__ == "__main__":
    main()
