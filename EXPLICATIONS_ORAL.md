# Explications du projet — préparation à l'oral

## 1. Vue d'ensemble : ce que fait le projet

Le projet reproduit **localement** ce que ferait un outil CI/CD (GitHub Actions,
GitLab CI, Jenkins...) pour un projet de Machine Learning : à partir du dataset
Iris, on entraîne un modèle, on l'évalue, on vérifie qu'il est assez bon, et si
oui on le "déploie".

Le schéma à garder en tête (celui de l'énoncé) :

```
Code → Trigger → Pipeline → Train → Evaluate → Validate → Deploy
```

## 2. Comment fonctionnent les fichiers, et pourquoi il y en a plusieurs

C'est le point le plus important à savoir expliquer à l'oral : **la séparation
entre déclaratif et impératif**.

- **`pipeline.yml`** est **déclaratif** : il décrit *quoi* faire (la liste des
  étapes, leur ordre, le seuil de validation) mais ne contient aucun code
  exécutable. C'est exactement ce que sont les fichiers `.github/workflows/*.yml`
  sur GitHub Actions ou `.gitlab-ci.yml` sur GitLab.
- **`run_pipeline.py`** est le **moteur d'exécution** (impératif) : il lit le
  YAML et exécute réellement chaque étape, gère les erreurs, écrit les logs.
  C'est le rôle que joue GitHub Actions ou Jenkins en interne — sauf qu'ici on
  l'a codé nous-mêmes pour comprendre la mécanique.
- **`train.py`** et **`evaluate.py`** sont des scripts "métier" indépendants,
  réutilisables : on peut les lancer seuls (`python train.py`) ou les faire
  orchestrer par la pipeline. C'est une bonne pratique : la logique ML est
  découplée de l'orchestration.
- **`test_pipeline.py`** : tests automatiques rapides (bonus), exécutés avant
  l'entraînement pour éviter de lancer un entraînement inutile si l'environnement
  est cassé.

## 3. Déroulé détaillé des étapes exécutées par `run_pipeline.py`

1. **INSTALL** : installe les dépendances (`requirements.txt`). Dans un vrai
   pipeline distant, cette étape crée un environnement propre à chaque exécution.
2. **TEST** : vérifie que le dataset Iris est cohérent (150 échantillons,
   4 features, 3 classes).
3. **TRAIN** (`train.py`) : charge Iris, split train/test (80/20,
   `random_state=42` pour la reproductibilité), entraîne un `RandomForestClassifier`,
   sauvegarde `model.joblib`.
4. **EVALUATE** (`evaluate.py`) : recharge le modèle et le jeu de test, calcule
   l'accuracy, écrit un rapport dans `reports/rapport.txt` et le score brut dans
   `reports/score.txt`.
5. **VALIDATE** : compare le score au seuil (`0.90`, défini dans `pipeline.yml`).
   Si le score est inférieur, une exception est levée → la pipeline s'arrête
   immédiatement (comme un vrai pipeline CI/CD qui bloque un déploiement si les
   tests échouent).
6. **DEPLOY** : si validé, le fichier `model.joblib` est copié dans `production/`.
   Cette copie simule une mise en production (dans la vraie vie, ce serait plutôt
   un push vers un registre de modèles, un serveur d'inférence, etc.).
7. **NOTIFY** (bonus) : affiche/loggue un message de succès ou d'échec, simulant
   une notification Slack/email.

En parallèle, deux mécanismes bonus tournent :
- **`logs/pipeline.log`** : trace horodatée de toutes les étapes.
- **`logs/history.json`** : historique cumulé des accuracy obtenues à chaque
  exécution (utile pour suivre la dérive/l'amélioration du modèle dans le temps).

## 4. Exemple de sortie obtenue en exécutant `python run_pipeline.py`

```
[PIPELINE] Démarrage — trigger=manual — étapes=[...]
[INSTALL] OK
[TEST] Tous les tests sont passés avec succès
[TEST] OK
[TRAIN] Modèle entraîné et sauvegardé dans model.joblib
[TRAIN] OK
[EVALUATE] Accuracy = 1.00
[VALIDATE] OK (accuracy 1.00 >= seuil 0.9)
[DEPLOY] Modèle copié dans production/
[PIPELINE] SUCCESS
[NOTIFY] ✅ Pipeline réussie — modèle déployé (accuracy=1.00)
```

(L'accuracy peut varier légèrement selon le split, mais reste très élevée car
Iris est un dataset facile.)

## 5. Réponses aux questions de l'énoncé

**1. Quelle différence faites-vous entre CI et CD ?**
La **CI (intégration continue)** consiste à valider automatiquement chaque
modification du code : installer les dépendances, lancer les tests,
entraîner/évaluer le modèle, dès qu'un changement est proposé. Elle répond à
la question *"est-ce que ce que je viens de faire fonctionne ?"*. La **CD
(déploiement continu)** prend le relais une fois que la CI a validé le résultat :
elle automatise la mise à disposition de l'artefact (ici, le modèle) dans un
environnement de production, sans intervention manuelle. Dans notre projet, les
étapes TRAIN/EVALUATE/TEST relèvent de la CI, et l'étape DEPLOY relève de la CD.

**2. Quel est le rôle d'un trigger ?**
Un trigger est l'événement qui déclenche automatiquement l'exécution de la
pipeline (un `git push`, une pull request, un planning cron, ou ici un
déclenchement manuel). Il évite d'avoir à lancer les étapes à la main : dès que
la condition définie survient, le pipeline se met en route tout seul.

**3. Pourquoi utiliser un fichier YAML pour décrire une pipeline ?**
Le YAML est lisible par un humain, facile à versionner dans Git aux côtés du
code, et il sépare clairement la **description** des étapes (le "quoi") de leur
**implémentation** (le "comment", géré par le moteur CI/CD). Cela rend la
pipeline portable : le même type de fichier peut être compris par différents
outils, et on peut modifier l'enchaînement des étapes sans toucher au code.

**4. Quels avantages apporte l'automatisation dans un projet ML ?**
Elle garantit la **reproductibilité** (mêmes étapes exécutées de la même façon
à chaque fois), réduit les erreurs humaines, fait gagner du temps, et surtout
permet de détecter rapidement une régression de performance avant qu'un modèle
défaillant n'arrive en production. Elle facilite aussi le travail en équipe :
tout le monde suit le même processus.

**5. Pourquoi est-il risqué de déployer un modèle sans étape de validation ?**
Sans validation, on pourrait mettre en production un modèle dont les
performances sont insuffisantes, biaisées, ou qui a régressé par rapport à la
version précédente — avec un impact direct sur les utilisateurs ou les
décisions prises à partir de ses prédictions. L'étape de validation agit comme
un garde-fou automatique : elle empêche un déploiement si un critère objectif
(ici, l'accuracy ≥ 0.90) n'est pas respecté.

## 6. Points clés à retenir pour l'oral (en une phrase par idée)

- Une pipeline CI/CD automatise le trajet **code → modèle validé → production**.
- Le YAML décrit *quoi* faire, le moteur (`run_pipeline.py`) décrit *comment*.
- Chaque étape est indépendante et peut échouer : la pipeline s'arrête net dès
  qu'une étape échoue (`VALIDATE` en est le meilleur exemple).
- Le seuil de validation (0.90) est **objectif et automatique** : il enlève la
  décision humaine subjective du chemin critique du déploiement.
- Les logs et l'historique (`logs/`) permettent la **traçabilité**, essentielle
  en MLOps pour auditer pourquoi un modèle a (ou n'a pas) été déployé.
