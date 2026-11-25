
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
    main()
