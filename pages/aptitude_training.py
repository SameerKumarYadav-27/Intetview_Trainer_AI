"""
pages/aptitude_training.py – Aptitude Training page.

Integrates: APTITUDE TRAINER tool via watsonx Orchestrate.
Modules: Quantitative Aptitude, Logical Reasoning, Verbal Ability.
"""

import json
import logging
import streamlit as st

import database as db
from ui_components import (
    page_header, alert, section_divider, section_title,
    ai_response_box, ai_not_configured_banner, empty_state, badge, score_gauge,
)
import watsonx_client as wxc

logger = logging.getLogger(__name__)

MODULES = {
    "Quantitative Aptitude": {
        "icon": "🔢",
        "topics": [
            "Percentages & Profit/Loss", "Time & Work", "Speed & Distance",
            "Number Series", "Averages & Mixtures", "Permutation & Combination",
            "Probability", "Algebra & Equations", "Geometry & Mensuration", "Mixed",
        ],
    },
    "Logical Reasoning": {
        "icon": "🧩",
        "topics": [
            "Blood Relations", "Seating Arrangements", "Syllogisms",
            "Coding-Decoding", "Direction Sense", "Analogies",
            "Statement & Assumptions", "Puzzles", "Data Sufficiency", "Mixed",
        ],
    },
    "Verbal Ability": {
        "icon": "📖",
        "topics": [
            "Reading Comprehension", "Sentence Correction", "Fill in the Blanks",
            "Para Jumbles", "Vocabulary (Synonyms/Antonyms)", "Idioms & Phrases",
            "Error Detection", "One Word Substitution", "Cloze Test", "Mixed",
        ],
    },
}

DIFFICULTY_OPTIONS = ["Easy", "Medium", "Hard"]
QUESTION_COUNTS = [5, 10, 15, 20]


def render_aptitude_training(user: dict) -> None:
    page_header(
        "Aptitude Training",
        "Sharpen your quantitative, logical, and verbal skills with AI-powered practice.",
        "🧠",
    )

    if not wxc.is_configured():
        ai_not_configured_banner()

    user_id = user["id"]

    tab_practice, tab_history = st.tabs(["🧠 Practice", "📊 My Results"])

    with tab_practice:
        _render_practice_tab(user_id)

    with tab_history:
        _render_history_tab(user_id)


def _render_practice_tab(user_id: int) -> None:
    # Module selection
    section_title("📚 Select Module")
    module_cols = st.columns(3)
    selected_module = st.session_state.get("apt_module", "Quantitative Aptitude")

    for i, (mod_name, mod_info) in enumerate(MODULES.items()):
        with module_cols[i]:
            is_active = selected_module == mod_name
            border = "2px solid #2563eb" if is_active else "1px solid rgba(59,130,246,0.15)"
            if st.button(
                f"{mod_info['icon']} {mod_name}",
                key=f"apt_mod_{i}",
                use_container_width=True,
                type="primary" if is_active else "secondary",
            ):
                st.session_state.apt_module = mod_name
                st.rerun()

    section_divider()
    module_info = MODULES[selected_module]

    # Configuration
    with st.container(border=True):
        section_title(f"{module_info['icon']} {selected_module} Settings")
        col1, col2, col3 = st.columns(3)
        with col1:
            topic = st.selectbox("Topic", module_info["topics"], key=f"apt_topic_{selected_module}")
        with col2:
            difficulty = st.selectbox("Difficulty", DIFFICULTY_OPTIONS, index=1, key="apt_diff")
        with col3:
            num_q = st.selectbox("Questions", QUESTION_COUNTS, index=1, key="apt_num_q")

    if st.button("🤖 Generate Practice Questions", type="primary", key="apt_generate"):
        if not wxc.is_configured():
            alert("AI features require watsonx Orchestrate credentials.", "error")
        else:
            topic_note = f" Topic: {topic}." if topic != "Mixed" else " Mix all topics."
            prompt = (
                f"Generate {num_q} {difficulty} difficulty {selected_module} questions.{topic_note}\n\n"
                "For each question provide:\n"
                "1) The question with 4 options labelled A, B, C, D\n"
                "2) The correct answer\n"
                "3) Detailed step-by-step explanation\n"
                "4) Key concept being tested\n\n"
                "Number each question clearly."
            )
            with st.spinner(f"🤖 Generating {selected_module} questions..."):
                try:
                    client = wxc.get_client()
                    result = client.chat(
                        user_message=prompt,
                        tool_hint="APTITUDE TRAINER",
                    )
                    st.session_state.apt_questions = result["text"]
                    st.session_state.apt_session_module = selected_module
                    st.session_state.apt_session_difficulty = difficulty
                    alert("Questions generated! Try answering them and then submit for scoring.", "success")
                except wxc.ConfigurationError as e:
                    alert(str(e), "error")
                except wxc.AuthenticationError as e:
                    alert(f"Authentication failed: {e}", "error")
                except wxc.OrchestrateAPIError as e:
                    alert(f"AI service error: {e}", "error")
                except Exception as e:
                    logger.exception("Aptitude generation error")
                    alert(f"Unexpected error: {e}", "error")

    # ---- Display questions ----
    if "apt_questions" in st.session_state and st.session_state.apt_questions:
        section_divider("Practice Questions")

        q_text = st.session_state.apt_questions
        q_module = st.session_state.get("apt_session_module", selected_module)
        q_diff = st.session_state.get("apt_session_difficulty", difficulty)

        st.markdown(
            f"""
            <div style="margin-bottom:1rem;">
                {badge(q_module, 'blue')}
                &nbsp;
                {badge(q_diff, 'purple')}
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_q, col_clear = st.columns([4, 1])
        with col_clear:
            if st.button("🗑️ Clear", key="apt_clear", type="secondary"):
                del st.session_state["apt_questions"]
                if "apt_score_result" in st.session_state:
                    del st.session_state["apt_score_result"]
                st.rerun()

        ai_response_box(q_text)

        section_divider("Self-Assessment")

        section_title("✍️ Record Your Answers")

        with st.form("apt_submit_form"):
            user_answers_input = st.text_area(
                "Your Answers (e.g. 1-B, 2-A, 3-D, ...)",
                placeholder="Enter your answers separated by commas or newlines:\n1-B\n2-C\n3-A\n...",
                key="apt_answers_input",
            )
            correct_count = st.number_input(
                "How many did you get correct? (self-report)",
                min_value=0,
                max_value=num_q,
                step=1,
                key="apt_correct_count",
            )
            submit_score = st.form_submit_button("📊 Save My Score", type="primary", use_container_width=True)

        if submit_score:
            score_pct = (correct_count / num_q) * 100 if num_q > 0 else 0
            result_data = {
                "module": q_module,
                "difficulty": q_diff,
                "correct": int(correct_count),
                "total": num_q,
                "score": score_pct,
                "user_answers": user_answers_input,
            }
            db.save_aptitude_result(
                user_id=user_id,
                module=q_module,
                score=score_pct,
                total_questions=num_q,
                correct=int(correct_count),
                result_json=json.dumps(result_data),
            )
            st.session_state.apt_score_result = score_pct
            alert(f"Score saved! You got {correct_count}/{num_q} ({score_pct:.0f}%)", "success")

        if "apt_score_result" in st.session_state:
            sc1, sc2 = st.columns([1, 2])
            with sc1:
                score_gauge(st.session_state.apt_score_result, "Your Score")
            with sc2:
                s = st.session_state.apt_score_result
                if s >= 80:
                    msg = "🎉 Excellent! You have a strong grasp of this topic."
                    kind = "success"
                elif s >= 60:
                    msg = "👍 Good performance! Review the explanations to improve further."
                    kind = "info"
                else:
                    msg = "📚 Keep practising! Study the explanations and retry."
                    kind = "warning"
                alert(msg, kind)

    else:
        empty_state(
            "🧠",
            "No questions generated yet",
            "Select a module, configure settings, and click 'Generate Practice Questions'.",
        )


def _render_history_tab(user_id: int) -> None:
    results = db.get_aptitude_results(user_id, limit=50)
    if not results:
        empty_state(
            "📊",
            "No aptitude test history",
            "Complete your first aptitude session to see results here.",
        )
        return

    # Summary by module
    module_stats: dict = {}
    for r in results:
        m = r["module"]
        if m not in module_stats:
            module_stats[m] = {"scores": [], "count": 0}
        module_stats[m]["scores"].append(r["score"])
        module_stats[m]["count"] += 1

    section_divider("Module Averages")
    stat_cols = st.columns(len(module_stats))
    for i, (mod_name, mod_data) in enumerate(module_stats.items()):
        avg = sum(mod_data["scores"]) / len(mod_data["scores"]) if mod_data["scores"] else 0
        with stat_cols[i]:
            score_gauge(avg, mod_name[:15])

    section_divider("All Results")
    for r in results:
        icon = MODULES.get(r["module"], {}).get("icon", "🧠")
        pct = r["score"]
        col_a, col_b, col_c = st.columns([3, 1, 1])
        with col_a:
            st.markdown(
                f"{icon} **{r['module']}** — {r['created_at'][:10]}",
                unsafe_allow_html=False,
            )
        with col_b:
            st.markdown(
                f"<span class='it-badge it-badge-{'green' if pct >= 70 else 'orange' if pct >= 40 else 'red'}'>{pct:.0f}%</span>",
                unsafe_allow_html=True,
            )
        with col_c:
            st.markdown(
                f"<span style='color:#64748b; font-size:0.8rem;'>{r['correct']}/{r['total_questions']}</span>",
                unsafe_allow_html=True,
            )
        st.divider()
