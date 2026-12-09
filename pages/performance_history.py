"""
pages/performance_history.py – Performance & Interview History page.

All charts use plotly.graph_objects. No pandas dependency.
"""

from datetime import datetime
import json
import logging
import streamlit as st
import plotly.graph_objects as go

import database as db
from ui_components import (
    page_header, alert, section_divider, ai_response_box,
    empty_state, badge, score_gauge, metric_card,
)

logger = logging.getLogger(__name__)

_TRANSPARENT = "rgba(0,0,0,0)"
_GRID        = "rgba(167,139,250,0.10)"
_TICK        = "#9D92BD"
_FONT        = "#F3F0FF"


def _line_chart(labels: list[str], values: list[float],
                color: str = "#8B5CF6", height: int = 180) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=labels, y=values,
        mode="lines+markers",
        line={"color": color, "width": 2.5, "shape": "spline"},
        fill="tozeroy",
        fillcolor=f"rgba{color[3:-1]},0.14)" if color.startswith("rgb(") else color + "1e",
        marker={"color": color, "size": 6},
        hovertemplate="%{x}: %{y:.1f}%<extra></extra>",
    ))
    fig.update_layout(
        height=height,
        margin={"t": 4, "b": 4, "l": 4, "r": 4},
        paper_bgcolor=_TRANSPARENT,
        plot_bgcolor=_TRANSPARENT,
        font={"color": _FONT, "size": 11},
        showlegend=False,
        xaxis={
            "showgrid": False,
            "tickcolor": _TICK,
            "tickfont": {"color": _TICK, "size": 10},
            "linecolor": "rgba(167,139,250,0.20)",
            "fixedrange": True,
        },
        yaxis={
            "showgrid": True,
            "gridcolor": _GRID,
            "tickcolor": _TICK,
            "tickfont": {"color": _TICK, "size": 10},
            "linecolor": _TRANSPARENT,
            "fixedrange": True,
        },
    )
    return fig


def _bar_chart(labels: list[str], values: list[float],
               color: str = "#8B5CF6", height: int = 180) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=labels, y=values,
        marker_color=color,
        marker_line_width=0,
        hovertemplate="%{x}: %{y:.1f}%<extra></extra>",
    ))
    fig.update_layout(
        height=height,
        margin={"t": 4, "b": 4, "l": 4, "r": 4},
        paper_bgcolor=_TRANSPARENT,
        plot_bgcolor=_TRANSPARENT,
        font={"color": _FONT, "size": 11},
        showlegend=False,
        xaxis={
            "showgrid": False,
            "tickcolor": _TICK,
            "tickfont": {"color": _TICK, "size": 10},
            "linecolor": "rgba(167,139,250,0.20)",
            "fixedrange": True,
        },
        yaxis={
            "showgrid": True,
            "gridcolor": _GRID,
            "tickcolor": _TICK,
            "tickfont": {"color": _TICK, "size": 10},
            "linecolor": _TRANSPARENT,
            "fixedrange": True,
        },
        bargap=0.25,
    )
    return fig


_CHART_CFG = {"displayModeBar": False}


def render_performance_history(user: dict) -> None:
    page_header(
        "Performance & Interview History",
        "Track your progress, review past sessions, and identify areas for improvement.",
        "📈",
    )

    user_id = user["id"]
    stats = db.get_dashboard_stats(user_id)

    # ---- KPI Summary ----
    kpi_cols = st.columns(4)
    with kpi_cols[0]:
        metric_card("Total Interviews", str(stats["interview_count"]), icon="💼")
    with kpi_cols[1]:
        metric_card("Avg Interview Score", f"{stats['interview_avg_score']:.1f}%", icon="📊")
    with kpi_cols[2]:
        metric_card("Aptitude Tests", str(stats["aptitude_count"]), icon="🧠")
    with kpi_cols[3]:
        metric_card("Avg Aptitude Score", f"{stats['aptitude_avg_score']:.1f}%", icon="🎯")

    # ---- Tabs ----
    tab_overview, tab_interviews, tab_aptitude, tab_resumes = st.tabs([
        "📊 Overview", "💼 Interview History", "🧠 Aptitude History", "🔍 Resume History"
    ])

    with tab_overview:
        _render_overview(user_id, stats)

    with tab_interviews:
        _render_interview_history(user_id)

    with tab_aptitude:
        _render_aptitude_history(user_id)

    with tab_resumes:
        _render_resume_history(user_id)


def _render_overview(user_id: int, stats: dict) -> None:
    section_divider("Score Trend – Last 10 Interviews")
    trend = stats.get("score_trend", [])

    if trend:
        dates  = [r["date"][:10] for r in reversed(trend)]
        scores = [r["score"] for r in reversed(trend)]
        st.plotly_chart(
            _line_chart(dates, scores, "#8B5CF6", 220),
            use_container_width=True, config=_CHART_CFG,
        )
    else:
        empty_state(
            "📊",
            "No interview scores yet",
            "Complete interview sessions to see your score trend.",
        )

    section_divider("Aptitude Performance by Module")
    apt_results = db.get_aptitude_results(user_id, limit=100)
    if apt_results:
        module_data: dict = {}
        for r in apt_results:
            m = r["module"]
            if m not in module_data:
                module_data[m] = []
            module_data[m].append(r["score"])

        mod_labels = list(module_data.keys())
        mod_avgs   = [sum(v) / len(v) for v in module_data.values()]
        st.plotly_chart(
            _bar_chart(mod_labels, mod_avgs, "#7C3AED", 200),
            use_container_width=True, config=_CHART_CFG,
        )
    else:
        empty_state("🧠", "No aptitude data", "Complete aptitude tests to see module scores.")

    section_divider("Weak Topic Analysis")
    _render_weak_topics(user_id)


def _render_weak_topics(user_id: int) -> None:
    interviews  = db.get_interview_sessions(user_id, limit=50)
    apt_results = db.get_aptitude_results(user_id, limit=50)

    weak_areas = []

    for session in interviews:
        if (session.get("overall_score") or 0) < 50:
            weak_areas.append({
                "area":  f"Technical: {session['role']}",
                "score": session.get("overall_score") or 0,
                "date":  session["created_at"][:10],
            })

    for r in apt_results:
        if r.get("score", 100) < 50:
            weak_areas.append({
                "area":  f"Aptitude: {r['module']}",
                "score": r["score"],
                "date":  r["created_at"][:10],
            })

    if not weak_areas:
        st.markdown(
            "<div style='text-align:center;padding:1.5rem;'>"
            "<div style='font-size:2rem;margin-bottom:0.5rem;'>🎉</div>"
            "<div style='color:#10B981;font-weight:600;'>No significant weak areas detected!</div>"
            "<div style='font-size:0.8rem;color:#5C5478;margin-top:0.25rem;'>"
            "Keep practising to maintain your performance.</div>"
            "</div>",
            unsafe_allow_html=True,
        )
        return

    for wa in sorted(weak_areas, key=lambda x: x["score"])[:8]:
        col_a, col_b, col_c = st.columns([3, 1, 1])
        with col_a:
            st.markdown(f"⚠️ **{wa['area']}**")
        with col_b:
            colour = "orange" if wa["score"] >= 30 else "red"
            st.markdown(
                f"<span class='it-badge it-badge-{colour}'>{wa['score']:.0f}%</span>",
                unsafe_allow_html=True,
            )
        with col_c:
            st.markdown(
                f"<span style='font-size:0.75rem;color:#64748b;'>{wa['date']}</span>",
                unsafe_allow_html=True,
            )
        st.divider()


def _render_interview_history(user_id: int) -> None:
    sessions = db.get_interview_sessions(user_id, limit=50)
    if not sessions:
        empty_state("💼", "No interview history", "Complete interview sessions to see them here.")
        return

    section_divider("All Interview Sessions")

    if len(sessions) >= 3:
        sc_labels = [f"#{i+1}" for i in range(len(sessions))]
        sc_values = [s.get("overall_score") or 0 for s in sessions]
        st.plotly_chart(
            _bar_chart(sc_labels, sc_values, "#8B5CF6", 150),
            use_container_width=True, config=_CHART_CFG,
        )

    for s in sessions:
        score = s.get("overall_score") or 0
        with st.expander(
            f"💼 {s['role']} – {s['difficulty']} | {s['created_at'][:10]} | Score: {score:.0f}%"
        ):
            sc1, sc2 = st.columns([1, 3])
            with sc1:
                score_gauge(score, "Score")
            with sc2:
                detail = db.get_interview_session_detail(s["id"], user_id)
                if detail:
                    st.markdown(f"**Role:** {detail['role']}")
                    st.markdown(f"**Difficulty:** {detail['difficulty']}")
                    st.markdown(f"**Date:** {detail['created_at'][:19]}")
                    if detail.get("evaluation_json"):
                        try:
                            eval_text = json.loads(detail["evaluation_json"]).get("text", "")
                        except Exception:
                            eval_text = detail["evaluation_json"]
                        if eval_text:
                            st.markdown("**AI Evaluation:**")
                            ai_response_box(eval_text[:1000] + ("..." if len(eval_text) > 1000 else ""))


def _render_aptitude_history(user_id: int) -> None:
    results = db.get_aptitude_results(user_id, limit=50)
    if not results:
        empty_state("🧠", "No aptitude history", "Complete aptitude tests to track your progress.")
        return

    section_divider("Aptitude Test Results")

    if len(results) >= 3:
        rev = list(reversed(results))
        apt_labels = [r["created_at"][:10] for r in rev]
        apt_scores = [r["score"] for r in rev]
        st.plotly_chart(
            _line_chart(apt_labels, apt_scores, "#22D3EE", 150),
            use_container_width=True, config=_CHART_CFG,
        )

    for r in results:
        score = r.get("score") or 0
        col_a, col_b, col_c, col_d = st.columns([2, 1, 1, 1])
        with col_a:
            st.markdown(f"**{r['module']}**")
        with col_b:
            colour = "green" if score >= 70 else "orange" if score >= 40 else "red"
            st.markdown(
                f"<span class='it-badge it-badge-{colour}'>{score:.0f}%</span>",
                unsafe_allow_html=True,
            )
        with col_c:
            st.markdown(
                f"<span style='font-size:0.8rem;color:#64748b;'>{r['correct']}/{r['total_questions']}</span>",
                unsafe_allow_html=True,
            )
        with col_d:
            st.markdown(
                f"<span style='font-size:0.75rem;color:#475569;'>{r['created_at'][:10]}</span>",
                unsafe_allow_html=True,
            )
        st.divider()


def _render_resume_history(user_id: int) -> None:
    analyses = db.get_resume_analyses(user_id, limit=20)
    if not analyses:
        empty_state("🔍", "No resume analyses", "Analyse resumes to track your ATS scores over time.")
        return

    section_divider("Resume ATS Scores Over Time")

    if len(analyses) >= 2:
        rev = list(reversed(analyses))
        res_labels = [a["created_at"][:10] for a in rev]
        res_scores = [a.get("ats_score") or 0 for a in rev]
        st.plotly_chart(
            _line_chart(res_labels, res_scores, "#EC4899", 150),
            use_container_width=True, config=_CHART_CFG,
        )

    for a in analyses:
        score = a.get("ats_score") or 0
        col_a, col_b, col_c = st.columns([3, 1, 1])
        with col_a:
            st.markdown(f"📄 **{a.get('filename') or 'Resume'}**")
        with col_b:
            colour = "green" if score >= 80 else "blue" if score >= 60 else "orange" if score >= 40 else "red"
            st.markdown(
                f"<span class='it-badge it-badge-{colour}'>{score:.0f}%</span>",
                unsafe_allow_html=True,
            )
        with col_c:
            st.markdown(
                f"<span style='font-size:0.75rem;color:#475569;'>{a['created_at'][:10]}</span>",
                unsafe_allow_html=True,
            )
        st.divider()
