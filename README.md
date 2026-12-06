# zombiecull

> **Zombie Resource Cleaner** — find and safely clean up unused cloud
> resources (FinOps). Scans an inventory, classifies zombies (unattached
> volumes, idle instances, expired snapshots, empty load balancers), protects
> anything still referenced, and produces a risk-ranked deletion plan that is
> **dry-run by default**.

[![Python](https://img.shields.io/badge/python-3.9+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/abhishekverma1996/zombiecull/actions/workflows/ci.yml/badge.svg)](https://github.com/abhishekverma1996/zombiecull/actions)

## Why

Developers spin up test instances, volumes, snapshots, and load balancers —
and forget to delete them. The cloud bill at month-end is the symptom. The
problem is that **deleting cloud resources is dangerous**: you must never
remove something that is still in use.

`zombiecull` solves the safety part properly:

- **Classifies** resources by configurable policies
  (unattached volume, idle instance, expired snapshot, empty load balancer).
- **Protects** any resource that is still referenced by something live
  (dependency guard) — those are never candidates.
- **Ranks risk** (low/medium/high) and never deletes high-risk by default.
- **Dry-run by default** — the CLI only *plans* until you pass `--apply`,
  and even then high-risk items require `--allow-high-risk`.

## Architecture

```
inventory (JSON) ──► CloudProvider (interface)
                          │  MockProvider (built-in, for tests/demo)
                          │  Azure/AWS/GCP providers plug in later
                          ▼
                     Engine.analyse()
                          │   policy rules → find zombies
                          │   referenced_by() → mark protected
                          ▼
                     Findings + Plan (risk-rank)
                          │
                          ▼
                     cull (dry-run default → --apply)
```

The provider interface (`CloudProvider`) is the integration point: today a
`MockProvider` runs against a JSON inventory so everything is testable offline.
A real cloud SDK provider implements the same three methods —
`list_resources`, `referenced_by`, `delete`.

## Quickstart

```bash
pip install -e .

# Scan (mock provider + sample inventory)
zombiecull scan --inventory example-inventory.json

# See the deletion plan
zombiecull plan --inventory example-inventory.json

# Dry-run cull (default — deletes nothing)
zombiecull cull --inventory example-inventory.json

# Actually delete eligible (low/medium) resources
zombiecull cull --inventory example-inventory.json --apply

# …and include high-risk candidates
zombiecull cull --inventory example-inventory.json --apply --allow-high-risk
```

### Example output (plan)

```
resource               type           status    risk    owner     reason
---------------------  -------------  --------  ------  -------  -------------------------
vol-zombie             disk           zombie    low     dev-team  unattached 60d
vm-idle                instance       zombie    high    dev-team  idle 30d
snap-old               snapshot       zombie    medium  data      older than retention
snap-referenced        snapshot       protected  medium  data      referenced by ['vm-active']
```

## Safety model

| Rule | Behaviour |
|---|---|
| Referenced resources | always `protected`, never deleted |
| High-risk | excluded from `cull` unless `--allow-high-risk` |
| Default | `cull` is dry-run; `--apply` required to delete |
| Exit codes | 0 success · 2 configuration/inventory error |

## Configuration (policies)

```json
{
  "policy": {
    "disk": { "zombie_age_days": 30 },
    "instance": { "idle_days": 14 },
    "snapshot": { "retention_days": 90 },
    "load_balancer": { "empty_pool_days": 7 }
  },
  "risk": {
    "high": ["instance"],
    "medium": ["snapshot", "load_balancer"],
    "low": ["disk"]
  }
}
```

## Project layout

```
.
├── zombiecull/
│   ├── models.py      # Resource, Finding, Risk
│   ├── provider.py    # CloudProvider ABC + MockProvider
│   ├── policy.py      # classification rules + default policies
│   ├── engine.py      # analyse / plan / cull
│   ├── report.py      # table + JSON
│   └── cli.py
├── tests/
├── example-inventory.json
├── pyproject.toml
└── .github/workflows/ci.yml
```

## Architecture

```mermaid
flowchart LR
    A[Inventory JSON] --> B[CloudProvider]
    B --> C[Engine.analyse]
    C --> D[Findings: zombie / protected]
    D --> E[Plan: risk-ranked]
    E --> F[cost_estimator.py: $/mo]
    F --> G[Cull --apply]
```

## Cost attribution & governance

- `scripts/cost_estimator.py` attaches an estimated monthly USD waste per
  finding (from a price table) so the plan answers **"how much can we save?"**
- `governance/` contains sample Azure policy assignments (deny public IP,
  require owner tag, allowed locations) to prevent new zombies from appearing.

## Author

**Abhishek Verma** — DevOps & SRE (Azure · Kubernetes · Terraform)
