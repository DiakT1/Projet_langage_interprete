
from velo.services.dashboard_service import get_dashboard_data


def test_dashboard_empty_data():
    data = get_dashboard_data([], [], [])

    assert data["total_stations"] == 0
    assert data["stations_in_service"] == 0
    assert data["stations_out_of_service"] == 0
    assert data["total_bikes"] == 0
    assert data["total_docks"] == 0
    assert data["favorites"] == []
    assert data["alerts"] == []


def test_dashboard_statistics():
    stations = [
        {
            "id": "station_1",
            "name": "Station 1",
            "bikes_available": 5,
            "docks_available": 3,
            "is_renting": True
        },
        {
            "id": "station_2",
            "name": "Station 2",
            "bikes_available": 0,
            "docks_available": 8,
            "is_renting": False
        }
    ]

    data = get_dashboard_data(stations, [], [])

    assert data["total_stations"] == 2
    assert data["stations_in_service"] == 1
    assert data["stations_out_of_service"] == 1
    assert data["empty_stations"] == 1
    assert data["total_bikes"] == 5
    assert data["total_docks"] == 11


def test_dashboard_favorites():
    stations = [
        {
            "id": "station_1",
            "name": "Station 1",
            "bikes_available": 5,
            "docks_available": 3,
            "is_renting": True
        }
    ]

    data = get_dashboard_data(stations, ["station_1"], [])

    assert len(data["favorites"]) == 1
    assert data["favorites"][0]["id"] == "station_1"


def test_dashboard_alerts():
    alerts = ["Station fermée", "Station presque vide"]

    data = get_dashboard_data([], [], alerts)

    assert data["alerts"] == alerts
