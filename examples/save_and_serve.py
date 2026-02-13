"""
End-to-end example: save a model, then use it in a BentoML service.

This example demonstrates:
1. Saving a scikit-learn model to the BentoML Model Store
2. Defining a service that loads the model from the store
3. Running the service locally

Requirements:
    pip install bentoml scikit-learn

Run:
    # Step 1: Save a trained model
    python examples/save_and_serve.py save

    # Step 2: Serve the model (in another terminal)
    bentoml serve examples.save_and_serve:ClassifierService
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import bentoml
from _bentoml_sdk.models import BentoModel


# ---------------------------------------------------------------------------
# Step 1: Train and save a model
# ---------------------------------------------------------------------------

def train_and_save() -> str:
    """Train a simple classifier and save it to the BentoML Model Store."""
    import pickle
    import tempfile

    from sklearn.datasets import load_iris
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import train_test_split

    # Train
    X, y = load_iris(return_X_y=True)
    X_train, X_test, y_train, y_test = train_test_split(X, y, random_state=42)
    clf = RandomForestClassifier(n_estimators=50, random_state=42)
    clf.fit(X_train, y_train)
    accuracy = clf.score(X_test, y_test)

    # Save model files to a temporary directory, then persist to BentoML
    with tempfile.TemporaryDirectory() as tmpdir:
        model_path = Path(tmpdir) / "model.pkl"
        with open(model_path, "wb") as f:
            pickle.dump(clf, f)

        with bentoml.models.create(
            "iris_classifier",
            labels={"framework": "sklearn", "dataset": "iris"},
            metadata={"accuracy": accuracy, "n_estimators": 50},
        ) as model_ref:
            import shutil
            shutil.copy2(model_path, Path(model_ref.path) / "model.pkl")

    print(f"Model saved: {model_ref.tag}")
    print(f"  Accuracy: {accuracy:.4f}")
    print(f"  Path: {model_ref.path}")
    return str(model_ref.tag)


# ---------------------------------------------------------------------------
# Step 2: Define a BentoML service that loads from the store
# ---------------------------------------------------------------------------

@bentoml.service(name="iris_classifier_service")
class ClassifierService:
    """A BentoML service that loads the iris classifier from the Model Store."""

    model_ref = BentoModel("iris_classifier:latest")

    def __init__(self) -> None:
        import pickle

        model_path = Path(self.model_ref.path) / "model.pkl"
        with open(model_path, "rb") as f:
            self.model = pickle.load(f)

    @bentoml.api
    def predict(self, features: list[float]) -> int:
        """Predict the iris species given 4 feature values."""
        import numpy as np

        X = np.array(features).reshape(1, -1)
        return int(self.model.predict(X)[0])


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "save":
        train_and_save()
    else:
        print("Usage:")
        print("  python examples/save_and_serve.py save       # Save a model")
        print("  bentoml serve examples.save_and_serve:ClassifierService  # Serve")
