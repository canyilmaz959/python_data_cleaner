"""Terminal and JSON reporting."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional, Union


def build_report(
    source_name: str,
    initial: dict[str, Any],
    final: dict[str, Any],
    found_duplicates: int,
    removed_duplicates: int,
    operations: list[str],
    output_name: Optional[str],
    result: str,
) -> dict[str, Any]:
    """Build a privacy-safe cleaning report."""
    return {
        "source_file": source_name,
        "initial": {
            "rows": initial["total_rows"],
            "columns": initial["total_columns"],
        },
        "final": {
            "rows": final["total_rows"],
            "columns": final["total_columns"],
        },
        "found_duplicates": found_duplicates,
        "removed_duplicates": removed_duplicates,
        "missing_values": initial["missing_values"],
        "missing_percentages": initial["missing_percentages"],
        "applied_operations": operations,
        "output_file": output_name,
        "result": result,
    }


def print_report(report: dict[str, Any]) -> None:
    """Print a readable report to the terminal."""
    print(f"Source file: {report['source_file']}")
    print(
        "Rows: "
        f"{report['initial']['rows']} -> {report['final']['rows']}"
    )
    print(
        "Columns: "
        f"{report['initial']['columns']} -> {report['final']['columns']}"
    )
    print(f"Found duplicates: {report['found_duplicates']}")
    print(f"Removed duplicates: {report['removed_duplicates']}")
    print(
        "Applied operations: "
        + (", ".join(report["applied_operations"]) or "none")
    )
    print(f"Output file: {report['output_file'] or '(not created; dry-run)'}")
    print(f"Result: {report['result']}")
    if report["missing_values"]:
        print("Missing values:")
        for column, count in report["missing_values"].items():
            percentage = report["missing_percentages"].get(column, 0.0)
            print(f"  - {column}: {count} ({percentage:.2f}%)")


def export_report_json(
    report: dict[str, Any],
    path: Union[str, Path],
) -> Path:
    """Write a report as JSON without raw data values."""
    report_path = Path(path).expanduser()
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with report_path.open("w", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
    return report_path
