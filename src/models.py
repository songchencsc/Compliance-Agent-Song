from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Evidence(StrictModel):
    evidence_id: str = Field(min_length=1)
    source_ref: str = Field(min_length=1)
    claim: str = Field(min_length=1)


class Requirement(StrictModel):
    requirement_id: str = Field(min_length=1)
    summary: str
    change_type: str = "UNKNOWN"
    mandatory_level: Literal["MANDATORY", "CONDITIONAL", "OPTIONAL", "UNKNOWN"] = "UNKNOWN"
    effective_date: date | None = None
    categories: list[str] = Field(default_factory=list)
    evidence: list[Evidence] = Field(default_factory=list)


class Bulletin(StrictModel):
    schema_version: Literal["1.0"] = "1.0"
    scheme: Literal["VISA", "MASTERCARD", "CUP"]
    bulletin_id: str
    revision: str
    title: str
    publication_date: date | None = None
    requirements: list[Requirement] = Field(min_length=1)

    @model_validator(mode="after")
    def unique_requirements(self):
        ids = [r.requirement_id for r in self.requirements]
        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate requirement IDs")
        return self


class ReviewInput(StrictModel):
    requirement_id: str
    system_id: str
    applicability: Literal["APPLICABLE", "NOT_APPLICABLE", "UNKNOWN"] = "UNKNOWN"
    compliance: Literal["COMPLIANT", "NONCOMPLIANT", "PARTIAL", "UNKNOWN"] = "UNKNOWN"
    change_required: bool | None = None
    conflict: bool = False
    exclusion_verified: bool = False
    gap_verified: bool = False
    suspected_gap: bool = False
    checks_complete: bool = False
    evidence: list[Evidence] = Field(default_factory=list)
