#Récupérer l'état actuel du réseau et enregistrer un relevé.
# src/velo/commands/collect.py

import time
from datetime import datetime, timedelta

from velo.models.snapshot import Snapshot
from velo.services.api_services import get_station_status
from velo.services.history_service import save_snapshot


def collect_once():

    data = get_station_status()

    last_updated = data["last_updated"]

    """previous = get_last_updated()

    if previous == last_updated:

        print("Aucune nouvelle donnée.")

        return False"""

    stations = data["data"]["stations"]

    snapshot = Snapshot(
        timestamp=datetime.now(),
        stations=stations,
        last_updated=last_updated
    )

    save_snapshot(snapshot)

    """save_last_updated(last_updated)"""

    print(
        f"Relevé enregistré : {len(stations)} stations"
    )

    return True
def collect_loop(interval):

    count = 0

    start_time = datetime.now()

    try:
        if interval < 60:
         raise ValueError(
        "L'intervalle minimum est 60 secondes"
    )

        while True:

            if collect_once():
                count += 1

            time.sleep(interval)

    except KeyboardInterrupt:

        end_time = datetime.now()

        print("\n=== Bilan ===")
        print(f"Début : {start_time}")
        print(f"Fin   : {end_time}")
        print(f"Relevés enregistrés : {count}")

def collect_duration(
    interval,
    duration_seconds
):

    count = 0

    start_time = datetime.now()

    end_time = (
        start_time
        + timedelta(seconds=duration_seconds)
    )

    while datetime.now() < end_time:

        if collect_once():
            count += 1

        time.sleep(interval)

    print("\n=== Bilan ===")
    print(f"Début : {start_time}")
    print(f"Fin   : {datetime.now()}")
    print(f"Relevés enregistrés : {count}")

def collect_until(
    interval,
    target_datetime
):

    count = 0

    start_time = datetime.now()

    while datetime.now() < target_datetime:

        if collect_once():
            count += 1

        time.sleep(interval)

    print("\n=== Bilan ===")
    print(f"Début : {start_time}")
    print(f"Fin   : {datetime.now()}")
    print(f"Relevés enregistrés : {count}")