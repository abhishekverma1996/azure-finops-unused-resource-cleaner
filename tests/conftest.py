import pytest

from zombiecull.models import Resource
from zombiecull.provider import MockProvider


def make_resource(rid, rtype, **props):
    tags = props.pop("tags", {})
    return Resource(id=rid, type=rtype, region="centralindia", tags=tags, props=props)


@pytest.fixture()
def provider():
    resources = [
        make_resource("vol-zombie", "disk", attached_to=None, age_days=60, tags={"owner": "dev-team"}),
        make_resource("vol-attached", "disk", attached_to="vm-active", age_days=100, tags={"owner": "dev-team"}),
        make_resource("vol-young", "disk", attached_to=None, age_days=5, tags={"owner": "dev-team"}),
        make_resource("vm-idle", "instance", idle_days=30, tags={"owner": "dev-team"}),
        make_resource("vm-active", "instance", idle_days=0, tags={"owner": "dev-team"}, refs=["vol-attached", "snap-referenced"]),
        make_resource("snap-old", "snapshot", age_days=200, tags={"owner": "data"}),
        make_resource("snap-new", "snapshot", age_days=10, tags={"owner": "data"}),
        make_resource("snap-referenced", "snapshot", age_days=500, tags={"owner": "data"}),
        make_resource("lb-empty", "load_balancer", empty_pool_days=20, tags={"owner": "platform"}),
    ]
    return MockProvider(resources)
