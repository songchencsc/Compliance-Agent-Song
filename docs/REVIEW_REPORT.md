# Report contract (asset 19)
One bulletin revision, one report, independent system and team reviews. Eight logical sheets: Readme, Bulletin, Requirements, Impact Matrix, System Reviews, Team Reviews, Evidence, Jira Tasks.
Matrix rows are requirements; columns are system IDs. Example synthetic:
| Requirement | S01 | S02 | S03 | S04 |
|---|---|---|---|---|
| R001 field length | Impact | Already Compliant | Potential Impact | Insufficient Evidence |
| R002 product rule | Already Compliant | Impact | Not Applicable | Not Applicable |
Each cell links to detail keyed by requirement/system/run: analysis mode, services, applicability, compliance, change, AI decision/comment, human decision/comment, evidence IDs, required checks, missing evidence, open questions, reviewer, status, approval, Jira keys, configuration release and deployed version.
Team reviews independently capture business/operations/interface/certification impact. Overall confirmed impact if any approved impact; unresolved reviews remain visible and block closure. Distinguish provisional from approved decisions. Matrix and summary derived from detail, not manually maintained snapshots in production.
Evidence: evidence_id, type, source_ref, page/section or commit/path/line, supported claim, version, timestamp, access classification. Jira task links: requirement, system/team, task type, owner, due date, issue key, status.
