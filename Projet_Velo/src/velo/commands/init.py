
"""Commande d'initialisation de Vélo."""

import logging

import yaml

from velo.services.api_service import (
    GBFSError,
    fetch_static_feeds,
    save_static_feeds,
)
from velo.utils.config import (
    default_config,
    get_config_dir,
    get_config_path,
    get_data_dir,
)

logger = logging.getLogger(__name__)


def init_command(force: bool = False) -> int:
    """Initialise la configuration et les données de Vélo."""
    config_path = get_config_path()

    try:
        # Création des dossiers nécessaires.
        get_config_dir().mkdir(parents=True, exist_ok=True)
        get_data_dir().mkdir(parents=True, exist_ok=True)

        # Ne pas écraser une configuration existante sans --force.
        if config_path.exists() and not force:
            print(
                "Configuration déjà existante. "
                "Utilisez --force pour la remplacer."
            )
            return 0

        config = default_config()

        with config_path.open("w", encoding="utf-8") as file:
            yaml.safe_dump(
                config,
                file,
                allow_unicode=True,
                sort_keys=False,
            )

        print(f"Configuration créée : {config_path}")

        # Téléchargement des flux statiques.
        network_dir = get_data_dir() / "vlille"

        try:
            feeds = fetch_static_feeds(
                config["network"]["gbfs_url"]
            )
            save_static_feeds(feeds, network_dir)

            stations = feeds["station_information"]["data"]["stations"]

            print("Initialisation réussie.")
            print(f"Nombre de stations : {len(stations)}")

        except GBFSError as exc:
            logger.warning("Téléchargement impossible : %s", exc)
            print(
                "Attention : configuration créée, "
                f"mais téléchargement impossible : {exc}"
            )

        return 0

    except (OSError, yaml.YAMLError) as exc:
        logger.error("Erreur pendant l'initialisation : %s", exc)
        print(f"Erreur : {exc}")
        return 1
