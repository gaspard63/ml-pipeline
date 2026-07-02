# ml-pipeline — Pipeline CI/CD appliquée au Machine Learning

Mini TP du module **MLOps** — École Hexagone.
Ce projet reproduit localement le comportement d'une pipeline CI/CD (à la GitHub
Actions / GitLab CI / Jenkins) appliquée à un cycle de vie Machine Learning
complet : entraînement, évaluation, validation et déploiement d'un modèle de
classification sur le dataset **Iris**.

## Objectif

Comprendre la logique générale d'une pipeline CI/CD — sans dépendre d'un outil
externe — en codant soi-même :
- un fichier **déclaratif** (`pipeline.yml`) décrivant les étapes ;
- un **moteur d'exécution** (`run_pipeline.py`) qui lit ce YAML et exécute
  réellement chaque étape, dans l'ordre, en s'arrêtant dès qu'une étape échoue.

```
Code → Trigger → Pipeline → Train → Evaluate → Validate → Deploy
```

## Structure du projet

```
ml-pipeline/
├── train.py            # Entraîne un RandomForest sur Iris, sauvegarde model.joblib
├── evaluate.py          # Évalue le modèle, génère reports/rapport.txt et score.txt
├── test_pipeline.py     # Tests automatiques (sanity checks) sur le dataset
├── run_pipeline.py       # Moteur CI/CD : lit pipeline.yml et orchestre les étapes
├── pipeline.yml           # Description déclarative des étapes de la pipeline
├── requirements.txt       # Dépendances Python du projet
├── reports/                # Rapport d'évaluation généré à chaque exécution
├── production/             # Modèle déployé (copié si validation réussie)
├── logs/                    # Logs d'exécution + historique des accuracy (JSON)
└── EXPLICATIONS_ORAL.md      # Notes détaillées pour la présentation orale
```

> `model.joblib`, `test_data.joblib`, `logs/` et le contenu de `reports/` et
> `production/` sont générés automatiquement par la pipeline et ne sont donc
> pas versionnés (voir `.gitignore`).

## Installation

```bash
git clone https://github.com/<ton-pseudo>/ml-pipeline.git
cd ml-pipeline
python -m venv venv
# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt
```

## Exécution

```bash
python run_pipeline.py
```

Sortie attendue :

```
[PIPELINE] Démarrage — trigger=manual — étapes=[...]
[INSTALL] OK
[TEST] OK
[TRAIN] OK
[EVALUATE] Accuracy = 1.00
[VALIDATE] OK (accuracy 1.00 >= seuil 0.9)
[DEPLOY] Modèle copié dans production/
[PIPELINE] SUCCESS
[NOTIFY] ✅ Pipeline réussie — modèle déployé (accuracy=1.00)
```

Si l'accuracy est inférieure au seuil de validation (`0.90`, défini dans
`pipeline.yml`), la pipeline s'arrête avant l'étape `DEPLOY` et se termine en
`FAILURE`.

## Étapes de la pipeline

| Étape | Rôle |
|---|---|
| INSTALL | Installe les dépendances (`requirements.txt`) |
| TEST | Vérifie l'intégrité du dataset avant tout entraînement |
| TRAIN | Entraîne un `RandomForestClassifier` sur Iris et sauvegarde `model.joblib` |
| EVALUATE | Calcule l'accuracy sur le jeu de test et génère un rapport |
| VALIDATE | Compare l'accuracy au seuil requis (0.90) |
| DEPLOY | Copie le modèle validé dans `production/` |
| NOTIFY | Simule une notification de fin de pipeline |

## Documentation

Le fichier [`EXPLICATIONS_ORAL.md`](./EXPLICATIONS_ORAL.md) détaille le
fonctionnement de chaque script, la logique déclaratif/impératif entre
`pipeline.yml` et `run_pipeline.py`, ainsi que les réponses aux questions du
TP (différence CI/CD, rôle d'un trigger, intérêt du YAML, etc.).

## Auteur

Projet réalisé dans le cadre du module MLOps — École Hexagone.
