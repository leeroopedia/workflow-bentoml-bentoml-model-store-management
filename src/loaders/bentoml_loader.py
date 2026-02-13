"""
Load models from the BentoML Model Store into services.

BentoModel is a descriptor that, when declared as a class attribute on a
BentoML service, registers the model as a dependency and resolves it to
a local path at runtime.
"""

import logging
from pathlib import Path
from typing import Optional, Union

import bentoml
from _bentoml_sdk.models import BentoModel

logger = logging.getLogger(__name__)


def load_bento_model(tag: Union[str, "bentoml.Tag"]) -> "bentoml.Model":
    """Retrieve a model from the local BentoML Model Store by tag.

    This is the programmatic equivalent of ``bentoml models get <tag>``.
    Use this outside of service classes when you need direct access to a
    stored model's path and metadata.

    Args:
        tag: Model tag, e.g. ``"my_model:latest"`` or ``"my_model:abc123"``.

    Returns:
        The ``bentoml.Model`` instance containing path, info, and metadata.

    Raises:
        bentoml.exceptions.NotFound: If the tag is not in the local store.

    Example::

        model = load_bento_model("text_classifier:latest")
        print(f"Model path: {model.path}")
        print(f"Labels: {model.info.labels}")
    """
    logger.info("Loading model from store: %s", tag)
    model = bentoml.models.get(tag)
    logger.info("Loaded model %s from %s", model.tag, model.path)
    return model


def get_model_path(tag: Union[str, "bentoml.Tag"]) -> Path:
    """Get the filesystem path for a model in the local store.

    Args:
        tag: Model tag to look up.

    Returns:
        Path to the model directory.

    Example::

        path = get_model_path("text_classifier:latest")
        # Load with your preferred framework
        import torch
        model = torch.load(path / "model.pt")
    """
    model = bentoml.models.get(tag)
    return Path(model.path)


def create_bento_model_reference(
    tag: str,
) -> BentoModel:
    """Create a BentoModel descriptor for use in service class definitions.

    This is a convenience wrapper. In practice you declare BentoModel
    directly as a class attribute::

        @bentoml.service
        class MyService:
            model_ref = BentoModel("my_model:latest")

            def __init__(self):
                self.model = load_framework(self.model_ref.path)

    Args:
        tag: Model tag string (e.g. ``"my_model:latest"``).

    Returns:
        A ``BentoModel`` descriptor instance.
    """
    return BentoModel(tag)
