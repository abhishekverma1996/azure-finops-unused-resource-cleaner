"""Data models."""
from dataclasses import dataclass, field
from enum import Enum


class Risk(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


RISK_ORDER = ("high", "medium", "low")


@dataclass
class Resource:
    id: str
    type: str
    region: str = ""
    tags: dict = field(default_factory=dict)
    props: dict = field(default_factory=dict)

    @property
    def owner(self):
        return self.tags.get("owner") or self.tags.get("team") or "unknown"


@dataclass
class Finding:
    resource_id: str
    resource_type: str
    status: str  # zombie | protected | ok
    reason: str
    risk: str = "low"
    owner: str = "unknown"
    age_days: int = None
