"""Compile a synthetic routing workbook into an immutable release candidate."""
from io import BytesIO
from zipfile import ZipFile

from openpyxl import load_workbook

from src.config import Release, RoutingRule, compile_release

HEADERS = ("rule_id", "category", "team", "enabled", "approval_status")
STATUSES = {"DRAFT", "PENDING_REVIEW", "APPROVED", "REJECTED", "RETIRED"}


def compile_workbook(data: bytes, version: str) -> Release:
    if len(data) > 2 * 1024 * 1024:
        raise ValueError("Workbook too large")
    try:
        with ZipFile(BytesIO(data)) as archive:
            if sum(i.file_size for i in archive.infolist()) > 20 * 1024 * 1024:
                raise ValueError("Expanded workbook too large")
        wb = load_workbook(BytesIO(data), read_only=True, data_only=False, keep_links=False)
        try:
            ws = wb["Routing Rules"]
            ws.reset_dimensions()
            rows = ws.iter_rows()
            header = next(rows)
            if tuple(c.value for c in header) != HEADERS:
                raise ValueError("Invalid routing headers")
            rules = []
            for index, row in enumerate(rows, 1):
                if index > 5000:
                    raise ValueError("Too many rows")
                if any(c.data_type == "f" for c in row):
                    raise ValueError("Formula cells forbidden")
                values = tuple(c.value for c in row)
                if not any(v is not None for v in values):
                    continue
                if len(values) != len(HEADERS):
                    raise ValueError("Invalid row width")
                rule_id, category, team, enabled, status = values
                if not all(isinstance(v, str) and v.strip() for v in (rule_id, category, team)):
                    raise ValueError("Missing rule identity")
                if enabled not in ("YES", "NO") or status not in STATUSES:
                    raise ValueError("Invalid enabled or approval status")
                rules.append(RoutingRule(rule_id=rule_id.strip(), category=category.strip(),
                                         team=team.strip(), enabled=enabled == "YES",
                                         approval_status=status))
            return compile_release(version, rules)
        finally:
            wb.close()
    except Exception as exc:
        raise ValueError("Invalid routing workbook") from exc
