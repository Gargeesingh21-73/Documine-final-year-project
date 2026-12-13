import pytest

from pdf_processor import PDFError, chunk_pages, extract_pages


def test_extracts_text_per_page(make_pdf):
    pages = extract_pages(make_pdf("first page", "second page"))
    assert pages == ["first page", "second page"]


def test_chunks_keep_page_and_overlap():
    words = " ".join(str(i) for i in range(300))
    chunks = chunk_pages(["", words])
    assert [c["page"] for c in chunks] == [2, 2]
    assert chunks[0]["text"].split()[-30:] == chunks[1]["text"].split()[:30]


@pytest.mark.parametrize("data", [b"", b"hello", b"%PDF-broken"])
def test_rejects_bad_files(data):
    with pytest.raises(PDFError):
        extract_pages(data)


def test_rejects_blank_pdf(make_pdf):
    with pytest.raises(PDFError):
        extract_pages(make_pdf(""))
