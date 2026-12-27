from pathlib import Path

import pytest

from autoanki import backend, create


@pytest.fixture
def profile(tmp_path, monkeypatch):
    monkeypatch.setattr(backend, "OPEN_COLLS", {})
    (tmp_path / "Test").mkdir()
    yield tmp_path
    backend.close_all()


def test_managed_collection_reopens(profile):
    with backend.managed_collection("Test", profile) as first:
        assert first.db is not None
        assert first is backend.get_collection("Test", profile)
    assert first.db is None
    assert not backend.OPEN_COLLS
    with backend.managed_collection("Test", profile) as second:
        assert second is not first


def test_managed_collection_closes_on_error(profile):
    with pytest.raises(RuntimeError, match="failed"):
        with backend.managed_collection("Test", profile) as coll:
            raise RuntimeError("failed")
    assert coll.db is None
    assert not backend.OPEN_COLLS


def test_nested_context_preserves_outer_collection(profile, monkeypatch):
    monkeypatch.chdir(profile)
    with backend.managed_collection("Test", Path(".")) as outer:
        with backend.managed_collection("Test", profile) as inner:
            assert inner is outer
        assert outer.db is not None
    assert outer.db is None


def test_borrowed_collection_is_left_open(profile):
    original = backend.get_collection("Test", profile)
    with backend.managed_collection("Test", profile) as coll:
        assert coll is original
    assert original.db is not None
    assert backend.get_collection("Test", profile) is original


def test_note_type_helpers_release_owned_collections(profile):
    assert create.get_note_type("Basic", "Test", profile)["name"] == "Basic"
    assert not backend.OPEN_COLLS
    with pytest.raises(ValueError):
        create.create_note_type("Basic", [], "Test", profile, exists_ok=False)
    assert not backend.OPEN_COLLS
