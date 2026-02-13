"""
Example: Complete model lifecycle — save, version, export, import, delete.

Demonstrates the full Model Store Management workflow end-to-end using
the Python API without requiring BentoCloud authentication.

Requirements:
    pip install bentoml

Run:
    python examples/full_lifecycle.py
"""

import json
import pickle
import shutil
import tempfile
from pathlib import Path

import bentoml


def main() -> None:
    print("=" * 60)
    print("BentoML Model Store — Full Lifecycle Demo")
    print("=" * 60)

    # ---- Step 1: Save a model ----
    print("\n--- Step 1: Save a Model ---")
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create a simple model artifact
        model_data = {"type": "demo", "weights": [0.1, 0.5, 0.9]}
        model_file = Path(tmpdir) / "model.pkl"
        with open(model_file, "wb") as f:
            pickle.dump(model_data, f)

        with bentoml.models.create(
            "demo_model",
            labels={"stage": "dev", "type": "demo"},
            metadata={"version_note": "initial version"},
        ) as model_ref:
            shutil.copy2(model_file, Path(model_ref.path) / "model.pkl")

    print(f"  Saved: {model_ref.tag}")

    # Save a second version
    with tempfile.TemporaryDirectory() as tmpdir:
        model_data = {"type": "demo", "weights": [0.2, 0.6, 0.95]}
        model_file = Path(tmpdir) / "model.pkl"
        with open(model_file, "wb") as f:
            pickle.dump(model_data, f)

        with bentoml.models.create(
            "demo_model",
            labels={"stage": "staging", "type": "demo"},
            metadata={"version_note": "improved weights"},
        ) as model_ref_v2:
            shutil.copy2(model_file, Path(model_ref_v2.path) / "model.pkl")

    print(f"  Saved: {model_ref_v2.tag}")

    # ---- Step 2: Version and organize ----
    print("\n--- Step 2: List & Inspect Versions ---")
    models = bentoml.models.list("demo_model")
    for m in models:
        print(f"  {m.tag}  labels={dict(m.info.labels)}")

    latest = bentoml.models.get("demo_model:latest")
    print(f"  Latest: {latest.tag}")

    # ---- Step 3: Export ----
    print("\n--- Step 3: Export Model ---")
    export_dir = Path(tempfile.mkdtemp())
    export_path = str(export_dir / "demo_model.bentomodel")
    result = bentoml.models.export_model(str(model_ref.tag), export_path)
    print(f"  Exported to: {result}")

    # ---- Step 4: Delete the original ----
    print("\n--- Step 4: Delete Original ---")
    bentoml.models.delete(model_ref.tag)
    print(f"  Deleted: {model_ref.tag}")

    remaining = bentoml.models.list("demo_model")
    print(f"  Remaining versions: {len(remaining)}")

    # ---- Step 5: Re-import ----
    print("\n--- Step 5: Import Model ---")
    imported = bentoml.models.import_model(export_path)
    print(f"  Imported: {imported.tag}")

    # ---- Step 6: Final listing ----
    print("\n--- Step 6: Final State ---")
    all_models = bentoml.models.list("demo_model")
    for m in all_models:
        print(f"  {m.tag}")

    # Cleanup
    print("\n--- Cleanup ---")
    for m in bentoml.models.list("demo_model"):
        bentoml.models.delete(m.tag)
    shutil.rmtree(export_dir, ignore_errors=True)
    print("  All demo models removed.")
    print("\nDone.")


if __name__ == "__main__":
    main()
