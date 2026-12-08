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
    get_config_path,
    get_data_dir,
)

logger = logging.getLogger(__name__)


def init_command(force: bool = False) -> int:
    """Initialise Vélo et télécharge les premiers fichiers GBFS."""

    config_path = get_config_path()
    data_dir = get_data_dir()

    try:
        # Création des dossiers nécessaires.
        config_path.parent.mkdir(parents=True, exist_ok=True)
        data_dir.mkdir(parents=True, exist_ok=True)

        # Protection contre l'écrasement de la configuration.
        if config_path.exists() and not force:
            print("Configuration déjà existante. Utilisez --force pour la remplacer.")
            return 1

        # Création de la configuration par défaut.
        config = default_config()

        with config_path.open("w", encoding="utf-8") as file:
            yaml.safe_dump(
                config,
                file,
                allow_unicode=True,
                sort_keys=False,
            )

        print(f"Configuration créée : {config_path}")

        # Création du dossier de stockage des données V'Lille.
        network_dir = data_dir / "vlille"
        network_dir.mkdir(parents=True, exist_ok=True)

        print(f"Dossier de données créé : {data_dir}")

        # Téléchargement des flux statiques GBFS.
        try:
            feeds = fetch_static_feeds(config["network"]["gbfs_url"])

            save_static_feeds(feeds, network_dir)

            stations = feeds["station_information"]["data"]["stations"]

            print(f"Connexion à V'Lille : OK ({len(stations)} stations)")

        except GBFSError as exc:
            logger.warning(
                "Initialisation sans téléchargement : %s",
                exc,
            )
            print(f"Avertissement : connexion à V'Lille impossible : {exc}")

        return 0

    except (OSError, ValueError, yaml.YAMLError) as exc:
        logger.error(
            "Erreur pendant l'initialisation : %s",
            exc,
        )
        print(f"Erreur : {exc}")
        return 1
