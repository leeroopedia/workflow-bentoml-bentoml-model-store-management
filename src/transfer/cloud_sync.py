"""
Push and pull models to/from BentoCloud.

BentoCloud provides a centralized model registry for team collaboration.
Requires prior authentication via ``bentoml cloud login``.
"""

import logging
from typing import Optional, Union

import bentoml

logger = logging.getLogger(__name__)


def push_model(
    tag: Union[str, "bentoml.Tag"],
    *,
    force: bool = False,
) -> None:
    """Push a local model to BentoCloud.

    Uploads the model artifact and metadata to the BentoCloud registry,
    making it available to other team members and deployment environments.

    Args:
        tag: Model tag to push (e.g. ``"my_model:abc123"``).
        force: If ``True``, overwrite the remote model even if it already
            exists. Defaults to ``False``.

    Raises:
        bentoml.exceptions.NotFound: If the model does not exist locally.
        bentoml.exceptions.CloudRESTApiClientError: If not authenticated.

    Example::

        push_model("text_classifier:latest")
        push_model("text_classifier:v2", force=True)
    """
    logger.info("Pushing model %s to BentoCloud (force=%s)", tag, force)
    bentoml.models.push(tag, force=force)
    logger.info("Model %s pushed to BentoCloud", tag)


def pull_model(
    tag: Union[str, "bentoml.Tag"],
    *,
    force: bool = False,
) -> Optional["bentoml.Model"]:
    """Pull a model from BentoCloud to the local store.

    Downloads the model artifact from BentoCloud and registers it in
    the local Model Store for use in services or further processing.

    Args:
        tag: Model tag to pull (e.g. ``"my_model:abc123"``).
        force: If ``True``, overwrite the local model even if it already
            exists. Defaults to ``False``.

    Returns:
        The pulled ``bentoml.Model`` instance, or ``None`` if not found.

    Raises:
        bentoml.exceptions.CloudRESTApiClientError: If not authenticated.

    Example::

        model = pull_model("text_classifier:latest")
        if model:
            print(f"Pulled model to: {model.path}")
    """
    logger.info("Pulling model %s from BentoCloud (force=%s)", tag, force)
    model = bentoml.models.pull(tag, force=force)
    if model:
        logger.info("Model %s pulled to %s", model.tag, model.path)
    else:
        logger.warning("Model %s not found on BentoCloud", tag)
    return model
