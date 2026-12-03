
"""Gestion de la configuration de Vélo."""

import os
from pathlib import Path
from typing import Any

import yaml


def get_config_dir() -> Path:
    """Retourne le dossier de configuration de Vélo."""
    if os.name == "nt":
        appdata = os.environ.get("APPDATA")
        if appdata:
            return Path(appdata) / "velo"

    return Path.home() / ".config" / "velo"


def get_data_dir() -> Path:
    """Retourne le dossier des données de Vélo."""
    if os.name == "nt":
        local_appdata = os.environ.get("LOCALAPPDATA")
        if local_appdata:
            return Path(local_appdata) / "velo"

    return Path.home() / ".local" / "share" / "velo"


def get_config_path() -> Path:
    """Retourne le chemin du fichier config.yaml."""
    return get_config_dir() / "config.yaml"


def default_config() -> dict[str, Any]:
    """Retourne la configuration par défaut."""
    return {
        "network": {
            "name": "V'Lille",
            "gbfs_url": "https://media.ilevia.fr/opendata/gbfs.json",
        },
        "data": {
            "folder": str(get_data_dir()),
        },
        "refresh": {
            "max_age_days": 7,
        },
        "collect": {
            "interval_seconds": 120,
        },
        "alerts": {
            "low_bikes": 2,
            "low_docks": 2,
        },
        "dashboard": {
            "refresh_seconds": 60,
        },
        "logging": {
            "level": "INFO",
        },
    }


def load_config() -> dict[str, Any]:
    """Charge et vérifie la configuration."""
    path = get_config_path()

    if not path.exists():
        raise ValueError(
            f"Configuration introuvable : {path}. Lancez velo init."
        )

    try:
        with path.open("r", encoding="utf-8") as file:
            config = yaml.safe_load(file)

    except (OSError, yaml.YAMLError) as exc:
        raise ValueError(
            f"Impossible de lire la configuration : {exc}"
        ) from exc

    if not isinstance(config, dict):
        raise TypeError("La configuration doit être un dictionnaire YAML.")

    for section in ("network", "data"):
        if not isinstance(config.get(section), dict):
            raise TypeError(
                f"Section de configuration invalide : {section}"
            )

    network = config["network"]

    name = network.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Réglage invalide : network.name")

    url = network.get("gbfs_url")
    if not isinstance(url, str) or not url.startswith(
        ("http://", "https://")
    ):
        raise ValueError("Réglage invalide : network.gbfs_url")

    folder = config["data"].get("folder")
    if not isinstance(folder, str) or not folder.strip():
        raise ValueError("Réglage invalide : data.folder")

    return config
