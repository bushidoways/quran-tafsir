"""
Test cache in-memory backend: harus punya batas ukuran dan membuang entri kedaluwarsa,
supaya pencarian dengan jutaan keyword unik tidak menghabiskan RAM server.
"""
import backend.main as m


def _reset(max_entries):
    m._cache.clear()
    m.CACHE_MAX_ENTRIES = max_entries


def test_cache_never_exceeds_max_entries():
    original = m.CACHE_MAX_ENTRIES
    try:
        _reset(5)
        for i in range(50):
            m.cache_set(f"search:{i}", i)
        assert len(m._cache) == 5
        assert list(m._cache) == [f"search:{i}" for i in range(45, 50)]
        assert m.cache_get("search:49") == 49
        assert m.cache_get("search:0") is None
    finally:
        m._cache.clear()
        m.CACHE_MAX_ENTRIES = original


def test_expired_entry_is_removed_on_read():
    original = m.CACHE_MAX_ENTRIES
    try:
        _reset(10)
        m.cache_set("equran:/surat/1", {"ok": True})
        m._cache["equran:/surat/1"]["ts"] -= m.CACHE_TTL + 1
        assert m.cache_get("equran:/surat/1") is None
        assert "equran:/surat/1" not in m._cache
    finally:
        m._cache.clear()
        m.CACHE_MAX_ENTRIES = original
