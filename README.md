# DocuMind Lite
AI document Q&A, summaries and comparison for PDFs, with page references.

## Problem
Finding one fact in long PDFs is slow, and general chatbots answer without showing where from.

## Features
Multi-PDF upload with validation, question answering with sources, summaries, two-document comparison, saved chat history.
Link - https://documine.onrender.com

## Stack
HTML, CSS, Bootstrap · Flask · SQLite · PyMuPDF · scikit-learn · Google Gen AI SDK · Pytest · Render

## Architecture
    Browser -> app.py (routes)
                 ├─ pdf_processor.py  PDF -> pages -> chunks
                 ├─ database.py       documents, chunks, history
                 ├─ retriever.py      TF-IDF + cosine similarity
                 └─ ai_service.py     prompts -> Gemini

**Question flow:** upload → text per page → 180-word chunks (30 overlap) → question → top 4 similar chunks → Gemini answers from those only → answer and sources saved.
Sources come from the database, never from the model.

## Retrieval in simple words (interview answer)
- **TF (term frequency):** how often a word appears in a chunk.
- **IDF (inverse document frequency):** rare words count more than common ones.
- **Vector:** each chunk and the question become a list of TF-IDF numbers.
- **Cosine similarity:** the angle between two vectors. 1 means same direction, 0 means no shared words. Length does not matter.
- **Limitation:** it matches words, not meaning ("car" will not match "automobile"). Embeddings would fix that.

**Why chunk?** It sends Gemini only the relevant text, and keeps page numbers exact.
**How is made-up content reduced?** A minimum similarity score, a "use only these passages" prompt, and visible passages to check. This lowers the risk but cannot remove it.

## Install and run
    python -m venv venv
    venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
    pip install -r requirements.txt
    copy .env.example .env         # macOS/Linux: cp
    python app.py                  # open http://127.0.0.1:5000

## Gemini API key
Open https://aistudio.google.com/apikey, create a key and put it in `.env` as `GEMINI_API_KEY=your_key`.
If the model name stops working, change `GEMINI_MODEL`.

## Tests
    python -m pytest -v
The tests replace Gemini with a stand-in, so they need no key.

## Manual test of every feature
1. Upload two text PDFs. Also try a .txt file and a scanned PDF to see the errors.
2. Ask something in the PDFs, and check the page number against the file.
3. Ask something unrelated: it should say the information could not be found.
4. Summarize one file, compare two, then view and clear history.

## Deploy on Render
1. Push to GitHub:
       git init
       git add .
       git commit -m "DocuMind Lite"
       git branch -M main
       git remote add origin https://github.com/YOUR_USERNAME/DocuMind-Lite.git
       git push -u origin main
2. On Render: New → Web Service → connect the repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app --timeout 180`
5. Add environment variables `GEMINI_API_KEY`, `GEMINI_MODEL`, `SECRET_KEY`, `APP_PASSWORD`.

`APP_PASSWORD` shows a login box (any username). This app has one shared library and no user accounts.
On Render's free plan the disk is temporary, so uploads and history are lost on restart or redeploy.

## Future improvements
User accounts, delete a document, OCR for scanned PDFs, embeddings, background processing.
