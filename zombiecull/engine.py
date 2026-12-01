"""Core engine: analyse, plan, cull."""
from . import policy as policy_mod
from .models import Finding


class Engine:
    def __init__(self, provider, policy_cfg=None, risk_map=None):
        self.provider = provider
        self.policy = policy_cfg or policy_mod.DEFAULT_POLICY
        self.risk_map = risk_map or policy_mod.DEFAULT_RISK

    def _age(self, resource):
        raw = resource.props.get("age_days")
        return int(raw) if raw is not None else None

    def analyse(self):
        findings = []
        for resource in self.provider.list_resources():
            status, reason = policy_mod.classify(resource, self.policy)
            risk = policy_mod.risk_for(resource.type, self.risk_map)
            age = self._age(resource)
            if status == "zombie":
                refs = self.provider.referenced_by(resource.id)
                if refs:
                    findings.append(Finding(
                        resource.id, resource.type, "protected",
                        f"referenced by {sorted(refs)}", risk=risk,
                        owner=resource.owner, age_days=age,
                    ))
                    continue
                findings.append(Finding(
                    resource.id, resource.type, "zombie", reason,
                    risk=risk, owner=resource.owner, age_days=age,
                ))
            else:
                findings.append(Finding(
                    resource.id, resource.type, "ok", reason,
                    risk=risk, owner=resource.owner, age_days=age,
                ))
        return findings

    def plan(self, findings, allow_high_risk=False):
        eligible = [
            f for f in findings
            if f.status == "zombie" and (f.risk != "high" or allow_high_risk)
        ]
        eligible.sort(key=lambda f: ("high", "medium", "low").index(f.risk))
        return eligible

    def cull(self, findings, apply=False, allow_high_risk=False):
        plan = self.plan(findings, allow_high_risk)
        deleted = []
        if apply:
            for finding in plan:
                if self.provider.delete(finding.resource_id):
                    deleted.append(finding.resource_id)
        return plan, deleted
