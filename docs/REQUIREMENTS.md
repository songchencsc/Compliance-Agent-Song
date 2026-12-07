# Requirements baseline V2.0
Public reference design; all examples synthetic.
## Functional scope
FR01 Acquire Visa, Mastercard and UnionPay bulletins through independent authorized portal adapters; manual upload fallback. Track manifests, attachments, retries, missing publications, document hashes, revisions and supersession.
FR02 Parse text, tables, footnotes and appendices; preserve original evidence and normalize to canonical JSON. Split independently actionable requirements; distinguish publication, effective, implementation and certification dates. Unknown values remain null.
FR03 Screen relevance, mandatory level, priority, category, region, role, product, channel, domain and change type. Unknown routes to manual triage; no automatic dismissal.
FR04 Route each requirement to all applicable review teams using approved category rules, ownership and reviewer assignment. Support primary, secondary, backup and manual override. Track independent team review states and deadlines.
FR05 Maintain service catalog and capability matrix per system, scheme, deployed version, interface and dependencies.
FR06 Support two illustrative source-available systems and two source-unavailable systems. Share extraction and analysis plans, never final decisions. Source-available: scoped code/config/schema/test search and module delta analysis. Source-unavailable: service specs, config, certification, vendor and SME evidence.
FR07 Retrieve approved historical reviews, prioritizing same system and version; history is supporting evidence only.
FR08 Evaluate applicability, compliance, change requirement and evidence completeness separately. Human approval of final decision. Include business, operation, interface and certification impact beyond systems.
FR09 Consolidate requirement-by-system matrix and independent team reviews; export Excel and web view from the same data.
FR10 Jira adapter creates review tasks after routing approval and implementation tasks after impact approval; link requirements, owners, deadlines and evidence. Idempotency, status sync, retries, escalation and reconciliation.
FR11 Closure requires all mandatory reviews, implementation, testing, certification and deployment evidence as applicable. Revised bulletins reopen affected reviews without deleting history.
FR12 Versioned configuration import, validation, regression, approval, publication, rollback and audit. Dashboard, role-based access, evidence retention and feedback mining.
## Open decisions
Portal access and MFA, actual roles and ownership, system inventory and deployed versions, Jira Cloud vs Data Center and issue mappings, authorized model/data scope, retention, SLAs and final approval authority require private stakeholder confirmation.
