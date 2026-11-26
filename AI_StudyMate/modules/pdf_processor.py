import fitz

def extract_pdf_pages(pdf_path):
    """Return page-level text while retaining 1-based PDF page numbers."""
    pages = []
    with fitz.open(pdf_path) as doc:
        for index, page in enumerate(doc):
            text = page.get_text("text", sort=True)
            pages.append({"page": index + 1, "text": text.strip()})
    return pages
