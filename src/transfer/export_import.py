"""
Export and import model artifacts for portability.

Models can be exported as standalone archives (.bentomodel) for sharing
between machines, CI/CD stages, or teams. Supports local filesystem
paths and remote storage protocols (S3, GCS, FTP).
"""

import logging
from typing import Dict, Optional, Union

import bentoml

logger = logging.getLogger(__name__)


def export_model(
    tag: Union[str, "bentoml.Tag"],
    path: str,
    *,
    output_format: Optional[str] = None,
    protocol: Optional[str] = None,
    user: Optional[str] = None,
    passwd: Optional[str] = None,
    params: Optional[Dict[str, str]] = None,
    subpath: Optional[str] = None,
) -> str:
    """Export a model from the local store to a file or remote location.

    Creates a portable archive of the model that can be imported on
    another machine or stored in remote object storage.

    Args:
        tag: Model tag to export (e.g. ``"my_model:latest"``).
        path: Destination path. Can be a local filesystem path or a remote
            URL (``s3://bucket/path``, ``gs://bucket/path``).
        output_format: Archive format. One of ``"bentomodel"``, ``"tar"``,
            ``"gz"``, ``"xz"``, ``"bz2"``, ``"zip"``, ``"folder"``.
            If ``None``, inferred from the file extension.
        protocol: Override filesystem protocol (e.g. ``"s3"``).
        user: Username for remote authentication.
        passwd: Password for remote authentication.
        params: Additional filesystem parameters.
        subpath: Subdirectory within the remote location.

    Returns:
        The resolved export path as a string.

    Example::

        # Export to local file
        export_model("text_classifier:latest", "./exports/classifier.bentomodel")

        # Export to S3
        export_model("text_classifier:latest", "s3://my-bucket/models/classifier.bentomodel")
    """
    logger.info("Exporting model %s to %s", tag, path)

    kwargs = {}
    if output_format is not None:
        kwargs["output_format"] = output_format
    if protocol is not None:
        kwargs["protocol"] = protocol
    if user is not None:
        kwargs["user"] = user
    if passwd is not None:
        kwargs["passwd"] = passwd
    if params is not None:
        kwargs["params"] = params
    if subpath is not None:
        kwargs["subpath"] = subpath

    result_path = bentoml.models.export_model(tag, path, **kwargs)
    logger.info("Model exported to: %s", result_path)
    return result_path


def import_model(
    path: str,
    *,
    input_format: Optional[str] = None,
    protocol: Optional[str] = None,
    user: Optional[str] = None,
    passwd: Optional[str] = None,
    params: Optional[Dict[str, str]] = None,
    subpath: Optional[str] = None,
) -> "bentoml.Model":
    """Import a model archive into the local Model Store.

    Reads a previously exported model archive and registers it in the
    local store, preserving its original tag, labels, and metadata.

    Args:
        path: Source path. Can be a local file or remote URL.
        input_format: Archive format to use for parsing. If ``None``,
            inferred from the file extension.
        protocol: Override filesystem protocol.
        user: Username for remote authentication.
        passwd: Password for remote authentication.
        params: Additional filesystem parameters.
        subpath: Subdirectory within the remote location.

    Returns:
        The imported ``bentoml.Model`` instance.

    Example::

        # Import from local file
        model = import_model("./exports/classifier.bentomodel")
        print(f"Imported: {model.tag}")

        # Import from S3
        model = import_model("s3://my-bucket/models/classifier.bentomodel")
    """
    logger.info("Importing model from %s", path)

    kwargs = {}
    if input_format is not None:
        kwargs["input_format"] = input_format
    if protocol is not None:
        kwargs["protocol"] = protocol
    if user is not None:
        kwargs["user"] = user
    if passwd is not None:
        kwargs["passwd"] = passwd
    if params is not None:
        kwargs["params"] = params
    if subpath is not None:
        kwargs["subpath"] = subpath

    model = bentoml.models.import_model(path, **kwargs)
    logger.info("Model imported: %s", model.tag)
    return model
