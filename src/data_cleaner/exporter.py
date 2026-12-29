"""Safe CSV and XLSX export."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Union

import pandas as pd

from .exceptions import ExportError, OutputExistsError, SourceOverwriteError

SUPPORTED_OUTPUT_EXTENSIONS = {".csv", ".xlsx"}


def paths_refer_to_same_file(
    first: Union[str, Path],
    second: Union[str, Path],
) -> bool:
    """Compare normalized paths and existing filesystem identities."""
    first_path = Path(first).expanduser()
    second_path = Path(second).expanduser()

    try:
        if first_path.exists() and second_path.exists():
            if os.path.samefile(first_path, second_path):
                return True
    except OSError:
        pass

    try:
        first_resolved = first_path.resolve(strict=False)
        second_resolved = second_path.resolve(strict=False)
    except OSError:
        first_resolved = Path(os.path.abspath(first_path))
        second_resolved = Path(os.path.abspath(second_path))

    return os.path.normcase(str(first_resolved)) == os.path.normcase(
        str(second_resolved)
    )


def validate_distinct_paths(
    source: Union[str, Path],
    output: Union[str, Path],
    report: Union[str, Path],
) -> None:
    """Reject report paths that alias the source or data output."""
    if paths_refer_to_same_file(source, report):
        raise ExportError("The JSON report path cannot refer to the source file.")
    if paths_refer_to_same_file(output, report):
        raise ExportError("The JSON report path cannot refer to the output file.")


def validate_output_path(
    output: Union[str, Path],
    source: Union[str, Path],
) -> Path:
    """Validate an output path and prevent overwriting the source."""
    output_path = Path(output).expanduser()
    source_path = Path(source).expanduser()

    if output_path.suffix.lower() not in SUPPORTED_OUTPUT_EXTENSIONS:
        raise ExportError(
            f"Unsupported output extension '{output_path.suffix or '(none)'}'. "
            "Supported formats: CSV and XLSX."
        )

    if paths_refer_to_same_file(output_path, source_path):
        raise SourceOverwriteError("The output path cannot overwrite the source file.")
    return output_path


def export_data(
    frame: pd.DataFrame,
    output: Union[str, Path],
    source: Union[str, Path],
    overwrite: bool = False,
) -> Path:
    """Export data safely to CSV or XLSX."""
    output_path = validate_output_path(output, source)
    if output_path.exists() and not overwrite:
        raise OutputExistsError(
            f"Output file already exists: {output_path}. "
            "Use explicit overwrite approval to replace it."
        )

    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        if output_path.suffix.lower() == ".csv":
            frame.to_csv(output_path, index=False, encoding="utf-8")
        else:
            frame.to_excel(output_path, index=False)
    except (OSError, PermissionError, ValueError) as exc:
        raise ExportError(f"Could not export data to {output_path}: {exc}") from exc
    return output_path
