import pytest

from problems.kvstore import KVStore


@pytest.fixture
def store_path(tmp_path):
    """Empty file path for a fresh KVStore in each test."""
    path = tmp_path / "store.dat"
    path.touch()
    return str(path)


class TestKVStore:
    def test_basic(self, store_path):
        k = KVStore(store_path)
        k.close()

    def test_addition(self, store_path):
        k = KVStore(store_path)
        k.add("Hi", "Bye")
        k.flush()
        assert k.get("Hi") == "Bye"
        k.add("Hi", "Yo")
        k.flush()
        assert k.get("Hi") == "Yo"
        k.close()

    def test_get_missing_key_returns_none(self, store_path):
        k = KVStore(store_path)
        k.add("a", "1")
        k.flush()
        assert k.get("x") is None
        k.close()

    def test_last_write_wins(self, store_path):
        k = KVStore(store_path)
        k.add("key", "first")
        k.add("key", "second")
        k.flush()
        assert k.get("key") == "second"
        k.close()

    def test_multiple_keys(self, store_path):
        k = KVStore(store_path)
        k.add("a", "1")
        k.add("b", "2")
        k.add("c", "3")
        k.flush()
        assert k.get("a") == "1"
        assert k.get("b") == "2"
        assert k.get("c") == "3"
        k.close()

    def test_persist_and_restore(self, store_path):
        k = KVStore(store_path)
        k.add("persisted", "value")
        k.flush()
        k.close()
        k2 = KVStore(store_path)
        assert k2.get("persisted") == "value"
        k2.close()

    def test_value_with_newline(self, store_path):
        k = KVStore(store_path)
        k.add("k", "line1\nline2")
        k.flush()
        assert k.get("k") == "line1\nline2"
        k.close()

    def test_key_and_value_with_colon(self, store_path):
        k = KVStore(store_path)
        k.add("a:b", "c:d")
        k.flush()
        assert k.get("a:b") == "c:d"
        k.close()

    def test_value_with_placeholder_sequence(self, store_path):
        k = KVStore(store_path)
        k.add("k", "v=========x")
        k.flush()
        assert k.get("k") == "v=========x"
        k.close()

    def test_empty_value(self, store_path):
        k = KVStore(store_path)
        k.add("empty", "")
        k.flush()
        assert k.get("empty") == ""
        k.close()

    def test_file_must_exist(self, tmp_path):
        path = tmp_path / "nonexistent.dat"
        assert not path.exists()
        with pytest.raises(ValueError, match="does not exist"):
            KVStore(str(path))
