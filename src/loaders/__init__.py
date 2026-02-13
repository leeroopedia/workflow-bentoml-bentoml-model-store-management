"""Model loaders for BentoML services."""

from .bentoml_loader import load_bento_model
from .huggingface_loader import load_huggingface_model

__all__ = ["load_bento_model", "load_huggingface_model"]
