"""Cloud provider abstraction + mock implementation."""
from abc import ABC, abstractmethod

from .models import Resource


class CloudProvider(ABC):
    """Interface every real cloud adapter must implement."""

    @abstractmethod
    def list_resources(self):
        """Return list[Resource] currently present."""

    @abstractmethod
    def referenced_by(self, resource_id):
        """Return set of resource ids that reference the given resource."""

    @abstractmethod
    def delete(self, resource_id):
        """Delete the resource; return True on success."""


class MockProvider(CloudProvider):
    """In-memory provider driven by a JSON inventory (tests + demo)."""

    def __init__(self, resources):
        self._resources = {r.id: r for r in resources}
        self._index = {}
        for rid, resource in self._resources.items():
            for ref in resource.props.get("refs", []) or []:
                self._index.setdefault(ref, set()).add(rid)

    def list_resources(self):
        return list(self._resources.values())

    def referenced_by(self, resource_id):
        return set(self._index.get(resource_id, set()))

    def delete(self, resource_id):
        if resource_id not in self._resources:
            return False
        del self._resources[resource_id]
        for refs in self._index.values():
            refs.discard(resource_id)
        return True

    @property
    def remaining_ids(self):
        return set(self._resources)
