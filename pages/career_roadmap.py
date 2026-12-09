"""
pages/career_roadmap.py – Career Roadmap page.

Integrates: TRAINING ROADMAP GENERATOR tool via watsonx Orchestrate.
"""

import json
import logging
import streamlit as st

import database as db
from ui_components import (
    page_header, alert, section_divider, section_title,
    ai_response_box, ai_not_configured_banner, empty_state, badge,
)
import watsonx_client as wxc

logger = logging.getLogger(__name__)

CAREER_GOALS = [
    "Full Stack Developer",
    "Machine Learning Engineer",
    "Data Scientist",
    "Cloud Solutions Architect",
    "DevOps / Platform Engineer",
    "Cybersecurity Analyst",
    "Mobile App Developer",
    "AI / NLP Engineer",
    "Blockchain Developer",
    "Product Manager (Technical)",
    "Site Reliability Engineer",
    "Data Engineer",
    "Frontend Developer",
    "Backend Developer",
    "Embedded Systems Engineer",
    "Other (describe below)",
]

EXPERIENCE_LEVELS = [
    "Student / No experience",
    "0-1 years",
    "1-2 years",
    "2-4 years",
    "4-6 years",
    "6+ years",
]

TIMELINE_OPTIONS = [4, 8, 12, 16, 24]


def render_career_roadmap(user: dict) -> None:
    page_header(
        "Career Roadmap",
        "Get a personalised, week-by-week learning plan tailored to your career goals.",
        "🗺️",
    )

    if not wxc.is_configured():
        ai_not_configured_banner()

    user_id = user["id"]

    # ---- Tabs ----
    tab_generate, tab_history = st.tabs(["🗺️ Generate Roadmap", "📂 Saved Roadmaps"])

    with tab_generate:
        _render_generate_tab(user_id)

    with tab_history:
        _render_history_tab(user_id)


def _render_generate_tab(user_id: int) -> None:
    with st.container(border=True):
        section_title("🎯 Define Your Goals")
        col1, col2 = st.columns(2)
        with col1:
            career_goal = st.selectbox("Career Goal", CAREER_GOALS, key="cr_goal")
            experience = st.selectbox("Current Experience Level", EXPERIENCE_LEVELS, key="cr_exp")
        with col2:
            timeline_weeks = st.selectbox("Learning Timeline (weeks)", TIMELINE_OPTIONS, index=2, key="cr_timeline")
            custom_goal = st.text_input(
                "Custom Goal / Specialisation (optional)",
                placeholder="e.g. 'Focus on AWS and Kubernetes'",
                key="cr_custom",
            )

        current_skills = st.text_area(
            "Current Skills & Technologies",
            placeholder="e.g. Python, HTML/CSS, basic SQL, React basics...",
            key="cr_skills",
        )

        target_role = st.text_input(
            "Target Job Title / Company Type (optional)",
            placeholder="e.g. Senior Backend Engineer at a fintech startup",
            key="cr_target",
        )

    if st.button("🤖 Generate Personalised Roadmap", type="primary", key="cr_generate"):
        if not wxc.is_configured():
            alert("AI features require watsonx Orchestrate credentials.", "error")
        elif not current_skills.strip():
            alert("Please describe your current skills to generate a relevant roadmap.", "warning")
        else:
            goal_label = custom_goal if career_goal == "Other (describe below)" and custom_goal else career_goal
            target_note = f" Target: {target_role}." if target_role else ""
            custom_note = f" Specialisation focus: {custom_goal}." if custom_goal and career_goal != "Other (describe below)" else ""

            prompt = (
                f"Create a detailed {timeline_weeks}-week personalised learning roadmap for someone who wants "
                f"to become a {goal_label}.{target_note}{custom_note}\n\n"
                f"Current experience level: {experience}\n"
                f"Current skills: {current_skills}\n\n"
                "Structure the roadmap as follows:\n"
                "1. Skills gap analysis (what they need to learn)\n"
                "2. Week-by-week learning schedule with topics and resources\n"
                "3. Key milestones and projects to build\n"
                "4. Recommended certifications or courses\n"
                "5. Job-ready criteria checklist\n\n"
                "Be specific, actionable, and practical."
            )

            with st.spinner("🤖 Generating your personalised roadmap..."):
                try:
                    client = wxc.get_client()
                    result = client.chat(
                        user_message=prompt,
                        tool_hint="TRAINING ROADMAP GENERATOR",
                    )
                    roadmap_text = result["text"]

                    # Persist
                    db.save_career_roadmap(
                        user_id=user_id,
                        career_goal=goal_label,
                        current_skills=current_skills,
                        roadmap_json=json.dumps({"text": roadmap_text}),
                    )

                    st.session_state.cr_roadmap = roadmap_text
                    st.session_state.cr_goal_label = goal_label
                    alert("Roadmap generated and saved!", "success")
                except wxc.ConfigurationError as e:
                    alert(str(e), "error")
                except wxc.AuthenticationError as e:
                    alert(f"Authentication failed: {e}", "error")
                except wxc.OrchestrateAPIError as e:
                    alert(f"AI service error: {e}", "error")
                except Exception as e:
                    logger.exception("Error generating roadmap")
                    alert(f"Unexpected error: {e}", "error")

    # ---- Display roadmap ----
    if "cr_roadmap" in st.session_state and st.session_state.cr_roadmap:
        section_divider("Your Personalised Roadmap")

        goal_label_disp = st.session_state.get("cr_goal_label", "")
        st.markdown(
            f"""
            <div style="margin-bottom:1rem;">
                {badge("AI Generated", "blue")}
                &nbsp;
                {badge(goal_label_disp, "purple")}
                &nbsp;
                {badge(f"{timeline_weeks} weeks", "green")}
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_road, col_action = st.columns([4, 1])
        with col_action:
            if st.button("🗑️ Clear", key="cr_clear", type="secondary"):
                del st.session_state["cr_roadmap"]
                st.rerun()

        ai_response_box(st.session_state.cr_roadmap)
    else:
        empty_state(
            "🗺️",
            "No roadmap generated yet",
            "Fill in your goals above and click 'Generate Personalised Roadmap'.",
        )


def _render_history_tab(user_id: int) -> None:
    roadmaps = db.get_career_roadmaps(user_id, limit=10)
    if not roadmaps:
        empty_state(
            "📂",
            "No saved roadmaps",
            "Generate your first career roadmap to see it here.",
        )
        return

    for rm in roadmaps:
        with st.expander(f"🗺️ {rm['career_goal']} — {rm['created_at'][:10]}"):
            st.markdown(f"**Career Goal:** {rm['career_goal']}")
            st.markdown(f"**Created:** {rm['created_at'][:19]}")
