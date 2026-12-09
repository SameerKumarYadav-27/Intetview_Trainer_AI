"""
pages/dashboard.py – 3-Row SaaS Dashboard for Interview Trainer AI.

All charts use plotly.graph_objects. No pandas or altair dependency.

Layout:
  Header Row  : Greeting + quick-action pill buttons
  Row 1       : 4 KPI stat cards with Plotly sparklines
  Row 2       : Interview Performance Trend (Plotly) + AI Readiness Gauge (Plotly)
  Row 3       : 4 quick-launch tool cards
  Footer      : Recent activity feed
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

import plotly.graph_objects as go
import streamlit as st

import database as db
from ui_components import (
    section_divider,
    section_title,
    empty_state,
    timeline_item,
)

# ──────────────────────────────────────────────────────────────────────────────
# Chart theme constants
# ──────────────────────────────────────────────────────────────────────────────
_TRANSPARENT = "rgba(0,0,0,0)"
_PAPER_BG    = "rgba(22,14,42,0)"
_GRID        = "rgba(167,139,250,0.10)"
_TICK_COLOR  = "#9D92BD"
_FONT_COLOR  = "#F3F0FF"


# ──────────────────────────────────────────────────────────────────────────────
# Sparkline helper (mini 40 px tall, no axes)
# ──────────────────────────────────────────────────────────────────────────────

def _sparkline(values: list[float], color: str) -> go.Figure:
    """Return a minimal Plotly sparkline figure with transparent background."""
    xs = list(range(len(values)))
    fig = go.Figure()
    # Filled area
    fig.add_trace(go.Scatter(
        x=xs, y=values,
        mode="lines",
        line={"color": color, "width": 2, "shape": "spline"},
        fill="tozeroy",
        fillcolor=color.replace(")", ",0.12)").replace("rgb", "rgba") if color.startswith("rgb") else color + "1e",
        hoverinfo="none",
    ))
    fig.update_layout(
        height=42,
        margin={"t": 0, "b": 0, "l": 0, "r": 0},
        paper_bgcolor=_TRANSPARENT,
        plot_bgcolor=_TRANSPARENT,
        xaxis={"visible": False, "fixedrange": True},
        yaxis={"visible": False, "fixedrange": True},
        showlegend=False,
    )
    return fig


# ──────────────────────────────────────────────────────────────────────────────
# KPI card with embedded sparkline
# ──────────────────────────────────────────────────────────────────────────────

def _kpi_sparkline_card(
    title: str,
    value: str,
    icon: str,
    spark_values: list[float],
    spark_color: str,
    delta: str = "",
    delta_good: bool = True,
) -> None:
    delta_color = "#10B981" if delta_good else "#F59E0B"
    with st.container(border=True):
        st.markdown(
            f"<div style='display:flex;align-items:center;gap:8px;margin-bottom:4px;'>"
            f"<div style='background:rgba(124,58,237,0.20);border:1px solid rgba(167,139,250,0.25);"
            f"border-radius:8px;width:32px;height:32px;display:flex;align-items:center;"
            f"justify-content:center;font-size:1rem;'>{icon}</div>"
            f"<span style='font-size:0.72rem;font-weight:600;color:#9D92BD;"
            f"text-transform:uppercase;letter-spacing:0.06em;'>{title}</span>"
            f"</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            f"<div style='font-size:1.9rem;font-weight:800;color:#F3F0FF;"
            f"line-height:1.1;margin-bottom:2px;'>{value}</div>",
            unsafe_allow_html=True,
        )
        if delta:
            st.markdown(
                f"<span style='font-size:0.72rem;font-weight:700;color:{delta_color};"
                f"background:rgba(16,185,129,0.10);border-radius:12px;padding:1px 8px;'>{delta}</span>",
                unsafe_allow_html=True,
            )
        if len(spark_values) >= 2:
            st.plotly_chart(
                _sparkline(spark_values, spark_color),
                use_container_width=True,
                config={"displayModeBar": False},
            )


# ──────────────────────────────────────────────────────────────────────────────
# Full-width Interview Performance Trend line chart
# ──────────────────────────────────────────────────────────────────────────────

def _trend_chart(dates: list[str], scores: list[float]) -> go.Figure:
    fig = go.Figure()
    # Filled area beneath the line
    fig.add_trace(go.Scatter(
        x=dates, y=scores,
        mode="lines+markers",
        line={"color": "#8B5CF6", "width": 2.5, "shape": "spline"},
        fill="tozeroy",
        fillcolor="rgba(139,92,246,0.14)",
        marker={"color": "#C4B5FD", "size": 7},
        hovertemplate="%{x}: %{y:.1f}%<extra></extra>",
        name="Score",
    ))
    fig.update_layout(
        height=230,
        margin={"t": 8, "b": 8, "l": 4, "r": 4},
        paper_bgcolor=_TRANSPARENT,
        plot_bgcolor=_TRANSPARENT,
        font={"color": _FONT_COLOR, "size": 11},
        showlegend=False,
        xaxis={
            "showgrid": False,
            "tickcolor": _TICK_COLOR,
            "tickfont": {"color": _TICK_COLOR, "size": 11},
            "linecolor": "rgba(167,139,250,0.20)",
            "fixedrange": True,
        },
        yaxis={
            "range": [0, 105],
            "showgrid": True,
            "gridcolor": _GRID,
            "tickcolor": _TICK_COLOR,
            "tickfont": {"color": _TICK_COLOR, "size": 11},
            "linecolor": "rgba(0,0,0,0)",
            "nticks": 6,
            "fixedrange": True,
        },
    )
    return fig


# ──────────────────────────────────────────────────────────────────────────────
# Semi-circular AI Readiness Gauge
# ──────────────────────────────────────────────────────────────────────────────

def _gauge_chart(score: float) -> go.Figure:
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={
            "font": {"color": _FONT_COLOR, "size": 36, "family": "Segoe UI"},
            "suffix": "%",
        },
        title={
            "text": "Overall Score",
            "font": {"color": _TICK_COLOR, "size": 13},
        },
        gauge={
            "axis": {
                "range": [0, 100],
                "tickcolor": "#5C5478",
                "tickfont": {"color": _TICK_COLOR, "size": 10},
                "dtick": 25,
            },
            "bar": {"color": _TRANSPARENT, "thickness": 0},
            "bgcolor": _TRANSPARENT,
            "borderwidth": 0,
            "steps": [
                {"range": [0,  34], "color": "rgba(34,211,238,0.70)"},
                {"range": [34, 67], "color": "rgba(139,92,246,0.80)"},
                {"range": [67,100], "color": "rgba(236,72,153,0.85)"},
            ],
            "threshold": {
                "line": {"color": _FONT_COLOR, "width": 3},
                "thickness": 0.80,
                "value": score,
            },
        },
    ))
    fig.update_layout(
        height=230,
        margin={"t": 20, "b": 10, "l": 20, "r": 20},
        paper_bgcolor=_TRANSPARENT,
        plot_bgcolor=_TRANSPARENT,
        font={"color": _FONT_COLOR},
    )
    return fig


# ──────────────────────────────────────────────────────────────────────────────
# Main render function
# ──────────────────────────────────────────────────────────────────────────────

def render_dashboard(user: dict) -> None:
    user_id: int = user["id"]
    full_name: str = user.get("full_name", "there")

    # ── Fetch data ────────────────────────────────────────────────────────────
    stats: dict[str, Any] = db.get_dashboard_stats(user_id)
    activity = db.get_recent_activity(user_id, limit=6)
    apt_results = db.get_aptitude_results(user_id, limit=20)

    interview_count: int   = stats.get("interview_count", 0)
    interview_avg: float   = stats.get("interview_avg_score", 0.0)
    aptitude_count: int    = stats.get("aptitude_count", 0)
    aptitude_avg: float    = stats.get("aptitude_avg_score", 0.0)
    resume_analyses: int   = stats.get("resume_analyses", 0)
    roadmaps_created: int  = stats.get("roadmaps_created", 0)
    score_trend: list      = stats.get("score_trend", [])

    # ── Derived metrics ───────────────────────────────────────────────────────
    questions_solved  = interview_count * 10 + aptitude_count * 10
    total_activities  = interview_count + aptitude_count + resume_analyses + roadmaps_created
    readiness         = min(total_activities * 5, 100)

    tech_score   = round(interview_avg)
    apt_score    = round(aptitude_avg)
    resume_score = min(resume_analyses * 25, 100)
    comm_score   = round((tech_score + apt_score) / 2) if (tech_score + apt_score) else 0

    # Sparkline series — always ≥2 points
    interview_spark: list[float] = [r["score"] for r in score_trend] if score_trend else [0, 0]
    if len(interview_spark) < 2:
        interview_spark += [0.0] * (2 - len(interview_spark))

    aptitude_spark: list[float] = [r["score"] for r in apt_results] if apt_results else [0, 0]
    if len(aptitude_spark) < 2:
        aptitude_spark += [0.0] * (2 - len(aptitude_spark))

    streak_spark: list[float] = [
        min(i * 2.0, float(min(total_activities, 30)))
        for i in range(max(len(interview_spark), 2))
    ]

    # ══════════════════════════════════════════════════════════════════════════
    # HEADER ROW
    # ══════════════════════════════════════════════════════════════════════════
    hdr_left, hdr_right = st.columns([2, 1])

    with hdr_left:
        st.markdown(
            f"<h1 style='font-size:1.9rem;font-weight:800;color:#F3F0FF;"
            f"margin-bottom:2px;'>👋 Welcome back, {full_name}</h1>",
            unsafe_allow_html=True,
        )
        st.markdown(
            "<p style='color:#9D92BD;font-size:0.9rem;margin-top:0;'>"
            "Your AI-powered career preparation hub — powered by IBM watsonx Orchestrate</p>",
            unsafe_allow_html=True,
        )

    with hdr_right:
        st.write("")
        qa_col1, qa_col2 = st.columns(2)
        with qa_col1:
            if st.button("💼 Interview", key="hdr_qa_interview", use_container_width=True):
                st.session_state.current_page = "Technical Interview"
                st.rerun()
            if st.button("🗺️ Roadmap", key="hdr_qa_roadmap",
                         use_container_width=True, type="secondary"):
                st.session_state.current_page = "Career Roadmap"
                st.rerun()
        with qa_col2:
            if st.button("🧠 Aptitude", key="hdr_qa_aptitude", use_container_width=True):
                st.session_state.current_page = "Aptitude Training"
                st.rerun()
            if st.button("📝 Resume", key="hdr_qa_resume",
                         use_container_width=True, type="secondary"):
                st.session_state.current_page = "Resume Builder"
                st.rerun()

    st.markdown(
        "<hr style='border:none;border-top:1px solid rgba(167,139,250,0.18);margin:0.75rem 0 1.25rem;'>",
        unsafe_allow_html=True,
    )

    # ══════════════════════════════════════════════════════════════════════════
    # ROW 1 — 4 KPI STAT CARDS
    # ══════════════════════════════════════════════════════════════════════════
    k1, k2, k3, k4 = st.columns(4)

    with k1:
        _kpi_sparkline_card(
            title="Sessions Completed",
            value=str(interview_count),
            icon="💼",
            spark_values=interview_spark,
            spark_color="#8B5CF6",
            delta=f"+{interview_count}" if interview_count else "Start now",
            delta_good=interview_count > 0,
        )

    with k2:
        _kpi_sparkline_card(
            title="Questions Solved",
            value=str(questions_solved),
            icon="🎯",
            spark_values=aptitude_spark,
            spark_color="#22D3EE",
            delta=f"+{questions_solved}" if questions_solved else "0 so far",
            delta_good=questions_solved > 0,
        )

    with k3:
        avg_display = f"{interview_avg:.0f}%" if interview_count > 0 else "—"
        _kpi_sparkline_card(
            title="Avg Accuracy",
            value=avg_display,
            icon="📊",
            spark_values=interview_spark[:],
            spark_color="#EC4899",
            delta=(
                "🟢 Strong" if interview_avg >= 70
                else "🟡 Growing" if interview_avg >= 40
                else ("🔴 New" if interview_count == 0 else "🔴 Practice more")
            ),
            delta_good=interview_avg >= 70,
        )

    with k4:
        _kpi_sparkline_card(
            title="Readiness Streak",
            value=f"{readiness}%",
            icon="🔥",
            spark_values=streak_spark,
            spark_color="#F59E0B",
            delta=f"{total_activities} activities" if total_activities else "Let's start!",
            delta_good=total_activities >= 5,
        )

    st.write("")

    # ══════════════════════════════════════════════════════════════════════════
    # ROW 2 — TREND CHART + READINESS GAUGE
    # ══════════════════════════════════════════════════════════════════════════
    chart_col, gauge_col = st.columns([1.6, 1])

    with chart_col:
        with st.container(border=True):
            section_title("📈 Interview Performance Trend")
            non_zero = [r for r in score_trend if r.get("score", 0) > 0]
            if len(non_zero) >= 2:
                trend_dates = [
                    datetime.strptime(r["date"][:19], "%Y-%m-%d %H:%M:%S").strftime("%d %b")
                    for r in reversed(score_trend)
                ]
                trend_scores = [r["score"] for r in reversed(score_trend)]
                st.plotly_chart(
                    _trend_chart(trend_dates, trend_scores),
                    use_container_width=True,
                    config={"displayModeBar": False},
                )
            else:
                st.write("")
                empty_state(
                    "📈",
                    "No trend data yet",
                    "Complete at least 2 interview sessions to see your performance trend.",
                )
                st.write("")

    with gauge_col:
        with st.container(border=True):
            section_title("🧭 AI Readiness Index")
            st.plotly_chart(
                _gauge_chart(float(readiness)),
                use_container_width=True,
                config={"displayModeBar": False},
            )
            # 2×2 sub-metric breakdown
            sm1, sm2 = st.columns(2)
            sub_metrics = [
                (sm1, "Technical",  tech_score,   "#8B5CF6"),
                (sm2, "Aptitude",   apt_score,    "#22D3EE"),
                (sm1, "Resume ATS", resume_score, "#EC4899"),
                (sm2, "Comms",      comm_score,   "#F59E0B"),
            ]
            for col, label, val, color in sub_metrics:
                with col:
                    st.markdown(
                        f"<div style='text-align:center;padding:0.4rem 0;'>"
                        f"<div style='font-size:1.1rem;font-weight:800;color:{color};'>{val}%</div>"
                        f"<div style='font-size:0.68rem;color:#9D92BD;text-transform:uppercase;"
                        f"letter-spacing:0.06em;'>{label}</div>"
                        f"</div>",
                        unsafe_allow_html=True,
                    )

    st.write("")

    # ══════════════════════════════════════════════════════════════════════════
    # ROW 3 — QUICK-LAUNCH TOOL CARDS
    # ══════════════════════════════════════════════════════════════════════════
    section_divider("Quick-Launch AI Tools")

    tool_cols = st.columns(4)
    tools = [
        ("💼", "Technical Interview",
         "Generate role-specific questions with model answers.",
         "Technical Interview", "#8B5CF6"),
        ("🗺️", "Career Roadmap",
         "Build a personalised week-by-week learning plan.",
         "Career Roadmap", "#22D3EE"),
        ("🧠", "Aptitude Training",
         "Sharpen quant, logical and verbal reasoning skills.",
         "Aptitude Training", "#EC4899"),
        ("📝", "Resume Builder",
         "Craft an ATS-optimised resume with AI assistance.",
         "Resume Builder", "#F59E0B"),
    ]

    for col, (icon, label, desc, page_key, accent) in zip(tool_cols, tools):
        with col:
            with st.container(border=True):
                st.markdown(
                    f"<div style='display:flex;flex-direction:column;align-items:center;"
                    f"padding:0.5rem 0 0.25rem;'>"
                    f"<div style='background:rgba(124,58,237,0.18);"
                    f"border:1px solid {accent}55;border-radius:12px;"
                    f"width:48px;height:48px;display:flex;align-items:center;"
                    f"justify-content:center;font-size:1.5rem;"
                    f"box-shadow:0 0 14px {accent}44;margin-bottom:0.5rem;'>{icon}</div>"
                    f"<div style='font-size:0.875rem;font-weight:700;color:#E9D5FF;"
                    f"margin-bottom:0.2rem;'>{label}</div>"
                    f"<div style='font-size:0.75rem;color:#9D92BD;text-align:center;"
                    f"line-height:1.4;'>{desc}</div>"
                    f"</div>",
                    unsafe_allow_html=True,
                )
                if st.button(
                    "Launch →",
                    key=f"tool_launch_{page_key}",
                    use_container_width=True,
                    type="secondary",
                ):
                    st.session_state.current_page = page_key
                    st.rerun()

    # ══════════════════════════════════════════════════════════════════════════
    # RECENT ACTIVITY — only rendered when records exist
    # ══════════════════════════════════════════════════════════════════════════
    if activity:
        section_divider("Recent Activity")
        type_icons = {
            "interview_session": "💼",
            "resume_analysis":   "🔍",
            "career_roadmap":    "🗺️",
            "aptitude_test":     "🧠",
            "resume_saved":      "📝",
        }
        for item in activity:
            icon = type_icons.get(item["activity_type"], "📌")
            raw_dt = item["created_at"]
            try:
                dt = datetime.strptime(raw_dt[:19], "%Y-%m-%d %H:%M:%S")
                display_dt = dt.strftime("%d %b %Y, %H:%M")
            except Exception:
                display_dt = raw_dt
            timeline_item(item["description"], display_dt, icon)
