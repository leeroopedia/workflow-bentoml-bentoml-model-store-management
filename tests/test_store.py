"""Tests for model store save and cleanup operations."""

import pickle
import shutil
import tempfile
from pathlib import Path

import bentoml
import pytest


@pytest.fixture
def model_dir(tmp_path: Path) -> Path:
    """Create a temporary directory with a dummy model file."""
    model_data = {"weights": [1.0, 2.0, 3.0]}
    model_file = tmp_path / "model.pkl"
    with open(model_file, "wb") as f:
        pickle.dump(model_data, f)
    return tmp_path


@pytest.fixture(autouse=True)
def cleanup_test_models():
    """Remove any test models after each test."""
    yield
    for m in bentoml.models.list("test_model"):
        try:
            bentoml.models.delete(m.tag)
        except Exception:
            pass


class TestSaveModel:
    def test_save_model_from_directory(self, model_dir: Path) -> None:
        from src.store.save import save_model

        model = save_model(
            "test_model",
            model_dir,
            labels={"env": "test"},
            metadata={"score": 0.9},
        )
        assert model.tag.name == "test_model"
        assert (Path(model.path) / "model.pkl").exists()
        assert model.info.labels["env"] == "test"

    def test_save_model_file(self, model_dir: Path) -> None:
        from src.store.save import save_model_file

        model_file = model_dir / "model.pkl"
        model = save_model_file("test_model", model_file)
        assert model.tag.name == "test_model"
        assert (Path(model.path) / "model.pkl").exists()

    def test_save_nonexistent_path_raises(self) -> None:
        from src.store.save import save_model

        with pytest.raises(FileNotFoundError):
            save_model("test_model", "/nonexistent/path")


class TestCleanup:
    def test_delete_model(self, model_dir: Path) -> None:
        from src.store.cleanup import delete_model
        from src.store.save import save_model

        model = save_model("test_model", model_dir)
        delete_model(model.tag)

        with pytest.raises(bentoml.exceptions.NotFound):
            bentoml.models.get(model.tag)

    def test_delete_all_versions(self, model_dir: Path) -> None:
        from src.store.cleanup import delete_all_versions
        from src.store.save import save_model

        save_model("test_model", model_dir)
        save_model("test_model", model_dir)

        deleted = delete_all_versions("test_model")
        assert len(deleted) == 2
        assert bentoml.models.list("test_model") == []
