#!/usr/bin/env python3
"""
Delete models from the BentoML Model Store.

Usage:
    python scripts/delete_model.py my_model:abc123
    python scripts/delete_model.py my_model --all-versions
    python scripts/delete_model.py my_model:abc123 --yes
    python scripts/delete_model.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.store.cleanup import delete_model, delete_all_versions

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
        "tag",
        help="Model tag to delete (e.g. 'my_model:abc123'). "
        "Use model name without version with --all-versions.",
    )
    parser.add_argument(
        "--all-versions",
        action="store_true",
        help="Delete all versions of the named model.",
    )
    parser.add_argument(
        "-y",
        "--yes",
        action="store_true",
        help="Skip confirmation prompt.",
    )

    args = parser.parse_args()

    if args.all_versions:
        if not args.yes:
            confirm = input(
                f"Delete ALL versions of '{args.tag}'? [y/N]: "
            )
            if confirm.lower() != "y":
                print("Cancelled.")
                return
        deleted = delete_all_versions(args.tag)
        if deleted:
            print(f"Deleted {len(deleted)} model version(s):")
            for tag_str in deleted:
                print(f"  - {tag_str}")
        else:
            print(f"No versions found for '{args.tag}'.")
    else:
        if not args.yes:
            confirm = input(f"Delete model '{args.tag}'? [y/N]: ")
            if confirm.lower() != "y":
                print("Cancelled.")
                return
        delete_model(args.tag)
        print(f"Deleted model: {args.tag}")


if __name__ == "__main__":
    main()
