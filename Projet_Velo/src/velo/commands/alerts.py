
import argparse
import json
import logging
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import yaml

logger = logging.getLogger(__name__)

CONFIG = Path(__file__).resolve().parents[1] / "config.yaml"


def entier_positif(valeur: object) -> int:
    """Valide un seuil saisi au terminal (zéro est autorisé)."""
    try:
        nombre = int(str(valeur))
    except ValueError:
        raise argparse.ArgumentTypeError(
            "Entrez un entier positif ou nul."
        ) from None

    if nombre < 0:
        raise argparse.ArgumentTypeError(
            "Le seuil doit être positif ou nul."
        )

    return nombre


def verifier_url(url: object) -> None:
    """Accepte une adresse HTTP ou HTTPS complète."""
    if not isinstance(url, str):
        raise TypeError("network.gbfs_url ou URL de flux manquante.")

    morceaux = urlparse(url)

    if morceaux.scheme not in ("http", "https") or not morceaux.netloc:
        raise ValueError(f"URL GBFS invalide : {url}")


def lire_config(chemin: Path) -> dict:
    """Lit l'URL et les seuils dans le fichier YAML."""
    with chemin.open(encoding="utf-8") as fichier:
        config = yaml.safe_load(fichier)

    if not isinstance(config, dict):
        raise TypeError(
            "config.yaml doit contenir des rubriques YAML."
        )

    network = config.get("network", {})

    if not isinstance(network, dict):
        raise TypeError("network doit être une rubrique YAML.")

    verifier_url(network.get("gbfs_url"))

    alertes = config.get("alerts", {})

    if not isinstance(alertes, dict):
        raise TypeError("alerts doit être une rubrique YAML.")

    for cle in ("low_bikes", "low_docks"):
        valeur = alertes.get(cle, 2)

        if type(valeur) is not int or valeur < 0:
            raise ValueError(
                f"alerts.{cle} doit être un entier positif ou nul."
            )

    return config


def telecharger_json(url: str) -> dict:
    """Télécharge un flux JSON avec un délai maximal de 20 secondes."""
    verifier_url(url)

    requete = Request(
        url,
        headers={
            "User-Agent": "velo-etudiant/1.0",
            "Accept": "application/json",
        },
    )

    try:
        with urlopen(requete, timeout=20) as reponse:
            contenu = json.load(reponse)

    except (URLError, TimeoutError, OSError) as erreur:
        raise ValueError(
            f"Téléchargement impossible : {url} ({erreur})"
        ) from None

    except (ValueError, UnicodeError):
        raise ValueError(
            f"Le serveur n'a pas renvoyé un JSON valide : {url}"
        ) from None

    if not isinstance(contenu, dict):
        raise TypeError(f"Structure GBFS invalide : {url}")

    if not isinstance(contenu.get("data"), dict):
        raise TypeError(f"Structure GBFS invalide : {url}")

    return contenu


def decouvrir_flux(document: dict) -> dict:
    """Trouve les URL des flux GBFS v2.3 et v3.0."""
    data = document.get("data")

    if not isinstance(data, dict):
        raise TypeError("Structure data invalide dans gbfs.json.")

    if "feeds" not in data:
        langues = [
            valeur
            for valeur in data.values()
            if isinstance(valeur, dict) and "feeds" in valeur
        ]

        if not langues:
            raise ValueError("Aucun flux trouvé dans gbfs.json.")

        data = data.get("fr", langues[0])

    if not isinstance(data, dict):
        raise TypeError("Structure des flux GBFS invalide.")

    flux = data.get("feeds")

    if not isinstance(flux, list):
        raise TypeError("La liste des flux GBFS est invalide.")

    resultat = {}

    for element in flux:
        if not isinstance(element, dict):
            raise TypeError("Un flux GBFS est invalide.")

        nom = element.get("name")
        url = element.get("url")

        if not isinstance(nom, str) or not nom:
            raise ValueError("Nom de flux GBFS invalide.")

        verifier_url(url)
        resultat[nom] = url

    return resultat


def texte(valeur: object) -> str:
    """Lit un nom simple (v2) ou une liste de traductions (v3)."""
    if isinstance(valeur, str) and valeur.strip():
        return valeur

    if isinstance(valeur, list) and valeur:
        traductions = [
            element
            for element in valeur
            if isinstance(element, dict)
        ]

        choix = next(
            (
                element
                for element in traductions
                if element.get("language") == "fr"
            ),
            traductions[0] if traductions else None,
        )

        if choix is not None:
            nom = choix.get("text")

            if isinstance(nom, str) and nom.strip():
                return nom

    raise ValueError("Nom de station ou de réseau invalide.")


def convertir_date(valeur: object, fuseau: str) -> str:
    """Convertit un timestamp v2 ou une date ISO v3."""
    if type(valeur) in (int, float):
        date = datetime.fromtimestamp(valeur, UTC)

    elif isinstance(valeur, str):
        date = datetime.fromisoformat(valeur)

        if date.tzinfo is None:
            raise ValueError(
                "La date GBFS doit contenir un fuseau horaire."
            )

    else:
        raise ValueError(
            "Date de mise à jour GBFS absente ou invalide."
        )

    return date.astimezone(
        ZoneInfo(fuseau)
    ).strftime("%d/%m/%Y à %H:%M:%S %Z")


def nombre(valeur: object) -> int | None:
    """Garde None pour une valeur absente : absence ne signifie pas zéro."""
    if valeur is None:
        return None

    if type(valeur) is not int or valeur < 0:
        raise ValueError(
            "Un nombre de vélos ou de places est invalide."
        )

    return valeur


def indexer(lignes: list) -> dict:
    """Associe chaque identifiant à son enregistrement et refuse les doublons."""
    if not isinstance(lignes, list):
        raise TypeError("La liste des stations est invalide.")

    resultat = {}

    for ligne in lignes:
        if not isinstance(ligne, dict):
            raise TypeError(
                "Un enregistrement de station est invalide."
            )

        identifiant = ligne.get("station_id")

        if not isinstance(identifiant, str) or not identifiant:
            raise ValueError("Identifiant de station invalide.")

        if identifiant in resultat:
            raise ValueError(f"Station en double : {identifiant}")

        resultat[identifiant] = ligne

    return resultat


def charger_reseau(config: dict, avec_etats: bool = True) -> dict:
    """Relie le catalogue et les disponibilités par station_id."""
    flux = decouvrir_flux(
        telecharger_json(config["network"]["gbfs_url"])
    )

    for obligatoire in ("system_information", "station_information"):
        if obligatoire not in flux:
            raise ValueError(f"Flux requis absent : {obligatoire}")

    systeme = telecharger_json(
        flux["system_information"]
    )["data"]

    infos = telecharger_json(
        flux["station_information"]
    )["data"]["stations"]

    catalogue = indexer(infos)

    etats = {}
    date = ""

    if avec_etats:
        if "station_status" not in flux:
            raise ValueError("Ce réseau ne publie pas station_status.")

        document = telecharger_json(flux["station_status"])

        date = convertir_date(
            document["last_updated"],
            systeme["timezone"],
        )

        etats = indexer(
            document["data"]["stations"]
        )

        inconnus = set(etats) - set(catalogue)

        if inconnus:
            logger.warning(
                "%s états sans station dans le catalogue : ignorés.",
                len(inconnus),
            )

    stations = []

    for identifiant, info in catalogue.items():
        etat = etats.get(identifiant, {})

        drapeaux = [
            etat.get(cle)
            for cle in (
                "is_installed",
                "is_renting",
                "is_returning",
            )
        ]

        for valeur in drapeaux:
            if valeur is not None and not (
                type(valeur) is bool
                or (type(valeur) is int and valeur in (0, 1))
            ):
                raise ValueError(
                    f"Indicateur de service invalide : station {identifiant}"
                )

        service = None if None in drapeaux else all(drapeaux)

        stations.append(
            {
                "id": identifiant,
                "nom": texte(info["name"]),
                "latitude": info.get("lat"),
                "longitude": info.get("lon"),
                "capacite": info.get("capacity"),
                "en_service": service,
                "velos": nombre(
                    etat.get(
                        "num_vehicles_available",
                        etat.get("num_bikes_available"),
                    )
                ),
                "places": nombre(
                    etat.get("num_docks_available")
                ),
            }
        )

    if avec_etats:
        manquantes = sum(
            station["en_service"] is None
            or station["velos"] is None
            or station["places"] is None
            for station in stations
        )

        if manquantes:
            logger.warning(
                "%s stations ont des disponibilités incomplètes ou inconnues.",
                manquantes,
            )

    return {
        "nom": texte(systeme["name"]),
        "date": date,
        "stations": stations,
    }


def afficher_nombre(valeur: object) -> str:
    """Affiche explicitement une donnée manquante."""
    return "inconnu" if valeur is None else str(valeur)


def classer_alertes(
    stations: list[dict],
    low_bikes: int,
    low_docks: int,
) -> dict:
    """Classe les stations selon leur état et leurs disponibilités."""
    groupes = {
        "Hors service": [],
        "Vide ou presque vide": [],
        "Pleine ou presque pleine": [],
    }

    for station in stations:
        if station["en_service"] is False:
            groupes["Hors service"].append(station)
            continue

        if station["en_service"] is None:
            continue

        if (
            station["velos"] is not None
            and station["velos"] <= low_bikes
        ):
            groupes["Vide ou presque vide"].append(station)

        if (
            station["places"] is not None
            and station["places"] <= low_docks
        ):
            groupes["Pleine ou presque pleine"].append(station)

    return groupes


def afficher_alertes(
    reseau: dict,
    low_bikes: int,
    low_docks: int,
) -> None:
    """Affiche les alertes regroupées par type."""
    print(f"{reseau['nom']} — alertes du {reseau['date']}")
    print(
        f"Seuil vélos : {low_bikes} "
        f"| seuil places : {low_docks}"
    )

    groupes = classer_alertes(
        reseau["stations"],
        low_bikes,
        low_docks,
    )

    if not any(groupes.values()):
        print("Aucune alerte détectée sur les données connues.")

    for titre, stations in groupes.items():
        print(f"\n{titre} ({len(stations)})")

        for station in stations:
            print(
                f"  {station['id']} — {station['nom']} | "
                f"vélos : {afficher_nombre(station['velos'])} | "
                f"places : {afficher_nombre(station['places'])}"
            )


def main() -> None:
    """Les options remplacent les seuils YAML pour ce lancement seulement."""
    parser = argparse.ArgumentParser(
        description="Alertes du réseau en temps réel."
    )

    parser.add_argument("--config", type=Path, default=CONFIG)
    parser.add_argument("--low-bikes", type=entier_positif)
    parser.add_argument("--low-docks", type=entier_positif)

    args = parser.parse_args()

    config = lire_config(args.config)
    seuils = config.get("alerts", {})

    low_bikes = (
        args.low_bikes
        if args.low_bikes is not None
        else seuils.get("low_bikes", 2)
    )

    low_docks = (
        args.low_docks
        if args.low_docks is not None
        else seuils.get("low_docks", 2)
    )

    afficher_alertes(
        charger_reseau(config),
        low_bikes,
        low_docks,
    )


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.WARNING,
        format="%(levelname)s : %(message)s",
    )

    try:
        main()

    except (
        OSError,
        ValueError,
        yaml.YAMLError,
        ZoneInfoNotFoundError,
    ) as erreur:
        logger.error("%s", erreur)
        raise SystemExit(1) from None

    except (
        KeyError,
        TypeError,
        AttributeError,
        IndexError,
        OverflowError,
    ) as erreur:
        logger.error(
            "Données GBFS incomplètes ou mal formées : %s",
            erreur,
        )
        raise SystemExit(1) from None

    except KeyboardInterrupt:
        raise SystemExit(130) from None
