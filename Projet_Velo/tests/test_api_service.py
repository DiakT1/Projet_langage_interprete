
"""Tests du service de communication avec l'API GBFS."""

import json  # noqa: I001
from unittest.mock import MagicMock, patch

import pytest

from velo.services import api_service

# ============================================================
# 1. TESTS DE DOWNLOAD_JSON
# ============================================================


def test_download_json_success():
    """Vérifie le téléchargement d'un JSON valide."""
    response = MagicMock()
    response.status = 200
    response.read.return_value = json.dumps(
        {"data": {"name": "V'Lille"}}
    ).encode("utf-8")

    with patch.object(api_service, "urlopen") as mock_urlopen:
        mock_urlopen.return_value.__enter__.return_value = response

        result = api_service.download_json(
            "https://example.com/gbfs.json"
        )

    assert result == {"data": {"name": "V'Lille"}}


def test_download_json_invalid_url():
    """Vérifie le rejet d'une URL vide."""
    with pytest.raises(api_service.GBFSError):
        api_service.download_json("")


def test_download_json_invalid_json():
    """Vérifie le rejet d'un contenu JSON incorrect."""
    response = MagicMock()
    response.status = 200
    response.read.return_value = b"invalid json"

    with patch.object(api_service, "urlopen") as mock_urlopen:
        mock_urlopen.return_value.__enter__.return_value = response

        with pytest.raises(api_service.GBFSError):
            api_service.download_json(
                "https://example.com/gbfs.json"
            )


def test_download_json_network_error():
    """Vérifie la gestion d'une erreur réseau."""
    with patch.object(
        api_service,
        "urlopen",
        side_effect=TimeoutError("Délai dépassé"),
    ), pytest.raises(api_service.GBFSError):
        api_service.download_json(
            "https://example.com/gbfs.json"
        )


# ============================================================
# 2. TESTS DE DISCOVER_FEEDS
# ============================================================


def test_discover_feeds_success():
    """Vérifie la découverte des trois flux obligatoires."""
    catalog = {
        "data": {
            "fr": {
                "feeds": [
                    {
                        "name": "system_information",
                        "url": "https://example.com/system",
                    },
                    {
                        "name": "station_information",
                        "url": "https://example.com/stations",
                    },
                    {
                        "name": "vehicle_types",
                        "url": "https://example.com/vehicles",
                    },
                ]
            }
        }
    }

    with patch.object(
        api_service,
        "download_json",
        return_value=catalog,
    ):
        result = api_service.discover_feeds(
            "https://example.com/gbfs.json"
        )

    assert result == {
        "system_information": "https://example.com/system",
        "station_information": "https://example.com/stations",
        "vehicle_types": "https://example.com/vehicles",
    }


def test_discover_feeds_missing_feed():
    """Vérifie qu'un flux obligatoire manquant déclenche une erreur."""
    catalog = {
        "data": {
            "fr": {
                "feeds": [
                    {
                        "name": "system_information",
                        "url": "https://example.com/system",
                    }
                ]
            }
        }
    }

    with patch.object(
        api_service,
        "download_json",
        return_value=catalog,
    ), pytest.raises(api_service.GBFSError):
        api_service.discover_feeds(
            "https://example.com/gbfs.json"
        )


def test_discover_feeds_invalid_catalog():
    """Vérifie le rejet d'un catalogue sans champ data valide."""
    catalog = {"invalid": {}}

    with patch.object(
        api_service,
        "download_json",
        return_value=catalog,
    ), pytest.raises(api_service.GBFSError):
        api_service.discover_feeds(
            "https://example.com/gbfs.json"
        )


# ============================================================
# 3. TESTS DE VALIDATE_FEED
# ============================================================


def test_validate_system_information():
    """Vérifie la validation des informations du réseau."""
    content = {
        "data": {
            "name": "V'Lille",
        }
    }

    api_service.validate_feed("system_information", content)


def test_validate_station_information():
    """Vérifie la validation des informations des stations."""
    content = {
        "data": {
            "stations": [
                {"station_id": "1"},
                {"station_id": "2"},
            ]
        }
    }

    api_service.validate_feed("station_information", content)


def test_validate_vehicle_types():
    """Vérifie la validation des types de vélos."""
    content = {
        "data": {
            "vehicle_types": [
                {"vehicle_type_id": "bike"},
                {"vehicle_type_id": "electric_bike"},
            ]
        }
    }

    api_service.validate_feed("vehicle_types", content)


@pytest.mark.parametrize(
    ("feed_name", "content"),
    [
        ("system_information", {"data": {}}),
        ("station_information", {"data": {"stations": "invalid"}}),
        ("vehicle_types", {"data": {"vehicle_types": "invalid"}}),
    ],
)
def test_validate_invalid_feed(feed_name, content):
    """Vérifie le rejet des flux dont la structure est incorrecte."""
    with pytest.raises(api_service.GBFSError):
        api_service.validate_feed(feed_name, content)


def test_validate_duplicate_station_ids():
    """Vérifie le rejet des identifiants de stations dupliqués."""
    content = {
        "data": {
            "stations": [
                {"station_id": "1"},
                {"station_id": "1"},
            ]
        }
    }

    with pytest.raises(api_service.GBFSError):
        api_service.validate_feed(
            "station_information",
            content,
        )


def test_validate_unknown_feed():
    """Vérifie le rejet d'un type de flux inconnu."""
    with pytest.raises(api_service.GBFSError):
        api_service.validate_feed("unknown_feed", {"data": {}})


# ============================================================
# 4. TESTS DE FETCH_STATIC_FEEDS
# ============================================================


def test_fetch_static_feeds_success():
    """Vérifie le téléchargement des trois flux statiques."""
    urls = {
        "system_information": "https://example.com/system",
        "station_information": "https://example.com/stations",
        "vehicle_types": "https://example.com/vehicles",
    }

    feeds = {
        "system_information": {
            "data": {"name": "V'Lille"}
        },
        "station_information": {
            "data": {
                "stations": [{"station_id": "1"}]
            }
        },
        "vehicle_types": {
            "data": {
                "vehicle_types": [{"vehicle_type_id": "bike"}]
            }
        },
    }

    with (
        patch.object(
            api_service,
            "discover_feeds",
            return_value=urls,
        ),
        patch.object(
            api_service,
            "download_json",
            side_effect=[
                feeds["system_information"],
                feeds["station_information"],
                feeds["vehicle_types"],
            ],
        ) as mock_download,
    ):
        result = api_service.fetch_static_feeds(
            "https://example.com/gbfs.json"
        )

    assert result == feeds
    assert mock_download.call_count == 3


def test_fetch_static_feeds_invalid_feed():
    """Vérifie qu'un flux invalide interrompt le téléchargement."""
    urls = {
        "system_information": "https://example.com/system",
        "station_information": "https://example.com/stations",
        "vehicle_types": "https://example.com/vehicles",
    }

    invalid_content = {"data": {}}

    with (
        patch.object(
            api_service,
            "discover_feeds",
            return_value=urls,
        ),
        patch.object(
            api_service,
            "download_json",
            return_value=invalid_content,
        ),pytest.raises(api_service.GBFSError)
    ):
           api_service.fetch_static_feeds(
               "https://example.com/gbfs.json"
           )


# ============================================================
# 5. TESTS DE SAVE_STATIC_FEEDS
# ============================================================


def test_save_static_feeds_success(tmp_path):
    """Vérifie l'enregistrement des trois fichiers JSON."""
    feeds = {
        "system_information": {
            "data": {"name": "V'Lille"}
        },
        "station_information": {
            "data": {
                "stations": [{"station_id": "1"}]
            }
        },
        "vehicle_types": {
            "data": {
                "vehicle_types": [{"vehicle_type_id": "bike"}]
            }
        },
    }

    api_service.save_static_feeds(feeds, tmp_path)

    for feed_name in api_service.REQUIRED_FEEDS:
        file_path = tmp_path / f"{feed_name}.json"

        assert file_path.exists()

        with file_path.open("r", encoding="utf-8") as file:
            saved_content = json.load(file)

        assert saved_content == feeds[feed_name]


def test_save_static_feeds_missing_feed(tmp_path):
    """Vérifie le rejet d'un dictionnaire auquel il manque un flux."""
    feeds = {
        "system_information": {
            "data": {"name": "V'Lille"}
        }
    }

    with pytest.raises(api_service.GBFSError):
        api_service.save_static_feeds(feeds, tmp_path)


def test_save_static_feeds_invalid_feed(tmp_path):
    """Vérifie le rejet d'un flux invalide avant son enregistrement."""
    feeds = {
        "system_information": {
            "data": {}
        },
        "station_information": {
            "data": {
                "stations": [{"station_id": "1"}]
            }
        },
        "vehicle_types": {
            "data": {
                "vehicle_types": [{"vehicle_type_id": "bike"}]
            }
        },
    }

    with pytest.raises(api_service.GBFSError):
        api_service.save_static_feeds(feeds, tmp_path)
