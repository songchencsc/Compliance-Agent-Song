from fastapi import FastAPI, HTTPException, Response, UploadFile
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from src.config import RoutingRule, compile_release, route
from src.dashboard import HTML
from src.decision import decide
from src.excel_config import compile_workbook
from src.extraction import MockAzureExtractionAdapter
from src.ingestion import MAX_BYTES, ingest_pdf
from src.jira_mock import MockJira
from src.models import Bulletin, ReviewInput
from src.normalization import normalize
from src.releases import ReleaseStore
from src.report import build_report
from src.services import CATALOG, discover

app = FastAPI(title="Compliance Agent synthetic MVP")
SYSTEMS = ("S01", "S02", "S03", "S04")
RELEASE = compile_release("demo-1", [
    RoutingRule(rule_id="R1", category="ATM", team="ATM_REVIEW", approval_status="APPROVED"),
    RoutingRule(rule_id="R2", category="ATM", team="OPERATIONS", approval_status="APPROVED"),
])


STORE = ReleaseStore(RELEASE)
JIRA = MockJira()


class MatrixRequest(BaseModel):
    bulletin: Bulletin
    reviews: list[ReviewInput] = Field(default_factory=list)
    config_release: str | None = None


@app.get("/health")
def health():
    return {"status": "ok", "mode": "synthetic"}


@app.get("/schema/bulletin")
def schema():
    return Bulletin.model_json_schema()


@app.post("/review/matrix")
def matrix(request: MatrixRequest):
    try:
        release = STORE.resolve(request.config_release)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    ids = {r.requirement_id for r in request.bulletin.requirements}
    reviews = {}
    for review in request.reviews:
        key = (review.requirement_id, review.system_id)
        if key in reviews or key[0] not in ids or key[1] not in SYSTEMS:
            raise HTTPException(422, "Duplicate or unknown review key")
        reviews[key] = review
    rows = []
    for req in request.bulletin.requirements:
        cells = {}
        for system in SYSTEMS:
            review = reviews.get((req.requirement_id, system))
            cells[system] = {
                "proposed_decision": decide(review) if review else "INSUFFICIENT_EVIDENCE",
                "approval_status": "PENDING_REVIEW",
                "service_discovery": discover(req, system),
                "analysis_mode": "SOURCE" if system in SYSTEMS[:2] else "DOCUMENT",
                "evidence": [e.model_dump() for e in review.evidence] if review else [],
            }
        rows.append({"requirement_id": req.requirement_id, "systems": cells,
                     "suggested_teams": route(req.categories, release)})
    return {"bulletin_id": request.bulletin.bulletin_id, "revision": request.bulletin.revision,
            "config_release": release.version, "closure_allowed": False, "rows": rows}


class NormalizeRequest(BaseModel):
    scheme: str
    record: dict


@app.post("/bulletin/normalize")
def normalize_endpoint(request: NormalizeRequest):
    try:
        return normalize(request.scheme, request.record)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/review/report")
def report_endpoint(request: MatrixRequest):
    return Response(build_report(request.bulletin, matrix(request)),
                    media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": "attachment; filename=review.xlsx"})


@app.post("/bulletin/ingest")
async def ingest_endpoint(file: UploadFile):
    try:
        return ingest_pdf(await file.read(MAX_BYTES + 1))
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


class MockExtractionRequest(BaseModel):
    scheme: str
    document: dict
    fixture: dict


@app.post("/bulletin/extract/mock")
def mock_extract(request: MockExtractionRequest):
    try:
        return MockAzureExtractionAdapter().extract(request.scheme, request.document, request.fixture)
    except (ValueError, KeyError, TypeError) as exc:
        raise HTTPException(422, "Invalid mock extraction input") from exc


@app.post("/config/compile")
async def compile_endpoint(file: UploadFile, version: str):
    try:
        release = compile_workbook(await file.read(2 * 1024 * 1024 + 1), version)
        return {"version": release.version, "routes": release.routes, "published": False}
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    return HTML


@app.get("/services")
def services():
    return CATALOG


@app.get("/config/current")
def current_config():
    return STORE.current()


@app.post("/config/publish")
async def publish_config(file: UploadFile, version: str, approved: bool = False):
    try:
        candidate = compile_workbook(await file.read(2 * 1024 * 1024 + 1), version)
        return STORE.publish(candidate, approved)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/config/rollback")
def rollback_config(version: str, approved: bool = False):
    try:
        return STORE.rollback(version, approved)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


class MockTaskRequest(BaseModel):
    bulletin: str
    revision: str
    requirement: str
    owner: str
    task_type: str
    approved: bool = False


@app.post("/jira/mock/tasks")
def create_mock_task(request: MockTaskRequest):
    try:
        return JIRA.create(**request.model_dump())
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/jira/mock/tasks")
def mock_tasks():
    return JIRA.list_tasks()
