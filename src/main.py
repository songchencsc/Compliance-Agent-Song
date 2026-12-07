from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.config import RoutingRule, compile_release, route
from src.decision import decide
from src.models import Bulletin, ReviewInput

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
