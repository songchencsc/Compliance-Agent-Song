"""Generate a provisional, synthetic eight-sheet review workbook."""
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from src.models import Bulletin


def safe(value):
    # Prevent spreadsheet formula injection from untrusted bulletin text.
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def build_report(bulletin: Bulletin, matrix: dict) -> bytes:
    wb = Workbook()
    wb.remove(wb.active)

    def sheet(name, headers, rows):
        ws = wb.create_sheet(name)
        ws.append(headers)
        for row in rows:
            ws.append([safe(v) for v in row])
        for cell in ws[1]:
            cell.fill = PatternFill("solid", fgColor="17365D")
            cell.font = Font(color="FFFFFF", bold=True)
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions
        for column in ws.columns:
            width = min(65, max(16, max(len(str(c.value or "")) for c in column) + 2))
            ws.column_dimensions[get_column_letter(column[0].column)].width = width
            for cell in column:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
        return ws

    sheet("Readme", ["Field", "Value"], [
        ["Status", "PROVISIONAL - human review required"],
        ["Config release", matrix["config_release"]],
        ["Closure allowed", False],
        ["Note", "Generated snapshot; regenerate after changes. Synthetic inputs only."],
    ])
    sheet("Bulletin", ["Field", "Value"], [
        ["Scheme", bulletin.scheme], ["Bulletin ID", bulletin.bulletin_id],
        ["Revision", bulletin.revision], ["Title", bulletin.title],
        ["Publication date", bulletin.publication_date],
    ])
    sheet("Requirements", ["ID", "Summary", "Change type", "Mandatory", "Effective date"],
          [[r.requirement_id, r.summary, r.change_type, r.mandatory_level, r.effective_date]
           for r in bulletin.requirements])
    systems = ("S01", "S02", "S03", "S04")
    details, evidence, teams, matrix_rows = [], [], [], []
    for req in bulletin.requirements:
        for e in req.evidence:
            evidence.append([req.requirement_id, "BULLETIN", e.evidence_id, e.source_ref, e.claim])
    for row in matrix["rows"]:
        rid = row["requirement_id"]
        matrix_rows.append([rid] + [row["systems"][s]["proposed_decision"] for s in systems])
        for system in systems:
            cell = row["systems"][system]
            details.append([rid, system, cell["analysis_mode"], cell["proposed_decision"],
                            cell["approval_status"], None,
                            ", ".join(e["evidence_id"] for e in cell["evidence"])])
            for e in cell["evidence"]:
                evidence.append([rid, system, e["evidence_id"], e["source_ref"], e["claim"]])
        for team in row["suggested_teams"]:
            teams.append([rid, team, "SUGGESTED", None])
    ws = sheet("Impact Matrix", ["Requirement", *systems], matrix_rows)
    colors = {"IMPACT": "FCE8E6", "ALREADY_COMPLIANT": "DDF3E8",
              "POTENTIAL_IMPACT": "FFF0CE", "INSUFFICIENT_EVIDENCE": "E8EDF2"}
    for row in ws.iter_rows(min_row=2, min_col=2):
        for cell in row:
            if cell.value in colors:
                cell.fill = PatternFill("solid", fgColor=colors[cell.value])
    sheet("System Reviews", ["Requirement", "System", "Mode", "Proposed decision",
                             "Approval", "Human decision", "Evidence IDs"], details)
    sheet("Team Reviews", ["Requirement", "Team", "Status", "Human decision"], teams)
    sheet("Evidence", ["Requirement", "Scope", "Evidence ID", "Source", "Claim"], evidence)
    sheet("Jira Tasks", ["Requirement", "System or team", "Task type", "Issue key", "Status"], [])
    output = BytesIO()
    wb.save(output)
    return output.getvalue()
