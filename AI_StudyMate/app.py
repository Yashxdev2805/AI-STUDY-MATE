import streamlit as st
from pathlib import Path
from modules.database import init_db, save_document, list_documents
from modules.pdf_processor import extract_pdf_pages
from modules.text_chunker import make_chunks
from modules.retriever import TfidfRetriever
from modules.gemini_client import summarize_document, answer_question
from modules.study_brief import render_brief

BASE_DIR = Path(__file__).parent
UPLOAD_DIR = BASE_DIR / "data" / "uploads"
OUTPUT_DIR = BASE_DIR / "data" / "outputs"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

st.set_page_config(page_title="StudyMate", page_icon="📚", layout="wide")
init_db()

st.markdown("""
<style>
    .block-container {max-width: 1120px; padding-top: 2rem; padding-bottom: 3rem;}
    .stApp {background-color: #fafafa; color: #111827;}
    [data-testid="stSidebar"] {background-color: #f2f4f7;}
    .hero {
        padding: 1.25rem 1.5rem;
        border: 1px solid #e5e7eb;
        border-radius: 16px;
        background-color: #ffffff;
        margin-bottom: 1rem;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
    }
    .hero h3 {
        color: #111827 !important;
        margin-top: 0;
        margin-bottom: 0.5rem;
        font-weight: 600;
    }
    .hero p.muted {
        color: #4b5563 !important;
        font-size: .92rem;
        margin-bottom: 0;
    }
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #eaecf0;
        padding: 12px;
        border-radius: 12px;
    }
    div[data-testid="stMetric"] label {
        color: #4b5563 !important;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #111827 !important;
    }
</style>
""", unsafe_allow_html=True)

st.title("📚 StudyMate")
st.caption("Your personal academic workspace")
st.markdown('<div class="hero"><h3>Understand your study material, not just store it.</h3><p class="muted">Upload an academic PDF to generate a structured study brief and ask questions grounded in the document.</p></div>', unsafe_allow_html=True)

with st.sidebar:
    st.header("Workspace")
    page = st.radio("Navigate", ["Document Intelligence", "My Library"])
    st.divider()
    st.caption("MVP · Local storage · Gemini-powered")

if page == "Document Intelligence":
    st.subheader("Upload a document")
    uploaded = st.file_uploader("Choose an academic PDF", type=["pdf"], help="For this first version, upload text-based PDFs. Scanned PDFs will need OCR support.")
    if uploaded:
        file_bytes = uploaded.getvalue()
        st.info(f"Selected: **{uploaded.name}** · {len(file_bytes)/1024:.1f} KB")
        if st.button("Process document", type="primary", use_container_width=True):
            with st.spinner("Extracting and analyzing your document..."):
                try:
                    safe_name = Path(uploaded.name).name
                    target = UPLOAD_DIR / safe_name
                    # Avoid silently overwriting a file with the same name.
                    if target.exists():
                        target = UPLOAD_DIR / f"{target.stem}_{abs(hash(file_bytes)) % 100000}{target.suffix}"
                    target.write_bytes(file_bytes)

                    pages = extract_pdf_pages(target)
                    nonempty = [p for p in pages if p["text"].strip()]
                    if not nonempty:
                        raise ValueError("No selectable text was found. This may be a scanned PDF; OCR support is not included yet.")

                    chunks = make_chunks(nonempty)
                    retriever = TfidfRetriever(chunks)
                    brief = summarize_document(uploaded.name, chunks)
                    doc_id = save_document(
                        filename=uploaded.name,
                        stored_path=str(target.relative_to(BASE_DIR)),
                        page_count=len(pages),
                        word_count=sum(len(p["text"].split()) for p in pages),
                        brief=brief,
                        pages=pages,
                        chunks=chunks,
                    )
                    st.session_state["active_doc_id"] = doc_id
                    st.session_state["active_doc_name"] = uploaded.name
                    st.session_state["active_chunks"] = chunks
                    st.session_state["active_brief"] = brief
                    st.session_state["active_retriever"] = retriever
                    st.session_state["chat_history"] = []
                    st.success("Your document has been processed.")
                except Exception as exc:
                    st.error(f"Processing failed: {exc}")

    if st.session_state.get("active_brief"):
        brief = st.session_state["active_brief"]
        chunks = st.session_state["active_chunks"]
        retriever = st.session_state["active_retriever"]
        st.divider()
        st.subheader(f"Study brief: {st.session_state['active_doc_name']}")
        c1, c2, c3 = st.columns(3)
        c1.metric("Pages", sum(1 for _ in [] ) if False else "Processed")
        c2.metric("Text chunks", len(chunks))
        c3.metric("Retrieval", "TF-IDF")
        render_brief(brief)

        st.divider()
        st.subheader("Ask your document")
        st.caption("Answers are generated from the most relevant retrieved passages. Check the cited page numbers against the original PDF.")
        for item in st.session_state.get("chat_history", []):
            with st.chat_message(item["role"]):
                st.markdown(item["content"])
        question = st.chat_input("Ask a question about this document...")
        if question:
            st.session_state.setdefault("chat_history", []).append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)
            with st.chat_message("assistant"):
                with st.spinner("Searching your document and preparing an answer..."):
                    passages = retriever.search(question, top_k=5)
                    answer = answer_question(question, passages)
                    st.markdown(answer)
            st.session_state["chat_history"].append({"role": "assistant", "content": answer})

elif page == "My Library":
    st.subheader("My academic library")
    docs = list_documents()
    if not docs:
        st.info("Your library is empty. Upload a PDF in Document Intelligence to get started.")
    else:
        for doc in docs:
            with st.container(border=True):
                col1, col2 = st.columns([4, 1])
                col1.markdown(f"**{doc['filename']}**")
                col1.caption(f"{doc['page_count']} pages · {doc['word_count']:,} words · Added {doc['created_at']}")
                if col2.button("Open brief", key=f"open_{doc['id']}"):
                    st.session_state["active_doc_id"] = doc["id"]
                    st.session_state["active_doc_name"] = doc["filename"]
                    st.session_state["active_brief"] = doc["brief"]
                    st.session_state["active_chunks"] = doc["chunks"]
                    st.session_state["active_retriever"] = TfidfRetriever(doc["chunks"])
                    st.session_state["chat_history"] = []
                    st.session_state["library_opened"] = True
        if st.session_state.get("library_opened"):
            st.info("Document loaded into session. Select **Document Intelligence** in the sidebar to view its brief and chat with it.")
