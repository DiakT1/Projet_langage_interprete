
import json
from pathlib import Path


MAX_FAVORITES = 10


def load_favorites(file_path: Path) -> list[str]:
    """Charge la liste des stations favorites."""

    if not file_path.exists():
        return []

    try:
        with file_path.open("r", encoding="utf-8") as file:
            favorites = json.load(file)

        if not isinstance(favorites, list):
            raise ValueError("Le fichier des favoris est invalide.")

        return favorites

    except json.JSONDecodeError:
        raise ValueError("Le fichier des favoris contient un JSON invalide.")


def save_favorites(favorites: list[str], file_path: Path) -> None:
    """Enregistre les stations favorites dans un fichier JSON."""

    file_path.parent.mkdir(parents=True, exist_ok=True)

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(favorites, file, indent=4, ensure_ascii=False)


def add_favorite(
    station_id: str,
    valid_station_ids: set[str],
    file_path: Path
) -> list[str]:
    """Ajoute une station aux favoris."""

    favorites = load_favorites(file_path)

    if station_id not in valid_station_ids:
        raise ValueError("Cette station n'existe pas.")

    if station_id in favorites:
        raise ValueError("Cette station est déjà dans les favoris.")

    if len(favorites) >= MAX_FAVORITES:
        raise ValueError("Vous avez atteint la limite de 10 favoris.")

    favorites.append(station_id)
    save_favorites(favorites, file_path)

    return favorites


def remove_favorite(
    station_id: str,
    file_path: Path
) -> list[str]:
    """Supprime une station des favoris."""

    favorites = load_favorites(file_path)

    if station_id not in favorites:
        raise ValueError("Cette station n'est pas dans les favoris.")

    favorites.remove(station_id)
    save_favorites(favorites, file_path)

    return favorites
