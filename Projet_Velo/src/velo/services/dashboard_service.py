
from datetime import datetime


def get_dashboard_data(stations, favorites, alerts):
    """
    Prépare les données nécessaires à l'affichage du dashboard.

    Args:
        stations : liste des stations du réseau
        favorites : liste des identifiants des stations favorites
        alerts : liste des alertes

    Returns:
        Un dictionnaire contenant les statistiques et les favoris.
    """

    total_stations = len(stations)
    stations_in_service = 0
    stations_out_of_service = 0
    empty_stations = 0
    full_stations = 0
    total_bikes = 0
    total_docks = 0

    favorite_stations = []

    for station in stations:
        station_id = str(station.get("id", ""))

        bikes = station.get("bikes_available", 0)
        docks = station.get("docks_available", 0)

        total_bikes += bikes
        total_docks += docks

        if station.get("is_renting", True):
            stations_in_service += 1
        else:
            stations_out_of_service += 1

        if bikes == 0:
            empty_stations += 1

        if docks == 0:
            full_stations += 1

        if station_id in favorites:
            favorite_stations.append(station)

    return {
        "timestamp": datetime.now(),
        "total_stations": total_stations,
        "stations_in_service": stations_in_service,
        "stations_out_of_service": stations_out_of_service,
        "empty_stations": empty_stations,
        "full_stations": full_stations,
        "total_bikes": total_bikes,
        "total_docks": total_docks,
        "favorites": favorite_stations,
        "alerts": alerts,
    }
