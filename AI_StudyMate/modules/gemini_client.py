from google import genai
from modules.config import GEMINI_API_KEY, GEMINI_MODEL

def get_client():
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is missing. Add it to your .env file.")
    return genai.Client(api_key=GEMINI_API_KEY)

def _generate(prompt, max_output_tokens=5000, temperature=0.2):
    client = get_client()
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config={
            "temperature": temperature,
            "max_output_tokens": max_output_tokens,
        },
    )
    text = getattr(response, "text", None)
    if not text:
        raise RuntimeError("Gemini returned an empty response. Please try again.")
    return text.strip()

def summarize_document(filename, chunks):
    """Map-reduce style summary: summarize groups, then synthesize."""
    if not chunks:
        raise ValueError("No text chunks are available to summarize.")

    partial_summaries = []
    group_size = 5
    for start in range(0, len(chunks), group_size):
        group = chunks[start:start + group_size]
        source = "\n\n".join(
            f"[Page {c['page']}]\n{c['text']}" for c in group
        )
        prompt = f"""
You are an expert academic study assistant.
Create a faithful, concise study summary of the supplied source passages.
Do not invent facts. If something is unclear or absent, say so.
Preserve technical terms, named entities, numbers, equations and important qualifications.
Use clear headings and bullet points.

Document: {filename}

SOURCE PASSAGES:
{source}
"""
        partial_summaries.append(_generate(prompt, max_output_tokens=2500))

    combined = "\n\n".join(
        f"SECTION SUMMARY {i+1}:\n{s}" for i, s in enumerate(partial_summaries)
    )
    final_prompt = f"""
You are StudyMate, an academic learning assistant.
Synthesize the section summaries into a useful study brief for a student.
Do not add information not supported by the summaries. Avoid repeating points.

Return Markdown with these headings:
# Document Overview
# Executive Summary
# Main Topics
# Important Concepts
# Key Definitions
# Important Facts, Figures and Dates
# Formulas and Equations
# Key Takeaways
# Suggested Revision Questions

If a category is not present in the source, write "Not clearly identified in this document."
Keep the overview concise and the rest detailed enough for revision.

Document: {filename}

SECTION SUMMARIES:
{combined}
"""
    return _generate(final_prompt, max_output_tokens=6000)

def answer_question(question, passages):
    if not passages:
        return "I couldn't find a relevant passage in this document. Try rephrasing your question using terms from the material."

    context = "\n\n".join(
        f"[Source: PDF page {p['page']} | relevance {p.get('score', 0):.3f}]\n{p['text']}"
        for p in passages
    )
    prompt = f"""
You are StudyMate, a careful academic assistant.
Answer the student's question using ONLY the source passages below.
If the passages do not contain enough evidence, clearly say that.
Explain difficult ideas in student-friendly language.
Do not fabricate citations. Cite supporting PDF page numbers like (PDF p. 4).
Distinguish direct source facts from simple explanatory examples.

SOURCE PASSAGES:
{context}

STUDENT QUESTION:
{question}

Write a clear, structured answer.
"""
    return _generate(prompt, max_output_tokens=2500, temperature=0.2)
