import json

import pytest

from zombiecull.cli import _load_inventory, main


def test_missing_inventory_exits_2(tmp_path):
    with pytest.raises(SystemExit) as exc_info:
        _load_inventory(str(tmp_path / "nope.json"))
    assert exc_info.value.code == 2


def test_scan_json(provider, tmp_path, capsys):
    inventory = tmp_path / "inv.json"
    inventory.write_text(json.dumps({
        "resources": [
            {"id": "v1", "type": "disk", "region": "r",
             "tags": {"owner": "x"}, "props": {"attached_to": None, "age_days": 50}}
        ]
    }), encoding="utf-8")
    with pytest.raises(SystemExit) as exc_info:
        main(["scan", "--inventory", str(inventory), "--json"])
    assert exc_info.value.code == 0
    out = json.loads(capsys.readouterr().out)
    assert out[0]["status"] == "zombie"


def test_cull_dry_run_no_delete(provider, tmp_path, capsys):
    inventory = tmp_path / "inv.json"
    inventory.write_text(json.dumps({
        "resources": [
            {"id": "v1", "type": "disk", "region": "r",
             "tags": {}, "props": {"attached_to": None, "age_days": 60}}
        ]
    }), encoding="utf-8")
    with pytest.raises(SystemExit) as exc_info:
        main(["cull", "--inventory", str(inventory)])
    assert exc_info.value.code == 0
    out = capsys.readouterr().out
    assert "dry-run" in out
    assert "deleted" not in out.split("dry-run")[0]
