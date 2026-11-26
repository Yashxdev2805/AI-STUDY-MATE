from modules.config import CHUNK_WORDS, CHUNK_OVERLAP

def make_chunks(pages, chunk_words=CHUNK_WORDS, overlap=CHUNK_OVERLAP):
    """Create word-window chunks, preserving the source page for citations."""
    chunks = []
    for page in pages:
        words = page["text"].split()
        if not words:
            continue
        start = 0
        while start < len(words):
            end = min(start + chunk_words, len(words))
            chunk_text = " ".join(words[start:end]).strip()
            if chunk_text:
                chunks.append({
                    "chunk_id": len(chunks),
                    "page": page["page"],
                    "text": chunk_text
                })
            if end == len(words):
                break
            start = max(end - overlap, start + 1)
    return chunks
