import pytest

from rethink_case import cache


@pytest.fixture
def tmp_cache(tmp_path, monkeypatch):
    """An empty cache folder of its own, and fresh counters."""
    monkeypatch.setenv("RETHINK_CACHE_DIR", str(tmp_path / "cache"))
    monkeypatch.delenv("RETHINK_CACHE", raising=False)
    monkeypatch.setattr(cache, "stats", {"hits": 0, "misses": 0, "saved_s": 0.0})
    return tmp_path / "cache"
