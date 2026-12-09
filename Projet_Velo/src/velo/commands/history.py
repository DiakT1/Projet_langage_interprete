#Afficher les périodes enregistrées.
import csv

from ..services.history_service import (
    build_periods,
    load_timestamps,
    summarize_periods,
)
from pathlib import Path


def load_snapshots():

    snapshots = []

    history_dir = Path(
        "data/history"
    )

    for csv_file in sorted(
        history_dir.glob("*.csv")
    ):

        with open(
            csv_file,
            "r",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(
                file
            )
    
            for row in reader:

                snapshots.append(
                    row["timestamp"]
                )

    return snapshots



def show_history():

    timestamps = load_timestamps()

    if not timestamps:

        print(
            "Aucun historique."
        )

        print(
            "Lancez velo collect."
        )

        return

    periods = build_periods(
        timestamps
    )

    summaries = summarize_periods(
        periods
    )

    print()

    print(
        f"Historique V'Lille : "
        f"{len(periods)} périodes, "
        f"{len(timestamps)} relevés"
    )

    print()

    print(
        f"{'#':<4}"
        f"{'Début':<22}"
        f"{'Fin':<22}"
        f"{'Durée':<15}"
        f"{'Relevés':<10}"
    )

    for i, period in enumerate(
        summaries,
        start=1
    ):

        print(
            f"{i:<4}"
            f"{period['start'].strftime('%d/%m/%Y %H:%M'):<22}"
            f"{period['end'].strftime('%d/%m/%Y %H:%M'):<22}"
            f"{format_duration(period['duration']):<15}"
            f"{period['count']:<10}"
        )
def format_duration(duration):

    total_seconds = int(
        duration.total_seconds()
    )

    hours = total_seconds // 3600

    minutes = (
        total_seconds % 3600
    ) // 60

    return (
        f"{hours} h "
        f"{minutes:02d}"
    )
