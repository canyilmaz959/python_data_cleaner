import pandas as pd

from data_cleaner.cleaner import (
    clean_data,
    normalize_column_names,
    remove_duplicate_rows,
    remove_empty_columns,
    remove_empty_rows,
    trim_whitespace,
)


def test_remove_duplicate_rows() -> None:
    frame = pd.DataFrame({"id": [1, 1, 2], "name": ["A", "A", "B"]})
    assert remove_duplicate_rows(frame).shape == (2, 2)


def test_remove_duplicates_by_subset() -> None:
    frame = pd.DataFrame({"id": [1, 1, 2], "name": ["A", "B", "C"]})
    cleaned = remove_duplicate_rows(frame, subset=["id"])
    assert cleaned["name"].tolist() == ["A", "C"]


def test_trim_whitespace() -> None:
    frame = pd.DataFrame({"name": ["  Alice ", "Bob  "]})
    assert trim_whitespace(frame)["name"].tolist() == ["Alice", "Bob"]


def test_normalize_column_names_and_make_unique() -> None:
    frame = pd.DataFrame([["x", "y"]], columns=[" Customer Name ", "Customer Name"])
    cleaned = normalize_column_names(frame)
    assert cleaned.columns.tolist() == ["customer_name", "customer_name_2"]


def test_remove_empty_rows() -> None:
    frame = pd.DataFrame({"a": [1.0, None], "b": ["x", None]})
    assert remove_empty_rows(frame).shape == (1, 2)


def test_remove_empty_columns() -> None:
    frame = pd.DataFrame({"a": [1.0, 2.0], "b": [None, None]})
    assert remove_empty_columns(frame).columns.tolist() == ["a"]


def test_duplicate_subset_maps_original_name_after_normalization() -> None:
    frame = pd.DataFrame(
        {
            "Customer Name": [" Alice ", "Alice", "Bob"],
            "Region": ["North", "North", "South"],
            "Value": [1, 2, 3],
        }
    )

    cleaned, _ = clean_data(
        frame,
        remove_duplicates=True,
        duplicate_subset=["Customer Name", "Region"],
        trim_whitespace_values=True,
        normalize_columns=True,
    )

    assert cleaned.columns.tolist() == ["customer_name", "region", "value"]
    assert cleaned["value"].tolist() == [1, 3]


def test_duplicate_subset_rejects_missing_or_ambiguous_names() -> None:
    import pytest

    frame = pd.DataFrame([[1, 2]], columns=["same", "same"])
    with pytest.raises(ValueError, match="ambiguous"):
        clean_data(
            frame,
            remove_duplicates=True,
            duplicate_subset=["same"],
            normalize_columns=True,
        )

    with pytest.raises(ValueError, match="was not found"):
        clean_data(
            pd.DataFrame({"name": ["x"]}),
            remove_duplicates=True,
            duplicate_subset=["missing"],
            normalize_columns=True,
        )


def test_duplicate_subset_maps_normalization_name_collisions() -> None:
    frame = pd.DataFrame(
        {
            "Customer Name": ["Alice", "Alice", "Bob"],
            "customer_name": ["first", "second", "third"],
        }
    )

    cleaned, _ = clean_data(
        frame,
        remove_duplicates=True,
        duplicate_subset=["Customer Name"],
        normalize_columns=True,
    )

    assert cleaned.columns.tolist() == ["customer_name", "customer_name_2"]
    assert cleaned["customer_name_2"].tolist() == ["first", "third"]
