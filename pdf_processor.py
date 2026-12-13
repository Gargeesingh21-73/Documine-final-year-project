"""Read a PDF and split it into chunks that remember their page number."""
import pymupdf


class PDFError(Exception):
    """A problem we can explain to the user."""


def extract_pages(data):
    if not data:
        raise PDFError("The file is empty.")
    if not data.startswith(b"%PDF"):
        raise PDFError("This is not a valid PDF file.")
    try:
        with pymupdf.open(stream=data, filetype="pdf") as pdf:
            if pdf.needs_pass:
                raise PDFError("Password-protected PDFs are not supported.")
            pages = [page.get_text().strip() for page in pdf]
    except PDFError:
        raise
    except Exception:
        raise PDFError("The PDF is corrupted and could not be read.")
    if not any(pages):
        raise PDFError("No text found. It may be blank or scanned (OCR is not supported).")
    return pages


def chunk_pages(pages, size=180, overlap=30):
    """Chunks never cross a page, so every page reference stays exact."""
    chunks = []
    for number, text in enumerate(pages, start=1):
        words = text.split()
        for start in range(0, len(words), size - overlap):
            chunks.append({"page": number, "text": " ".join(words[start:start + size])})
            if start + size >= len(words):
                break
    return chunks
