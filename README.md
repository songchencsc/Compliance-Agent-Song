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
