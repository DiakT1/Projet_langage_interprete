import pytest

from velo.services.favorite_service import (
    load_favorites,
    save_favorites,
    add_favorite,
    remove_favorite,
)


def test_load_favorites_empty(tmp_path):
    file_path = tmp_path / "favorites.json"
    assert load_favorites(file_path) == []


def test_add_favorite(tmp_path):
    file_path = tmp_path / "favorites.json"
    favorites = add_favorite("station_1", {"station_1"}, file_path)
    assert favorites == ["station_1"]


def test_add_favorite_already_exists(tmp_path):
    file_path = tmp_path / "favorites.json"
    add_favorite("station_1", {"station_1"}, file_path)

    with pytest.raises(ValueError):
        add_favorite("station_1", {"station_1"}, file_path)


def test_add_favorite_unknown_station(tmp_path):
    file_path = tmp_path / "favorites.json"

    with pytest.raises(ValueError):
        add_favorite("station_inconnue", {"station_1"}, file_path)


def test_add_favorite_limit(tmp_path):
    file_path = tmp_path / "favorites.json"
    station_ids = {f"station_{i}" for i in range(11)}

    for i in range(10):
        add_favorite(f"station_{i}", station_ids, file_path)

    with pytest.raises(ValueError):
        add_favorite("station_10", station_ids, file_path)


def test_remove_favorite(tmp_path):
    file_path = tmp_path / "favorites.json"
    add_favorite("station_1", {"station_1"}, file_path)

    favorites = remove_favorite("station_1", file_path)

    assert favorites == []


def test_remove_nonexistent_favorite(tmp_path):
    file_path = tmp_path / "favorites.json"

    with pytest.raises(ValueError):
        remove_favorite("station_1", file_path)


def test_save_favorites(tmp_path):
    file_path = tmp_path / "favorites.json"

    save_favorites(["station_1", "station_2"], file_path)

    assert load_favorites(file_path) == ["station_1", "station_2"]