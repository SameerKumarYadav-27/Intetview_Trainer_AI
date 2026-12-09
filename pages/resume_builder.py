"""
pages/resume_builder.py – Resume Builder page.

Integrates: RESUME BUILDER tool via watsonx Orchestrate.
Features: multi-section form, AI content generation, PDF export, template selection.
"""

import json
import logging
import streamlit as st
from fpdf import FPDF

import database as db
from ui_components import (
    page_header, alert, section_divider,
    ai_response_box, ai_not_configured_banner, empty_state, badge,
)
import watsonx_client as wxc

logger = logging.getLogger(__name__)

TEMPLATES = ["Professional Classic", "Modern Minimalist", "Creative Bold", "ATS Optimised"]

SKILL_CATEGORIES = [
    "Programming Languages", "Frameworks & Libraries",
    "Databases", "Cloud & DevOps", "Tools & IDEs",
    "Soft Skills", "Certifications", "Languages",
]


def _generate_resume_pdf(resume_text: str) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    effective_width = pdf.w - pdf.l_margin - pdf.r_margin

    replacements = {
        "\u2022": "-",
        "\u2013": "-",
        "\u2014": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
    }
    clean = resume_text or ""
    for bad, good in replacements.items():
        clean = clean.replace(bad, good)
    clean = clean.encode("latin-1", "replace").decode("latin-1")

    for line in clean.splitlines():
        stripped = line.strip()
        pdf.set_x(pdf.l_margin)
        if not stripped:
            pdf.ln(4)
        elif stripped.startswith("#") or (stripped.isupper() and len(stripped) < 45):
            heading = stripped.lstrip("# ").strip()
            if heading:
                pdf.set_font("Helvetica", style="B", size=13)
                pdf.multi_cell(effective_width, 7, heading)
                pdf.set_font("Helvetica", size=11)
        else:
            pdf.multi_cell(effective_width, 6, stripped.replace("**", ""))

    return bytes(pdf.output())


def render_resume_builder(user: dict) -> None:
    page_header(
        "Resume Builder",
        "Create an ATS-friendly professional resume with AI-powered content suggestions.",
        "📝",
    )

    if not wxc.is_configured():
        ai_not_configured_banner()

    user_id = user["id"]

    tab_build, tab_saved = st.tabs(["📝 Build Resume", "📂 Saved Resumes"])

    with tab_build:
        _render_build_tab(user_id, user)

    with tab_saved:
        _render_saved_tab(user_id)


def _render_build_tab(user_id: int, user: dict) -> None:
    # ---- Personal Information ----
    section_divider("Personal Information")
    col1, col2 = st.columns(2)
    with col1:
        full_name = st.text_input("Full Name *", value=user.get("full_name", ""), key="rb_name")
        email = st.text_input("Email *", value=user.get("email", ""), key="rb_email")
        phone = st.text_input("Phone Number", placeholder="+44 7700 900000", key="rb_phone")
    with col2:
        location = st.text_input("Location", placeholder="London, UK", key="rb_location")
        linkedin = st.text_input("LinkedIn URL", placeholder="linkedin.com/in/yourname", key="rb_linkedin")
        github = st.text_input("GitHub / Portfolio", placeholder="github.com/yourname", key="rb_github")

    target_role = st.text_input(
        "Target Role / Professional Title *",
        placeholder="Senior Software Engineer",
        key="rb_target_role",
    )
    summary = st.text_area(
        "Professional Summary",
        placeholder="A brief 2-3 sentence overview of your experience and goals (AI can generate this for you).",
        key="rb_summary",
    )

    # ---- Education ----
    section_divider("Education")
    edu_entries = st.session_state.get("rb_edu_entries", 1)

    education_list = []
    for i in range(edu_entries):
        with st.expander(f"🎓 Education Entry {i+1}", expanded=(i == 0)):
            ec1, ec2 = st.columns(2)
            with ec1:
                degree = st.text_input("Degree / Qualification", key=f"rb_edu_degree_{i}",
                                       placeholder="B.Sc. Computer Science")
                institution = st.text_input("Institution", key=f"rb_edu_inst_{i}",
                                            placeholder="University of London")
            with ec2:
                grad_year = st.text_input("Graduation Year", key=f"rb_edu_year_{i}",
                                          placeholder="2023")
                grade = st.text_input("Grade / GPA (optional)", key=f"rb_edu_grade_{i}",
                                      placeholder="First Class / 3.9 GPA")
            edu_desc = st.text_area("Relevant Modules / Achievements", key=f"rb_edu_desc_{i}",
                                    placeholder="Relevant coursework, dissertation...")
            education_list.append({
                "degree": degree, "institution": institution,
                "year": grad_year, "grade": grade, "description": edu_desc,
            })

    if st.button("➕ Add Another Education Entry", key="rb_add_edu", type="secondary"):
        st.session_state.rb_edu_entries = edu_entries + 1
        st.rerun()

    # ---- Work Experience ----
    section_divider("Work Experience")
    exp_entries = st.session_state.get("rb_exp_entries", 1)

    experience_list = []
    for i in range(exp_entries):
        with st.expander(f"💼 Experience Entry {i+1}", expanded=(i == 0)):
            xc1, xc2 = st.columns(2)
            with xc1:
                job_title = st.text_input("Job Title", key=f"rb_exp_title_{i}",
                                          placeholder="Software Engineer")
                company_name = st.text_input("Company", key=f"rb_exp_company_{i}",
                                              placeholder="Acme Corp")
            with xc2:
                start_date = st.text_input("Start Date", key=f"rb_exp_start_{i}",
                                           placeholder="Jan 2022")
                end_date = st.text_input("End Date", key=f"rb_exp_end_{i}",
                                         placeholder="Present")
            responsibilities = st.text_area(
                "Responsibilities & Achievements",
                key=f"rb_exp_resp_{i}",
                placeholder=(
                    "• Led development of REST APIs serving 50k daily users\n"
                    "• Reduced deployment time by 40% through CI/CD automation\n"
                    "• Mentored 3 junior developers..."
                ),
            )
            experience_list.append({
                "title": job_title, "company": company_name,
                "start": start_date, "end": end_date,
                "responsibilities": responsibilities,
            })

    if st.button("➕ Add Another Experience Entry", key="rb_add_exp", type="secondary"):
        st.session_state.rb_exp_entries = exp_entries + 1
        st.rerun()

    # ---- Skills ----
    section_divider("Skills")
    skill_cols = st.columns(2)
    skills_data = {}
    for i, cat in enumerate(SKILL_CATEGORIES):
        with skill_cols[i % 2]:
            skills_data[cat] = st.text_input(
                cat,
                key=f"rb_skill_{cat}",
                placeholder="Comma-separated values...",
            )

    # ---- Projects ----
    section_divider("Projects")
    proj_entries = st.session_state.get("rb_proj_entries", 1)
    project_list = []
    for i in range(proj_entries):
        with st.expander(f"🚀 Project {i+1}", expanded=(i == 0)):
            pc1, pc2 = st.columns([2, 1])
            with pc1:
                proj_name = st.text_input("Project Name", key=f"rb_proj_name_{i}")
                proj_tech = st.text_input("Technologies Used", key=f"rb_proj_tech_{i}",
                                          placeholder="Python, React, PostgreSQL...")
            with pc2:
                proj_url = st.text_input("Project URL / GitHub", key=f"rb_proj_url_{i}")
            proj_desc = st.text_area("Description & Impact", key=f"rb_proj_desc_{i}")
            project_list.append({
                "name": proj_name, "tech": proj_tech,
                "url": proj_url, "description": proj_desc,
            })

    if st.button("➕ Add Another Project", key="rb_add_proj", type="secondary"):
        st.session_state.rb_proj_entries = proj_entries + 1
        st.rerun()

    # ---- Certifications & Achievements ----
    section_divider("Certifications & Achievements")
    certifications = st.text_area(
        "Certifications",
        placeholder="AWS Certified Solutions Architect (2023)\nIBM Data Science Professional Certificate",
        key="rb_certs",
    )
    achievements = st.text_area(
        "Awards & Achievements",
        placeholder="Hackathon winner, Dean's List, Open source contributor...",
        key="rb_achievements",
    )

    # ---- Template & AI ----
    section_divider("Generate & Save")
    col_t, col_n = st.columns(2)
    with col_t:
        template = st.selectbox("Resume Template", TEMPLATES, key="rb_template")
    with col_n:
        resume_name = st.text_input(
            "Save As",
            placeholder="My Software Engineer Resume",
            key="rb_save_name",
        )

    btn_col1, btn_col2 = st.columns(2)

    with btn_col1:
        if st.button("🤖 Enhance with AI", type="primary", key="rb_ai_enhance", use_container_width=True):
            if not wxc.is_configured():
                alert("AI enhancement requires watsonx Orchestrate credentials.", "error")
            else:
                resume_data = _collect_resume_data(
                    full_name, email, phone, location, linkedin, github,
                    target_role, summary, education_list, experience_list,
                    skills_data, project_list, certifications, achievements,
                )
                with st.spinner("🤖 Enhancing your resume content with AI..."):
                    try:
                        client = wxc.get_client()
                        enhanced = client.build_resume_content(json.dumps(resume_data, indent=2))
                        st.session_state.rb_enhanced = enhanced
                        alert("Resume content enhanced! See suggestions below.", "success")
                    except Exception as e:
                        logger.exception("Resume build error")
                        alert(f"AI enhancement error: {e}", "error")

    with btn_col2:
        if st.button("💾 Save Resume", type="secondary", key="rb_save", use_container_width=True):
            if not full_name or not email or not target_role:
                alert("Please fill in Full Name, Email, and Target Role before saving.", "warning")
            elif not resume_name.strip():
                alert("Please provide a name for this resume.", "warning")
            else:
                resume_data = _collect_resume_data(
                    full_name, email, phone, location, linkedin, github,
                    target_role, summary, education_list, experience_list,
                    skills_data, project_list, certifications, achievements,
                )
                db.save_resume(
                    user_id=user_id,
                    resume_name=resume_name,
                    resume_json=json.dumps(resume_data),
                    template=template,
                )
                alert(f"Resume '{resume_name}' saved successfully!", "success")

    # ---- AI enhanced output ----
    if "rb_enhanced" in st.session_state and st.session_state.rb_enhanced:
        section_divider("AI-Enhanced Resume Content")
        st.markdown(
            f"""
            <div style="margin-bottom:0.75rem;">
                {badge("AI Enhanced", "blue")}
                &nbsp;
                {badge(template, "purple")}
            </div>
            """,
            unsafe_allow_html=True,
        )
        ai_response_box(st.session_state.rb_enhanced)

        st.download_button(
            label="📄 Export as PDF",
            data=_generate_resume_pdf(st.session_state.rb_enhanced),
            file_name="resume.pdf",
            mime="application/pdf",
            key="rb_download_pdf",
        )

        if st.button("🗑️ Clear AI Output", key="rb_clear_ai", type="secondary"):
            del st.session_state["rb_enhanced"]
            st.rerun()


def _render_saved_tab(user_id: int) -> None:
    resumes = db.get_saved_resumes(user_id)
    if not resumes:
        empty_state(
            "📂",
            "No saved resumes",
            "Build and save your first resume using the 'Build Resume' tab.",
        )
        return

    for r in resumes:
        col_a, col_b, col_c = st.columns([3, 1, 1])
        with col_a:
            st.markdown(f"📄 **{r['resume_name']}**")
            st.markdown(
                f"<span style='font-size:0.75rem; color:#64748b;'>{r['template']} · Updated {r['updated_at'][:10]}</span>",
                unsafe_allow_html=True,
            )
        with col_b:
            if st.button("View", key=f"rb_view_{r['id']}", type="secondary"):
                detail = db.get_resume_by_id(r["id"], user_id)
                if detail:
                    st.session_state.rb_view_resume = detail
                    st.rerun()
        with col_c:
            pass  # future: delete button
        st.divider()

    if "rb_view_resume" in st.session_state:
        detail = st.session_state.rb_view_resume
        section_divider(f"Resume: {detail['resume_name']}")
        try:
            data = json.loads(detail["resume_json"])
            st.json(data)
        except Exception:
            st.text(detail["resume_json"])
        if st.button("Close", key="rb_close_resume", type="secondary"):
            del st.session_state["rb_view_resume"]
            st.rerun()


def _collect_resume_data(
    full_name, email, phone, location, linkedin, github,
    target_role, summary, education_list, experience_list,
    skills_data, project_list, certifications, achievements,
) -> dict:
    return {
        "personal": {
            "name": full_name, "email": email, "phone": phone,
            "location": location, "linkedin": linkedin, "github": github,
            "target_role": target_role, "summary": summary,
        },
        "education": education_list,
        "experience": experience_list,
        "skills": skills_data,
        "projects": project_list,
        "certifications": certifications,
        "achievements": achievements,
    }
