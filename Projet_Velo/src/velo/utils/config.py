
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[3]
CONFIG_FILE = PROJECT_DIR / "data" / "config.yaml"

DEFAULT_CONFIG = {
    "refresh_interval": 60
}


def load_config():
    """Charge la configuration du projet."""
    if not CONFIG_FILE.exists():
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()

    config = DEFAULT_CONFIG.copy()

    with CONFIG_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            if ":" in line:
                key, value = line.strip().split(":", 1)
                config[key.strip()] = value.strip()

    return config


def save_config(config):
    """Enregistre la configuration."""
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)

    with CONFIG_FILE.open("w", encoding="utf-8") as file:
        for key, value in config.items():
            file.write(f"{key}: {value}\n")


def get_refresh_interval():
    """Retourne l'intervalle d'actualisation en secondes."""
    config = load_config()

    try:
        interval = int(config.get("refresh_interval", 60))
    except (ValueError, TypeError):
        return 60

    return interval if interval >= 60 else 60
