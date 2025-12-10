import uuid

import rhizome.ids as legacy_ids
from rhizome.identity import namespace_from_url, random_uuid, stable_uuid


def test_stable_uuid_deterministic() -> None:
    ns = namespace_from_url("rhizome")
    assert stable_uuid(ns, "foo") == stable_uuid(ns, "foo")
    assert stable_uuid(ns, "foo") != stable_uuid(ns, "bar")
    assert stable_uuid(ns, "foo") == legacy_ids.stable_uuid(ns, "foo")


def test_random_uuid_uniqueness() -> None:
    a = random_uuid()
    b = random_uuid()
    assert a != b
    # Basic structure check
    assert uuid.UUID(a).version == 4
    assert uuid.UUID(b).version == 4


def test_namespace_from_url_matches_uuid5() -> None:
    seed = "rhizome:test"
    assert namespace_from_url(seed) == uuid.uuid5(uuid.NAMESPACE_URL, seed)
