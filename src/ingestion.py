"""Bounded local PDF text extraction; no OCR or external requests."""
from hashlib import sha256
from io import BytesIO

from pypdf import PdfReader

MAX_BYTES = 10 * 1024 * 1024
MAX_PAGES = 100


def ingest_pdf(data: bytes) -> dict:
    if len(data) > MAX_BYTES or not data.startswith(b"%PDF-"):
        raise ValueError("Invalid or oversized PDF")
    try:
        reader = PdfReader(BytesIO(data))
        if reader.is_encrypted or not 0 < len(reader.pages) <= MAX_PAGES:
            raise ValueError("Encrypted, empty or oversized PDF")
        pages = []
        for number, page in enumerate(reader.pages, 1):
            text = page.extract_text() or ""
            pages.append({"page": number, "text": text,
                          "needs_ocr": not bool(text.strip())})
        return {"document_hash": sha256(data).hexdigest(), "pages": pages,
                "needs_review": any(p["needs_ocr"] for p in pages)}
    except Exception as exc:
        raise ValueError("PDF extraction failed or unsupported PDF") from exc
