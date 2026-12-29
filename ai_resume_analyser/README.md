# AI Resume Analyzer

A beginner-friendly Python + Streamlit application that uses Google's Gemini LLM to compare a PDF resume with a job description and provide structured feedback.

## Features

- Extracts selectable text from PDF resumes.
- Compares resume content with a pasted job description.
- Uses a carefully constrained prompt to avoid inventing experience or skills.
- Returns matching skills, missing/unclear skills, project alignment, improvements, truthfulness checks, and editable resume-bullet suggestions.
- Shows an estimated match score and allows downloading the analysis as JSON.

## Tech stack

- Python
- Streamlit
- Google Gemini API (`google-genai`)
- pypdf
- Prompt engineering and structured JSON output

## Run locally

1. Install Python 3.10 or newer.
2. Download or clone this repository.
3. Open a terminal in the project folder.
4. Create and activate a virtual environment (recommended):

   **Windows**
   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

   **macOS/Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

5. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
6. Copy `.env.example` to `.env` and add your Gemini API key:
   ```env
   GEMINI_API_KEY=your_actual_key
   ```
7. Start the app:
   ```bash
   streamlit run app.py
   ```

## Get a Gemini API key

Create a key in Google AI Studio: https://aistudio.google.com/app/apikey

Keep the key private. Never commit `.env` or paste the key into source code.

## Important limitations

- Scanned/image-only PDFs may not contain extractable text; use a PDF with selectable text.
- The match score is an AI-generated estimate, not an objective hiring score.
- Review all generated suggestions. Do not add skills or experience you do not actually have.
- Resume text is sent to the configured Gemini API for analysis. Do not upload sensitive documents unless you are comfortable with that processing.

## Future improvements

- DOCX support
- Skill extraction with a deterministic parser
- Evaluation tests for prompt quality
- Resume section detection
- Local-only mode and privacy controls

## Author

Add your name and GitHub profile here before publishing.
