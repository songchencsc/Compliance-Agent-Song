from io import BytesIO

from fastapi.testclient import TestClient
from openpyxl import Workbook, load_workbook

from src import main
from src.config import RoutingRule, compile_release
from src.excel_config import HEADERS
from src.releases import ReleaseStore


def test_release_publish_pin_export_and_rollback(monkeypatch):
    initial = compile_release("initial", [
        RoutingRule(rule_id="R0", category="ATM", team="OLD", approval_status="APPROVED"),
    ])
    monkeypatch.setattr(main, "STORE", ReleaseStore(initial))
    client = TestClient(main.app)
    payload = {"bulletin": {"scheme": "VISA", "bulletin_id": "DEMO", "revision": "1",
                            "title": "Demo", "requirements": [{"requirement_id": "R1",
                            "summary": "Demo", "categories": ["ATM"]}]}}
    first = client.post("/review/matrix", json=payload).json()
    assert first["config_release"] == "initial"
    assert first["rows"][0]["suggested_teams"] == ["OLD"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Routing Rules"
    ws.append(HEADERS)
    ws.append(["R1", "ATM", "NEW", "YES", "APPROVED"])
    stream = BytesIO()
    wb.save(stream)
    upload = {"file": ("demo.xlsx", stream.getvalue())}
    path = "/config/publish?version=next"
    assert client.post(path, files=upload).status_code == 422
    assert client.post(path + "&approved=true", files=upload).status_code == 200
    assert client.post(path + "&approved=true", files=upload).status_code == 422
    current = client.post("/review/matrix", json=payload).json()
    assert current["rows"][0]["suggested_teams"] == ["NEW"]
    pinned = {**payload, "config_release": "initial"}
    assert client.post("/review/matrix", json=pinned).json() == first
    report = load_workbook(BytesIO(client.post("/review/report", json=pinned).content))
    assert report["Readme"]["B3"].value == "initial"
    assert report["Team Reviews"]["B2"].value == "OLD"
    report.close()
    for endpoint in ("/review/matrix", "/review/report"):
        assert client.post(endpoint, json={**payload, "config_release": "missing"}).status_code == 422
    assert client.post("/config/rollback?version=initial").status_code == 422
    assert client.post("/config/rollback?version=initial&approved=true").status_code == 200
    assert client.post("/review/matrix", json=payload).json() == first
    assert client.post("/review/matrix", json={**payload, "config_release": "next"}).json() == current
