"""
Delete models from the BentoML Model Store.

Provides utilities for removing specific model versions or
all versions of a named model to free disk space.
"""

import logging
from typing import List, Union

import bentoml

logger = logging.getLogger(__name__)


def delete_model(tag: Union[str, "bentoml.Tag"]) -> None:
    """Delete a specific model version from the local Model Store.

    Args:
        tag: Model tag to delete (e.g. ``"my_model:abc123"``).

    Raises:
        bentoml.exceptions.NotFound: If the model tag does not exist.

    Example::

        delete_model("text_classifier:latest")
    """
    logger.info("Deleting model: %s", tag)
    bentoml.models.delete(tag)
    logger.info("Deleted model: %s", tag)


def delete_all_versions(name: str) -> List[str]:
    """Delete all versions of a named model from the local store.

    Args:
        name: Model name (without version) to delete all versions of.

    Returns:
        List of deleted model tag strings.

    Example::

        deleted = delete_all_versions("text_classifier")
        print(f"Removed {len(deleted)} model versions")
    """
    models = bentoml.models.list(name)
    deleted: List[str] = []

    for model in models:
        tag_str = str(model.tag)
        logger.info("Deleting model version: %s", tag_str)
        bentoml.models.delete(model.tag)
        deleted.append(tag_str)

    logger.info("Deleted %d versions of '%s'", len(deleted), name)
    return deleted
