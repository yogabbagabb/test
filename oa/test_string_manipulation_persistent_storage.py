import os
import pytest
from oa.string_manipulation_persistent_storage_2 import KVStore


@pytest.fixture
def store_path(tmp_path):
    return str(tmp_path / "kvstore.bin")


def test_basic_set_and_get(store_path):
    with KVStore(store_path) as kv:
        kv.set("key", "value")
        assert kv.get("key") == "value"


def test_get_missing_key_returns_none(store_path):
    with KVStore(store_path) as kv:
        assert kv.get("nonexistent") is None


def test_overwrite_returns_latest_value(store_path):
    with KVStore(store_path) as kv:
        kv.set("a", "first")
        kv.set("a", "second")
        kv.set("a", "third")
        assert kv.get("a") == "third"


def test_multiple_keys(store_path):
    with KVStore(store_path) as kv:
        kv.set("x", "1")
        kv.set("y", "2")
        assert kv.get("x") == "1"
        assert kv.get("y") == "2"


def test_persistence_across_sessions(store_path):
    with KVStore(store_path) as kv:
        kv.set("persistent", "data")

    with KVStore(store_path) as kv:
        assert kv.get("persistent") == "data"


def test_overwrite_persists_correctly(store_path):
    with KVStore(store_path) as kv:
        kv.set("k", "old")

    with KVStore(store_path) as kv:
        kv.set("k", "new")

    with KVStore(store_path) as kv:
        assert kv.get("k") == "new"


def test_value_with_newline(store_path):
    with KVStore(store_path) as kv:
        kv.set("k", "line1\nline2")
        assert kv.get("k") == "line1\nline2"


def test_key_with_newline(store_path):
    with KVStore(store_path) as kv:
        kv.set("ke\ny", "val")
        assert kv.get("ke\ny") == "val"


def test_key_and_value_with_special_characters(store_path):
    with KVStore(store_path) as kv:
        kv.set("k\x00e\tY", "v\x00\nalue")
        assert kv.get("k\x00e\tY") == "v\x00\nalue"


def test_empty_value(store_path):
    with KVStore(store_path) as kv:
        kv.set("empty", "")
        assert kv.get("empty") == ""


def test_creates_file_if_not_exists(store_path):
    assert not os.path.exists(store_path)
    with KVStore(store_path) as kv:
        kv.set("a", "b")
    assert os.path.exists(store_path)
