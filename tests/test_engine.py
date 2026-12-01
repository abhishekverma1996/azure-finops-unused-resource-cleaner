from zombiecull.engine import Engine


def test_analyse_statuses(provider):
    engine = Engine(provider)
    findings = engine.analyse()
    by_id = {f.resource_id: f for f in findings}

    assert by_id["vol-zombie"].status == "zombie"
    assert by_id["vol-zombie"].risk == "low"
    assert by_id["vol-attached"].status == "ok"
    assert by_id["vol-young"].status == "ok"
    assert by_id["vm-idle"].status == "zombie"
    assert by_id["vm-idle"].risk == "high"
    assert by_id["vm-active"].status == "ok"
    assert by_id["snap-old"].status == "zombie"
    assert by_id["snap-old"].risk == "medium"
    assert by_id["snap-new"].status == "ok"
    assert by_id["lb-empty"].status == "zombie"
    assert by_id["lb-empty"].risk == "medium"
    assert by_id["snap-referenced"].status == "protected"


def test_plan_excludes_high_risk_by_default(provider):
    engine = Engine(provider)
    findings = engine.analyse()
    plan = engine.plan(findings)
    ids = {f.resource_id for f in plan}
    assert "vm-idle" not in ids
    assert {"vol-zombie", "snap-old", "lb-empty"}.issubset(ids)


def test_plan_includes_high_risk_when_allowed(provider):
    engine = Engine(provider)
    findings = engine.analyse()
    plan = engine.plan(findings, allow_high_risk=True)
    ids = {f.resource_id for f in plan}
    assert "vm-idle" in ids


def test_cull_dry_run_deletes_nothing(provider):
    engine = Engine(provider)
    findings = engine.analyse()
    plan, deleted = engine.cull(findings, apply=False)
    assert deleted == []
    assert len(plan) == 3


def test_cull_apply_deletes_eligible_only(provider):
    engine = Engine(provider)
    findings = engine.analyse()
    plan, deleted = engine.cull(findings, apply=True)
    assert sorted(deleted) == ["lb-empty", "snap-old", "vol-zombie"]
    assert "vm-idle" not in deleted
    assert "snap-referenced" not in deleted
    # provider state reflects deletion
    assert "vol-zombie" not in provider.remaining_ids


def test_cull_apply_with_high_risk(provider):
    engine = Engine(provider)
    findings = engine.analyse()
    plan, deleted = engine.cull(findings, apply=True, allow_high_risk=True)
    assert "vm-idle" in deleted
    assert "snap-referenced" not in deleted
