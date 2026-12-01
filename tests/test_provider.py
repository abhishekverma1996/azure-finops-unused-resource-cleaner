from zombiecull.models import Resource
from zombiecull.provider import MockProvider


def test_mock_provider_referenced_by():
    r1 = Resource(id="a", type="disk", props={"refs": ["b"]})
    r2 = Resource(id="b", type="snapshot")
    provider = MockProvider([r1, r2])
    assert provider.referenced_by("b") == {"a"}
    assert provider.referenced_by("a") == set()


def test_mock_provider_delete():
    provider = MockProvider([Resource(id="a", type="disk")])
    assert provider.delete("a") is True
    assert provider.delete("a") is False
    assert "a" not in provider.remaining_ids
