from hashlib import sha256
from pathlib import Path

import pandas as pd
import pytest

from data_cleaner.cli import main


def test_inspect_command(tmp_path: Path, capsys) -> None:
    source = tmp_path / "input.csv"
    source.write_text("name,value\nAlice,10\nBob,\n", encoding="utf-8")
    exit_code = main(["inspect", str(source)])
    output = capsys.readouterr().out
    assert exit_code == 0
    assert "Total rows: 2" in output
    assert "Alice" not in output


def test_inspect_reports_duplicate_headers_by_position(
    tmp_path: Path,
    capsys,
) -> None:
    source = tmp_path / "duplicate.csv"
    source.write_text("same,,same\n1,2,3\n", encoding="utf-8")

    exit_code = main(["inspect", str(source)])
    output = capsys.readouterr().out

    assert exit_code == 0
    assert "Duplicate column names: same" in output
    assert "same [column 1]" in output
    assert "same [column 3]" in output


def test_clean_command_writes_output(tmp_path: Path) -> None:
    source = tmp_path / "input.csv"
    source.write_text("name,value\n Alice ,10\nAlice,10\n", encoding="utf-8")
    output = tmp_path / "clean.csv"
    exit_code = main([
        "clean", str(source), "--output", str(output),
        "--remove-duplicates", "--trim-whitespace",
    ])
    assert exit_code == 0
    assert pd.read_csv(output)["name"].tolist() == ["Alice"]
    assert source.read_text(encoding="utf-8").startswith("name,value")


def test_dry_run_creates_no_output(tmp_path: Path) -> None:
    source = tmp_path / "input.csv"
    source.write_text("name\nAlice\nAlice\n", encoding="utf-8")
    output = tmp_path / "clean.csv"
    exit_code = main([
        "clean", str(source), "--output", str(output),
        "--remove-duplicates", "--dry-run",
    ])
    assert exit_code == 0
    assert not output.exists()


@pytest.mark.parametrize("extension", [".csv", ".xlsx"])
def test_json_report_cannot_overwrite_source(
    tmp_path: Path,
    capsys,
    extension: str,
) -> None:
    source = tmp_path / f"source{extension}"
    if extension == ".csv":
        source.write_text("name\nAlice\n", encoding="utf-8")
    else:
        pd.DataFrame({"name": ["Alice"]}).to_excel(source, index=False)
    output = tmp_path / "cleaned.csv"
    original_hash = sha256(source.read_bytes()).digest()

    exit_code = main([
        "clean",
        str(source),
        "--output",
        str(output),
        "--json-report",
        str(source),
    ])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "JSON report path cannot refer to the source file" in captured.err
    assert "Created output" not in captured.out
    assert not output.exists()
    assert sha256(source.read_bytes()).digest() == original_hash


def test_json_report_cannot_overwrite_output(tmp_path: Path, capsys) -> None:
    source = tmp_path / "source.csv"
    source.write_text("name\nAlice\n", encoding="utf-8")
    output = tmp_path / "cleaned.csv"
    original_hash = sha256(source.read_bytes()).digest()

    exit_code = main([
        "clean",
        str(source),
        "--output",
        str(output),
        "--json-report",
        str(output),
    ])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "JSON report path cannot refer to the output file" in captured.err
    assert "Created output" not in captured.out
    assert not output.exists()
    assert sha256(source.read_bytes()).digest() == original_hash


def test_json_report_detects_relative_path_alias(tmp_path: Path, monkeypatch, capsys) -> None:
    source = tmp_path / "source.csv"
    source.write_text("name\nAlice\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    output = tmp_path / "cleaned.csv"

    exit_code = main([
        "clean",
        str(source),
        "--output",
        str(output),
        "--json-report",
        str(Path("subdir") / ".." / "source.csv"),
    ])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "JSON report path cannot refer to the source file" in captured.err
    assert "Created output" not in captured.out
    assert not output.exists()
    assert source.read_text(encoding="utf-8") == "name\nAlice\n"


def test_json_report_detects_case_alias_on_windows(
    tmp_path: Path,
    capsys,
) -> None:
    if __import__("os").name != "nt":
        pytest.skip("Case-insensitive path comparison is Windows-specific.")
    source = tmp_path / "source.csv"
    source.write_text("name\nAlice\n", encoding="utf-8")
    output = tmp_path / "cleaned.csv"
    original_hash = sha256(source.read_bytes()).digest()

    exit_code = main([
        "clean",
        str(source),
        "--output",
        str(output),
        "--json-report",
        str(source).upper(),
    ])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "JSON report path cannot refer to the source file" in captured.err
    assert "Created output" not in captured.out
    assert not output.exists()
    assert sha256(source.read_bytes()).digest() == original_hash


def test_json_report_excludes_raw_cells(tmp_path: Path) -> None:
    source = tmp_path / "source.csv"
    source.write_text("name,secret\nFictionalName,PRIVATE_VALUE\n", encoding="utf-8")
    output = tmp_path / "cleaned.csv"
    report_path = tmp_path / "report.json"

    exit_code = main([
        "clean",
        str(source),
        "--output",
        str(output),
        "--json-report",
        str(report_path),
    ])

    assert exit_code == 0
    assert "PRIVATE_VALUE" not in report_path.read_text(encoding="utf-8")


def test_duplicate_subset_maps_names_in_cli(tmp_path: Path, capsys) -> None:
    source = tmp_path / "input.csv"
    source.write_text(
        "Customer Name,Region,Value\n Alice ,North,1\nAlice,North,2\nBob,South,3\n",
        encoding="utf-8",
    )
    output = tmp_path / "cleaned.csv"

    exit_code = main([
        "clean",
        str(source),
        "--output",
        str(output),
        "--normalize-columns",
        "--trim-whitespace",
        "--remove-duplicates",
        "--duplicate-subset",
        "Customer Name,Region",
        "--report",
    ])

    assert exit_code == 0
    assert "Found duplicates: 1" in capsys.readouterr().out
    cleaned = pd.read_csv(output)
    assert cleaned.columns.tolist() == ["customer_name", "region", "value"]
    assert cleaned["value"].tolist() == [1, 3]


def test_unknown_duplicate_subset_is_a_cli_error(
    tmp_path: Path,
    capsys,
) -> None:
    source = tmp_path / "input.csv"
    source.write_text("name,value\nAlice,1\n", encoding="utf-8")
    output = tmp_path / "cleaned.csv"

    exit_code = main([
        "clean",
        str(source),
        "--output",
        str(output),
        "--normalize-columns",
        "--remove-duplicates",
        "--duplicate-subset",
        "unknown",
    ])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "Duplicate subset column 'unknown' was not found" in captured.err
    assert "Traceback" not in captured.err
    assert not output.exists()
