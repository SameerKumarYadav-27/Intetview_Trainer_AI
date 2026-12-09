"""
pages/interview_evaluation.py – Interview Evaluation page.

Integrates: INTERVIEW EVALUATOR tool via watsonx Orchestrate.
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
from pages.technical_interview import _extract_score

logger = logging.getLogger(__name__)

EVAL_MODES = [
    "Free-form Q&A (paste questions and answers)",
    "Structured entry (enter questions and answers one by one)",
]

INTERVIEW_TYPES = [
    "Technical – Software Engineering",
    "Technical – Data Science",
    "Technical – DevOps / Cloud",
    "Behavioural / STAR",
    "System Design",
    "Case Study",
    "HR / Fit",
    "Mixed Technical & Behavioural",
]


def render_interview_evaluation(user: dict) -> None:
    page_header(
        "Interview Evaluation",
        "Submit your interview answers and receive AI-powered scoring, strengths, and improvement tips.",
        "📊",
    )

    if not wxc.is_configured():
        ai_not_configured_banner()

    user_id = user["id"]

    tab_eval, tab_history = st.tabs(["📊 New Evaluation", "📂 Past Evaluations"])

    with tab_eval:
        _render_evaluation_tab(user_id)

    with tab_history:
        _render_history_tab(user_id)


def _render_evaluation_tab(user_id: int) -> None:
    # Metadata
    with st.container(border=True):
        section_title("ℹ️ Session Details")
        col1, col2 = st.columns(2)
        with col1:
            interview_type = st.selectbox("Interview Type", INTERVIEW_TYPES, key="ie_type")
            role = st.text_input(
                "Role Applied For",
                placeholder="e.g. Senior Python Developer",
                key="ie_role",
            )
        with col2:
            difficulty = st.select_slider(
                "Interview Difficulty",
                options=["Easy", "Medium", "Hard", "Very Hard"],
                value="Medium",
                key="ie_difficulty",
            )
            company = st.text_input(
                "Company / Context (optional)",
                placeholder="e.g. FAANG, startup, banking...",
                key="ie_company",
            )

    section_divider("Interview Questions & Answers")

    mode = st.radio("Entry Mode", EVAL_MODES, key="ie_mode", horizontal=True)

    if mode == EVAL_MODES[0]:
        # Free-form
        section_subtitle("Paste all questions, then write your answers below them.")
        qa_text = st.text_area(
            "Questions & Answers",
            placeholder=(
                "Q1: Tell me about yourself.\n"
                "A1: I am a software engineer with 3 years of experience...\n\n"
                "Q2: What is your approach to debugging complex issues?\n"
                "A2: I start by reproducing the issue in isolation..."
            ),
            key="ie_qa_freeform",
        )
    else:
        # Structured entry
        num_questions = st.number_input(
            "Number of Questions", min_value=1, max_value=20, value=5, key="ie_num_q"
        )
        qa_pairs = []
        for i in range(int(num_questions)):
            with st.expander(f"Question {i+1}", expanded=True):
                q = st.text_input(
                    f"Question {i+1}", key=f"ie_q_{i}", placeholder="Enter interview question..."
                )
                a = st.text_area(
                    f"Your Answer {i+1}", key=f"ie_a_{i}",
                    placeholder="Enter your answer..."
                )
                if q and a:
                    qa_pairs.append(f"Q{i+1}: {q}\nA{i+1}: {a}")
        qa_text = "\n\n".join(qa_pairs)

    section_divider()

    if st.button("🤖 Evaluate My Interview Performance", type="primary", key="ie_evaluate"):
        final_qa = qa_text.strip() if isinstance(qa_text, str) else ""
        if not final_qa:
            alert("Please enter your interview questions and answers before evaluating.", "warning")
        elif not wxc.is_configured():
            alert("AI evaluation requires watsonx Orchestrate credentials.", "error")
        else:
            context = (
                f"Interview Type: {interview_type}\n"
                f"Role: {role or 'Not specified'}\n"
                f"Difficulty: {difficulty}\n"
                f"Company Context: {company or 'Not specified'}\n\n"
            )
            full_prompt = context + final_qa

            with st.spinner("🤖 Evaluating your interview performance..."):
                try:
                    client = wxc.get_client()
                    result = client.evaluate_interview(full_prompt)

                    overall_score = _extract_score(result)

                    # Persist
                    db.save_interview_session(
                        user_id=user_id,
                        role=role or interview_type,
                        difficulty=difficulty,
                        questions_json=json.dumps({"text": final_qa}),
                        answers_json=json.dumps({"text": final_qa}),
                        evaluation_json=json.dumps({"text": result}),
                        overall_score=overall_score,
                    )

                    st.session_state.ie_result = result
                    st.session_state.ie_score = overall_score
                    alert("Evaluation complete! See detailed results below.", "success")
                except wxc.ConfigurationError as e:
                    alert(str(e), "error")
                except wxc.AuthenticationError as e:
                    alert(f"Authentication failed: {e}", "error")
                except wxc.OrchestrateAPIError as e:
                    alert(f"AI service error: {e}", "error")
                except Exception as e:
                    logger.exception("Interview evaluation error")
                    alert(f"Unexpected error: {e}", "error")

    # ---- Results ----
    if "ie_result" in st.session_state and st.session_state.ie_result:
        section_divider("Evaluation Results")

        score = st.session_state.get("ie_score", 0.0)
        res_col1, res_col2 = st.columns([1, 3])

        with res_col1:
            score_gauge(score, "Overall Score")
            st.markdown(
                f"""
                <div style="text-align:center; margin-top:0.5rem;">
                    {badge(
                        "Strong" if score >= 75 else "Moderate" if score >= 50 else "Needs Work",
                        "green" if score >= 75 else "orange" if score >= 50 else "red"
                    )}
                </div>
                """,
                unsafe_allow_html=True,
            )

        with res_col2:
            ai_response_box(st.session_state.ie_result)

        if st.button("🗑️ Clear Results", key="ie_clear", type="secondary"):
            del st.session_state["ie_result"]
            del st.session_state["ie_score"]
            st.rerun()

    elif "ie_result" not in st.session_state:
        empty_state(
            "📊",
            "No evaluation yet",
            "Enter your interview Q&A above and click 'Evaluate My Interview Performance'.",
        )


def _render_history_tab(user_id: int) -> None:
    sessions = db.get_interview_sessions(user_id, limit=20)
    if not sessions:
        empty_state(
            "📂",
            "No evaluation history",
            "Complete your first evaluation to see it recorded here.",
        )
        return

    section_divider("Previous Evaluations")
    for s in sessions:
        score = s.get("overall_score") or 0
        col_a, col_b, col_c, col_d = st.columns([3, 1, 1, 1])
        with col_a:
            st.markdown(f"**{s['role']}** — *{s['difficulty']}*")
        with col_b:
            st.markdown(
                f"<span class='it-badge it-badge-{'green' if score >= 70 else 'orange' if score >= 40 else 'red'}'>{score:.0f}%</span>",
                unsafe_allow_html=True,
            )
        with col_c:
            st.markdown(
                f"<span style='font-size:0.8rem; color:#64748b;'>{s['created_at'][:10]}</span>",
                unsafe_allow_html=True,
            )
        with col_d:
            if st.button("View", key=f"ie_view_{s['id']}", type="secondary"):
                detail = db.get_interview_session_detail(s["id"], user_id)
                if detail:
                    st.session_state.ie_view_detail = detail
                    st.rerun()
        st.divider()

    if "ie_view_detail" in st.session_state:
        detail = st.session_state.ie_view_detail
        section_divider("Session Detail")
        try:
            eval_text = json.loads(detail["evaluation_json"]).get("text", "")
        except Exception:
            eval_text = detail.get("evaluation_json", "")
        ai_response_box(eval_text)
        if st.button("Close Detail", key="ie_close_detail", type="secondary"):
            del st.session_state["ie_view_detail"]
            st.rerun()
