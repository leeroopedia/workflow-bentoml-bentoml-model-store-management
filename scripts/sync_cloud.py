#!/usr/bin/env python3
"""
Push and pull models to/from BentoCloud.

Requires prior authentication: bentoml cloud login --api-token <token>

Usage:
    python scripts/sync_cloud.py push my_model:latest
    python scripts/sync_cloud.py pull my_model:abc123
    python scripts/sync_cloud.py push my_model:latest --force
    python scripts/sync_cloud.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.transfer.cloud_sync import push_model, pull_model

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
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Push subcommand
    push_parser = subparsers.add_parser("push", help="Push a model to BentoCloud.")
    push_parser.add_argument("tag", help="Model tag to push.")
    push_parser.add_argument(
        "--force", action="store_true", help="Overwrite remote model if exists."
    )

    # Pull subcommand
    pull_parser = subparsers.add_parser("pull", help="Pull a model from BentoCloud.")
    pull_parser.add_argument("tag", help="Model tag to pull.")
    pull_parser.add_argument(
        "--force", action="store_true", help="Overwrite local model if exists."
    )

    args = parser.parse_args()

    if args.command == "push":
        push_model(args.tag, force=args.force)
        print(f"Model {args.tag} pushed to BentoCloud.")

    elif args.command == "pull":
        model = pull_model(args.tag, force=args.force)
        if model:
            print(f"Model pulled: {model.tag}")
            print(f"  Path: {model.path}")
        else:
            print(f"Model {args.tag} not found on BentoCloud.")
            sys.exit(1)


if __name__ == "__main__":
    main()
