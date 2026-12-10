
import json
from pathlib import Path

from velo.services.favorite_service import (
    load_favorites,
    add_favorite,
    remove_favorite,
)


DATA_DIR = Path(__file__).resolve().parents[3] / "data"
FAVORITES_FILE = DATA_DIR / "favorites.json"
STATIONS_FILE = DATA_DIR / "stations.json"


def get_valid_station_ids():
    """Récupère les identifiants des stations disponibles."""
    if not STATIONS_FILE.exists():
        return set()

    with STATIONS_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if isinstance(data, list):
        return {
            str(station["id"])
            for station in data
            if isinstance(station, dict) and "id" in station
        }

    if isinstance(data, dict):
        stations = data.get("stations", [])
        return {
            str(station["id"])
            for station in stations
            if isinstance(station, dict) and "id" in station
        }

    return set()


def display_favorites():
    """Affiche les stations favorites."""
    favorites = load_favorites(FAVORITES_FILE)

    if not favorites:
        print("Aucun favori enregistré.")
        print("Ajoutez une station avec : velo favorites add <id>")
        return

    print("Mes stations favorites :")
    for station_id in favorites:
        print(f"- {station_id}")


def run_favorites(args):
    """Exécute les commandes liées aux favoris."""
    try:
        if args.action == "add":
            valid_ids = get_valid_station_ids()
            favorites = add_favorite(
                args.station_id,
                valid_ids,
                FAVORITES_FILE,
            )
            print(f"Station {args.station_id} ajoutée aux favoris.")
            print(f"Nombre de favoris : {len(favorites)}/10")

        elif args.action == "remove":
            remove_favorite(args.station_id, FAVORITES_FILE)
            print(f"Station {args.station_id} supprimée des favoris.")

        else:
            display_favorites()

    except (ValueError, json.JSONDecodeError) as error:
        print(f"Erreur : {error}")
