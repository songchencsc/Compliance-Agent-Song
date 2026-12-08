from dataclasses import dataclass

from pydantic import BaseModel, ConfigDict


class RoutingRule(BaseModel):
    model_config = ConfigDict(extra="forbid")
    rule_id: str
    category: str
    team: str
    enabled: bool = True
    approval_status: str = "DRAFT"


@dataclass(frozen=True)
class Release:
    version: str
    routes: tuple[tuple[str, str], ...]


def compile_release(version: str, rules: list[RoutingRule]) -> Release:
    """Compile synthetic approved records once; no Excel reads at runtime."""
    if not version.strip():
        raise ValueError("Release version required")
    if len({r.rule_id for r in rules}) != len(rules):
        raise ValueError("Duplicate rule IDs")
    return Release(version, tuple(sorted({(r.category, r.team) for r in rules
                                         if r.enabled and r.approval_status == "APPROVED"})))


def route(categories: list[str], release: Release) -> list[str]:
    teams = {team for category, team in release.routes if category in categories}
    if not categories or any(c not in {cat for cat, _ in release.routes} for c in categories):
        teams.add("MANUAL_TRIAGE")
    return sorted(teams)
