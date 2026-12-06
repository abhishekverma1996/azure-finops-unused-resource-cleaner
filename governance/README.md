# Governance & Observability runbooks

- `policy-assignments.json` — example policy initiatives (deny public IP,
  require owner tag, allowed locations). Enforce the same baseline the landing
  zone treats as code.
- Observability: point Log Analytics diagnostics at the same workspace; alert
  on zombie growth (count of findings) weekly.

Runbooks:
1. **Weekly FinOps review** — run the cleaner dry-run, review plan, approve.
2. **Quarterly policy audit** — re-apply policy assignments, check exemptions.
