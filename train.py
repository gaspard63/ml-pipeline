"""
train.py
--------
Étape "TRAIN" de la pipeline CI/CD.

Rôle :
    - charger le dataset Iris (fourni par scikit-learn) ;
    - séparer les données en train / test ;
    - entraîner un modèle de classification (RandomForest) ;
    - sauvegarder le modèle entraîné dans model.joblib.

Ce script est volontairement autonome : il peut être exécuté seul
(`python train.py`) ou appelé comme une étape par run_pipeline.py.
"""

from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import joblib


def train_model():
    # 1. Chargement du dataset Iris
    iris = load_iris()
    X, y = iris.data, iris.target

    # 2. Préparation des données : split train/test
    #    random_state fixé pour la reproductibilité (important en MLOps)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # 3. Entraînement du modèle
    #    RandomForest choisi car robuste et rapide, aucun tuning nécessaire
    #    pour ce mini TP.
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # 4. Sauvegarde du modèle entraîné
    joblib.dump(model, "model.joblib")

    # 5. On sauvegarde aussi le split de test, pour que evaluate.py
    #    utilise exactement les mêmes données de test (cohérence de la pipeline).
    joblib.dump((X_test, y_test), "test_data.joblib")

    print("[TRAIN] Modèle entraîné et sauvegardé dans model.joblib")
    return model


if __name__ == "__main__":
    train_model()
