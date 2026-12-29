"""Explicit, non-destructive data cleaning operations."""

from __future__ import annotations

import re
from typing import Iterable, Optional

import pandas as pd


def remove_duplicate_rows(
    frame: pd.DataFrame,
    subset: Optional[Iterable[str]] = None,
) -> pd.DataFrame:
    """Remove duplicate rows, optionally restricted to selected columns."""
    return frame.drop_duplicates(subset=subset, keep="first").copy()


def trim_whitespace(frame: pd.DataFrame) -> pd.DataFrame:
    """Trim leading and trailing whitespace from text/object values."""
    cleaned = frame.copy()
    for column in cleaned.select_dtypes(include=["object", "string"]).columns:
        cleaned[column] = cleaned[column].map(
            lambda value: value.strip() if isinstance(value, str) else value
        )
    return cleaned


def normalize_column_names(frame: pd.DataFrame) -> pd.DataFrame:
    """Convert column names to lowercase unique snake_case names."""
    cleaned = frame.copy()
    used: set[str] = set()
    normalized_names: list[str] = []

    for original in cleaned.columns:
        name = re.sub(r"[^\w]+", "_", str(original).strip().lower())
        name = re.sub(r"_+", "_", name).strip("_")
        if not name:
            name = "unnamed"

        unique_name = name
        suffix = 2
        while unique_name in used:
            unique_name = f"{name}_{suffix}"
            suffix += 1
        used.add(unique_name)
        normalized_names.append(unique_name)

    cleaned.columns = normalized_names
    return cleaned


def resolve_duplicate_subset(
    frame: pd.DataFrame,
    subset: Iterable[str],
    *,
    normalize_columns: bool = False,
) -> list[str]:
    """Resolve requested columns to their names after optional normalization."""
    original_names = [str(column) for column in frame.columns]
    normalized_names = (
        [str(column) for column in normalize_column_names(frame).columns]
        if normalize_columns
        else original_names
    )
    resolved: list[str] = []

    for requested in subset:
        matches = [
            position
            for position, name in enumerate(original_names)
            if name == requested
        ]
        if len(matches) > 1:
            raise ValueError(
                f"Duplicate subset column '{requested}' is ambiguous because "
                "the input contains that column name more than once."
            )
        if len(matches) == 1:
            resolved.append(normalized_names[matches[0]])
        elif normalize_columns and requested in normalized_names:
            resolved.append(requested)
        else:
            raise ValueError(
                f"Duplicate subset column '{requested}' was not found."
            )

    return resolved


def remove_empty_rows(frame: pd.DataFrame) -> pd.DataFrame:
    """Remove rows for which every value is missing."""
    return frame.dropna(how="all").copy()


def remove_empty_columns(frame: pd.DataFrame) -> pd.DataFrame:
    """Remove columns for which every value is missing."""
    return frame.dropna(axis=1, how="all").copy()


def clean_data(
    frame: pd.DataFrame,
    *,
    remove_duplicates: bool = False,
    duplicate_subset: Optional[Iterable[str]] = None,
    trim_whitespace_values: bool = False,
    normalize_columns: bool = False,
    remove_empty_rows_flag: bool = False,
    remove_empty_columns_flag: bool = False,
) -> tuple[pd.DataFrame, list[str]]:
    """Apply only explicitly enabled cleaning operations."""
    cleaned = frame.copy()
    operations: list[str] = []

    if remove_empty_rows_flag:
        cleaned = remove_empty_rows(cleaned)
        operations.append("remove-empty-rows")
    if remove_empty_columns_flag:
        cleaned = remove_empty_columns(cleaned)
        operations.append("remove-empty-columns")
    if trim_whitespace_values:
        cleaned = trim_whitespace(cleaned)
        operations.append("trim-whitespace")
    if normalize_columns:
        if remove_duplicates and duplicate_subset is not None:
            duplicate_subset = resolve_duplicate_subset(
                cleaned,
                duplicate_subset,
                normalize_columns=True,
            )
        cleaned = normalize_column_names(cleaned)
        operations.append("normalize-columns")
    if remove_duplicates:
        if duplicate_subset is not None and not normalize_columns:
            duplicate_subset = resolve_duplicate_subset(
                cleaned,
                duplicate_subset,
            )
        cleaned = remove_duplicate_rows(cleaned, subset=duplicate_subset)
        operations.append("remove-duplicates")

    return cleaned, operations
