
"""Tests de la commande d'actualisation."""

from velo.commands import refresh as refresh_module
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


def test_refresh_success(monkeypatch, tmp_path, capsys):
    """Vérifie une actualisation réussie."""
    config = {
        "network": {
            "name": "V'Lille",
            "gbfs_url": "https://example.com/gbfs.json",
        },
        "data": {
            "folder": str(tmp_path),
        },
    }

    monkeypatch.setattr(
        refresh_module,
        "load_config",
        lambda: config,
    )
    monkeypatch.setattr(
        refresh_module,
        "fetch_static_feeds",
        lambda url: fake_feeds(),
    )

    saved = []
    monkeypatch.setattr(
        refresh_module,
        "save_static_feeds",
        lambda feeds, destination: saved.append(destination),
    )

    result = refresh_module.refresh_command()
    output = capsys.readouterr().out

    assert result == 0
    assert "actualisation réussie" in output
    assert "Nombre de stations : 2" in output
    assert "Date de mise à jour :" in output
    assert saved == [tmp_path / "vlille"]


def test_refresh_network_error(monkeypatch, capsys):
    """Vérifie la gestion d'une erreur réseau."""
    config = {
        "network": {
            "name": "V'Lille",
            "gbfs_url": "https://example.com/gbfs.json",
        },
        "data": {
            "folder": "data",
        },
    }

    monkeypatch.setattr(
        refresh_module,
        "load_config",
        lambda: config,
    )

    def fail_download(url):
        """Simule une erreur réseau."""
        raise GBFSError("Erreur réseau simulée")

    monkeypatch.setattr(
        refresh_module,
        "fetch_static_feeds",
        fail_download,
    )

    result = refresh_module.refresh_command()
    output = capsys.readouterr().out

    assert result == 1
    assert "Erreur réseau simulée" in output


def test_refresh_invalid_config(monkeypatch, capsys):
    """Vérifie la gestion d'une configuration invalide."""

    def fail_config():
        """Simule une configuration invalide."""
        raise ValueError("Configuration invalide")

    monkeypatch.setattr(
        refresh_module,
        "load_config",
        fail_config,
    )

    result = refresh_module.refresh_command()
    output = capsys.readouterr().out

    assert result == 1
    assert "Configuration invalide" in output
