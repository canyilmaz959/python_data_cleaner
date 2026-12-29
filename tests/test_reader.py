from pathlib import Path

import pandas as pd
import pytest

from data_cleaner.exceptions import EmptyFileError, InvalidExtensionError
from data_cleaner.reader import read_file


def test_read_csv(tmp_path: Path) -> None:
    source = tmp_path / "input.csv"
    source.write_text("name;value\nAlice;10\nBob;20\n", encoding="utf-8")
    frame = read_file(source)
    assert frame["name"].tolist() == ["Alice", "Bob"]
    assert frame["value"].tolist() == [10, 20]


def test_read_xlsx(tmp_path: Path) -> None:
    source = tmp_path / "input.xlsx"
    pd.DataFrame({"name": ["Alice"], "value": [10]}).to_excel(source, index=False)
    frame = read_file(source)
    assert frame.shape == (1, 2)


def test_read_csv_preserves_duplicate_and_blank_headers(tmp_path: Path) -> None:
    source = tmp_path / "duplicate.csv"
    source.write_text("same,,same\n1,2,3\n", encoding="utf-8")

    frame = read_file(source)

    assert frame.columns.tolist() == ["same", "", "same"]
    assert frame.iloc[0].tolist() == [1, 2, 3]


def test_read_xlsx_preserves_duplicate_and_blank_headers(tmp_path: Path) -> None:
    source = tmp_path / "duplicate.xlsx"
    pd.DataFrame([[1, 2, 3]], columns=["same", None, "same"]).to_excel(
        source,
        index=False,
    )

    frame = read_file(source)

    assert frame.columns.tolist() == ["same", "", "same"]
    assert frame.iloc[0].tolist() == [1, 2, 3]


def test_utf8_character_at_sample_boundary(tmp_path: Path) -> None:
    source = tmp_path / "boundary.csv"
    prefix = b"name,value\n"
    padding = b"a" * (65535 - len(prefix))
    source.write_bytes(prefix + padding + "é".encode("utf-8") + b",1\n")

    frame = read_file(source)

    assert frame.iloc[0, 0].endswith("é")
    assert frame.iloc[0, 1] == 1


def test_legacy_csv_encoding_is_detected(tmp_path: Path) -> None:
    source = tmp_path / "legacy.csv"
    source.write_bytes(b"name;city\nAndre\xe9;Montreal\n")

    frame = read_file(source)

    assert frame.iloc[0, 0] == "Andreé"
    assert frame.iloc[0, 1] == "Montreal"


def test_unknown_csv_encoding_is_an_application_error(tmp_path: Path) -> None:
    source = tmp_path / "input.csv"
    source.write_text("name\nAlice\n", encoding="utf-8")

    with pytest.raises(EmptyFileError, match="Unsupported CSV encoding"):
        read_file(source, encoding="unknown-encoding")


def test_missing_xlsx_sheet_is_an_application_error(tmp_path: Path) -> None:
    source = tmp_path / "input.xlsx"
    pd.DataFrame({"name": ["Alice"]}).to_excel(source, index=False)

    with pytest.raises(EmptyFileError, match="Could not read XLSX"):
        read_file(source, sheet_name="missing")


def test_unsupported_extension(tmp_path: Path) -> None:
    source = tmp_path / "input.txt"
    source.write_text("name,value", encoding="utf-8")
    with pytest.raises(InvalidExtensionError):
        read_file(source)


@pytest.mark.parametrize("content", ["", "   \n"])
def test_empty_csv(tmp_path: Path, content: str) -> None:
    source = tmp_path / "empty.csv"
    source.write_text(content, encoding="utf-8")
    with pytest.raises(EmptyFileError):
        read_file(source)


def test_corrupt_xlsx(tmp_path: Path) -> None:
    source = tmp_path / "broken.xlsx"
    source.write_bytes(b"not an xlsx file")
    with pytest.raises(EmptyFileError):
        read_file(source)
