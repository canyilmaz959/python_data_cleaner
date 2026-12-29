import pandas as pd

from data_cleaner.analyzer import analyze


def test_missing_value_and_duplicate_analysis() -> None:
    frame = pd.DataFrame({
        "Name": ["Alice", "Alice", None],
        "Age": [20, 20, None],
        "Empty": [None, None, None],
    })
    report = analyze(frame)
    assert report["total_rows"] == 3
    assert report["total_columns"] == 3
    assert report["duplicate_rows"] == 1
    assert report["missing_values"]["Name"] == 1
    assert report["missing_percentages"]["Name"] == 33.33
    assert report["empty_rows"] == 1
    assert report["empty_columns"] == 1


def test_duplicate_and_blank_column_names_are_positionally_distinguished() -> None:
    frame = pd.DataFrame(
        [["left", None, "right"]],
        columns=["same", "", "same"],
    )

    report = analyze(frame)

    assert report["total_columns"] == 3
    assert report["duplicate_column_names"] == ["same"]
    assert [item["position"] for item in report["column_details"]] == [0, 1, 2]
    assert [item["name"] for item in report["column_details"]] == [
        "same",
        "",
        "same",
    ]
    assert len(set(report["missing_values"])) == 3
