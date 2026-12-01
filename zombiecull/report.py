"""Output formatting."""
import json


def render_table(findings):
    header = ("resource", "type", "status", "risk", "owner", "reason")
    rows = [header]
    for f in findings:
        rows.append((
            f.resource_id, f.resource_type, f.status, f.risk,
            f.owner, f.reason,
        ))
    widths = [max(len(str(row[i])) for row in rows) for i in range(len(header))]
    lines = []
    for row in rows:
        lines.append("  ".join(str(cell).ljust(widths[i]) for i, cell in enumerate(row)))
    lines.insert(1, "  ".join("-" * w for w in widths))
    return "\n".join(lines)


def findings_to_dicts(findings):
    return [
        {
            "resource": f.resource_id,
            "type": f.resource_type,
            "status": f.status,
            "risk": f.risk,
            "owner": f.owner,
            "reason": f.reason,
            "age_days": f.age_days,
        }
        for f in findings
    ]


def to_json(findings):
    return json.dumps(findings_to_dicts(findings), indent=2)
