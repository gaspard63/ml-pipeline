"""
run_pipeline.py
----------------
Ce script joue le rôle d'un moteur CI/CD simplifié (comme le fait
GitHub Actions / GitLab CI en interne, mais en beaucoup plus simple).

Il :
    1. lit le fichier pipeline.yml ;
    2. exécute les étapes dans l'ordre décrit dans le YAML ;
    3. affiche les résultats dans le terminal ;
    4. interrompt la pipeline dès qu'une étape échoue ;
    5. écrit un fichier de logs et conserve un historique des scores ;
    6. simule une notification finale.

Logique clé pour l'oral :
    Le YAML (pipeline.yml) ne fait que DÉCRIRE les étapes (déclaratif).
    C'est CE script (run_pipeline.py) qui contient la logique
    d'exécution (impératif). C'est exactement la séparation qu'on
    retrouve dans GitHub Actions : le fichier .yml décrit le "quoi",
    le moteur GitHub Actions gère le "comment".
"""

import subprocess
import sys
import shutil
import os
import json
from datetime import datetime

import yaml  # PyYAML

import train
import evaluate
import test_pipeline

LOG_FILE = "logs/pipeline.log"
HISTORY_FILE = "logs/history.json"


def log(message):
    """Écrit un message à la fois dans le terminal et dans le fichier de logs."""
    try:
        print(message)
    except UnicodeEncodeError:
        # Certaines consoles Windows (cp1252) ne savent pas afficher les emojis.
        # On retombe alors sur une version sans caractères spéciaux.
        print(message.encode("ascii", "ignore").decode("ascii"))
    os.makedirs("logs", exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # encoding="utf-8" est indispensable : sur Windows, l'encodage par défaut
    # (cp1252) ne sait pas écrire les emojis utilisés dans les messages.
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {message}\n")


def save_history(accuracy, status):
    """Conserve un historique des performances obtenues au fil des exécutions."""
    os.makedirs("logs", exist_ok=True)
    history = []
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            history = json.load(f)

    history.append({
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "accuracy": accuracy,
        "status": status,
    })

    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)


def notify(status, accuracy):
    """Simule l'envoi d'une notification (ex : Slack, email...) en fin de pipeline."""
    if status == "SUCCESS":
        log(f"[NOTIFY] ✅ Pipeline réussie — modèle déployé (accuracy={accuracy:.2f})")
    else:
        log(f"[NOTIFY] ❌ Pipeline échouée — modèle non déployé")


def run_pipeline(config_path="pipeline.yml"):
    # 1. Lecture du fichier YAML décrivant la pipeline
    with open(config_path, "r") as f:
        config = yaml.safe_load(f)

    threshold = config.get("threshold", 0.90)
    steps = [step["name"] for step in config["steps"]]

    log(f"[PIPELINE] Démarrage — trigger={config.get('trigger')} — étapes={steps}")

    accuracy = None

    try:
        # --- INSTALL ---
        # Dans un vrai pipeline, on appellerait vraiment `pip install -r requirements.txt`.
        # Ici, comme on tourne déjà dans l'environnement du projet, on simule
        # cette étape pour rester rapide (elle reste bien présente dans le YAML).
        try:
            subprocess.run(
                [sys.executable, "-m", "pip", "install", "-q", "-r", "requirements.txt"],
                check=True,
                capture_output=True,
            )
        except subprocess.CalledProcessError:
            # Sur certains environnements (ex: venv déjà configuré), pip peut
            # refuser d'installer si les paquets sont déjà présents système.
            # On vérifie alors simplement que les imports nécessaires fonctionnent.
            import importlib
            for pkg in ("sklearn", "joblib", "yaml"):
                importlib.import_module(pkg)
        log("[INSTALL] OK")

        # --- TEST (bonus) ---
        test_pipeline.run_tests()
        log("[TEST] OK")

        # --- TRAIN ---
        train.train_model()
        log("[TRAIN] OK")

        # --- EVALUATE ---
        accuracy = evaluate.evaluate_model()
        log(f"[EVALUATE] Accuracy = {accuracy:.2f}")

        # --- VALIDATE ---
        if accuracy >= threshold:
            log(f"[VALIDATE] OK (accuracy {accuracy:.2f} >= seuil {threshold})")
        else:
            raise ValueError(
                f"Score insuffisant : {accuracy:.2f} < seuil requis {threshold}"
            )

        # --- DEPLOY ---
        os.makedirs("production", exist_ok=True)
        shutil.copy("model.joblib", os.path.join("production", "model.joblib"))
        log("[DEPLOY] Modèle copié dans production/")

        # --- Fin : succès ---
        log("[PIPELINE] SUCCESS")
        save_history(accuracy, "SUCCESS")
        notify("SUCCESS", accuracy)

    except Exception as e:
        # Toute erreur dans une étape interrompt immédiatement la pipeline,
        # exactement comme le ferait un vrai outil CI/CD.
        log(f"[ERROR] {e}")
        log("[PIPELINE] FAILURE")
        save_history(accuracy if accuracy is not None else 0.0, "FAILURE")
        notify("FAILURE", accuracy if accuracy is not None else 0.0)
        sys.exit(1)


if __name__ == "__main__":
    run_pipeline()
