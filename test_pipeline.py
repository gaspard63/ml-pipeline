"""
test_pipeline.py
-----------------
Étape "TEST" (travail complémentaire).

Ce sont des tests très simples ("sanity checks") exécutés AVANT
l'entraînement, pour vérifier que l'environnement et les données
sont cohérents. Dans un vrai pipeline CI/CD, cette étape empêcherait
un entraînement inutile si le projet est mal configuré.
"""

from sklearn.datasets import load_iris


def test_dataset_loading():
    iris = load_iris()
    assert iris.data.shape[0] == 150, "Le dataset Iris doit contenir 150 échantillons"
    assert iris.data.shape[1] == 4, "Le dataset Iris doit contenir 4 features"


def test_dataset_classes():
    iris = load_iris()
    assert len(set(iris.target)) == 3, "Le dataset Iris doit contenir 3 classes"


def run_tests():
    test_dataset_loading()
    test_dataset_classes()
    print("[TEST] Tous les tests sont passés avec succès")


if __name__ == "__main__":
    run_tests()
