#!/usr/bin/env python3
"""
Export a model from the BentoML store or import an archive back.

Usage:
    python scripts/export_model.py export my_model:latest ./exports/model.bentomodel
    python scripts/export_model.py import ./exports/model.bentomodel
    python scripts/export_model.py export my_model:latest s3://bucket/models/model.bentomodel
    python scripts/export_model.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.transfer.export_import import export_model, import_model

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

    # Export subcommand
    export_parser = subparsers.add_parser("export", help="Export a model to a file.")
    export_parser.add_argument("tag", help="Model tag to export (e.g. 'my_model:latest').")
    export_parser.add_argument("path", help="Destination path (local or remote URL).")
    export_parser.add_argument(
        "--format",
        dest="output_format",
        default=None,
        help="Archive format (bentomodel, tar, gz, xz, bz2, zip, folder).",
    )

    # Import subcommand
    import_parser = subparsers.add_parser("import", help="Import a model archive.")
    import_parser.add_argument("path", help="Source path (local file or remote URL).")
    import_parser.add_argument(
        "--format",
        dest="input_format",
        default=None,
        help="Archive format to parse.",
    )

    args = parser.parse_args()

    if args.command == "export":
        result_path = export_model(
            args.tag, args.path, output_format=args.output_format
        )
        print(f"Model exported to: {result_path}")

    elif args.command == "import":
        model = import_model(args.path, input_format=args.input_format)
        print(f"Model imported: {model.tag}")
        print(f"  Path: {model.path}")


if __name__ == "__main__":
    main()
