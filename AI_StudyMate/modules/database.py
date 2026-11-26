import sqlite3
import json
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "studymate.db"

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            stored_path TEXT NOT NULL,
            page_count INTEGER NOT NULL,
            word_count INTEGER NOT NULL,
            brief TEXT NOT NULL,
            pages_json TEXT NOT NULL,
            chunks_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """)

def save_document(filename, stored_path, page_count, word_count, brief, pages, chunks):
    with get_connection() as conn:
        cur = conn.execute("""
        INSERT INTO documents
        (filename, stored_path, page_count, word_count, brief, pages_json, chunks_json, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            filename, stored_path, page_count, word_count, brief,
            json.dumps(pages), json.dumps(chunks), datetime.now().strftime("%Y-%m-%d %H:%M")
        ))
        return cur.lastrowid

def list_documents():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT id, filename, page_count, word_count, brief, chunks_json, created_at
            FROM documents ORDER BY id DESC
        """).fetchall()
    return [{
        "id": row["id"],
        "filename": row["filename"],
        "page_count": row["page_count"],
        "word_count": row["word_count"],
        "brief": row["brief"],
        "chunks": json.loads(row["chunks_json"]),
        "created_at": row["created_at"]
    } for row in rows]
