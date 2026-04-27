"""SQLite storage for extracted document data."""

import json
import sqlite3
from datetime import datetime


DB_PATH = "documents.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the documents table if it doesn't exist."""
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            raw_text TEXT,
            ocr_confidence REAL,
            document_type TEXT,
            names TEXT,
            dates TEXT,
            amounts TEXT,
            addresses TEXT,
            phone_numbers TEXT,
            id_numbers TEXT,
            summary_ar TEXT,
            summary_en TEXT,
            all_fields TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def save_document(filename: str, raw_text: str, confidence: float,
                  fields: dict) -> int:
    """Save extracted document data to the database."""
    conn = get_connection()
    cursor = conn.execute(
        """INSERT INTO documents
        (filename, raw_text, ocr_confidence, document_type, names, dates,
         amounts, addresses, phone_numbers, id_numbers, summary_ar,
         summary_en, all_fields)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            filename,
            raw_text,
            confidence,
            fields.get("document_type", ""),
            json.dumps(fields.get("names", []), ensure_ascii=False),
            json.dumps(fields.get("dates", []), ensure_ascii=False),
            json.dumps(fields.get("amounts", []), ensure_ascii=False),
            json.dumps(fields.get("addresses", []), ensure_ascii=False),
            json.dumps(fields.get("phone_numbers", []), ensure_ascii=False),
            json.dumps(fields.get("id_numbers", []), ensure_ascii=False),
            fields.get("summary_ar", ""),
            fields.get("summary_en", ""),
            json.dumps(fields, ensure_ascii=False),
        ),
    )
    conn.commit()
    doc_id = cursor.lastrowid
    conn.close()
    return doc_id


def get_all_documents() -> list[dict]:
    """Retrieve all documents from the database."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM documents ORDER BY created_at DESC"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def search_documents(query: str) -> list[dict]:
    """Search documents by text content."""
    conn = get_connection()
    rows = conn.execute(
        """SELECT * FROM documents
        WHERE raw_text LIKE ? OR names LIKE ? OR addresses LIKE ?
        OR summary_ar LIKE ? OR summary_en LIKE ?
        ORDER BY created_at DESC""",
        (f"%{query}%",) * 5,
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_document_count() -> int:
    conn = get_connection()
    count = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
    conn.close()
    return count
