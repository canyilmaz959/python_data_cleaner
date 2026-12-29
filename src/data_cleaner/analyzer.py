"""Read-only data quality analysis."""

from __future__ import annotations

from collections import Counter
from typing import Any

import pandas as pd


def analyze(frame: pd.DataFrame) -> dict[str, Any]:
    """Build a privacy-safe data quality report without raw cell values."""
    column_names = [str(column) for column in frame.columns]
    duplicate_counts = Counter(column_names)
    duplicate_column_names = sorted(
        name for name, count in duplicate_counts.items() if count > 1
    )
    missing_counts = frame.isna().sum()
    report_keys: list[str] = []
    used_keys: set[str] = set()
    for position, name in enumerate(column_names):
        key = (
            f"{name} [column {position + 1}]"
            if duplicate_counts[name] > 1
            else name
        )
        while key in used_keys:
            key = f"{key} [position {position + 1}]"
        used_keys.add(key)
        report_keys.append(key)

    column_details: list[dict[str, Any]] = []
    missing_values: dict[str, int] = {}
    missing_percentages: dict[str, float] = {}
    data_types: dict[str, str] = {}
    for position, (name, report_key) in enumerate(zip(column_names, report_keys)):
        missing_count = int(missing_counts.iloc[position])
        missing_percentage = round(
            (missing_count / len(frame) * 100) if len(frame) else 0.0,
            2,
        )
        data_type = str(frame.dtypes.iloc[position])
        missing_values[report_key] = missing_count
        missing_percentages[report_key] = missing_percentage
        data_types[report_key] = data_type
        column_details.append(
            {
                "position": position,
                "name": name,
                "report_key": report_key,
                "data_type": data_type,
                "missing_values": missing_count,
                "missing_percentage": missing_percentage,
            }
        )

    return {
        "total_rows": int(frame.shape[0]),
        "total_columns": int(frame.shape[1]),
        "duplicate_rows": int(frame.duplicated(keep="first").sum()),
        "missing_values": missing_values,
        "missing_percentages": missing_percentages,
        "empty_rows": int(frame.isna().all(axis=1).sum()),
        "empty_columns": int(frame.isna().all(axis=0).sum()),
        "duplicate_column_names": duplicate_column_names,
        "column_names": column_names,
        "column_details": column_details,
        "data_types": data_types,
    }
