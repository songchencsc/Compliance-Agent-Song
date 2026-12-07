from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from openpyxl import load_workbook

from src.main import app
from src.normalization import ALIASES, normalize


@pytest.mark.parametrize("scheme", list(ALIASES))
def test_normalize(scheme):
    identifier, title, _ = ALIASES[scheme]
    result = normalize(scheme, {identifier: "DEMO", title: "Synthetic", "revision": "1",
                                "requirements": [{"requirement_id": "R1", "summary": "Demo"}]})
    assert result.publication_date is None
    assert result.requirements[0].mandatory_level == "UNKNOWN"


def test_missing_identifier():
    with pytest.raises(ValueError):
        normalize("VISA", {})


def test_report_roundtrip():
    payload = {"bulletin": {"scheme": "VISA", "bulletin_id": "DEMO", "revision": "1",
                            "title": "=1+1", "requirements": [{"requirement_id": "R1",
                            "summary": "Demo"}]}}
    response = TestClient(app).post("/review/report", json=payload)
    assert response.status_code == 200
    wb = load_workbook(BytesIO(response.content))
    assert len(wb.sheetnames) == 8
    assert wb["System Reviews"].max_row == 5
    assert wb["Impact Matrix"]["B2"].value == "INSUFFICIENT_EVIDENCE"
    assert wb["Bulletin"]["B5"].data_type != "f"
    assert wb["Jira Tasks"].max_row == 1
