# AI StudyMate — Document Intelligence MVP

A local Streamlit application that extracts text from academic PDFs, creates a structured study brief with Gemini, indexes passages using TF-IDF, and answers questions from retrieved passages.

## Requirements
- Python 3.10+
- A Gemini API key from Google AI Studio
- Internet connection for Gemini API requests

## Setup

### 1. Create and activate a virtual environment

Windows PowerShell:
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS/Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure Gemini
Copy `.env.example` to `.env` and add your API key:
```env
GEMINI_API_KEY=your_real_key
GEMINI_MODEL=gemini-3.8-flash
```
Keep `.env` private. Do not commit it to Git.

### 4. Run the app
```bash
streamlit run app.py
```

## Current features
- PDF upload and local file storage
- Page-level text extraction with PyMuPDF
- Word-based chunking with page metadata
- TF-IDF retrieval using scikit-learn
- Gemini-powered study brief generation
- Document-grounded Q&A with page citations
- SQLite metadata and brief storage
- Markdown study brief download

## Current limitations
- This first version handles selectable-text PDFs. Image-only scanned PDFs need OCR.
- PPTX, DOCX and images are not yet supported.
- TF-IDF is lexical retrieval, not semantic retrieval.
- The app is a local single-user prototype; it does not yet provide authentication or multi-user isolation.
- Gemini API calls require internet access and may incur usage costs.

## Troubleshooting
- `GEMINI_API_KEY is missing`: check that `.env` is in the project root beside `app.py`.
- `No selectable text`: the PDF may be scanned. Add OCR in a later milestone.
- `429` or quota errors: check your Gemini API quota and billing/usage limits.
- If a model name is unavailable for your account, set `GEMINI_MODEL` to a model currently enabled for your Gemini API key.
