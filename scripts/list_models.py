#!/usr/bin/env python3
"""
List and inspect models in the BentoML Model Store.

Usage:
    python scripts/list_models.py
    python scripts/list_models.py --name text_classifier
    python scripts/list_models.py --name text_classifier --output json
    python scripts/list_models.py --tag text_classifier:latest
    python scripts/list_models.py --label stage=production
    python scripts/list_models.py --help
"""

import argparse
import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.versioning.listing import (
    list_models,
    get_model_info,
    get_latest_version,
    filter_models_by_label,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--name",
        default=None,
        help="Filter by model name.",
    )
    parser.add_argument(
        "--tag",
        default=None,
        help="Get detailed info for a specific tag (e.g. 'my_model:latest').",
    )
    parser.add_argument(
        "--label",
        default=None,
        help="Filter by label in key=value or key format.",
    )
    parser.add_argument(
        "--output",
        choices=["table", "json"],
        default="table",
        help="Output format (default: table).",
    )

    args = parser.parse_args()

    # Detailed info for a specific tag
    if args.tag:
        info = get_model_info(args.tag)
        if args.output == "json":
            print(json.dumps(info, indent=2))
        else:
            for key, value in info.items():
                print(f"  {key}: {value}")
        return

    # Filter by label
    if args.label:
        if "=" in args.label:
            key, value = args.label.split("=", 1)
            models = filter_models_by_label(
                name=args.name, label_key=key, label_value=value
            )
        else:
            models = filter_models_by_label(name=args.name, label_key=args.label)
    else:
        models = list_models(args.name)

    # Output
    if args.output == "json":
        data = []
        for m in models:
            data.append({
                "tag": str(m.tag),
                "labels": dict(m.info.labels),
                "creation_time": m.info.creation_time.isoformat(),
            })
        print(json.dumps(data, indent=2))
    else:
        if not models:
            print("No models found.")
            return
        print(f"{'Tag':<40} {'Labels':<30} {'Created'}")
        print("-" * 90)
        for m in models:
            labels_str = ", ".join(
                f"{k}={v}" for k, v in m.info.labels.items()
            )
            created = m.info.creation_time.strftime("%Y-%m-%d %H:%M:%S")
            print(f"{str(m.tag):<40} {labels_str:<30} {created}")


if __name__ == "__main__":
    main()
