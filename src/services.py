"""Synthetic service discovery; matches are leads, not impact evidence."""
from dataclasses import dataclass

from src.models import Requirement


@dataclass(frozen=True)
class Service:
    service_id: str
    system_id: str
    category: str
    support_status: str
    version: str
    evidence_ref: str
    dependencies: tuple[str, ...] = ()


CATALOG = (
    Service("ATM-01", "S01", "ATM", "SUPPORTED", "demo", "synthetic:ATM-01", ("AUTH-01",)),
    Service("AUTH-01", "S01", "AUTH", "SUPPORTED", "demo", "synthetic:AUTH-01"),
    Service("ATM-02", "S02", "ATM", "UNKNOWN", "demo", "synthetic:ATM-02"),
    Service("ATM-03", "S03", "ATM", "SUPPORTED", "demo", "synthetic:ATM-03"),
    Service("ATM-04", "S04", "ATM", "NOT_SUPPORTED", "demo", "synthetic:ATM-04"),
)


def discover(requirement: Requirement, system: str) -> dict:
    services = {s.service_id: s for s in CATALOG if s.system_id == system}
    matched = {s.service_id for s in services.values() if s.category in requirement.categories}
    pending = list(matched)
    missing = set()
    while pending:
        for dependency in services[pending.pop()].dependencies:
            if dependency not in services:
                missing.add(dependency)
            elif dependency not in matched:
                matched.add(dependency)
                pending.append(dependency)
    return {"service_ids": sorted(matched), "missing_dependencies": sorted(missing),
            "needs_review": True, "reason": "Candidate services only" if matched else "No match; investigate"}
