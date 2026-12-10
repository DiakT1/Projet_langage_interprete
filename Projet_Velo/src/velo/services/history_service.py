
"""Gestion de l'enregistrement et de la consultation de l'historique."""

import csv
from datetime import datetime
from pathlib import Path

METADATA_FILE = Path("data/collect_metadata.json")


def save_snapshot(snapshot):
    """Enregistrer les données d'un relevé dans un fichier CSV quotidien."""
    data_dir = Path("data/history")
    data_dir.mkdir(parents=True, exist_ok=True)

    filename = snapshot.timestamp.strftime("%Y-%m-%d.csv")
    filepath = data_dir / filename
    file_exists = filepath.exists()

    with filepath.open(
        "a",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "timestamp",
                "station_id",
                "bikes",
                "docks",
                "is_installed",
                "is_renting",
                "is_returning",
                "last_reported",
            ])

        for station in snapshot.stations:
            writer.writerow([
                snapshot.timestamp.isoformat(),
                station["station_id"],
                station["num_bikes_available"],
                station["num_docks_available"],
                station["is_installed"],
                station["is_renting"],
                station["is_returning"],
                station["last_reported"],
            ])


def load_timestamps():
    """Charger tous les timestamps uniques des fichiers CSV."""
    timestamps = set()
    history_dir = Path("data/history")

    if not history_dir.exists():
        return []

    for csv_file in history_dir.glob("*.csv"):
        with csv_file.open("r", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                timestamp = row.get("timestamp")
                if timestamp:
                    timestamps.add(timestamp)

    return sorted(
        datetime.fromisoformat(timestamp)
        for timestamp in timestamps
    )


def build_periods(timestamps, threshold_minutes=3):
    """Regrouper les timestamps en périodes selon leur écart."""
    if not timestamps:
        return []

    periods = []
    current_period = [timestamps[0]]

    for current in timestamps[1:]:
        previous = current_period[-1]
        delta = current - previous

        if delta.total_seconds() <= threshold_minutes * 60:
            current_period.append(current)
        else:
            periods.append(current_period)
            current_period = [current]

    periods.append(current_period)

    return periods


def summarize_periods(periods):
    """Calculer le début, la fin, la durée et le nombre de relevés."""
    summaries = []

    for period in periods:
        start = period[0]
        end = period[-1]

        summaries.append({
            "start": start,
            "end": end,
            "duration": end - start,
            "count": len(period),
        })

    return summaries


def load_records():
    """Charger tous les enregistrements des fichiers CSV."""
    records = []
    history_dir = Path("data/history")

    if not history_dir.exists():
        return records

    for csv_file in history_dir.glob("*.csv"):
        with csv_file.open("r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            records.extend(reader)

    return records
