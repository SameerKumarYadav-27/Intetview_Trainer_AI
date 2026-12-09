"""
pages/resume_analyzer.py – Resume Analyzer page.

Integrates: RESUME ANALYZER tool via watsonx Orchestrate.
Supports: PDF, DOCX, TXT file uploads with text extraction.
"""

import io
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

MAX_FILE_MB = 5


def render_resume_analyzer(user: dict) -> None:
    page_header(
        "Resume Analyzer",
        "Upload your resume for instant ATS compatibility scoring and actionable improvements.",
        "🔍",
    )

    if not wxc.is_configured():
        ai_not_configured_banner()

    user_id = user["id"]

    tab_analyze, tab_history = st.tabs(["🔍 Analyze Resume", "📂 Analysis History"])

    with tab_analyze:
        _render_analyze_tab(user_id)

    with tab_history:
        _render_history_tab(user_id)


def _render_analyze_tab(user_id: int) -> None:
    # Upload section
    with st.container(border=True):
        section_title("📂 Upload Your Resume")
        section_subtitle("Supported formats: PDF, DOCX, TXT · Max size: 5 MB")
        uploaded_file = st.file_uploader(
            "Drop your resume here or click to browse",
            type=["pdf", "docx", "txt"],
            key="ra_upload",
            help="PDF, DOCX, and TXT files are supported. Maximum 5 MB.",
        )

    if uploaded_file is not None:
        file_size_mb = uploaded_file.size / (1024 * 1024)
        if file_size_mb > MAX_FILE_MB:
            alert(f"File too large ({file_size_mb:.1f} MB). Maximum allowed is {MAX_FILE_MB} MB.", "error")
            return

        st.markdown(
            f"""
            <div style="display:flex; align-items:center; gap:10px; margin:0.75rem 0;">
                📄
                <div>
                    <div style="font-size:0.875rem; color:#e2e8f0; font-weight:600;">{uploaded_file.name}</div>
                    <div style="font-size:0.75rem; color:#64748b;">{file_size_mb:.2f} MB · {uploaded_file.type}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Optional: target job description for context
        target_jd = st.text_area(
            "Target Job Description (optional – improves keyword analysis)",
            placeholder="Paste the job description you are applying for to get targeted keyword recommendations...",
            key="ra_jd",
        )

        col_analyze, col_clear = st.columns([3, 1])
        with col_analyze:
            analyze_clicked = st.button(
                "🤖 Analyse with AI", type="primary", key="ra_analyze", use_container_width=True
            )
        with col_clear:
            if st.button("🗑️ Clear", key="ra_clear_upload", type="secondary", use_container_width=True):
                st.session_state.ra_result = None
                st.rerun()

        if analyze_clicked:
            if not wxc.is_configured():
                alert("AI analysis requires watsonx Orchestrate credentials.", "error")
            else:
                with st.spinner("📄 Extracting resume text..."):
                    resume_text = _extract_text(uploaded_file)

                if not resume_text or len(resume_text.strip()) < 100:
                    alert(
                        "Could not extract sufficient text from this file. "
                        "Try saving as plain text (.txt) and re-uploading.",
                        "warning",
                    )
                    return

                jd_note = (
                    f"\n\nTARGET JOB DESCRIPTION:\n{target_jd}"
                    if target_jd.strip()
                    else ""
                )
                full_text = resume_text + jd_note

                with st.spinner("🤖 Analysing resume with IBM watsonx Orchestrate..."):
                    try:
                        client = wxc.get_client()
                        analysis = client.analyze_resume(full_text)

                        ats_score = _extract_ats_score(analysis)

                        db.save_resume_analysis(
                            user_id=user_id,
                            filename=uploaded_file.name,
                            ats_score=ats_score,
                            analysis_json=json.dumps({"text": analysis}),
                        )

                        st.session_state.ra_result = {
                            "analysis": analysis,
                            "ats_score": ats_score,
                            "filename": uploaded_file.name,
                        }
                        alert("Analysis complete! See results below.", "success")
                    except wxc.ConfigurationError as e:
                        alert(str(e), "error")
                    except wxc.AuthenticationError as e:
                        alert(f"Authentication failed: {e}", "error")
                    except wxc.OrchestrateAPIError as e:
                        alert(f"AI service error: {e}", "error")
                    except Exception as e:
                        logger.exception("Resume analysis error")
                        alert(f"Unexpected error: {e}", "error")

    # ---- Results ----
    if st.session_state.get("ra_result"):
        result = st.session_state.ra_result
        section_divider("Analysis Results")

        col_score, col_meta = st.columns([1, 3])
        with col_score:
            score_gauge(result["ats_score"], "ATS Score")
        with col_meta:
            ats = result["ats_score"]
            level = "Excellent" if ats >= 80 else "Good" if ats >= 60 else "Needs Work" if ats >= 40 else "Poor"
            colour = "green" if ats >= 80 else "blue" if ats >= 60 else "orange" if ats >= 40 else "red"
            st.markdown(
                f"""
                <div class="it-card">
                    <div style="font-size:1rem; font-weight:700; color:#e2e8f0; margin-bottom:0.5rem;">
                        ATS Compatibility: {badge(level, colour)}
                    </div>
                    <div style="font-size:0.85rem; color:#94a3b8; line-height:1.6;">
                        {"✅ Your resume is well-optimised for Applicant Tracking Systems." if ats >= 80
                         else "⚡ Your resume has decent ATS compatibility but can be improved." if ats >= 60
                         else "⚠️ Your resume may be filtered by ATS. Apply the recommendations below." if ats >= 40
                         else "🔴 Your resume needs significant improvements to pass ATS screening."}
                    </div>
                    <div style="margin-top:0.5rem; font-size:0.75rem; color:#475569;">
                        File: {result['filename']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        section_divider("Detailed Analysis")
        ai_response_box(result["analysis"])

    elif not uploaded_file:
        empty_state(
            "🔍",
            "No resume uploaded",
            "Upload a PDF, DOCX, or TXT file to get your ATS score and improvement recommendations.",
        )


def _render_history_tab(user_id: int) -> None:
    analyses = db.get_resume_analyses(user_id, limit=20)
    if not analyses:
        empty_state(
            "📂",
            "No analysis history",
            "Analyse your first resume to see historical scores here.",
        )
        return

    section_divider("Analysis History")
    for a in analyses:
        score = a.get("ats_score") or 0
        col_a, col_b, col_c = st.columns([3, 1, 1])
        with col_a:
            st.markdown(f"📄 **{a['filename'] or 'Uploaded Resume'}**")
            st.markdown(
                f"<span style='font-size:0.75rem; color:#64748b;'>{a['created_at'][:10]}</span>",
                unsafe_allow_html=True,
            )
        with col_b:
            colour = "green" if score >= 80 else "blue" if score >= 60 else "orange" if score >= 40 else "red"
            st.markdown(
                f"<span class='it-badge it-badge-{colour}'>{score:.0f}%</span>",
                unsafe_allow_html=True,
            )
        with col_c:
            st.markdown(
                f"<span style='font-size:0.75rem; color:#64748b;'>ATS Score</span>",
                unsafe_allow_html=True,
            )
        st.divider()


# ---------------------------------------------------------------------------
# Text extraction helpers
# ---------------------------------------------------------------------------

def _extract_text(uploaded_file) -> str:
    """Extract text from PDF, DOCX, or TXT file."""
    name = uploaded_file.name.lower()
    content = uploaded_file.read()

    if name.endswith(".txt"):
        return _decode_safe(content)

    if name.endswith(".pdf"):
        return _extract_pdf(content)

    if name.endswith(".docx"):
        return _extract_docx(content)

    return ""


def _decode_safe(content: bytes) -> str:
    for enc in ("utf-8", "latin-1", "cp1252"):
        try:
            return content.decode(enc)
        except UnicodeDecodeError:
            continue
    return content.decode("utf-8", errors="replace")


def _extract_pdf(content: bytes) -> str:
    try:
        import pypdf  # preferred
        reader = pypdf.PdfReader(io.BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except ImportError:
        pass
    try:
        import PyPDF2
        reader = PyPDF2.PdfReader(io.BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except ImportError:
        pass
    return "[PDF text extraction requires the 'pypdf' library. Install with: pip install pypdf]"


def _extract_docx(content: bytes) -> str:
    try:
        from docx import Document
        doc = Document(io.BytesIO(content))
        return "\n".join(para.text for para in doc.paragraphs)
    except ImportError:
        return "[DOCX text extraction requires the 'python-docx' library. Install with: pip install python-docx]"
    except Exception as e:
        return f"[Error reading DOCX: {e}]"


def _extract_ats_score(analysis_text: str) -> float:
    """Parse ATS score from AI output."""
    import re
    patterns = [
        r"ats[^:]*score[^:]*:\s*(\d+(?:\.\d+)?)\s*/?\s*100",
        r"ats[^:]*score[^:]*:\s*(\d+(?:\.\d+)?)\s*%",
        r"ats[^:]*:\s*(\d+(?:\.\d+)?)",
        r"score[^:]*:\s*(\d+(?:\.\d+)?)\s*/?\s*100",
        r"(\d+(?:\.\d+)?)\s*/\s*100",
        r"(\d+(?:\.\d+)?)\s*%",
    ]
    for pat in patterns:
        m = re.search(pat, analysis_text, re.IGNORECASE)
        if m:
            val = float(m.group(1))
            if val <= 1:
                return val * 100
            return min(val, 100)
    return 0.0
