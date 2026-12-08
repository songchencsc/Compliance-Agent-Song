"""Synthetic structured portal adapters; not real scheme format specifications."""
from pydantic import ValidationError

from src.models import Bulletin

ALIASES = {
    "VISA": ("Article ID", "Title", "Publication Date"),
    "MASTERCARD": ("Announcement ID", "Title", "Published Date"),
    "CUP": ("公告编号", "标题", "发布日期"),
}


def normalize(scheme: str, record: dict) -> Bulletin:
    if scheme not in ALIASES:
        raise ValueError("Unsupported scheme")
    identifier, title, published = ALIASES[scheme]
    # Requirements must already be extracted; never guess missing dates or scope.
    try:
        return Bulletin.model_validate({
            "scheme": scheme,
            "bulletin_id": record[identifier],
            "title": record[title],
            "publication_date": record.get(published),
            "revision": record["revision"],
            "requirements": record["requirements"],
        })
    except (KeyError, ValidationError) as exc:
        raise ValueError("Incomplete or invalid structured bulletin") from exc
