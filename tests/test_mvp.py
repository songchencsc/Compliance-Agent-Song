from fastapi.testclient import TestClient

from src.config import RoutingRule, compile_release, route
from src.decision import decide
from src.main import app
from src.models import Evidence, ReviewInput

EVIDENCE = [Evidence(evidence_id="E1", source_ref="synthetic:1", claim="Demo gap")]


def test_unknown_is_not_no_impact():
    assert decide(ReviewInput(requirement_id="R1", system_id="S01")) == "INSUFFICIENT_EVIDENCE"


def test_verified_gap():
    review = ReviewInput(requirement_id="R1", system_id="S01", applicability="APPLICABLE",
                         compliance="NONCOMPLIANT", change_required=True, gap_verified=True,
                         evidence=EVIDENCE)
    assert decide(review) == "IMPACT"
    assert decide(review.model_copy(update={"conflict": True})) == "INSUFFICIENT_EVIDENCE"


def test_compliance_requires_evidence():
    review = ReviewInput(requirement_id="R1", system_id="S02", applicability="APPLICABLE",
                         compliance="COMPLIANT", change_required=False, checks_complete=True)
    assert decide(review) == "INSUFFICIENT_EVIDENCE"
    assert decide(review.model_copy(update={"evidence": EVIDENCE})) == "ALREADY_COMPLIANT"


def test_draft_routing_excluded():
    release = compile_release("v1", [RoutingRule(rule_id="1", category="ATM", team="A")])
    assert route(["ATM"], release) == ["MANUAL_TRIAGE"]


def test_matrix_independent():
    payload = {"bulletin": {"scheme": "VISA", "bulletin_id": "DEMO", "revision": "1",
                            "title": "Synthetic", "requirements": [{"requirement_id": "R1",
                            "summary": "Demo", "categories": ["ATM"]}]},
               "reviews": [{"requirement_id": "R1", "system_id": "S01",
                            "applicability": "APPLICABLE", "compliance": "NONCOMPLIANT",
                            "change_required": True, "gap_verified": True,
                            "evidence": [e.model_dump() for e in EVIDENCE]}]}
    response = TestClient(app).post("/review/matrix", json=payload)
    assert response.status_code == 200
    result = response.json()
    cells = result["rows"][0]["systems"]
    assert len(cells) == 4
    assert cells["S01"]["proposed_decision"] == "IMPACT"
    assert cells["S02"]["proposed_decision"] == "INSUFFICIENT_EVIDENCE"
    assert not result["closure_allowed"]
