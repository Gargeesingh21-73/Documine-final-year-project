import io

import ai_service
import database


def send(client, data, name="notes.pdf"):
    return client.post("/upload", data={"files": (io.BytesIO(data), name)},
                       follow_redirects=True)


def test_pages_load(client):
    for url in ["/", "/upload", "/ask", "/summarize", "/compare", "/history"]:
        assert client.get(url).status_code == 200


def test_invalid_upload_is_rejected(client):
    assert b"not a valid PDF" in send(client, b"hello").data
    assert database.get_documents() == []


def test_missing_key_shows_setup_message(client, make_pdf):
    send(client, make_pdf("The library opens at nine"))
    page = client.post("/ask", data={"question": "When does the library open?"})
    assert b"Setup needed" in page.data


def test_answer_shows_real_source(client, make_pdf, monkeypatch):
    monkeypatch.setattr(ai_service, "generate", lambda prompt: "At nine [1]")  # test stand-in only
    send(client, make_pdf("intro", "The library opens at nine"))
    page = client.post("/ask", data={"question": "library opens"})
    assert b"page 2" in page.data
    assert database.get_history()[0]["sources"][0]["page"] == 2
