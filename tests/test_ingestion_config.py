from io import BytesIO

import pytest
from openpyxl import Workbook
from pypdf import PdfWriter

from src.config import route
from src.excel_config import HEADERS, compile_workbook
from src.extraction import MockAzureExtractionAdapter
from src.ingestion import ingest_pdf


def test_blank_pdf_needs_review():
    writer = PdfWriter()
    writer.add_blank_page(width=100, height=100)
    stream = BytesIO()
    writer.write(stream)
    result = ingest_pdf(stream.getvalue())
    assert result["pages"][0]["page"] == 1
    assert result["needs_review"]
    with pytest.raises(ValueError):
        MockAzureExtractionAdapter().extract("VISA", result, {})


def test_invalid_pdf():
    with pytest.raises(ValueError):
        ingest_pdf(b"invalid")


def test_mock_evidence():
    document = {"pages": [{"page": 1, "text": "Synthetic requirement"}], "needs_review": False}
    fixture = {"Article ID": "DEMO", "Title": "Demo", "revision": "1",
               "requirements": [{"requirement_id": "R1", "summary": "Demo",
                                 "evidence": [{"evidence_id": "E1", "source_ref": "page:1",
                                               "claim": "Synthetic requirement"}]}]}
    adapter = MockAzureExtractionAdapter()
    assert adapter.extract("VISA", document, fixture).bulletin_id == "DEMO"
    fixture["requirements"][0]["evidence"][0]["claim"] = "invented"
    with pytest.raises(ValueError):
        adapter.extract("VISA", document, fixture)


def workbook(rows):
    wb = Workbook()
    ws = wb.active
    ws.title = "Routing Rules"
    ws.append(HEADERS)
    for row in rows:
        ws.append(row)
    stream = BytesIO()
    wb.save(stream)
    return stream.getvalue()


def test_compile_approved_only():
    release = compile_workbook(workbook([
        ["R1", "ATM", "A", "YES", "APPROVED"],
        ["R2", "ATM", "B", "YES", "DRAFT"],
        ["R3", "ATM", "C", "NO", "APPROVED"],
    ]), "v1")
    assert route(["ATM"], release) == ["A"]


def test_duplicate_and_formula_rejected():
    row = ["R1", "ATM", "A", "YES", "APPROVED"]
    with pytest.raises(ValueError):
        compile_workbook(workbook([row, row]), "v1")
    with pytest.raises(ValueError):
        compile_workbook(workbook([["=1+1", "ATM", "A", "YES", "APPROVED"]]), "v1")
