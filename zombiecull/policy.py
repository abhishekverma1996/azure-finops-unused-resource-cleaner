"""Zombie classification rules."""
DEFAULT_POLICY = {
    "disk": {"zombie_age_days": 30},
    "instance": {"idle_days": 14},
    "snapshot": {"retention_days": 90},
    "load_balancer": {"empty_pool_days": 7},
}

DEFAULT_RISK = {
    "high": ["instance"],
    "medium": ["snapshot", "load_balancer"],
    "low": ["disk"],
}


def classify(resource, policy_cfg):
    """Return (status, reason): status is 'zombie' or None."""
    res_type = resource.type
    p = policy_cfg.get(res_type, {})
    props = resource.props

    if res_type == "disk":
        attached = props.get("attached_to")
        if attached:
            return None, f"attached to {attached}"
        age = int(props.get("age_days", 0) or 0)
        threshold = int(p.get("zombie_age_days", 30))
        if age >= threshold:
            return "zombie", f"unattached {age}d"
        return None, f"unattached but young ({age}d)"

    if res_type == "instance":
        idle = int(props.get("idle_days", 0) or 0)
        threshold = int(p.get("idle_days", 14))
        if idle >= threshold:
            return "zombie", f"idle {idle}d"
        return None, f"active (idle {idle}d)"

    if res_type == "snapshot":
        age = int(props.get("age_days", 0) or 0)
        threshold = int(p.get("retention_days", 90))
        if age >= threshold:
            return "zombie", f"older than retention ({age}d)"
        return None, f"within retention ({age}d)"

    if res_type == "load_balancer":
        empty = int(props.get("empty_pool_days", 0) or 0)
        threshold = int(p.get("empty_pool_days", 7))
        if empty >= threshold:
            return "zombie", f"empty backend pool for {empty}d"
        return None, "backend pool has targets"

    return None, "no policy for type"


def risk_for(res_type, risk_map):
    for risk, types in risk_map.items():
        if res_type in types:
            return risk
    return "low"
