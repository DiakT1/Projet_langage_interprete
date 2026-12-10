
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
        raise ValueError("URL GBFS manquante ou invalide.")

    morceaux = urlparse(url)

    if morceaux.scheme not in ("http", "https") or not morceaux.netloc:
        raise ValueError(f"URL GBFS invalide : {url}")


def lire_config(chemin: Path) -> dict:
    """Lit l'URL et les seuils dans le fichier YAML."""
    with chemin.open(encoding="utf-8") as fichier:
        config = yaml.safe_load(fichier)

    if not isinstance(config, dict):
        raise ValueError("config.yaml doit contenir des rubriques YAML.")

    network = config.get("network", {})
    if not isinstance(network, dict):
        raise ValueError("network doit être une rubrique YAML.")

    verifier_url(network.get("gbfs_url"))

    alertes = config.get("alerts", {})
    if not isinstance(alertes, dict):
        raise ValueError("alerts doit être une rubrique YAML.")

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
        raise ValueError(f"Structure GBFS invalide : {url}")

    if not isinstance(contenu.get("data"), dict):
        raise ValueError(f"Structure GBFS invalide : {url}")

    return contenu


def decouvrir_flux(document: dict) -> dict:
    """Trouve les URL des flux GBFS v2.3 et v3.0."""
    data = document.get("data")

    if not isinstance(data, dict):
        raise ValueError("Structure data invalide dans gbfs.json.")

    if "feeds" not in data:
        langues = [
            valeur
            for valeur in data.values()
            if isinstance(valeur, dict) and "feeds" in valeur
        ]

        if not langues:
            raise ValueError("Aucun flux trouvé dans gbfs.json.")

        data = data.get("fr", langues[0])

    flux = data.get("feeds")

    if not isinstance(flux, list):
        raise ValueError("La liste des flux GBFS est invalide.")

    resultat = {}

    for element in flux:
        if not isinstance(element, dict):
            raise ValueError("Un flux GBFS est invalide.")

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
    """Valide un nombre sans confondre absence et zéro."""
    if valeur is None:
        return None

    if type(valeur) is not int or valeur < 0:
        raise ValueError(
            "Un nombre de vélos ou de places est invalide."
        )

    return valeur


def indexer(lignes: list) -> dict:
    """Associe chaque identifiant à son enregistrement."""
    if not isinstance(lignes, list):
        raise ValueError("La liste des stations est invalide.")

    resultat = {}

    for ligne in lignes:
        if not isinstance(ligne, dict):
            raise ValueError("Un enregistrement de station est invalide.")

        identifiant = ligne.get("station_id")

        if not isinstance(identifiant, str) or not identifiant:
            raise ValueError("Identifiant de station invalide.")

        if identifiant in resultat:
            raise ValueError(f"Station en double : {identifiant}")

        resultat[identifiant] = ligne

    return resultat


def charger_reseau(config: dict, avec_etats: bool = True) -> dict:
    """Relie les informations et les disponibilités par station_id."""
    flux = decouvrir_flux(
        telecharger_json(config["network"]["gbfs_url"])
    )

    for obligatoire in ("system_information", "station_information"):
        if obligatoire not in flux:
            raise ValueError(f"Flux requis absent : {obligatoire}")

    systeme = telecharger_json(flux["system_information"])["data"]

    infos = telecharger_json(
        flux["station_information"]
    )["data"].get("stations")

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


def calculer_resume(stations: list[dict]) -> dict:
    """Calcule les totaux sur les stations en service."""
    actives = [
        station
        for station in stations
        if station["en_service"] is True
    ]

    velos = [
        station["velos"]
        for station in actives
        if station["velos"] is not None
    ]

    places = [
        station["places"]
        for station in actives
        if station["places"] is not None
    ]

    total_velos = sum(velos) if velos else None
    total_places = sum(places) if places else None

    complet = (
        len(velos) == len(places) == len(actives)
        and bool(actives)
    )

    taux = None

    if complet and total_velos + total_places > 0:
        taux = 100 * total_velos / (
            total_velos + total_places
        )

    return {
        "total": len(stations),
        "en_service": len(actives),
        "hors_service": sum(
            station["en_service"] is False
            for station in stations
        ),
        "inconnues": sum(
            station["en_service"] is None
            for station in stations
        ),
        "vides": sum(
            station["velos"] == 0
            for station in actives
        ),
        "pleines": sum(
            station["places"] == 0
            for station in actives
        ),
        "velos": total_velos,
        "places": total_places,
        "taux": taux,
        "mesures_velos": len(velos),
        "mesures_places": len(places),
    }


def afficher_resume(reseau: dict) -> None:
    """Présente les résultats calculés."""
    resume = calculer_resume(reseau["stations"])

    print(f"{reseau['nom']} — données du {reseau['date']}")
    print(
        f"Stations : {resume['total']} "
        f"| en service : {resume['en_service']}"
    )
    print(
        f"Hors service : {resume['hors_service']} "
        f"| état inconnu : {resume['inconnues']}"
    )
    print(
        f"Stations en service vides : {resume['vides']} "
        f"| pleines : {resume['pleines']}"
    )
    print(
        f"Vélos disponibles : {afficher_nombre(resume['velos'])} "
        f"({resume['mesures_velos']}/{resume['en_service']} "
        "stations en service renseignées)"
    )
    print(
        f"Places libres : {afficher_nombre(resume['places'])} "
        f"({resume['mesures_places']}/{resume['en_service']} "
        "stations en service renseignées)"
    )

    taux = (
        "indéterminé"
        if resume["taux"] is None
        else f"{resume['taux']:.1f} %"
    )

    print(
        f"Taux de remplissage des stations en service : {taux}"
    )


def main() -> None:
    """Lance le résumé du réseau."""
    parser = argparse.ArgumentParser(
        description="État réel du réseau de vélos."
    )

    parser.add_argument("--config", type=Path, default=CONFIG)

    args = parser.parse_args()

    afficher_resume(
        charger_reseau(
            lire_config(args.config)
        )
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
