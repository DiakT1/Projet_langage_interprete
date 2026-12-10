"""Point d'entrée principal de l'application Vélo."""

import argparse
import logging
from datetime import datetime
from pathlib import Path

from velo.commands.alerts import afficher_alertes, entier_positif
from velo.commands.collect import (
    collect_duration,
    collect_loop,
    collect_once,
    collect_until,
)
from velo.commands.dashboard import run_dashboard
from velo.commands.favorites import run_favorites
from velo.commands.history import show_history
from velo.commands.init import init_command
from velo.commands.query import (
    compute_metric,
    filter_date,
    filter_interval,
    filter_period,
    filter_station,
    filter_weekdays,
    filter_weekend,
    get_period_timestamps,
    load_records,
    top_stations,
)
from velo.commands.refresh import refresh_command
from velo.commands.station import (
    afficher_nombre,
    charger_reseau,
    lire_config,
)
from velo.commands.status import afficher_resume


logger = logging.getLogger(__name__)

# Racine du projet : Projet_Velo/
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = PROJECT_ROOT / "data" / "config.yaml"


def creer_parser() -> argparse.ArgumentParser:
    """Construit l'ensemble des commandes de l'application."""
    parser = argparse.ArgumentParser(
        prog="velo",
        description="Application de consultation du réseau de vélos.",
    )

    commandes = parser.add_subparsers(dest="commande", required=True)

    # Initialisation
    init_parser = commandes.add_parser(
        "init",
        help="Initialiser l'application.",
    )
    init_parser.add_argument(
        "--force",
        action="store_true",
        help="Forcer la réinitialisation.",
    )

    # Actualisation des données
    commandes.add_parser(
        "refresh",
        help="Actualiser les données du réseau.",
    )

    # État général du réseau
    commandes.add_parser(
        "status",
        help="Afficher le résumé du réseau.",
    )

    # Consultation des stations
    station_parser = commandes.add_parser(
        "station",
        help="Afficher les stations du réseau.",
    )
    station_parser.add_argument(
        "identifiant",
        nargs="?",
        help="Identifiant d'une station précise.",
    )

    # Alertes
    alerts_parser = commandes.add_parser(
        "alerts",
        help="Afficher les alertes du réseau.",
    )
    alerts_parser.add_argument(
        "--low-bikes",
        type=entier_positif,
        help="Seuil de vélos disponibles.",
    )
    alerts_parser.add_argument(
        "--low-docks",
        type=entier_positif,
        help="Seuil de places libres.",
    )

    # Favoris
    favorites_parser = commandes.add_parser(
        "favorites",
        help="Gérer les stations favorites.",
    )
    favorites_actions = favorites_parser.add_subparsers(
        dest="action",
        required=True,
    )

    favorites_actions.add_parser("list", help="Afficher les favoris.")

    add_parser = favorites_actions.add_parser(
        "add",
        help="Ajouter une station aux favoris.",
    )
    add_parser.add_argument("station_id")

    remove_parser = favorites_actions.add_parser(
        "remove",
        help="Supprimer une station des favoris.",
    )
    remove_parser.add_argument("station_id")

    # Tableau de bord
    dashboard_parser = commandes.add_parser(
        "dashboard",
        help="Afficher le tableau de bord.",
    )
    dashboard_parser.add_argument(
        "--refresh",
        help="Actualiser les données avant l'affichage.",
    )

    # Collecte de données
    collect_parser = commandes.add_parser(
        "collect",
        help="Enregistrer des relevés du réseau.",
    )
    collect_parser.add_argument(
        "--once",
        action="store_true",
        help="Effectuer un seul relevé.",
    )
    collect_parser.add_argument(
        "--interval",
        type=int,
        default=300,
        help="Intervalle entre deux relevés, en secondes (minimum 60).",
    )

    collect_mode = collect_parser.add_mutually_exclusive_group()
    collect_mode.add_argument(
        "--duration",
        type=int,
        help="Durée totale de la collecte, en secondes.",
    )
    collect_mode.add_argument(
        "--until",
        type=datetime.fromisoformat,
        help="Date et heure de fin au format ISO.",
    )

    # Historique
    commandes.add_parser(
        "history",
        help="Afficher les périodes de collecte enregistrées.",
    )

    # Requêtes sur l'historique
    query_parser = commandes.add_parser(
        "query",
        help="Analyser les données historiques.",
    )
    query_parser.add_argument(
        "--metric",
        choices=("avg_bikes", "avg_docks", "empty_rate", "full_rate"),
        default="avg_bikes",
        help="Indicateur à calculer.",
    )
    query_parser.add_argument(
        "--station",
        type=int,
        help="Filtrer sur une station.",
    )
    query_parser.add_argument(
        "--date",
        help="Filtrer sur une date (AAAA-MM-JJ).",
    )
    query_parser.add_argument(
        "--from-date",
        type=datetime.fromisoformat,
        help="Début de la période au format ISO.",
    )
    query_parser.add_argument(
        "--to-date",
        type=datetime.fromisoformat,
        help="Fin de la période au format ISO.",
    )
    query_parser.add_argument(
        "--period",
        type=int,
        help="Numéro de la période historique.",
    )
    query_parser.add_argument(
        "--weekend",
        action="store_true",
        help="Limiter les résultats aux week-ends.",
    )
    query_parser.add_argument(
        "--weekdays",
        action="store_true",
        help="Limiter les résultats aux jours de semaine.",
    )
    query_parser.add_argument(
        "--top",
        type=int,
        help="Afficher les N stations les mieux classées.",
    )

    return parser


def executer_station(identifiant: str | None) -> None:
    """Affiche toutes les stations ou une station précise."""
    config = lire_config(CONFIG_PATH)
    reseau = charger_reseau(config)

    print(f"{reseau['nom']} — données du {reseau['date']}")

    stations = reseau["stations"]

    if identifiant is not None:
        stations = [station for station in stations if station["id"] == identifiant]

        if not stations:
            raise ValueError(f"Station inconnue : {identifiant}")

    if not stations:
        print("Aucune station trouvée.")
        return

    largeur = max(2, max(len(str(station["id"])) for station in stations))

    print(f"{'ID':<{largeur}}  Station | Vélos | Places")

    for station in stations:
        print(
            f"{station['id']!s:<{largeur}}  "
            f"{station['nom']} | "
            f"{afficher_nombre(station['velos'])} | "
            f"{afficher_nombre(station['places'])}"
        )


def executer_alertes(args: argparse.Namespace) -> None:
    """Affiche les alertes avec les seuils de la configuration."""
    config = lire_config(CONFIG_PATH)
    seuils = config.get("alerts", {})

    low_bikes = (
        args.low_bikes if args.low_bikes is not None else seuils.get("low_bikes", 2)
    )
    low_docks = (
        args.low_docks if args.low_docks is not None else seuils.get("low_docks", 2)
    )

    reseau = charger_reseau(config)
    afficher_alertes(reseau, low_bikes, low_docks)


def executer_collecte(args: argparse.Namespace) -> None:
    """Lance le mode de collecte demandé."""
    if args.interval < 60:
        raise ValueError("L'intervalle minimum est de 60 secondes.")

    if args.duration is not None and args.duration <= 0:
        raise ValueError("La durée doit être strictement positive.")

    if args.once:
        collect_once()
    elif args.duration is not None:
        collect_duration(args.interval, args.duration)
    elif args.until is not None:
        collect_until(args.interval, args.until)
    else:
        collect_loop(args.interval)


def executer_requete(args: argparse.Namespace) -> None:
    """Applique les filtres et calcule l'indicateur demandé."""
    if args.from_date is not None and args.to_date is None:
        raise ValueError("--from-date doit être accompagné de --to-date.")

    if args.to_date is not None and args.from_date is None:
        raise ValueError("--to-date doit être accompagné de --from-date.")

    if args.from_date is not None and args.from_date > args.to_date:
        raise ValueError("La date de début doit précéder la date de fin.")

    if args.weekend and args.weekdays:
        raise ValueError("Choisissez --weekend ou --weekdays, pas les deux.")

    if args.top is not None and args.top <= 0:
        raise ValueError("--top doit être strictement positif.")

    records = load_records()

    if args.station is not None:
        records = filter_station(records, args.station)

    if args.date is not None:
        records = filter_date(records, args.date)

    if args.from_date is not None and args.to_date is not None:
        records = filter_interval(records, args.from_date, args.to_date)

    if args.weekend:
        records = filter_weekend(records)

    if args.weekdays:
        records = filter_weekdays(records)

    if args.period is not None:
        timestamps = get_period_timestamps(args.period)
        records = filter_period(records, timestamps)

    if not records:
        print("Aucune donnée ne correspond aux critères.")
        return

    if args.top is not None:
        resultats = top_stations(records, args.metric, args.top)

        print(f"Top {args.top} stations — {args.metric}")

        for rang, (station_id, valeur) in enumerate(resultats, start=1):
            print(f"{rang}. Station {station_id} : {valeur:.2f}")

        return

    resultat = compute_metric(args.metric, records)
    print(f"{args.metric} : {resultat:.2f}")


def executer_commande(args: argparse.Namespace) -> None:
    """Exécute la commande choisie par l'utilisateur."""
    if args.commande == "init":
        init_command(args)

    elif args.commande == "refresh":
        refresh_command(args)

    elif args.commande == "status":
        config = lire_config(CONFIG_PATH)
        afficher_resume(charger_reseau(config))

    elif args.commande == "station":
        executer_station(args.identifiant)

    elif args.commande == "alerts":
        executer_alertes(args)

    elif args.commande == "favorites":
        run_favorites(args)

    elif args.commande == "dashboard":
        run_dashboard(args)

    elif args.commande == "collect":
        executer_collecte(args)

    elif args.commande == "history":
        show_history()

    elif args.commande == "query":
        executer_requete(args)


def main() -> int:
    """Point d'entrée principal de l'application."""
    parser = creer_parser()
    args = parser.parse_args()

    try:
        executer_commande(args)
    except KeyboardInterrupt:
        logger.warning("Opération interrompue par l'utilisateur.")
        return 130
    except (OSError, ValueError, KeyError, TypeError, IndexError) as erreur:
        logger.error("%s", erreur)
        return 1

    return 0


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.WARNING,
        format="%(levelname)s : %(message)s",
    )
    raise SystemExit(main())
