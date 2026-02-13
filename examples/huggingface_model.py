"""
Example: Loading a HuggingFace model in a BentoML service.

This example demonstrates using HuggingFaceModel to declare a model
dependency from HuggingFace Hub. The model is automatically downloaded,
cached, and bundled when building a Bento.

Requirements:
    pip install bentoml transformers torch

Run:
    bentoml serve examples.huggingface_model:SentimentService
"""

import bentoml
from _bentoml_sdk.models import HuggingFaceModel


@bentoml.service(name="sentiment_analysis_service")
class SentimentService:
    """Sentiment analysis using a HuggingFace model."""

    # Declare the model as a class attribute so BentoML tracks it
    model_ref = HuggingFaceModel(
        "distilbert-base-uncased-finetuned-sst-2-english",
        include=["*.safetensors", "config.json", "tokenizer*", "vocab*"],
    )

    def __init__(self) -> None:
        from transformers import pipeline

        self.classifier = pipeline(
            "sentiment-analysis",
            model=self.model_ref,
            tokenizer=self.model_ref,
        )

    @bentoml.api
    def classify(self, text: str) -> dict:
        """Classify the sentiment of the input text.

        Args:
            text: Input text to analyze.

        Returns:
            Dictionary with ``label`` and ``score`` keys.
        """
        result = self.classifier(text)[0]
        return {"label": result["label"], "score": round(result["score"], 4)}
