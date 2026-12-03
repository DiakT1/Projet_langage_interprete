
"""Tests de la commande d'initialisation."""

import yaml

from velo.commands import init as init_module
from velo.services.api_service import GBFSError


def fake_feeds():
    """Retourne des flux GBFS fictifs pour les tests."""
    return {
        "system_information": {
            "data": {"name": "V'Lille"},
        },
        "station_information": {
            "data": {
                "stations": [
                    {"station_id": "1"},
                    {"station_id": "2"},
                ],
            },
        },
        "vehicle_types": {
            "data": {"vehicle_types": []},
        },
    }


def setup_init(monkeypatch, tmp_path):
    """Prépare un environnement temporaire pour init."""
    config_dir = tmp_path / "config"
    data_dir = tmp_path / "data"
    config_path = config_dir / "config.yaml"

    monkeypatch.setattr(
        init_module,
        "get_config_dir",
        lambda: config_dir,
    )
    monkeypatch.setattr(
        init_module,
        "get_data_dir",
        lambda: data_dir,
    )
    monkeypatch.setattr(
        init_module,
        "get_config_path",
        lambda: config_path,
    )

    config = {
        "network": {
            "name": "V'Lille",
            "gbfs_url": "https://example.com/gbfs.json",
        },
        "data": {
            "folder": str(data_dir),
        },
    }

    monkeypatch.setattr(
        init_module,
        "default_config",
        lambda: config,
    )

    return config_path, config, config_dir, data_dir


def test_init_success(monkeypatch, tmp_path):
    """Vérifie une initialisation réussie."""
    config_path, config, config_dir, data_dir = setup_init(
        monkeypatch, tmp_path
    )

    monkeypatch.setattr(
        init_module,
        "fetch_static_feeds",
        lambda url: fake_feeds(),
    )

    saved = []
    monkeypatch.setattr(
        init_module,
        "save_static_feeds",
        lambda feeds, destination: saved.append(destination),
    )

    result = init_module.init_command()

    assert result == 0
    assert config_path.exists()
    assert config_dir.exists()
    assert data_dir.exists()

    saved_config = yaml.safe_load(
        config_path.read_text(encoding="utf-8")
    )

    assert saved_config == config
    assert len(saved) == 1
    assert saved[0] == data_dir / "vlille"


def test_init_existing_config(monkeypatch, tmp_path):
    """Vérifie qu'une configuration existante n'est pas écrasée."""
    config_path, _, config_dir, data_dir = setup_init(
        monkeypatch, tmp_path
    )

    config_dir.mkdir(parents=True)
    original_content = "ancienne: configuration"
    config_path.write_text(original_content, encoding="utf-8")

    result = init_module.init_command()

    assert result == 0
    assert config_path.read_text(encoding="utf-8") == original_content
    assert data_dir.exists()


def test_init_force(monkeypatch, tmp_path):
    """Vérifie que force permet de remplacer la configuration."""
    config_path, config, _, _ = setup_init(monkeypatch, tmp_path)

    config_path.parent.mkdir(parents=True)
    config_path.write_text(
        "ancienne: configuration",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        init_module,
        "fetch_static_feeds",
        lambda url: fake_feeds(),
    )
    monkeypatch.setattr(
        init_module,
        "save_static_feeds",
        lambda feeds, destination: None,
    )

    result = init_module.init_command(force=True)

    assert result == 0

    saved_config = yaml.safe_load(
        config_path.read_text(encoding="utf-8")
    )

    assert saved_config == config


def test_init_network_error(monkeypatch, tmp_path):
    """Vérifie que la configuration reste créée si le réseau échoue."""
    config_path, _, config_dir, data_dir = setup_init(
        monkeypatch, tmp_path
    )

    def fail_download(url):
        """Simule une erreur réseau."""
        raise GBFSError("Erreur réseau simulée")

    monkeypatch.setattr(
        init_module,
        "fetch_static_feeds",
        fail_download,
    )

    result = init_module.init_command()

    assert result == 0
    assert config_path.exists()
    assert config_dir.exists()
    assert data_dir.exists()
