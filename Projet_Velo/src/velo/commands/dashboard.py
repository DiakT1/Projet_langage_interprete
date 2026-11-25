
import time

from velo.services.dashboard_service import get_dashboard_data
from velo.utils.config import get_refresh_interval


def display_dashboard(data):
    """Affiche les informations du tableau de bord."""

    print("\n" + "=" * 45)
    print("              DASHBOARD VÉLO")
    print("=" * 45)

    print(f"\nDernière mise à jour : {data['timestamp']}")

    print("\n--- STATISTIQUES DU RÉSEAU ---")
    print(f"Nombre de stations : {data['total_stations']}")
    print(f"Stations en service : {data['stations_in_service']}")
    print(f"Stations hors service : {data['stations_out_of_service']}")
    print(f"Stations vides : {data['empty_stations']}")
    print(f"Stations pleines : {data['full_stations']}")
    print(f"Vélos disponibles : {data['total_bikes']}")
    print(f"Places libres : {data['total_docks']}")

    print("\n--- MES FAVORIS ---")

    if data["favorites"]:
        for station in data["favorites"]:
            name = station.get("name", station.get("id", "Station inconnue"))
            bikes = station.get("bikes_available", 0)
            docks = station.get("docks_available", 0)
            print(f"- {name} | Vélos : {bikes} | Places libres : {docks}")
    else:
        print("Aucune station favorite.")

    print("\n--- ALERTES ---")

    if data["alerts"]:
        for alert in data["alerts"]:
            print(f"- {alert}")
    else:
        print("Aucune alerte.")

    print("\n" + "=" * 45)


def run_dashboard(args):
    """Lance le tableau de bord."""

    interval = args.refresh

    if interval is None:
        interval = get_refresh_interval()
    elif interval < 60:
        print("Erreur : l'intervalle minimum est de 60 secondes.")
        return

    print("Le dashboard attend la connexion aux données du réseau.")
    print(f"Intervalle d'actualisation prévu : {interval} secondes.")
    print("Appuyez sur Ctrl+C pour quitter.")
