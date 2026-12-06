#!/usr/bin/env python3
"""Attach estimated monthly cost to zombie findings (illustrative price table).

Usage: zombie findings JSON -> each finding gets "est_monthly_usd".
"""
import json
import sys

PRICE_TABLE = {
    "disk": 0.10,            # per GB-month placeholder
    "instance": 18.00,       # B2s placeholder
    "snapshot": 0.05,        # per GB-month placeholder
    "load_balancer": 15.00,  # standard LB placeholder
}


def estimate(findings, per_gb=None):
    total = 0.0
    for f in findings:
        unit = PRICE_TABLE.get(f.get("type", ""), 0.0)
        # when age_days present, scale snapshot/disk by size placeholder
        if f.get("type") in ("disk", "snapshot"):
            gb = per_gb or 100
            unit = unit * gb
        est = unit
        f["est_monthly_usd"] = round(est, 2)
        total += est
    return findings, round(total, 2)


def main(path):
    with open(path, encoding="utf-8") as fh:
        findings = json.load(fh)
    findings, total = estimate(findings)
    for f in findings:
        print(f"- {f.get('resource')} ({f.get('type')}) ~${f.get('est_monthly_usd')}/mo")
    print(f"total estimated monthly waste: ${total}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
