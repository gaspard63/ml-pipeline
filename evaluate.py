"""
evaluate.py
-----------
Étape "EVALUATE" de la pipeline CI/CD.

Rôle :
    - charger le modèle entraîné (model.joblib) ;
    - charger le jeu de test sauvegardé par train.py ;
    - calculer l'accuracy ;
    - générer un rapport texte dans reports/ ;
    - retourner (via un fichier reports/score.txt) le score obtenu,
      pour que run_pipeline.py puisse l'utiliser lors de l'étape VALIDATE.
"""

from sklearn.metrics import accuracy_score
from datetime import datetime
import joblib
import os


def evaluate_model():
    # 1. Chargement du modèle et des données de test
    model = joblib.load("model.joblib")
    X_test, y_test = joblib.load("test_data.joblib")

    # 2. Calcul des performances
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(f"[EVALUATE] Accuracy = {accuracy:.2f}")

    # 3. Génération du rapport dans reports/
    os.makedirs("reports", exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    report_path = os.path.join("reports", "rapport.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(f"Rapport d'évaluation - {timestamp}\n")
        f.write(f"Accuracy = {accuracy:.2f}\n")

    # 4. On écrit aussi le score seul dans un fichier dédié,
    #    pour que run_pipeline.py le relise facilement à l'étape VALIDATE.
    score_path = os.path.join("reports", "score.txt")
    with open(score_path, "w", encoding="utf-8") as f:
        f.write(str(accuracy))

    return accuracy


if __name__ == "__main__":
    evaluate_model()
