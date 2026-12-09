
"""Gestion des communications avec l'API GBFS."""

import json
import logging
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT = 15

REQUIRED_FEEDS = (
    "system_information",
    "station_information",
    "vehicle_types",
)


class GBFSError(Exception):
    """Erreur liée au téléchargement ou à la validation des flux GBFS."""


def download_json(url: str) -> dict[str, Any]:
    """Télécharge une ressource JSON depuis une URL.

    Args:
        url: Adresse de la ressource JSON.

    Returns:
        Contenu JSON sous forme de dictionnaire.

    Raises:
        GBFSError: Si le téléchargement ou le décodage échoue.
    """
    if not isinstance(url, str) or not url.strip():
        raise GBFSError("URL invalide ou absente.")

    request = Request(
        url,
        headers={"User-Agent": "Velo/1.0"},
    )

    try:
        with urlopen(request, timeout=DEFAULT_TIMEOUT) as response:
            status = getattr(response, "status", None)

            if status is not None and status != 200:
                raise GBFSError(
                    f"Réponse HTTP invalide : {status}."
                )

            raw_data = response.read()

        decoded_data = raw_data.decode("utf-8")
        content = json.loads(decoded_data)

        if not isinstance(content, dict):
            raise GBFSError(
                "Le contenu JSON doit être un objet."
            )

        logger.info("Téléchargement réussi : %s", url)
        return content

    except GBFSError:
        raise

    except HTTPError as exc:
        logger.error("Erreur HTTP lors du téléchargement : %s", exc)
        raise GBFSError(
            f"Impossible de télécharger {url} : erreur HTTP {exc.code}."
        ) from exc

    except (URLError, TimeoutError, OSError) as exc:
        logger.error("Erreur réseau lors du téléchargement : %s", exc)
        raise GBFSError(
            f"Impossible de télécharger {url} : {exc}"
        ) from exc

    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        logger.error("Réponse JSON invalide : %s", exc)
        raise GBFSError(
            f"Réponse JSON invalide depuis {url}."
        ) from exc


def _find_feed_lists(catalog: dict[str, Any]) -> list[list]:
    """Récupère les listes de flux dans les catalogues GBFS.

    Accepte les catalogues avec une organisation par langue
    ou une liste de flux directement dans data.
    """
    if not isinstance(catalog, dict):
        raise GBFSError("Catalogue GBFS invalide.")

    data = catalog.get("data")

    if not isinstance(data, dict):
        raise GBFSError(
            "Catalogue GBFS invalide : champ data absent ou incorrect."
        )

    feed_lists = []

    if isinstance(data.get("feeds"), list):
        feed_lists.append(data["feeds"])

    for language_data in data.values():
        if not isinstance(language_data, dict):
            continue

        feeds = language_data.get("feeds")

        if isinstance(feeds, list):
            feed_lists.append(feeds)

    if not feed_lists:
        raise GBFSError(
            "Aucune liste de flux trouvée dans le catalogue GBFS."
        )

    return feed_lists


def discover_feeds(gbfs_url: str) -> dict[str, str]:
    """Découvre les URL des trois flux statiques depuis gbfs.json.

    Args:
        gbfs_url: URL du catalogue GBFS.

    Returns:
        Dictionnaire associant chaque flux à son URL.

    Raises:
        GBFSError: Si un flux obligatoire est absent ou invalide.
    """
    catalog = download_json(gbfs_url)
    feed_lists = _find_feed_lists(catalog)

    discovered = {}

    for feeds in feed_lists:
        for feed in feeds:
            if not isinstance(feed, dict):
                continue

            name = feed.get("name")
            url = feed.get("url")

            if (
                name in REQUIRED_FEEDS
                and isinstance(url, str)
                and url.strip()
            ):
                discovered.setdefault(name, url)

    missing_feeds = [
        name for name in REQUIRED_FEEDS
        if name not in discovered
    ]

    if missing_feeds:
        raise GBFSError(
            "Flux GBFS manquants ou invalides : "
            + ", ".join(missing_feeds)
        )

    logger.info("Découverte des trois flux GBFS réussie.")

    return discovered


def validate_feed(
    feed_name: str,
    content: dict[str, Any],
) -> None:
    """Vérifie la structure et les champs obligatoires d'un flux GBFS.

    Args:
        feed_name: Nom du flux à valider.
        content: Contenu JSON du flux.

    Raises:
        GBFSError: Si le flux ne respecte pas les vérifications.
    """
    if not isinstance(content, dict):
        raise GBFSError(
            f"Flux {feed_name} invalide : objet JSON attendu."
        )

    data = content.get("data")

    if not isinstance(data, dict):
        raise GBFSError(
            f"Flux {feed_name} invalide : champ data absent."
        )

    if feed_name == "system_information":
        name = data.get("name")

        if not isinstance(name, str) or not name.strip():
            raise GBFSError("Nom du réseau absent ou invalide.")

    elif feed_name == "station_information":
        stations = data.get("stations")

        if not isinstance(stations, list):
            raise GBFSError(
                "Liste des stations absente ou invalide."
            )

        station_ids = set()

        for station in stations:
            if not isinstance(station, dict):
                raise GBFSError(
                    "Une station possède un format invalide."
                )

            station_id = station.get("station_id")

            if (
                not isinstance(station_id, str)
                or not station_id.strip()
            ):
                raise GBFSError(
                    "Identifiant de station manquant ou invalide."
                )

            if station_id in station_ids:
                raise GBFSError(
                    "Identifiant de station dupliqué : "
                    f"{station_id}."
                )

            station_ids.add(station_id)

    elif feed_name == "vehicle_types":
        vehicle_types = data.get("vehicle_types")

        if not isinstance(vehicle_types, list):
            raise GBFSError(
                "Liste des types de vélos absente ou invalide."
            )

        for vehicle in vehicle_types:
            if not isinstance(vehicle, dict):
                raise GBFSError(
                    "Un type de vélo possède un format invalide."
                )

            vehicle_id = vehicle.get("vehicle_type_id")

            if (
                not isinstance(vehicle_id, str)
                or not vehicle_id.strip()
            ):
                raise GBFSError(
                    "Identifiant de type de vélo manquant ou invalide."
                )

    else:
        raise GBFSError(
            f"Type de flux GBFS inconnu : {feed_name}."
        )

    logger.debug("Validation réussie pour le flux %s.", feed_name)


def fetch_static_feeds(
    gbfs_url: str,
) -> dict[str, dict[str, Any]]:
    """Télécharge et valide les trois flux statiques GBFS.

    Args:
        gbfs_url: URL du catalogue GBFS.

    Returns:
        Dictionnaire contenant les trois flux validés.

    Raises:
        GBFSError: Si la découverte, le téléchargement
            ou la validation échoue.
    """
    urls = discover_feeds(gbfs_url)

    feeds = {}

    for feed_name in REQUIRED_FEEDS:
        content = download_json(urls[feed_name])
        validate_feed(feed_name, content)
        feeds[feed_name] = content

    logger.info("Téléchargement des flux statiques terminé.")

    return feeds


def save_static_feeds(
    feeds: dict[str, dict[str, Any]],
    destination: Path,
) -> None:
    """Enregistre les trois flux statiques au format JSON.

    Args:
        feeds: Dictionnaire des flux GBFS.
        destination: Dossier de destination.

    Raises:
        GBFSError: Si un flux manque ou si l'enregistrement échoue.
    """
    if not isinstance(feeds, dict):
        raise GBFSError("Dictionnaire de flux invalide.")

    missing_feeds = [
        name for name in REQUIRED_FEEDS
        if name not in feeds
    ]

    if missing_feeds:
        raise GBFSError(
            "Flux manquants pour l'enregistrement : "
            + ", ".join(missing_feeds)
        )

    for name in REQUIRED_FEEDS:
        validate_feed(name, feeds[name])

    try:
        destination = Path(destination)
        destination.mkdir(parents=True, exist_ok=True)

        for name in REQUIRED_FEEDS:
            file_path = destination / f"{name}.json"

            with file_path.open("w", encoding="utf-8") as file:
                json.dump(
                    feeds[name],
                    file,
                    ensure_ascii=False,
                    indent=2,
                )
                file.write("\n")

            logger.info("Fichier enregistré : %s", file_path)

    except (OSError, TypeError, ValueError) as exc:
        logger.error("Erreur pendant la sauvegarde : %s", exc)

        raise GBFSError(
            f"Impossible d'enregistrer les flux dans {destination}."
        ) from exc

# src/velo/services/api_service.py
# src/velo/services/api_service.py

import requests

STATION_STATUS_URL = (
    "https://media.ilevia.fr/opendata/station_status.json"
)


def get_station_status():

    response = requests.get(
        STATION_STATUS_URL,
        timeout=10
    )

    response.raise_for_status()

    return response.json()

