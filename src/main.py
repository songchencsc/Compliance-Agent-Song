from fastapi import FastAPI, HTTPException, Response, UploadFile
from pydantic import BaseModel, Field

from src.config import RoutingRule, compile_release, route
from src.decision import decide
from src.models import Bulletin, ReviewInput
from src.ingestion import ingest_pdf, MAX_BYTES
from src.extraction import MockAzureExtractionAdapter
from src.excel_config import compile_workbook
from src.normalization import normalize
from src.report import build_report

app = FastAPI(title="Compliance Agent synthetic MVP")
SYSTEMS = ("S01", "S02", "S03", "S04")
RELEASE = compile_release("demo-1", [
    RoutingRule(rule_id="R1", category="ATM", team="ATM_REVIEW", approval_status="APPROVED"),
    RoutingRule(rule_id="R2", category="ATM", team="OPERATIONS", approval_status="APPROVED"),
])


class MatrixRequest(BaseModel):
    bulletin: Bulletin
    reviews: list[ReviewInput] = Field(default_factory=list)


@app.get("/health")
def health():
    return {"status": "ok", "mode": "synthetic"}


@app.get("/schema/bulletin")
def schema():
    return Bulletin.model_json_schema()


@app.post("/review/matrix")
def matrix(request: MatrixRequest):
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
                "analysis_mode": "SOURCE" if system in SYSTEMS[:2] else "DOCUMENT",
                "evidence": [e.model_dump() for e in review.evidence] if review else [],
            }
        rows.append({"requirement_id": req.requirement_id, "systems": cells,
                     "suggested_teams": route(req.categories, RELEASE)})
    return {"bulletin_id": request.bulletin.bulletin_id, "revision": request.bulletin.revision,
            "config_release": RELEASE.version, "closure_allowed": False, "rows": rows}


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
