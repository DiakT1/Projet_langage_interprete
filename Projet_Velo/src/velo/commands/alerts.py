import argparse
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import yaml

CONFIG = Path(__file__).resolve().parents[1] / "config.yaml"


def entier_positif(valeur: object) -> int:
    """Valide un seuil saisi au terminal (zéro est autorisé)."""
    try:
        nombre = int(str(valeur))
    except ValueError:
        raise argparse.ArgumentTypeError("Entrez un entier positif ou nul.") from None
    if nombre < 0:
        raise argparse.ArgumentTypeError("Le seuil doit être positif ou nul.")
    return nombre


def lire_config(chemin: Path) -> dict:
    """Lit l'URL et les seuils dans le fichier YAML."""
    with chemin.open(encoding="utf-8") as fichier:
        config = yaml.safe_load(fichier)
    if not isinstance(config, dict):
        raise ValueError("config.yaml doit contenir des rubriques YAML.")
    network = config.get("network", {})
    if not isinstance(network, dict):
        raise ValueError("network doit être une rubrique YAML.")
    url = network.get("gbfs_url")
    verifier_url(url)
    alertes = config.get("alerts", {})
    if not isinstance(alertes, dict):
        raise ValueError("alerts doit être une rubrique YAML.")
    for cle in ("low_bikes", "low_docks"):
        valeur = alertes.get(cle, 2)
        if type(valeur) is not int or valeur < 0:
            raise ValueError(f"alerts.{cle} doit être un entier positif ou nul.")
    return config


def verifier_url(url: object) -> None:
    """Accepte une adresse HTTP ou HTTPS complète."""
    if not isinstance(url, str):
        raise ValueError("network.gbfs_url ou URL de flux manquante.")
    morceaux = urlparse(url)
    if morceaux.scheme not in ("http", "https") or not morceaux.netloc:
        raise ValueError(f"URL GBFS invalide : {url}")


def telecharger_json(url: str) -> dict:
    """Télécharge un vrai flux avec un délai maximal de 20 secondes."""
    verifier_url(url)
    requete = Request(
        url, headers={"User-Agent": "velo-etudiant/1.0", "Accept": "application/json"}
    )
    try:
        with urlopen(requete, timeout=20) as reponse:
            contenu = json.load(reponse)
    except (URLError, TimeoutError, OSError) as erreur:
        raise ValueError(f"Téléchargement impossible : {url} ({erreur})") from None
    except (ValueError, UnicodeError):
        raise ValueError(f"Le serveur n'a pas renvoyé un JSON valide : {url}") from None
    if not isinstance(contenu, dict) or not isinstance(contenu.get("data"), dict):
        raise ValueError(f"Structure GBFS invalide : {url}")
    return contenu
def decouvrir_flux(document: dict) -> dict:
    """Trouve les URL : langues en v2.3, directement data.feeds en v3.0."""
    data = document["data"]
    if "feeds" not in data:
        langues = [
            valeur for valeur in data.values() if isinstance(valeur, dict) and "feeds" in valeur
        ]
        if not langues:
            raise ValueError("Aucun flux trouvé dans gbfs.json.")
        data = data.get("fr", langues[0])
    return {flux["name"]: flux["url"] for flux in data["feeds"]}


def texte(valeur: object) -> str:
    """Lit un nom simple (v2) ou une liste de traductions (v3)."""
    if isinstance(valeur, str) and valeur.strip():
        return valeur
    if isinstance(valeur, list) and valeur:
        choix = next((v for v in valeur if v.get("language") == "fr"), valeur[0])
        if isinstance(choix.get("text"), str) and choix["text"].strip():
            return choix["text"]
    raise ValueError("Nom de station ou de réseau invalide.")


def convertir_date(valeur: object, fuseau: str) -> str:
    """Convertit un timestamp v2 ou une date ISO v3 dans le fuseau du réseau."""
    if type(valeur) in (int, float):
        date = datetime.fromtimestamp(valeur, timezone.utc)
    elif isinstance(valeur, str):
        date = datetime.fromisoformat(valeur.replace("Z", "+00:00"))
        if date.tzinfo is None:
            raise ValueError("La date GBFS doit contenir un fuseau horaire.")
    else:
        raise ValueError("Date de mise à jour GBFS absente ou invalide.")
    return date.astimezone(ZoneInfo(fuseau)).strftime("%d/%m/%Y à %H:%M:%S %Z")


def nombre(valeur: object) -> int | None:
    """Garde None pour une valeur absente : absence ne signifie pas zéro."""
    if valeur is None:
        return None
    if type(valeur) is not int or valeur < 0:
        raise ValueError("Un nombre de vélos ou de places est invalide.")
    return valeur

def indexer(lignes: list) -> dict:
    """Associe chaque identifiant à son enregistrement et refuse les doublons."""
    resultat = {}
    if not isinstance(lignes, list):
        raise ValueError("La liste des stations est invalide.")
    for ligne in lignes:
        identifiant = ligne["station_id"]
        if not isinstance(identifiant, str) or not identifiant:
            raise ValueError("Identifiant de station invalide.")
        if identifiant in resultat:
            raise ValueError(f"Station en double : {identifiant}")
        resultat[identifiant] = ligne
    return resultat


def charger_reseau(config: dict, avec_etats: bool = True) -> dict:
    """Relie le catalogue et les disponibilités par station_id, jamais par position."""
    flux = decouvrir_flux(telecharger_json(config["network"]["gbfs_url"]))
    for obligatoire in ("system_information", "station_information"):
        if obligatoire not in flux:
            raise ValueError(f"Flux requis absent : {obligatoire}")
    systeme = telecharger_json(flux["system_information"])["data"]
    infos = telecharger_json(flux["station_information"])["data"]["stations"]
    catalogue = indexer(infos)
    etats = {}
    date = ""
    if avec_etats:
        if "station_status" not in flux:
            raise ValueError("Ce réseau ne publie pas station_status.")
        document = telecharger_json(flux["station_status"])
        date = convertir_date(document["last_updated"], systeme["timezone"])
        etats = indexer(document["data"]["stations"])
        inconnus = set(etats) - set(catalogue)
        if inconnus:
            logging.warning("%s états sans station dans le catalogue : ignorés.", len(inconnus))
    stations = []
    for identifiant, info in catalogue.items():
        etat = etats.get(identifiant, {})
        drapeaux = [etat.get(cle) for cle in ("is_installed", "is_renting", "is_returning")]
        for valeur in drapeaux:
            if valeur is not None and not (
                type(valeur) is bool or (type(valeur) is int and valeur in (0, 1))
            ):raise ValueError(f"Indicateur de service invalide : station {identifiant}")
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
                    etat.get("num_vehicles_available", etat.get("num_bikes_available"))
                ),
                "places": nombre(etat.get("num_docks_available")),
            }
        )
    if avec_etats:
        manquantes = sum(
            s["en_service"] is None or s["velos"] is None or s["places"] is None for s in stations
        )
        if manquantes:
            logging.warning(
                "%s stations ont des disponibilités incomplètes ou inconnues.", manquantes
            )
    return {"nom": texte(systeme["name"]), "date": date, "stations": stations}


def afficher_nombre(valeur: object) -> str:
    """Affiche explicitement une donnée manquante."""
    return "inconnu" if valeur is None else str(valeur)


def classer_alertes(stations: list[dict], low_bikes: int, low_docks: int) -> dict:
    """Une station hors service n'apparaît pas dans les alertes de disponibilité."""
    groupes = {"Hors service": [], "Vide ou presque vide": [], "Pleine ou presque pleine": []}
    for station in stations:
        if station["en_service"] is False:
            groupes["Hors service"].append(station)
            continue
        if station["en_service"] is None:
            continue
        if station["velos"] is not None and station["velos"] <= low_bikes:
            groupes["Vide ou presque vide"].append(station)
        if station["places"] is not None and station["places"] <= low_docks:
            groupes["Pleine ou presque pleine"].append(station)
    return groupes


def afficher_alertes(reseau: dict, low_bikes: int, low_docks: int) -> None:
    """Affiche les alertes regroupées par type."""
    print(f"{reseau['nom']} — alertes du {reseau['date']}")
    print(f"Seuil vélos : {low_bikes} | seuil places : {low_docks}")
    groupes = classer_alertes(reseau["stations"], low_bikes, low_docks)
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
    parser = argparse.ArgumentParser(description="Alertes du réseau en temps réel.")
    parser.add_argument("--config", type=Path, default=CONFIG)
    parser.add_argument("--low-bikes", type=entier_positif)
    parser.add_argument("--low-docks", type=entier_positif)
    args = parser.parse_args()
    config = lire_config(args.config)
    seuils = config.get("alerts", {})
    low_bikes = args.low_bikes if args.low_bikes is not None else seuils.get("low_bikes", 2)
    low_docks = args.low_docks if args.low_docks is not None else seuils.get("low_docks", 2)
    afficher_alertes(charger_reseau(config), low_bikes, low_docks)


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s : %(message)s")
    try:
        main()
    except (OSError, ValueError, yaml.YAMLError, ZoneInfoNotFoundError) as erreur:
        logging.error("%s", erreur)
        raise SystemExit(1) from None
    except (KeyError, TypeError, AttributeError, IndexError, OverflowError) as erreur:
        logging.error("Données GBFS incomplètes ou mal formées : %s", erreur)
        raise SystemExit(1) from None
    except KeyboardInterrupt:
        raise SystemExit(130) from None
if __name__ == "__main__":
    main()