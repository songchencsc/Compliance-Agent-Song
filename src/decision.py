from src.models import ReviewInput


def decide(review: ReviewInput) -> str:
    """Provisional only. Evidence assertions must be independently verified."""
    if review.conflict:
        return "INSUFFICIENT_EVIDENCE"
    if review.applicability == "NOT_APPLICABLE":
        if review.exclusion_verified and review.evidence and not review.gap_verified and review.change_required is not True:
            return "NOT_APPLICABLE"
        return "INSUFFICIENT_EVIDENCE"
    if review.applicability != "APPLICABLE":
        return "INSUFFICIENT_EVIDENCE"
    if review.gap_verified and review.evidence and review.change_required is True and review.compliance in {"NONCOMPLIANT", "PARTIAL"}:
        return "IMPACT"
    if review.suspected_gap:
        return "POTENTIAL_IMPACT"
    if not review.checks_complete or not review.evidence or review.gap_verified:
        return "INSUFFICIENT_EVIDENCE"
    if review.compliance == "COMPLIANT" and review.change_required is False:
        return "ALREADY_COMPLIANT"
    return "INSUFFICIENT_EVIDENCE"
