import os
from hashlib import sha256
from pathlib import Path

import pandas as pd
import pytest

from data_cleaner.exceptions import OutputExistsError, SourceOverwriteError
from data_cleaner.exporter import export_data


def test_export_csv(tmp_path: Path) -> None:
    source = tmp_path / "source.csv"
    source.write_text("name\nAlice\n", encoding="utf-8")
    output = export_data(pd.DataFrame({"name": ["Alice"]}), tmp_path / "clean.csv", source)
    assert output.exists()
    assert pd.read_csv(output)["name"].tolist() == ["Alice"]


def test_export_xlsx(tmp_path: Path) -> None:
    source = tmp_path / "source.xlsx"
    source.write_bytes(b"source")
    output = export_data(pd.DataFrame({"name": ["Alice"]}), tmp_path / "clean.xlsx", source)
    assert output.exists()
    assert pd.read_excel(output)["name"].tolist() == ["Alice"]


def test_existing_output_is_preserved(tmp_path: Path) -> None:
    source = tmp_path / "source.csv"
    source.write_text("name\nAlice\n", encoding="utf-8")
    output = tmp_path / "clean.csv"
    output.write_text("original", encoding="utf-8")
    with pytest.raises(OutputExistsError):
        export_data(pd.DataFrame({"name": ["Bob"]}), output, source)
    assert output.read_text(encoding="utf-8") == "original"


def test_force_overwrite(tmp_path: Path) -> None:
    source = tmp_path / "source.csv"
    source.write_text("name\nAlice\n", encoding="utf-8")
    output = tmp_path / "clean.csv"
    output.write_text("original", encoding="utf-8")
    export_data(pd.DataFrame({"name": ["Bob"]}), output, source, overwrite=True)
    assert pd.read_csv(output)["name"].tolist() == ["Bob"]


def test_source_overwrite_is_blocked(tmp_path: Path) -> None:
    source = tmp_path / "source.csv"
    source.write_text("name\nAlice\n", encoding="utf-8")
    with pytest.raises(SourceOverwriteError):
        export_data(pd.DataFrame({"name": ["Bob"]}), source, source)
    assert source.read_text(encoding="utf-8") == "name\nAlice\n"


def test_hard_link_cannot_overwrite_source_even_with_force(tmp_path: Path) -> None:
    source = tmp_path / "source.csv"
    source.write_text("name\nAlice\n", encoding="utf-8")
    alias = tmp_path / "source-alias.csv"
    try:
        os.link(source, alias)
    except OSError as exc:
        pytest.skip(f"Hard links are unavailable: {exc}")

    original_hash = sha256(source.read_bytes()).digest()
    with pytest.raises(SourceOverwriteError):
        export_data(
            pd.DataFrame({"name": ["Bob"]}),
            alias,
            source,
            overwrite=True,
        )

    assert sha256(source.read_bytes()).digest() == original_hash


def test_symlink_cannot_overwrite_source_even_with_force(tmp_path: Path) -> None:
    source = tmp_path / "source.csv"
    source.write_text("name\nAlice\n", encoding="utf-8")
    alias = tmp_path / "source-alias.csv"
    try:
        alias.symlink_to(source)
    except OSError as exc:
        pytest.skip(f"Symbolic links are unavailable: {exc}")

    original_hash = sha256(source.read_bytes()).digest()
    with pytest.raises(SourceOverwriteError):
        export_data(
            pd.DataFrame({"name": ["Bob"]}),
            alias,
            source,
            overwrite=True,
        )

    assert sha256(source.read_bytes()).digest() == original_hash
