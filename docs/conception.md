# Conception : API de tarification automobile

## Objectif

Mettre en production le modèle de prime développé en Data Science (TD 2, « Industrialisation
IA ») : une API qui reçoit un contrat en JSON et renvoie la fréquence, le montant et la prime.

Le travail est réalisé seul. Il est noté sur la qualité du code, l'usage de Git et GitHub, le
fonctionnement de l'application et la capacité à expliquer chaque choix.

**À éviter :** du code que son auteur ne sait pas expliquer, une architecture plus lourde que le
besoin, un historique Git reconstitué après coup.

**Hors périmètre :** améliorer le modèle, réentraîner via l'API, authentification, base de
données, interface graphique.

## Contrat d'API (imposé)

| Route | Méthode | Réponse |
|---|---|---|
| `/health` | GET | `{"status": "ok"}` |
| `/predict_frequency` | POST | `{"frequency": 0.12}` |
| `/predict_amount` | POST | `{"amount": 1500.0}` |
| `/predict` | POST | `{"frequency": 0.12, "amount": 1500.0, "premium": 180.0}` |

- Les champs d'entrée sont les colonnes du jeu de données, sans les deux cibles.
- `sex_conducteur2` et `anciennete_vehicule` peuvent valoir `null`.
- Les prédictions sont des nombres JSON positifs ou nuls, identiques pour une même entrée.
- `premium = frequency × amount`.
- Une entrée invalide renvoie une erreur 4xx, jamais 500.
- La documentation est disponible sur `/docs` et `/openapi.json`.

## Approches envisagées

### Où placer le traitement des données

| Approche | Avantage | Inconvénient |
|---|---|---|
| **A. Dans le pipeline scikit-learn** (retenue) | Le même code sert à l'entraînement et à la prédiction | Le pickle dépend du module Python du projet |
| B. Fonction appelée avant le pipeline | Pickle plus simple | On peut oublier l'appel ou diverger |
| C. Réécriture pour un seul contrat, sans pandas | Plus rapide | Deux versions du même traitement à maintenir |

A évite qu'une donnée soit traitée différemment en production et à l'entraînement.

### Framework de l'API

**FastAPI** (retenu) fournit la validation et la documentation OpenAPI. Flask demanderait des
extensions pour les deux. Django est trop lourd pour quatre routes.

## Modèle à industrialiser

Celui de la partie 13 du notebook `projet_tarification_angle4b.ipynb` :

- **Fréquence :** régression logistique (`C = 0,01`), 23 variables.
- **Montant :** GLM Gamma (`alpha = 0,3`), entraîné sur les contrats sinistrés.
- **Préparation :** `preparer` puis `ajouter_variables`, imputation par la médiane avec
  indicatrice, normalisation, modalités de moins de 1 % regroupées.
- Les variables de sexe sont exigées par le contrat d'API mais **non utilisées** par le modèle
  (interdites en tarification dans l'UE).

La liste des 23 variables est calculée par le notebook (partie 12). Elle sera réobtenue par
exécution puis écrite en dur dans `config.py` : l'énumération en texte de la partie 12.6 compte
14 variables retirées au lieu des 13 annoncées.

**Critère de reproduction :** en validation croisée sur les mêmes plis, log loss ≈ 0,21346 et
AUC ≈ 0,657.

## Structure du dépôt

```
tarification-auto-api/
  src/tarification/
    config.py        listes de variables et hyperparamètres
    features.py      traitement des données
    train.py         entraîne et enregistre les deux modèles
    predict.py       charge les modèles, prédit pour un contrat
    api/             routes (main.py) et schémas d'entrée (schemas.py)
  models/            frequency.pkl, severity.pkl
  tests/             unitaires, modèles, API
  notebooks/         notebook de développement
  data/              CSV, non versionnés
  docs/              conception, veille déploiement
  Dockerfile
  .github/workflows/ci.yml
  pyproject.toml, uv.lock, README.md
```

## Validation des entrées

- Types stricts : `"29"` est refusé là où un entier est attendu.
- Tous les champs sont obligatoires, y compris les identifiants présents dans l'exemple du sujet.
- Les champs en trop (par exemple `index`) sont ignorés.
- Listes fermées pour les catégories connues (formule, usage, carburant, etc.). Marque, modèle et
  code postal sont libres : une valeur inconnue reste tarifable.
- Pas de valeur négative. `din_vehicule` et `duree_contrat` strictement positifs, pour éviter les
  divisions par zéro.
- `prix_vehicule`, `poids_vehicule` et `cylindre_vehicule` acceptent 0, qui code une valeur
  manquante dans les données.
- `NaN` et `Infinity` sont refusés, et le message d'erreur ne les recopie pas (sinon sa
  conversion en JSON provoque une erreur 500).
- **Toutes les lignes de `train.csv` et `test.csv` doivent passer la validation.**

## Défauts connus à corriger

Observés en exécutant le traitement du notebook sur un seul contrat :

- `anciennete_vehicule: null` provoque une `TypeError` (colonne de type objet).
- `din_vehicule: 0` produit deux valeurs infinies.

## Tests

| Niveau | Vérifie |
|---|---|
| Unitaire | Chaque règle de traitement, sur un contrat à la fois |
| Modèles | Prédictions positives, stables, identiques seules ou en lot |
| API | Les quatre routes, le contrat, les entrées invalides |
| Conteneur | L'image démarre, `/health` et `/predict` répondent |

Les tests de la CI n'ont pas besoin des CSV. Les tests qui les utilisent sont ignorés s'ils sont
absents. Les tests sont écrits avant le code qu'ils vérifient.

## Intégration et déploiement

- **CI (GitHub Actions) :** installation avec `uv`, `ruff` (style et format), `pytest` avec
  couverture, construction de l'image et test du conteneur.
- **CD :** publication de l'image sur GitHub Container Registry à chaque fusion dans `main`.
- **Hébergement :** choisi après la veille demandée par le sujet (`docs/veille_deploiement.md`).
  La création du compte chez l'hébergeur reste à la charge de l'auteur.

## Organisation Git

Dépôt privé. Une branche et une pull request par étape, relues et fusionnées par l'auteur.
Messages de commit au format `type: description`.

1. Mise en place du projet
2. Traitement des données et entraînement
3. API et tests
4. Docker et CI
5. Veille, déploiement et README
