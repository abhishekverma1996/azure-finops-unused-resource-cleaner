"""CLI entry point for zombiecull."""
import argparse
import json
import sys

from . import report
from .engine import Engine
from .models import Resource
from .provider import MockProvider


def _load_inventory(path):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as exc:
        print(f"error: cannot load inventory '{path}': {exc}", file=sys.stderr)
        raise SystemExit(2)
    resources = [Resource(**item) for item in data.get("resources", [])]
    return MockProvider(resources)


def _build_engine(inventory):
    return Engine(inventory)


def _print_results(findings, as_json):
    if as_json:
        print(report.to_json(findings))
    else:
        print(report.render_table(findings))


def cmd_scan(inventory, as_json):
    engine = _build_engine(inventory)
    findings = engine.analyse()
    _print_results(findings, as_json)
    return 0


def cmd_plan(inventory, as_json, allow_high_risk):
    engine = _build_engine(inventory)
    findings = engine.analyse()
    eligible = engine.plan(findings, allow_high_risk)
    if as_json:
        print(report.to_json(eligible))
    else:
        print("=== deletion plan (dry-run) ===")
        print(report.render_table(eligible))
        print(f"\n{len(eligible)} resource(s) eligible for deletion")
    return 0


def cmd_cull(inventory, as_json, apply, allow_high_risk):
    engine = _build_engine(inventory)
    findings = engine.analyse()
    plan, deleted = engine.cull(findings, apply=apply, allow_high_risk=allow_high_risk)
    if as_json:
        print(json.dumps({"plan": report.findings_to_dicts(plan), "deleted": deleted}, indent=2))
    else:
        print("=== plan ===")
        print(report.render_table(plan))
        if apply:
            print(f"\ndeleted ({len(deleted)}): {sorted(deleted)}")
        else:
            print(f"\ndry-run: {len(plan)} eligible, nothing deleted "
                  "(pass --apply to delete; --allow-high-risk to include high-risk)")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="zombiecull", description="Zombie resource cleaner")
    sub = parser.add_subparsers(dest="cmd", required=True)

    def _common(p):
        p.add_argument("--inventory", default="inventory.json", help="inventory JSON (mock provider)")
        p.add_argument("--json", action="store_true", help="machine-readable output")

    p_scan = sub.add_parser("scan", help="scan and classify resources")
    _common(p_scan)

    p_plan = sub.add_parser("plan", help="show deletion plan")
    _common(p_plan)
    p_plan.add_argument("--allow-high-risk", action="store_true")

    p_cull = sub.add_parser("cull", help="dry-run or apply deletion plan")
    _common(p_cull)
    p_cull.add_argument("--apply", action="store_true", help="actually delete (dry-run by default)")
    p_cull.add_argument("--allow-high-risk", action="store_true")

    args = parser.parse_args(argv)
    inventory = _load_inventory(args.inventory)
    if args.cmd == "scan":
        code = cmd_scan(inventory, args.json)
    elif args.cmd == "plan":
        code = cmd_plan(inventory, args.json, args.allow_high_risk)
    else:
        code = cmd_cull(inventory, args.json, args.apply, args.allow_high_risk)
    raise SystemExit(code)


if __name__ == "__main__":
    main()
