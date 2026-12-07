"""Mock Azure OpenAI adapter contract; never contacts a model."""
from typing import Protocol

from src.models import Bulletin
from src.normalization import normalize


class ExtractionAdapter(Protocol):
    def extract(self, scheme: str, document: dict, fixture: dict) -> Bulletin: ...


class MockAzureExtractionAdapter:
    def extract(self, scheme: str, document: dict, fixture: dict) -> Bulletin:
        if document.get("needs_review") or not document.get("pages"):
            raise ValueError("Document requires manual review")
        bulletin = normalize(scheme, fixture)
        pages = {f"page:{p['page']}": p["text"] for p in document["pages"]}
        for requirement in bulletin.requirements:
            if not requirement.evidence:
                raise ValueError("Fixture requirement lacks evidence")
            for evidence in requirement.evidence:
                if evidence.source_ref not in pages or evidence.claim not in pages[evidence.source_ref]:
                    raise ValueError("Fixture evidence does not match document")
        return bulletin
