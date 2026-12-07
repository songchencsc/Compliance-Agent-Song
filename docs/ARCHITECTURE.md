# Architecture
Proposed modular monolith: React web UI, FastAPI API, Python worker, PostgreSQL, object storage, hybrid search, queue and Azure OpenAI. Azure AI Search, Document Intelligence, Service Bus, Container Apps, Entra ID, Key Vault and Monitor are candidates subject to approval. Start with local synthetic fixtures and manual uploads.
## Flow
Acquisition -> parsing -> normalization -> screening/classification -> approved routing -> parallel team and system reviews -> decision engine -> human approval -> Jira implementation -> validation -> closure.
Logical modules: acquisition, normalization, screening, classification, routing, service discovery, historical retrieval, source analysis, document evidence analysis, decision, Jira management, rule mining. Deterministic operations use code, not autonomous LLM calls.
## Data model
bulletins, bulletin_versions, documents, requirements, systems, services, module_mappings, repository_snapshots, historical_reviews, analysis_runs, evidence, system_reviews, team_reviews, review_tasks, implementation_tasks, jira_links, notifications, audit_events, config_assets, config_versions, config_releases, release_items, approvals, test_results.
Unique review key: bulletin revision + requirement + system or team + run. Immutable evidence references include source page/section or commit SHA/path/line, version, timestamp and access policy. Pin configuration, model, prompt, KB and source snapshot per run.
## Lifecycle
Downloaded -> Normalized -> Screened -> Assigned -> Under Review -> Review Completed -> Impact Confirmed -> Implementation -> Validation -> Closed. Separate review and implementation status; allow hold, superseded and reopened. Never equate Jira Done with compliance closure.
## Integrations
Portal adapters use approved API or permitted browser automation, never bypass MFA. GitHub read-only scoped app, deployed revision verification, local indexing and hybrid retrieval. Jira adapter supports Cloud/Data Center mapping, idempotency key, outbox retries, webhook verification or polling, conflict reconciliation. Platform owns compliance decisions; Jira owns execution status.
