"""
List, inspect, and organize models in the BentoML Model Store.

Provides utilities for querying models by name, filtering by labels,
and retrieving detailed model information including metadata and tags.
"""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional, Union

import bentoml

logger = logging.getLogger(__name__)


def list_models(
    name: Optional[str] = None,
) -> List["bentoml.Model"]:
    """List models in the local Model Store.

    Args:
        name: Optional model name to filter by. If provided, only versions
            of that model are returned. If ``None``, all models are listed.

    Returns:
        List of ``bentoml.Model`` instances sorted by creation time.

    Example::

        # List all models
        all_models = list_models()
        for m in all_models:
            print(f"{m.tag} - {m.info.creation_time}")

        # List versions of a specific model
        versions = list_models("text_classifier")
    """
    models = bentoml.models.list(name)
    logger.info("Found %d model(s)%s", len(models), f" for '{name}'" if name else "")
    return models


def get_model_info(tag: Union[str, "bentoml.Tag"]) -> Dict[str, Any]:
    """Retrieve detailed information about a specific model version.

    Args:
        tag: Model tag (e.g. ``"my_model:latest"`` or ``"my_model:abc123"``).

    Returns:
        Dictionary with model details including tag, labels, metadata,
        creation time, and path.

    Raises:
        bentoml.exceptions.NotFound: If the model tag does not exist.

    Example::

        info = get_model_info("text_classifier:latest")
        print(f"Tag: {info['tag']}")
        print(f"Labels: {info['labels']}")
        print(f"Created: {info['creation_time']}")
    """
    model = bentoml.models.get(tag)
    info = {
        "tag": str(model.tag),
        "name": model.tag.name,
        "version": model.tag.version,
        "path": str(model.path),
        "labels": dict(model.info.labels),
        "metadata": dict(model.info.metadata),
        "creation_time": model.info.creation_time.isoformat(),
        "module": model.info.module,
        "api_version": model.info.api_version,
    }
    logger.info("Retrieved info for model: %s", tag)
    return info


def get_latest_version(name: str) -> Optional["bentoml.Model"]:
    """Get the latest version of a named model.

    Args:
        name: Model name (without version suffix).

    Returns:
        The latest ``bentoml.Model`` instance, or ``None`` if no versions exist.

    Example::

        latest = get_latest_version("text_classifier")
        if latest:
            print(f"Latest: {latest.tag}")
    """
    try:
        model = bentoml.models.get(f"{name}:latest")
        logger.info("Latest version of '%s': %s", name, model.tag)
        return model
    except bentoml.exceptions.NotFound:
        logger.info("No versions found for model '%s'", name)
        return None


def filter_models_by_label(
    name: Optional[str] = None,
    label_key: str = "",
    label_value: Optional[str] = None,
) -> List["bentoml.Model"]:
    """Filter models by a label key and optionally its value.

    Args:
        name: Optional model name to restrict the search to.
        label_key: Label key to filter on (required).
        label_value: If provided, only models where the label matches
            this value are returned. If ``None``, any value for the key qualifies.

    Returns:
        Filtered list of ``bentoml.Model`` instances.

    Example::

        # Find all production models
        prod = filter_models_by_label(label_key="stage", label_value="production")

        # Find all models with a "framework" label
        fw = filter_models_by_label(label_key="framework")
    """
    models = bentoml.models.list(name)
    filtered = []
    for model in models:
        labels = model.info.labels
        if label_key in labels:
            if label_value is None or labels[label_key] == label_value:
                filtered.append(model)

    logger.info(
        "Filtered %d model(s) with label %s=%s",
        len(filtered),
        label_key,
        label_value or "*",
    )
    return filtered
