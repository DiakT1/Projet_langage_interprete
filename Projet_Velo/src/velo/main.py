
"""Point d'entrée de l'application Vélo."""

import argparse
import logging

from velo.commands.init import init_command
from velo.commands.refresh import refresh_command


def configure_logging() -> None:
    """Configure les messages de journalisation."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )


def main() -> int:
    """Analyse les arguments et exécute la commande demandée."""
    configure_logging()

    parser = argparse.ArgumentParser(
        prog="velo",
        description="Outil de suivi du réseau de vélos V'Lille.",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    # Commande init
    init_parser = subparsers.add_parser(
        "init",
        help="Initialiser l'application Vélo.",
    )
    init_parser.add_argument(
        "--force",
        action="store_true",
        help="Remplacer la configuration existante.",
    )

    # Commande refresh
    subparsers.add_parser(
        "refresh",
        help="Actualiser les données statiques du réseau.",
    )

    args = parser.parse_args()

    if args.command == "init":
        return init_command(force=args.force)

    if args.command == "refresh":
        return refresh_command()

    return 0

import argparse

from velo.commands.favorites import run_favorites
from velo.commands.dashboard import run_dashboard


def main():
    parser = argparse.ArgumentParser(
        prog="velo",
        description="Application de gestion des stations vélo"
    )

    subparsers = parser.add_subparsers(dest="command")

    # Commande favorites
    favorites_parser = subparsers.add_parser(
        "favorites",
        help="Gérer les stations favorites"
    )

    favorites_subparsers = favorites_parser.add_subparsers(dest="action")

    favorites_subparsers.add_parser(
        "list",
        help="Afficher les favoris"
    )

    add_parser = favorites_subparsers.add_parser(
        "add",
        help="Ajouter un favori"
    )
    add_parser.add_argument("station_id")

    remove_parser = favorites_subparsers.add_parser(
        "remove",
        help="Supprimer un favori"
    )
    remove_parser.add_argument("station_id")

    # Commande dashboard
    dashboard_parser = subparsers.add_parser(
        "dashboard",
        help="Afficher le tableau de bord"
    )

    dashboard_parser.add_argument(
        "--refresh",
        type=int,
        default=None,
        help="Intervalle d'actualisation en secondes"
    )

    args = parser.parse_args()

    if args.command == "favorites":
        run_favorites(args)

    elif args.command == "dashboard":
        run_dashboard(args)

    else:
        parser.print_help()



if __name__ == "__main__":
    raise SystemExit(main())
import argparse
from datetime import datetime

from velo.commands.collect import (
    collect_duration,
    collect_loop,
    collect_once,
    collect_until,
)

from velo.commands.history import (
    show_history,
)

from velo.commands.query import (
    compute_metric,
    filter_date,
    filter_hours,
    filter_interval,
    filter_period,
    filter_station,
    get_period_timestamps,
    load_records,
    top_stations,
)


def main():

    parser = argparse.ArgumentParser(
        prog="velo"
    )

    subparsers = parser.add_subparsers(
        dest="command"
    )

    # ------------------
    # COLLECT
    # ------------------

    collect_parser = (
        subparsers.add_parser(
            "collect"
        )
    )

    collect_parser.add_argument(
        "--once",
        action="store_true"
    )

    collect_parser.add_argument(
        "--interval",
        type=int,
        default=60
    )

    collect_parser.add_argument(
        "--duration",
        type=int
    )

    collect_parser.add_argument(
        "--until"
    )

    # ------------------
    # HISTORY
    # ------------------

    subparsers.add_parser(
        "history"
    )

    # ------------------
    # QUERY
    # ------------------

    query_parser = (
        subparsers.add_parser(
            "query"
        )
    )

    query_parser.add_argument(
        "--metric",
        required=True
    )

    query_parser.add_argument(
        "--station",
        type=int
    )

    query_parser.add_argument(
        "--date"
    )

    query_parser.add_argument(
        "--from-date"
    )

    query_parser.add_argument(
        "--to-date"
    )

    query_parser.add_argument(
        "--period",
        type=int
    )

    query_parser.add_argument(
        "--top",
        type=int
    )

    args = parser.parse_args()

    # ==================
    # COLLECT
    # ==================

    if args.command == "collect":

        if args.once:

            collect_once()

        elif args.duration:

            collect_duration(
                args.interval,
                args.duration
            )

        elif args.until:

            collect_until(
                args.interval,
                datetime.fromisoformat(
                    args.until
                )
            )

        else:

            collect_loop(
                args.interval
            )

    # ==================
    # HISTORY
    # ==================

    elif args.command == "history":

        show_history()

    # ==================
    # QUERY
    # ==================

    elif args.command == "query":

        records = load_records()

        if args.station:

            records = filter_station(
                records,
                args.station
            )

        if args.date:

            records = filter_date(
                records,
                args.date
            )

        if (
            args.from_date
            and args.to_date
        ):

            records = filter_interval(
                records,
                datetime.fromisoformat(
                    args.from_date
                ),
                datetime.fromisoformat(
                    args.to_date
                ),
            )

        if args.period:

            timestamps = (
                get_period_timestamps(
                    args.period
                )
            )

            records = filter_period(
                records,
                timestamps
            )

        if args.top:

            results = top_stations(
                records,
                args.metric,
                args.top
            )

            print()

            print(
                f"TOP {args.top}"
            )

            for station_id, value in results:

                print(
                    f"{station_id}: "
                    f"{value:.2f}"
                )

        else:

            value = compute_metric(
                args.metric,
                records
            )

            print()

            print(
                f"{args.metric} = "
                f"{value:.2f}"
            )


if __name__ == "__main__":
    main()