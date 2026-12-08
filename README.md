# Compliance-Agent-Song

Payment scheme compliance management reference design, baseline V2.0. Not a deployed application.

Visa, Mastercard and UnionPay acquisition, normalization, screening, routing, service-based impact analysis, independent system and team reviews, Jira tracking and closure.

- [Requirements](docs/REQUIREMENTS.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Analysis](docs/ANALYSIS.md)
- [Configuration](docs/CONFIGURATION.md)
- [Review report](docs/REVIEW_REPORT.md)
- [Roadmap](ROADMAP.md)
- [Agent instructions](AGENTS.md)
- [Security](SECURITY.md)

Public design only; synthetic examples, no proprietary data. Human approval required for compliance decisions.

## Synthetic MVP quickstart

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn src.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/docs or POST examples/bulletin.json to /review/matrix. GET /schema/bulletin returns the current minimal schema. The API accepts synthetic evidence assertions, not verified production evidence. No authentication, persistence, actual extraction, Excel import, Jira or Azure integration yet. Never expose this prototype publicly.

## V0.2 prototype

POST /bulletin/normalize accepts {scheme, record} with synthetic scheme aliases and pre-extracted requirements. POST /review/report accepts the same payload as /review/matrix and returns an eight-sheet XLSX snapshot. These adapters do not parse PDFs or call AI. All review decisions remain provisional. Jira sheet is empty. See tests/test_normalization_report.py. Issues DEV-001 through DEV-010 track remaining work.

## V0.3 prototype

POST /bulletin/ingest accepts multipart PDF (10 MiB, 100 pages); blank pages flag OCR/manual review. POST /bulletin/extract/mock accepts scheme, ingested document and synthetic structured fixture; exact evidence text must occur on the referenced page. No Azure request. POST /config/compile?version=demo accepts XLSX with Routing Rules sheet and headers rule_id, category, team, enabled, approval_status. Only enabled approved rows compile. This is a release candidate, not publication; V0.4 adds explicit demo publication. No real documents or configs in this public repo. OCR, table extraction, attachment handling and full 18-asset compiler remain future work.

## V0.4
Open /dashboard locally for JSON input, four-system matrix and XLSX download. GET /services lists synthetic services. Discovery includes same-system dependencies and never determines impact. POST /config/publish?version=demo-2&approved=true accepts the routing XLSX; GET /config/current and POST /config/rollback?version=demo-1&approved=true manage the process-local immutable release cache. Each matrix request pins its release. POST /jira/mock/tasks accepts bulletin, revision, requirement, owner, task_type and approved; GET lists simulated tasks. Approval flags are demo assertions, not authenticated approvals. No automatic routing-to-task creation, persistence, status sync or external Jira. Restart clears releases and tasks; single process only. Do not expose publicly.

### V0.4.1 configuration snapshot consistency
Matrix and report accept optional config_release selecting a retained immutable version; unknown versions return 422. Dashboard exports the input and release from the last successful displayed matrix, even after editing the input or publishing a new release. Regenerate to use new input. This pins routing configuration only, not durable review runs or service catalogs. Browser acceptance remains pending.
