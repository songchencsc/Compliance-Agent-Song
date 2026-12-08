from fastapi.testclient import TestClient

from src.config import RoutingRule, compile_release, route
from src.jira_mock import MockJira
from src.main import app
from src.models import Requirement
from src.releases import ReleaseStore
from src.services import discover


def test_release_snapshot_and_rollback():
    first = compile_release("v1", [])
    store = ReleaseStore(first)
    second = compile_release("v2", [RoutingRule(rule_id="R1", category="ATM", team="A",
                                                approval_status="APPROVED")])
    store.publish(second, True)
    assert route(["ATM"], store.current()) == ["A"]
    assert route(["ATM"], first) == ["MANUAL_TRIAGE"]
    assert store.rollback("v1", True) == first


def test_service_discovery_independent():
    req = Requirement(requirement_id="R1", summary="Demo", categories=["ATM"])
    assert discover(req, "S01")["service_ids"] == ["ATM-01", "AUTH-01"]
    assert discover(req, "S04")["service_ids"] == ["ATM-04"]
    assert discover(req, "S04")["needs_review"]


def test_mock_jira_idempotent():
    jira = MockJira()
    first = jira.create("B", "1", "R", "TEAM", "REVIEW", True)
    assert jira.create("B", "1", "R", "TEAM", "REVIEW", True) == first
    assert len(jira.list_tasks()) == 1


def test_dashboard():
    response = TestClient(app).get("/dashboard")
    assert response.status_code == 200
    assert "Generate matrix" in response.text
