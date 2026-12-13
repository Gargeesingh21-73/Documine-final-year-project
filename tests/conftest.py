import os
import sys

import pymupdf
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database


@pytest.fixture
def make_pdf():
    def build(*pages):
        with pymupdf.open() as pdf:
            for text in pages:
                page = pdf.new_page()
                if text:
                    page.insert_text((72, 72), text)
            return pdf.tobytes()
    return build


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", str(tmp_path / "test.db"))
    import app as web
    monkeypatch.setattr(web, "UPLOAD_DIR", str(tmp_path))
    monkeypatch.delenv("APP_PASSWORD", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    database.init_db()
    web.app.testing = True
    return web.app.test_client()
