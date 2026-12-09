"""
pages/technical_interview.py – Technical Interview Preparation page.

Integrates: QUESTION GENERATOR tool via watsonx Orchestrate.
"""

import json
import logging
import streamlit as st

import database as db
from ui_components import (
    page_header, alert, section_divider, section_title, section_subtitle,
    ai_response_box, ai_not_configured_banner, score_gauge, empty_state, badge,
)
import watsonx_client as wxc

logger = logging.getLogger(__name__)

DEVELOPER_ROLES = [
    "Software Engineer", "Frontend Developer", "Backend Developer",
    "Full Stack Developer", "Data Engineer", "Data Scientist",
    "Machine Learning Engineer", "DevOps Engineer", "Cloud Architect",
    "Mobile Developer (iOS)", "Mobile Developer (Android)",
    "Cybersecurity Engineer", "Database Administrator", "QA Engineer",
    "Site Reliability Engineer (SRE)", "Embedded Systems Engineer",
]

DIFFICULTY_LEVELS = ["Beginner", "Intermediate", "Advanced", "Expert"]

QUESTION_COUNTS = [5, 10, 15, 20]


def render_technical_interview(user: dict) -> None:
    page_header(
        "Technical Interview Preparation",
        "Generate role-specific interview questions with model answers and explanations.",
        "💼",
    )

    if not wxc.is_configured():
        ai_not_configured_banner()

    user_id = user["id"]

    # ---- Configuration panel ----
    with st.container(border=True):
        section_title("⚙️ Configure Your Practice Session")
        col1, col2, col3 = st.columns(3)
        with col1:
            role = st.selectbox("Developer Role", DEVELOPER_ROLES, key="ti_role")
        with col2:
            difficulty = st.selectbox("Difficulty Level", DIFFICULTY_LEVELS, index=1, key="ti_difficulty")
        with col3:
            num_q = st.selectbox("Number of Questions", QUESTION_COUNTS, index=1, key="ti_num_q")

        custom_focus = st.text_input(
            "Custom Focus (optional)",
            placeholder="e.g. React hooks, system design, SQL optimisation...",
            key="ti_focus",
        )

    generate_clicked = st.button(
        "🤖 Generate Questions with AI", type="primary", key="ti_generate"
    )

    # ---- Generate questions ----
    if generate_clicked:
        if not wxc.is_configured():
            alert(
                "AI features are disabled – watsonx Orchestrate credentials are not configured. "
                "See .env.example for setup instructions.",
                "error",
            )
        else:
            focus_note = f" Focus specifically on: {custom_focus}." if custom_focus else ""
            prompt = (
                f"Generate {num_q} technical interview questions for the role of {role} "
                f"at {difficulty} difficulty level.{focus_note} "
                "For each question provide:\n"
                "1) The interview question\n"
                "2) A comprehensive model answer\n"
                "3) Key concepts/technologies being tested\n"
                "4) Follow-up probe questions an interviewer might ask\n\n"
                "Format clearly with question numbers."
            )
            with st.spinner("🤖 Generating questions via IBM watsonx Orchestrate..."):
                try:
                    client = wxc.get_client()
                    result = client.chat(
                        user_message=prompt,
                        tool_hint="QUESTION GENERATOR",
                    )
                    st.session_state.ti_questions = result["text"]
                    st.session_state.ti_session_role = role
                    st.session_state.ti_session_difficulty = difficulty
                    st.session_state.ti_session_id = result.get("session_id")
                    alert("Questions generated successfully! Review them below.", "success")
                except wxc.ConfigurationError as e:
                    alert(str(e), "error")
                except wxc.AuthenticationError as e:
                    alert(f"Authentication failed: {e}", "error")
                except wxc.OrchestrateAPIError as e:
                    alert(f"AI service error: {e}", "error")
                except Exception as e:
                    logger.exception("Unexpected error generating questions")
                    alert(f"Unexpected error: {e}", "error")

    # ---- Display questions ----
    if "ti_questions" in st.session_state and st.session_state.ti_questions:
        section_divider("Generated Questions")

        questions_text = st.session_state.ti_questions
        saved_role = st.session_state.get("ti_session_role", role)
        saved_difficulty = st.session_state.get("ti_session_difficulty", difficulty)

        col_meta, col_actions = st.columns([3, 1])
        with col_meta:
            st.markdown(
                f"""
                <div style="margin-bottom:1rem;">
                    {badge(saved_role, 'blue')}
                    &nbsp;
                    {badge(saved_difficulty, 'purple')}
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col_actions:
            if st.button("🗑️ Clear", key="ti_clear", type="secondary"):
                del st.session_state["ti_questions"]
                st.rerun()

        # Display the AI response
        ai_response_box(questions_text)

        section_divider("Practice Mode")

        # ---- Practice: submit answers ----
        section_title("✍️ Practice Your Answers")
        section_subtitle("Type your answers below to get AI evaluation and feedback.")

        with st.form("ti_practice_form"):
            user_answers = st.text_area(
                "Your Answers",
                placeholder=(
                    "Paste the questions above and write your answers for each one.\n\n"
                    "Example:\nQ1: [your answer here]\nQ2: [your answer here]..."
                ),
                key="ti_user_answers",
            )
            eval_submitted = st.form_submit_button(
                "📊 Evaluate My Answers", type="primary", use_container_width=True
            )

        if eval_submitted:
            if not user_answers.strip():
                alert("Please write your answers before submitting.", "warning")
            elif not wxc.is_configured():
                alert("AI evaluation requires watsonx Orchestrate credentials.", "error")
            else:
                qa_text = (
                    f"QUESTIONS:\n{questions_text}\n\n"
                    f"CANDIDATE ANSWERS:\n{user_answers}"
                )
                with st.spinner("🤖 Evaluating your answers..."):
                    try:
                        client = wxc.get_client()
                        eval_result = client.evaluate_interview(qa_text)

                        # Save to DB
                        session_id = db.save_interview_session(
                            user_id=user_id,
                            role=saved_role,
                            difficulty=saved_difficulty,
                            questions_json=json.dumps({"text": questions_text}),
                            answers_json=json.dumps({"text": user_answers}),
                            evaluation_json=json.dumps({"text": eval_result}),
                            overall_score=_extract_score(eval_result),
                        )

                        st.session_state.ti_evaluation = eval_result
                        alert("Evaluation complete! See results below.", "success")
                    except Exception as e:
                        logger.exception("Error evaluating answers")
                        alert(f"Evaluation error: {e}", "error")

        if "ti_evaluation" in st.session_state:
            section_divider("Evaluation Results")
            score = _extract_score(st.session_state.ti_evaluation)
            sc1, sc2 = st.columns([1, 3])
            with sc1:
                score_gauge(score, "Overall Score")
            with sc2:
                ai_response_box(st.session_state.ti_evaluation)

    else:
        # Empty state hint
        section_divider()
        empty_state(
            "💼",
            "No questions generated yet",
            "Configure your session above and click 'Generate Questions with AI' to begin.",
        )


def _extract_score(text: str) -> float:
    """
    Try to parse an overall score from AI evaluation text.
    Returns a float 0-100; falls back to 0 if not parseable.
    """
    import re
    patterns = [
        r"overall[^:]*score[^:]*:\s*(\d+(?:\.\d+)?)\s*/?\s*10",
        r"overall[^:]*score[^:]*:\s*(\d+(?:\.\d+)?)\s*%",
        r"overall[^:]*:\s*(\d+(?:\.\d+)?)",
        r"total[^:]*score[^:]*:\s*(\d+(?:\.\d+)?)\s*/?\s*10",
    ]
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            val = float(m.group(1))
            return val * 10 if val <= 10 else val
    return 0.0
