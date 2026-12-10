# Vélo — Outil de suivi du réseau V'Lille

**Projet de Langage Interprété — 1re année du cycle ingénieur ISEN Lille**  
**Année universitaire : 2026–2027**  
**Enseignant : Abderrahmane Kasmi**

## 1. Présentation du projet

Vélo est une application en ligne de commande développée en Python. Elle exploite les données ouvertes du réseau de vélos en libre-service V'Lille, publiées par Ilévia au format GBFS (*General Bikeshare Feed Specification*).

L'application permet de consulter les informations du réseau, de suivre les stations, de gérer des favoris, de détecter les stations nécessitant une attention particulière et de constituer un historique des données afin de réaliser des analyses.

Les données sont récupérées à partir du catalogue GBFS de V'Lille :

https://media.ilevia.fr/opendata/gbfs.json

## 2. Fonctionnalités du projet

L'application propose les commandes suivantes :

| Commande | Description |
|---|---|
| `velo init` | Initialise l'application et crée sa configuration. |
| `velo refresh` | Actualise les données statiques du réseau. |
| `velo status` | Consulte l'état général du réseau. |
| `velo station` | Recherche et liste les stations. |
| `velo favorites` | Gère les stations favorites. |
| `velo alerts` | Détecte les stations présentant des situations particulières. |
| `velo dashboard` | Affiche un tableau de bord actualisé périodiquement. |
| `velo collect` | Enregistre des relevés du réseau. |
| `velo history` | Consulte les données collectées et les périodes d'enregistrement. |
| `velo query` | Effectue des analyses sur l'historique. |

La présence d'une commande dans cette liste signifie qu'elle est intégrée à l'interface CLI ; son niveau de validation est précisé dans la section 8.

## 3. Installation

### Prérequis

- Python 3.13 ou supérieur.
- [uv](https://docs.astral.sh/uv/), pour gérer l'environnement et les dépendances.
- Une connexion Internet pour récupérer les données GBFS.

### Récupération du projet

```bash
git clone <URL_DU_DEPOT>
cd Projet_Velo
```

### Installation des dépendances

```bash
uv sync
```

Cette commande installe les dépendances du projet et les outils de développement.

### Initialisation

```bash
uv run velo init
```

L'initialisation crée le fichier de configuration, prépare le dossier de données et tente de récupérer les trois flux statiques GBFS.

Si une configuration existe déjà, l'option `--force` permet de la remplacer :

```bash
uv run velo init --force
```

## 4. Utilisation des commandes

Les commandes peuvent être exécutées avec `uv run velo`.

### Initialisation et actualisation

```bash
uv run velo init
uv run velo refresh
```

- `init` prépare l'application.
- `refresh` récupère les informations statiques du réseau : `system_information`, `station_information` et `vehicle_types`.

### Consultation du réseau

```bash
uv run velo status
```

Cette commande est destinée à afficher un résumé de l'état du réseau.

### Consultation des stations

```bash
uv run velo station list
uv run velo station search gare
```

La recherche permet de retrouver des stations à partir de leur nom.

### Gestion des favoris

```bash
uv run velo favorites list
uv run velo favorites add 42
uv run velo favorites remove 42
```

Les stations sont identifiées par leur `station_id`.

### Alertes

```bash
uv run velo alerts
uv run velo alerts --low-bikes 5 --low-docks 5
```

Les seuils permettent de personnaliser la détection des stations presque vides ou presque pleines.

### Tableau de bord

```bash
uv run velo dashboard
```

L'objectif de cette commande est de présenter les informations du réseau et de les actualiser périodiquement.

### Collecte des données

```bash
uv run velo collect --once
uv run velo collect --interval 120
uv run velo collect --duration 3h
```

- `--once` effectue un seul relevé.
- `--interval` définit l'intervalle entre deux relevés.
- `--duration` permet de limiter la durée de collecte.

La collecte continue peut être interrompue avec `Ctrl+C`.

### Consultation de l'historique

```bash
uv run velo history
```

Cette commande permet de consulter les relevés enregistrés.

### Analyse des données

```bash
uv run velo query --metric avg_bikes
uv run velo query --metric empty_rate --days weekdays
```

Les requêtes permettent notamment d'étudier le nombre moyen de vélos disponibles et la fréquence à laquelle une station est vide.

## 5. Organisation des données

Les informations sont réparties entre les fichiers de configuration et les données enregistrées.

Le fichier de configuration du projet est situé dans :

```text
data/config.yaml
```

Le dossier de données est déterminé par la configuration et par le système d'exploitation.

Sous Windows, le répertoire utilisé est basé sur `%LOCALAPPDATA%\velo`. Sous Linux, il est basé sur `~/.local/share/velo`.

Les données du réseau V'Lille sont organisées dans un sous-dossier `vlille`, qui contient notamment :

```text
vlille/
├── system_information.json
├── station_information.json
└── vehicle_types.json
```

Les relevés historiques sont enregistrés dans des fichiers CSV.

## 6. Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python 3.13+ | Langage de programmation |
| uv | Gestion du projet et des dépendances |
| argparse | Gestion des commandes et arguments CLI |
| PyYAML | Lecture et écriture de la configuration YAML |
| Requests | Requêtes HTTP |
| pytest | Tests automatisés |
| Ruff | Vérification de la qualité du code |
| pathlib | Gestion des chemins et fichiers |

## 7. Tests et vérifications

Les tests automatisés sont réalisés avec pytest :

```bash
uv run pytest -v
```

La vérification du code avec Ruff peut être lancée avec :

```bash
uv run ruff check src/velo tests
```

La vérification syntaxique des fichiers Python peut également être réalisée avec :

```bash
uv run python -m compileall -q src/velo
```

Des tests unitaires ont déjà été exécutés sur plusieurs parties du projet :

- Tests de l'historique : **4 tests réussis**.
- Tests des requêtes historiques : **15 tests réussis**.
- Vérification Ruff : plusieurs modules corrigés et vérifiés individuellement.
- Test de collecte : **267 stations récupérées et un relevé enregistré**.

Ces résultats correspondent aux vérifications déjà réalisées pendant le développement. Ils ne signifient pas que l'ensemble du projet est entièrement validé.

## 8. État d'avancement du projet

Cette section présente l'état réel du développement à la date de rédaction.

### Fonctionnalités déjà testées avec succès

- Récupération de données lors d'une collecte réelle.
- Enregistrement d'un relevé contenant 267 stations.
- Tests unitaires de l'historique : 4 tests réussis.
- Tests unitaires des requêtes historiques : 15 tests réussis.
- Vérification individuelle de plusieurs modules avec Ruff.
- Vérification de la syntaxe de certains fichiers Python.
- Lecture de la configuration et récupération de certains paramètres, notamment l'intervalle d'actualisation.

### Fonctionnalités développées, mais dont la validation complète reste à effectuer

- `velo init` : création de la configuration et téléchargement des flux statiques.
- `velo refresh` : actualisation des fichiers GBFS.
- `velo status` : consultation de l'état du réseau.
- `velo station` : recherche et affichage des stations.
- `velo favorites` : gestion des stations favorites.
- `velo alerts` : détection des stations nécessitant une alerte.
- `velo dashboard` : affichage du tableau de bord.
- `velo collect` : collecte périodique des données.
- `velo history` : consultation des périodes de collecte.
- `velo query` : analyse des données historiques.

### Points restant à corriger ou à vérifier

**1. Cohérence entre le programme principal et les commandes**

Les appels de `main.py` à `init_command` et `refresh_command` doivent respecter les signatures réelles de ces fonctions.

Les appels attendus avec les implémentations actuellement examinées sont :

```python
init_command(force=args.force)
refresh_command()
```

**2. Tableau de bord**

Le fonctionnement complet du tableau de bord reste à valider : actualisation automatique, affichage des statistiques, favoris, alertes et gestion des erreurs réseau.

**3. Tests globaux**

La suite complète de tests pytest doit être exécutée et ses résultats analysés. La vérification Ruff de l'ensemble du projet doit également être terminée.

**4. Conformité du stockage**

Le format CSV doit être vérifié par rapport au cahier des charges, notamment les colonnes obligatoires, les dates ISO 8601, les interruptions de collecte et la gestion des relevés en double.

**5. Gestion des erreurs**

Les commandes doivent être testées avec une configuration invalide, une connexion indisponible, un identifiant de station inconnu et des données incorrectes.

**6. Conformité fonctionnelle**

Chaque commande obligatoire doit être testée dans des conditions réelles afin de confirmer que son comportement correspond au cahier des charges.

## 9. Conclusion

Le projet Vélo met en œuvre une application Python en ligne de commande destinée à exploiter les données ouvertes du réseau V'Lille.

Le développement couvre la récupération des données GBFS, leur stockage, la collecte de relevés et l'analyse de l'historique.

Plusieurs modules ont déjà fait l'objet de tests unitaires et de vérifications individuelles. Des validations complémentaires restent nécessaires pour confirmer le bon fonctionnement de toutes les commandes et la conformité complète au cahier des charges.

MARIAMA BA 
DIAKITE FATIMATH
AKOA ORLANE
OUATTARA DAVID