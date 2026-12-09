import csv
from pathlib import Path

METADATA_FILE = Path(
    "data/collect_metadata.json"
)

def save_snapshot(snapshot):

    data_dir = Path("data/history")
    data_dir.mkdir(parents=True, exist_ok=True)

    filename = snapshot.timestamp.strftime(
        "%Y-%m-%d.csv"
    )

    filepath = data_dir / filename
    """last_recorded = get_last_updated_recorded(filepath)"""
    file_exists = filepath.exists()
    """if (
        last_recorded is not None
        and str(snapshot.last_updated)
        == str(last_recorded)
    ):
        print(
            "Snapshot ignoré : "
            "last_updated identique."
        )
        return"""
    with open(
        filepath,
        "a",
        newline="",
        encoding="utf-8"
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
                "last_reported"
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
                station["last_reported"]
            ])
from datetime import datetime
from pathlib import Path


def load_timestamps():
    """
    Charge tous les timestamps uniques
    de tous les fichiers CSV.
    """

    timestamps = set()

    history_dir = Path("data/history")

    if not history_dir.exists():
        return []

    for csv_file in history_dir.glob("*.csv"):

        with open(
            csv_file,
            "r",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:

                timestamps.add(
                    row["timestamp"]
                )

    timestamps = sorted(
        datetime.fromisoformat(ts)
        for ts in timestamps
    )

    return timestamps


def build_periods(
    timestamps,
    threshold_minutes=3
):
    """
    Construit les périodes à partir
    des timestamps.
    """

    if not timestamps:
        return []

    periods = []

    current_period = [
        timestamps[0]
    ]

    for current in timestamps[1:]:

        previous = current_period[-1]

        delta = current - previous

        if (
            delta.total_seconds()
            <= threshold_minutes * 60
        ):

            current_period.append(
                current
            )

        else:

            periods.append(
                current_period
            )

            current_period = [
                current
            ]

    periods.append(
        current_period
    )

    return periods


def summarize_periods(periods):
    """
    Résumé des périodes.
    """

    summaries = []

    for period in periods:

        start = period[0]

        end = period[-1]

        count = len(period)

        duration = end - start

        summaries.append(
            {
                "start": start,
                "end": end,
                "duration": duration,
                "count": count
            }
        )

    return summaries
import csv
from datetime import datetime
from pathlib import Path

METADATA_FILE = Path(
    "data/collect_metadata.json"
)

def save_snapshot(snapshot):

    data_dir = Path("data/history")
    data_dir.mkdir(parents=True, exist_ok=True)

    filename = snapshot.timestamp.strftime(
        "%Y-%m-%d.csv"
    )

    filepath = data_dir / filename
    """last_recorded = get_last_updated_recorded(filepath)"""
    file_exists = filepath.exists()
    """if (
        last_recorded is not None
        and str(snapshot.last_updated)
        == str(last_recorded)
    ):
        print(
            "Snapshot ignoré : "
            "last_updated identique."
        )
        return"""
    with open(
        filepath,
        "a",
        newline="",
        encoding="utf-8"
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
                "last_reported"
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
                station["last_reported"]
            ])




def load_timestamps():
    """
    Charge tous les timestamps uniques
    de tous les fichiers CSV.
    """

    timestamps = set()

    history_dir = Path("data/history")

    if not history_dir.exists():
        return []

    for csv_file in history_dir.glob("*.csv"):

        with open(
            csv_file,
            "r",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:

                timestamps.add(
                    row["timestamp"]
                )

    timestamps = sorted(
        datetime.fromisoformat(ts)
        for ts in timestamps
    )

    return timestamps


def build_periods(
    timestamps,
    threshold_minutes=3
):
    """
    Construit les périodes à partir
    des timestamps.
    """

    if not timestamps:
        return []

    periods = []

    current_period = [
        timestamps[0]
    ]

    for current in timestamps[1:]:

        previous = current_period[-1]

        delta = current - previous

        if (
            delta.total_seconds()
            <= threshold_minutes * 60
        ):

            current_period.append(
                current
            )

        else:

            periods.append(
                current_period
            )

            current_period = [
                current
            ]

    periods.append(
        current_period
    )

    return periods


def summarize_periods(periods):
    """
    Résumé des périodes.
    """

    summaries = []

    for period in periods:

        start = period[0]

        end = period[-1]

        count = len(period)

        duration = end - start

        summaries.append(
            {
                "start": start,
                "end": end,
                "duration": duration,
                "count": count
            }
        )

    return summaries



def load_records():

    records = []

    history_dir = Path("data/history")

    if not history_dir.exists():
        return records

    for csv_file in history_dir.glob("*.csv"):

        with open(
            csv_file,
            "r",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:

                records.append(row)

    return records