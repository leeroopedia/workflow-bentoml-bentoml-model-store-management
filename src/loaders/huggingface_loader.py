"""
Load models from HuggingFace Hub for use in BentoML services.

HuggingFaceModel downloads and caches models from the HuggingFace Hub,
automatically registering them as service dependencies when declared
as class attributes.
"""

import logging
from typing import List, Optional

from _bentoml_sdk.models import HuggingFaceModel

logger = logging.getLogger(__name__)


def load_huggingface_model(
    model_id: str,
    *,
    revision: str = "main",
    include: Optional[List[str]] = None,
    exclude: Optional[List[str]] = None,
) -> HuggingFaceModel:
    """Create a HuggingFaceModel descriptor for loading models from HF Hub.

    When used as a class attribute on a BentoML service, this descriptor
    downloads the model from HuggingFace Hub and caches it locally.
    During Bento builds, the model is bundled with the service.

    Args:
        model_id: HuggingFace repository ID (e.g. ``"google-bert/bert-base-uncased"``).
        revision: Git revision to pin (branch, tag, or commit hash).
            Defaults to ``"main"``.
        include: Optional list of glob patterns for files to download.
            Only matching files will be fetched.
        exclude: Optional list of glob patterns for files to skip.

    Returns:
        A ``HuggingFaceModel`` descriptor instance.

    Example::

        # In a service class:
        @bentoml.service
        class TextService:
            model_ref = load_huggingface_model(
                "google-bert/bert-base-uncased",
                revision="main",
                include=["*.safetensors", "config.json", "tokenizer*"],
            )

            def __init__(self):
                from transformers import AutoModel
                self.model = AutoModel.from_pretrained(self.model_ref)
    """
    logger.info(
        "Creating HuggingFaceModel reference: %s (revision=%s)", model_id, revision
    )

    kwargs = {"model_id": model_id, "revision": revision}
    if include is not None:
        kwargs["include"] = include
    if exclude is not None:
        kwargs["exclude"] = exclude

    return HuggingFaceModel(**kwargs)
