"""Flask routes. Run with: python app.py"""
import os
import secrets
import uuid

from dotenv import load_dotenv
from flask import Flask, Response, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.utils import secure_filename

import ai_service
import database
from pdf_processor import PDFError, chunk_pages, extract_pages
from retriever import retrieve

load_dotenv()
MAX_FILE = 10 * 1024 * 1024
UPLOAD_DIR = "uploads"  # not inside static/, so files are never served publicly

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 30 * 1024 * 1024
app.secret_key = os.getenv("SECRET_KEY") or secrets.token_hex(16)
database.init_db()
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.before_request
def protect():
    password = os.getenv("APP_PASSWORD")
    auth = request.authorization
    if password and not (auth and auth.password == password):
        return Response("Login required", 401, {"WWW-Authenticate": 'Basic realm="DocuMind"'})
    session.setdefault("token", secrets.token_hex(16))
    # CSRF check: every form sends back the token stored in the user's session
    if request.method == "POST" and not app.testing:
        if request.form.get("token") != session["token"]:
            abort(400)


@app.errorhandler(413)
def too_large(_):
    flash("Upload is too large (30 MB total limit).", "danger")
    return redirect(url_for("upload"))


@app.route("/")
def index():
    history = database.get_history()
    return render_template("index.html", documents=database.get_documents(),
                           questions=len(history))


@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        files = [f for f in request.files.getlist("files") if f.filename]
        if not files:
            flash("Choose at least one PDF.", "warning")
        for file in files:
            name = secure_filename(file.filename) or "document.pdf"
            data = file.read()
            try:
                if not file.filename.lower().endswith(".pdf"):
                    raise PDFError("Only .pdf files are allowed.")
                if len(data) > MAX_FILE:
                    raise PDFError("File is larger than 10 MB.")
                pages = extract_pages(data)
            except PDFError as error:
                flash(f"{name}: {error}", "danger")
                continue
            doc_id = database.add_document(name, len(pages), chunk_pages(pages))
            with open(os.path.join(UPLOAD_DIR, f"{doc_id}_{uuid.uuid4().hex}.pdf"), "wb") as out:
                out.write(data)
            flash(f"{name} uploaded ({len(pages)} pages).", "success")
        return redirect(url_for("upload"))
    return render_template("upload.html", documents=database.get_documents())


@app.route("/ask", methods=["GET", "POST"])
def ask():
    question, answer, sources = "", None, []
    if request.method == "POST":
        question = request.form.get("question", "").strip()[:500]
        chunks = database.get_chunks()
        if not question:
            flash("Type a question first.", "warning")
        elif not chunks:
            flash("Upload a document first.", "warning")
        else:
            try:
                sources = retrieve(question, chunks)
                answer = (ai_service.answer_question(question, sources)
                          if sources else ai_service.NOT_FOUND)
                if ai_service.NOT_FOUND in answer:
                    sources = []
                database.save_chat(question, answer, sources)
            except ai_service.AIError as error:
                flash(str(error), "danger")
    return render_template("ask.html", question=question, answer=answer, sources=sources)


@app.route("/summarize", methods=["GET", "POST"])
def summarize():
    result = None
    if request.method == "POST":
        chunks = database.get_chunks(request.form.get("document", type=int) or -1)
        if not chunks:
            flash("Select a document.", "warning")
        else:
            try:
                result = ai_service.summarize(chunks[0]["filename"], chunks)
            except ai_service.AIError as error:
                flash(str(error), "danger")
    return render_template("summarize.html", documents=database.get_documents(), result=result)


@app.route("/compare", methods=["GET", "POST"])
def compare():
    result = None
    if request.method == "POST":
        first = request.form.get("first", type=int) or -1
        second = request.form.get("second", type=int) or -1
        a, b = database.get_chunks(first), database.get_chunks(second)
        if first == second or not a or not b:
            flash("Select two different documents.", "warning")
        else:
            try:
                result = ai_service.compare(a[0]["filename"], a, b[0]["filename"], b)
            except ai_service.AIError as error:
                flash(str(error), "danger")
    return render_template("compare.html", documents=database.get_documents(), result=result)


@app.route("/history")
def history():
    return render_template("history.html", history=database.get_history())


@app.route("/history/clear", methods=["POST"])
def clear_history():
    database.query("DELETE FROM history")
    flash("History cleared.", "success")
    return redirect(url_for("history"))


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")
