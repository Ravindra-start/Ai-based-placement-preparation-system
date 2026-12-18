"""
models/chatbot_model.py
------------------------
Phase 6 — Database access layer for the RAG chatbot.

Tables:
  chatbot_documents — knowledge-base document metadata
  chatbot_chunks    — text chunks derived from documents

All queries use parameterised statements.
Knowledge-base content is system data (read-only for students).
"""

from utils.db import get_db


# ---------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------

def get_all_documents():
    """
    Return all chatbot_documents rows.

    Returns:
        list of dicts: [{id, title, topic, source, created_at}, ...]
    """
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            "SELECT id, title, topic, source, created_at "
            "FROM chatbot_documents ORDER BY id ASC"
        )
        return cur.fetchall()


def get_document_by_id(doc_id):
    """Return a single chatbot_documents row, or None."""
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            "SELECT id, title, topic, source FROM chatbot_documents WHERE id = %s",
            (doc_id,)
        )
        return cur.fetchone()


def upsert_document(title, topic, source):
    """
    Insert or update a document record (idempotent — safe to re-seed).

    Returns:
        int — the document id
    """
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """
            INSERT INTO chatbot_documents (title, topic, source)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE topic = VALUES(topic), source = VALUES(source)
            """,
            (title, topic, source)
        )
        db.commit()
        cur.execute("SELECT id FROM chatbot_documents WHERE title = %s", (title,))
        return cur.fetchone()["id"]


def document_count():
    """Return the number of documents in the knowledge base."""
    db = get_db()
    with db.cursor() as cur:
        cur.execute("SELECT COUNT(*) AS cnt FROM chatbot_documents")
        return cur.fetchone()["cnt"]


# ---------------------------------------------------------------------------
# Chunks
# ---------------------------------------------------------------------------

def get_all_chunks():
    """
    Return all chatbot_chunks joined with their document title.

    Returns:
        list of dicts:
            [{id, document_id, chunk_index, chunk_text, title, topic, source}, ...]
    """
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """
            SELECT cc.id, cc.document_id, cc.chunk_index, cc.chunk_text,
                   cd.title, cd.topic, cd.source
            FROM chatbot_chunks cc
            JOIN chatbot_documents cd ON cc.document_id = cd.id
            ORDER BY cc.document_id ASC, cc.chunk_index ASC
            """
        )
        return cur.fetchall()


def get_chunks_for_document(doc_id):
    """
    Return all chunks for a specific document, ordered by chunk_index.

    Returns:
        list of dicts: [{id, document_id, chunk_index, chunk_text}, ...]
    """
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            """
            SELECT id, document_id, chunk_index, chunk_text
            FROM chatbot_chunks
            WHERE document_id = %s
            ORDER BY chunk_index ASC
            """,
            (doc_id,)
        )
        return cur.fetchall()


def chunk_count():
    """Return the total number of chunks stored."""
    db = get_db()
    with db.cursor() as cur:
        cur.execute("SELECT COUNT(*) AS cnt FROM chatbot_chunks")
        return cur.fetchone()["cnt"]


def insert_chunks(doc_id, chunks):
    """
    Insert a list of chunk texts for a document (idempotent via ON DUPLICATE KEY).

    Args:
        doc_id  : int
        chunks  : list of str — chunk text strings in order
    """
    if not chunks:
        return
    db = get_db()
    with db.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO chatbot_chunks (document_id, chunk_index, chunk_text)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE chunk_text = VALUES(chunk_text)
            """,
            [(doc_id, idx, text) for idx, text in enumerate(chunks)]
        )
    db.commit()


def delete_chunks_for_document(doc_id):
    """Remove all chunks for a document (used during re-seeding)."""
    db = get_db()
    with db.cursor() as cur:
        cur.execute(
            "DELETE FROM chatbot_chunks WHERE document_id = %s", (doc_id,)
        )
    db.commit()
