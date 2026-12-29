import os
import json
import re
from io import BytesIO

import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader
from google import genai

load_dotenv(override=True)

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")

st.title("📄 AI Resume Analyzer")
st.caption("Compare a resume with a job description and get practical, evidence-based feedback.")

with st.sidebar:
    st.header("Setup")
    st.write("Add your Gemini API key to a local `.env` file.")
    st.code("GEMINI_API_KEY=your_api_key_here", language="bash")
    st.caption("Never upload your API key to GitHub.")

def extract_pdf_text(uploaded_file):
    reader = PdfReader(BytesIO(uploaded_file.getvalue()))
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return "\n".join(pages).strip()

def analyze_with_gemini(resume_text, job_description, api_key, model_name):
    client = genai.Client(api_key=api_key)
    prompt = f"""
You are a careful resume coach. Analyze the resume against the job description.
Use only evidence present in the resume. Do not invent experience, skills, projects,
certifications, scores, or achievements. If something is missing, say it is not shown.

Return valid JSON only, with this exact structure:
{{
  "match_score": integer from 0 to 100,
  "short_summary": "2-3 sentences",
  "matching_skills": ["..."],
  "missing_or_unclear_skills": ["..."],
  "experience_and_project_alignment": ["..."],
  "improvements": ["specific actionable suggestions"],
  "truthfulness_warnings": ["claims that need evidence or clarification"],
  "suggested_resume_bullets": ["truthful editable bullet suggestions; use placeholders if needed"]
}}

Job description:
{job_description[:12000]}

Resume text:
{resume_text[:16000]}
"""
    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config={"response_mime_type": "application/json"},
    )
    return json.loads(response.text)

with st.form("analyze_form"):
    resume_file = st.file_uploader("Upload your resume (PDF)", type=["pdf"])
    job_description = st.text_area("Paste the job description", height=220,
                                   placeholder="Paste the complete internship/job description here...")
    model_name = st.text_input("Gemini model", value="gemini-3.5-flash-lite")
    submitted = st.form_submit_button("Analyze my resume", type="primary")

if submitted:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not resume_file:
        st.error("Please upload a PDF resume.")
    elif not job_description.strip():
        st.error("Please paste the job description.")
    elif not api_key:
        st.error("GEMINI_API_KEY is missing. Add it to your .env file and restart the app.")
    else:
        try:
            with st.spinner("Reading your resume and generating feedback..."):
                resume_text = extract_pdf_text(resume_file)
                if not resume_text:
                    st.error("No selectable text was found. If this is a scanned PDF, use an OCR-readable PDF.")
                    st.stop()
                result = analyze_with_gemini(resume_text, job_description, api_key, model_name.strip())
            st.success("Analysis complete.")
            score = max(0, min(100, int(result.get("match_score", 0))))
            st.metric("Estimated job-match score", f"{score}/100")
            st.info(result.get("short_summary", "No summary returned."))

            sections = [
                ("Matching skills", "matching_skills"),
                ("Missing or unclear skills", "missing_or_unclear_skills"),
                ("Project and experience alignment", "experience_and_project_alignment"),
                ("Suggested improvements", "improvements"),
                ("Truthfulness checks", "truthfulness_warnings"),
                ("Suggested resume bullets", "suggested_resume_bullets"),
            ]
            for heading, key in sections:
                st.subheader(heading)
                items = result.get(key, [])
                if items:
                    for item in items:
                        st.markdown(f"- {item}")
                else:
                    st.write("None identified.")

            st.download_button(
                "Download analysis as JSON",
                data=json.dumps(result, indent=2, ensure_ascii=False),
                file_name="resume_analysis.json",
                mime="application/json",
            )
            st.caption("The score is an AI-generated estimate, not a hiring decision. Review all suggestions before using them.")
        except json.JSONDecodeError:
            st.error("The AI response was not valid JSON. Try again.")
        except Exception as exc:
            st.error(f"Analysis failed: {exc}")
            st.caption("Check your API key, internet connection, model name, and package installation.")
