#!/usr/bin/env python3
"""
Save a model directory into the BentoML Model Store.

Usage:
    python scripts/save_model.py ./my_model_dir --name my_model
    python scripts/save_model.py ./weights/ --name bert_finetuned --label stage=prod --label framework=pytorch
    python scripts/save_model.py ./model.pkl --name classifier --metadata '{"accuracy": 0.95}'
    python scripts/save_model.py --help
"""

import argparse
import json
import logging
import sys
from pathlib import Path

# Allow running from the repo root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.store.save import save_model, save_model_file

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def parse_label(value: str) -> tuple:
    """Parse a key=value label string."""
    if "=" not in value:
        raise argparse.ArgumentTypeError(
            f"Label must be in key=value format, got: {value}"
        )
    key, val = value.split("=", 1)
    return key.strip(), val.strip()


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "source",
        help="Path to model directory or file to save.",
    )
    parser.add_argument(
        "--name",
        required=True,
        help="Model name for the BentoML tag (e.g. 'text_classifier').",
    )
    parser.add_argument(
        "--label",
        action="append",
        type=parse_label,
        default=[],
        help="Label in key=value format. Can be repeated.",
    )
    parser.add_argument(
        "--metadata",
        type=json.loads,
        default=None,
        help='JSON string of metadata (e.g. \'{"accuracy": 0.95}\').',
    )

    args = parser.parse_args()
    source = Path(args.source)
    labels = dict(args.label) if args.label else None
    metadata = args.metadata

    if source.is_dir():
        model = save_model(
            args.name, source, labels=labels, metadata=metadata
        )
    elif source.is_file():
        model = save_model_file(
            args.name, source, labels=labels, metadata=metadata
        )
    else:
        logger.error("Source path does not exist: %s", source)
        sys.exit(1)

    print(f"Model saved: {model.tag}")
    print(f"  Path: {model.path}")


if __name__ == "__main__":
    main()
