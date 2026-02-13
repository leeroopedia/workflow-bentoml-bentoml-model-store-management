"""
Save ML model artifacts to the BentoML Model Store.

Uses bentoml.models.create() as a context manager to register models
with tag-based versioning, labels, and metadata.
"""

import logging
import shutil
from pathlib import Path
from typing import Any, Dict, Optional, Union

import bentoml

logger = logging.getLogger(__name__)


def save_model(
    name: str,
    source_path: Union[str, Path],
    *,
    labels: Optional[Dict[str, str]] = None,
    metadata: Optional[Dict[str, Any]] = None,
) -> "bentoml.Model":
    """Save model files from a directory into the BentoML Model Store.

    Copies all files from ``source_path`` into a new versioned model entry
    in the local Model Store (``~/bentoml/models/<name>/<version>/``).

    Args:
        name: Model name used as the tag prefix (e.g. ``"my_model"``).
        source_path: Directory containing the serialized model files to save.
        labels: Optional key-value labels for filtering and organization.
        metadata: Optional arbitrary metadata (hyperparameters, metrics, etc.).

    Returns:
        The saved ``bentoml.Model`` instance with its assigned tag.

    Raises:
        FileNotFoundError: If ``source_path`` does not exist.
        ValueError: If ``source_path`` is not a directory.

    Example::

        model = save_model(
            "text_classifier",
            "./trained_model/",
            labels={"stage": "production", "framework": "pytorch"},
            metadata={"accuracy": 0.95, "epochs": 10},
        )
        print(model.tag)  # text_classifier:<auto-version>
    """
    source = Path(source_path)
    if not source.exists():
        raise FileNotFoundError(f"Source path does not exist: {source}")
    if not source.is_dir():
        raise ValueError(f"Source path must be a directory: {source}")

    logger.info("Saving model '%s' from %s", name, source)

    with bentoml.models.create(
        name,
        labels=labels or {},
        metadata=metadata or {},
    ) as model_ref:
        target = Path(model_ref.path)
        for item in source.iterdir():
            dest = target / item.name
            if item.is_dir():
                shutil.copytree(item, dest)
            else:
                shutil.copy2(item, dest)
            logger.debug("Copied %s -> %s", item, dest)

    logger.info("Model saved: %s", model_ref.tag)
    return model_ref


def save_model_file(
    name: str,
    file_path: Union[str, Path],
    *,
    labels: Optional[Dict[str, str]] = None,
    metadata: Optional[Dict[str, Any]] = None,
) -> "bentoml.Model":
    """Save a single model file into the BentoML Model Store.

    Args:
        name: Model name for the tag prefix.
        file_path: Path to a single model file (e.g. ``model.pkl``).
        labels: Optional key-value labels.
        metadata: Optional metadata dictionary.

    Returns:
        The saved ``bentoml.Model`` instance.

    Example::

        model = save_model_file("classifier", "model.pkl")
    """
    src = Path(file_path)
    if not src.exists():
        raise FileNotFoundError(f"File does not exist: {src}")
    if not src.is_file():
        raise ValueError(f"Path must be a file: {src}")

    logger.info("Saving model '%s' from file %s", name, src)

    with bentoml.models.create(
        name,
        labels=labels or {},
        metadata=metadata or {},
    ) as model_ref:
        target = Path(model_ref.path) / src.name
        shutil.copy2(src, target)
        logger.debug("Copied %s -> %s", src, target)

    logger.info("Model saved: %s", model_ref.tag)
    return model_ref
