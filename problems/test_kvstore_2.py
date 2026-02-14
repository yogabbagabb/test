"""
Tests for KVStore (set/get and context manager API).
These tests are written for the intended behavior and uncover failures in kvstore.py.
Do not fix kvstore.py; this file only adds tests.
"""
import pytest

from problems.kvstore import KVStore


@pytest.fixture
def store_path(tmp_path):
    path = tmp_path / "store.dat"
    path.touch()
    return str(path)


class TestKVStore2:
    # """Tests that exercise set(), get(), and context manager behavior."""

    def test_sync_context_manager_opens_and_closes(self, store_path):
        """Using 'with KVStore(path) as k' should open the file and allow set/get."""
        with KVStore(store_path) as k:
            k.set("x", "y")
            assert k.get("x") == "y"

    def test_set_then_get_returns_value(self, store_path):
        """set(key, value) then get(key) should return value."""
        with KVStore(store_path) as k:
            k.set("a", "b")
            assert k.get("a") == "b"

    def test_get_missing_key_returns_none(self, store_path):
        """get(key) for unknown key should return None."""
        with KVStore(store_path) as k:
            k.set("a", "b")
            assert k.get("missing") is None

    def test_multiple_entries(self, store_path):
        """Multiple set() calls; each get() returns the correct value."""
        with KVStore(store_path) as k:
            k.set("k1", "v1")
            k.set("k2", "v2")
            assert k.get("k1") == "v1"
            assert k.get("k2") == "v2"

    def test_last_write_wins(self, store_path):
        """Overwriting same key; get() returns latest value."""
        with KVStore(store_path) as k:
            k.set("key", "first")
            k.set("key", "second")
            assert k.get("key") == "second"

    def test_value_with_utf8_multibyte(self, store_path):
        """Keys/values with multi-byte UTF-8 (character length != byte length) round-trip correctly."""
        with KVStore(store_path) as k:
            k.set("café", "café")
            assert k.get("café") == "café"

    def test_exit_receives_exception_info(self, store_path):
        """Context manager __exit__ is called with (exc_type, exc_val, exc_tb) on exception."""
        with pytest.raises(ZeroDivisionError):
            with KVStore(store_path) as k:
                k.set("a", "b")
                1 / 0  # trigger __exit__ with exception

    def test_set_get_with_manual_file_handle(self, store_path):
        """With file opened and assigned to opened_file, set then get round-trips."""
        k = KVStore(store_path)
        with open(store_path, "wb+") as f:
            k.opened_file = f
            k.set("manual", "value")
            assert k.get("manual") == "value"

    def test_set_get_utf8_with_manual_file_handle(self, store_path):
        """Multi-byte UTF-8 round-trips when file is opened manually."""
        k = KVStore(store_path)
        with open(store_path, "wb+") as f:
            k.opened_file = f
            k.set("café", "résumé")
            assert k.get("café") == "résumé"
