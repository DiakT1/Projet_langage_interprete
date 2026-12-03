
"""Commande d'actualisation des données statiques."""

import logging
from datetime import datetime
from pathlib import Path

from velo.services.api_service import (
    GBFSError,
    fetch_static_feeds,
    save_static_feeds,
)
from velo.utils.config import load_config

logger = logging.getLogger(__name__)


def refresh_command() -> int:
    """Actualise les trois fichiers statiques du réseau."""
    try:
        config = load_config()

        network_name = config["network"]["name"]
        gbfs_url = config["network"]["gbfs_url"]

        data_folder = Path(config["data"]["folder"])

        # Création d'un dossier propre au réseau.
        network_slug = "vlille" if network_name == "V'Lille" else (
            network_name.lower().replace(" ", "_")
        )

        network_dir = data_folder / network_slug

        feeds = fetch_static_feeds(gbfs_url)
        save_static_feeds(feeds, network_dir)

        stations = feeds["station_information"]["data"]["stations"]

        now = datetime.now().astimezone()
        date_text = now.strftime("%d/%m/%Y à %H:%M")

        print(f"{network_name} : actualisation réussie")
        print(f"Date de mise à jour : {date_text}")
        print(f"Nombre de stations : {len(stations)}")

        return 0

    except (GBFSError, ValueError, OSError) as exc:
        logger.error("Erreur pendant l'actualisation : %s", exc)
        print(f"Erreur : {exc}")
        return 1
