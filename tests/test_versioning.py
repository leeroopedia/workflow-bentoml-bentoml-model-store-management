"""Tests for model versioning and listing operations."""

import pickle
import shutil
from pathlib import Path

import bentoml
import pytest


@pytest.fixture
def saved_models(tmp_path: Path):
    """Save two test model versions and return them."""
    models = []
    for i in range(2):
        model_file = tmp_path / f"model_{i}.pkl"
        with open(model_file, "wb") as f:
            pickle.dump({"version": i}, f)

        with bentoml.models.create(
            "test_versioned",
            labels={"iteration": str(i)},
            metadata={"score": 0.8 + i * 0.05},
        ) as ref:
            shutil.copy2(model_file, Path(ref.path) / "model.pkl")

        models.append(ref)
    yield models
    for m in bentoml.models.list("test_versioned"):
        try:
            bentoml.models.delete(m.tag)
        except Exception:
            pass


class TestListModels:
    def test_list_all(self, saved_models) -> None:
        from src.versioning.listing import list_models

        models = list_models("test_versioned")
        assert len(models) >= 2

    def test_get_model_info(self, saved_models) -> None:
        from src.versioning.listing import get_model_info

        info = get_model_info(str(saved_models[0].tag))
        assert info["name"] == "test_versioned"
        assert "creation_time" in info

    def test_get_latest_version(self, saved_models) -> None:
        from src.versioning.listing import get_latest_version

        latest = get_latest_version("test_versioned")
        assert latest is not None
        assert latest.tag == saved_models[-1].tag

    def test_filter_by_label(self, saved_models) -> None:
        from src.versioning.listing import filter_models_by_label

        filtered = filter_models_by_label(
            name="test_versioned", label_key="iteration", label_value="1"
        )
        assert len(filtered) == 1
