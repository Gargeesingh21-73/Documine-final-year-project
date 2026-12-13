"""All SQLite code lives here."""
import json
import sqlite3
from contextlib import contextmanager

DB_PATH = "documind.db"


@contextmanager
def connect():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    try:
        with db:  # commits on success, rolls back on error
            yield db
    finally:
        db.close()


def init_db():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS documents(
            id INTEGER PRIMARY KEY, filename TEXT NOT NULL, pages INTEGER,
            uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS chunks(
            id INTEGER PRIMARY KEY,
            document_id INTEGER REFERENCES documents(id) ON DELETE CASCADE,
            page INTEGER, text TEXT);
        CREATE TABLE IF NOT EXISTS history(
            id INTEGER PRIMARY KEY, question TEXT, answer TEXT, sources TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        """)


def add_document(filename, pages, chunks):
    with connect() as db:
        doc_id = db.execute("INSERT INTO documents(filename, pages) VALUES(?, ?)",
                            (filename, pages)).lastrowid
        db.executemany("INSERT INTO chunks(document_id, page, text) VALUES(?, ?, ?)",
                       [(doc_id, c["page"], c["text"]) for c in chunks])
    return doc_id


def query(sql, args=()):
    with connect() as db:
        return [dict(row) for row in db.execute(sql, args)]


def get_documents():
    return query("SELECT * FROM documents ORDER BY id DESC")


def get_chunks(doc_id=None):
    sql = ("SELECT c.text, c.page, d.filename, d.id AS document_id FROM chunks c "
           "JOIN documents d ON d.id = c.document_id")
    if doc_id:
        return query(sql + " WHERE d.id = ? ORDER BY c.id", (doc_id,))
    return query(sql)


def save_chat(question, answer, sources):
    query("INSERT INTO history(question, answer, sources) VALUES(?, ?, ?)",
          (question, answer, json.dumps(sources)))


def get_history():
    rows = query("SELECT * FROM history ORDER BY id DESC")
    for row in rows:
        row["sources"] = json.loads(row["sources"])
    return rows
