import uuid

from rhizome.ids import random_uuid, stable_uuid


def test_stable_uuid_deterministic() -> None:
    ns = uuid.uuid5(uuid.NAMESPACE_URL, "rhizome")
    assert stable_uuid(ns, "foo") == stable_uuid(ns, "foo")
    assert stable_uuid(ns, "foo") != stable_uuid(ns, "bar")


def test_random_uuid_uniqueness() -> None:
    a = random_uuid()
    b = random_uuid()
    assert a != b
    # Basic structure check
    uuid.UUID(a)
    uuid.UUID(b)
