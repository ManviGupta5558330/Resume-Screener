"""
Smart HR — Resume Screener & Interview Guide
Streamlit entry point. Run with: streamlit run app.py
"""

import streamlit as st

import config
from src.llm_insights import generate_insights
from src.matcher import get_top_keywords, rank_resumes
from src.pdf_parser import parse_resumes

st.set_page_config(page_title="Smart HR — Resume Screener", page_icon="🧠", layout="wide")

if "parsed_resumes" not in st.session_state:
    st.session_state.parsed_resumes = []
if "ranked_df" not in st.session_state:
    st.session_state.ranked_df = None
if "insights_cache" not in st.session_state:
    st.session_state.insights_cache = {}

st.title("🧠 Smart HR — Resume Screener & Interview Guide")
st.caption("Rank resumes against a job description, then generate AI interview questions for top candidates.")

with st.sidebar:
    st.header("Setup status")
    if config.api_key_configured():
        st.success(f"LLM provider: {config.LLM_PROVIDER}")
    else:
        st.warning(
            f"No API key found for provider '{config.LLM_PROVIDER}'. "
            "Add it to your .env file to enable AI insights. "
            "Resume ranking still works without it."
        )
    st.divider()
    st.markdown(
        "**How to use**\n\n"
        "1. Paste the job description\n"
        "2. Upload resume PDFs\n"
        "3. Click Rank Candidates\n"
        "4. Expand a candidate to generate AI insights"
    )

col1, col2 = st.columns(2)

with col1:
    jd_text = st.text_area("Job Description", height=280, placeholder="Paste the full job description here...")

with col2:
    uploaded_files = st.file_uploader("Upload resumes (PDF)", type=["pdf"], accept_multiple_files=True)
    if uploaded_files:
        st.caption(f"{len(uploaded_files)} file(s) selected")

rank_clicked = st.button("🔍 Rank Candidates", type="primary", use_container_width=True)

if rank_clicked:
    if not jd_text.strip():
        st.error("Please paste a job description first.")
    elif not uploaded_files:
        st.error("Please upload at least one resume PDF.")
    else:
        with st.spinner("Parsing resumes..."):
            parsed = parse_resumes(uploaded_files)
            st.session_state.parsed_resumes = parsed

        scanned_warnings = [p.filename for p in parsed if p.is_likely_scanned and not p.error]
        error_files = [p.filename for p in parsed if p.error]

        if error_files:
            st.warning(f"Could not read: {', '.join(error_files)} — file may be corrupted or password-protected.")
        if scanned_warnings:
            st.info(
                "These files returned almost no extractable text, likely scanned/image-based PDFs: "
                f"{', '.join(scanned_warnings)}. OCR is not yet supported (see README → Future Scope)."
            )

        resume_dicts = [
            {"filename": p.filename, "text": p.text, "word_count": p.word_count}
            for p in parsed
            if p.text.strip()
        ]

        if not resume_dicts:
            st.error("No readable text could be extracted from any uploaded resume.")
        else:
            with st.spinner("Scoring candidates..."):
                try:
                    df = rank_resumes(jd_text, resume_dicts)
                    st.session_state.ranked_df = df
                    st.session_state.insights_cache = {}
                except ValueError as e:
                    st.error(str(e))

if st.session_state.ranked_df is not None:
    df = st.session_state.ranked_df
    st.subheader("📊 Candidate Ranking")
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.bar_chart(df.set_index("filename")["score"])

    st.subheader("🎯 Candidate Insights")
    st.caption("Expand a candidate to generate AI-powered missing skills and interview questions.")

    resume_lookup = {p.filename: p.text for p in st.session_state.parsed_resumes}

    for _, row in df.iterrows():
        filename = row["filename"]
        with st.expander(f"#{int(row['rank'])} — {filename} ({row['score']}% match)"):
            resume_text = resume_lookup.get(filename, "")

            if st.button("✨ Generate AI Insights", key=f"insights_{filename}"):
                if not config.api_key_configured():
                    st.error("No API key configured. Add one to your .env file — see README.md.")
                else:
                    with st.spinner("Calling LLM..."):
                        result = generate_insights(jd_text, resume_text)
                        st.session_state.insights_cache[filename] = result

            cached = st.session_state.insights_cache.get(filename)
            if cached:
                if cached.error:
                    st.error(cached.error)
                else:
                    if cached.summary:
                        st.markdown(f"**Summary:** {cached.summary}")
                    if cached.missing_skills:
                        st.markdown("**Missing / weak skills:**")
                        for skill in cached.missing_skills:
                            st.markdown(f"- {skill}")
                    if cached.interview_questions:
                        st.markdown("**Suggested interview questions:**")
                        for i, q in enumerate(cached.interview_questions, 1):
                            st.markdown(f"{i}. {q}")
            else:
                with st.popover("Quick keyword gaps (no API needed)"):
                    keywords = get_top_keywords(jd_text, resume_text)
                    if keywords:
                        st.write(", ".join(keywords))
                    else:
                        st.write("No obvious keyword gaps detected.")
else:
    st.info("Paste a job description and upload resumes to get started.")
