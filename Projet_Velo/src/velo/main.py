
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


if __name__ == "__main__":
    raise SystemExit(main())
