"""Afficher les périodes enregistrées."""

from pathlib import Path

from ..services.history_service import (
    build_periods,
    load_timestamps,
    summarize_periods,
)


def load_snapshots():
    """Charger les timestamps des fichiers CSV d'historique."""
    snapshots = []
    history_dir = Path("data/history")

    if not history_dir.exists():
        return snapshots

    for csv_file in sorted(history_dir.glob("*.csv")):
        import csv

        with csv_file.open("r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)

            for row in reader:
                timestamp = row.get("timestamp")
                if timestamp:
                    snapshots.append(timestamp)

    return snapshots


def show_history():
    """Afficher les périodes et leurs statistiques."""
    timestamps = load_timestamps()

    if not timestamps:
        print("Aucun historique.")
        print("Lancez velo collect.")
        return

    periods = build_periods(timestamps)
    summaries = summarize_periods(periods)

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

    for i, period in enumerate(summaries, start=1):
        print(
            f"{i:<4}"
            f"{period['start'].strftime('%d/%m/%Y %H:%M'):<22}"
            f"{period['end'].strftime('%d/%m/%Y %H:%M'):<22}"
            f"{format_duration(period['duration']):<15}"
            f"{period['count']:<10}"
        )


def format_duration(duration):
    """Convertir une durée en heures et minutes."""
    total_seconds = int(duration.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60

    return f"{hours} h {minutes:02d}"