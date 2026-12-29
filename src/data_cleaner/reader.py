"""Reading and validating CSV and XLSX files."""

from __future__ import annotations

import csv
import zipfile
from pathlib import Path
from typing import Optional, Union

from openpyxl import load_workbook
import pandas as pd

from .exceptions import EmptyFileError, InvalidExtensionError

SUPPORTED_EXTENSIONS = {".csv", ".xlsx"}
CSV_SAMPLE_SIZE = 65536


def validate_input_path(path: Union[str, Path]) -> Path:
    """Validate that a supported, readable input file exists."""
    file_path = Path(path).expanduser()
    if not file_path.exists():
        raise FileNotFoundError(f"Input file not found: {file_path}")
    if not file_path.is_file():
        raise FileNotFoundError(f"Input path is not a file: {file_path}")

    suffix = file_path.suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise InvalidExtensionError(
            f"Unsupported file extension '{suffix or '(none)'}'. "
            "Supported formats: CSV and XLSX."
        )
    return file_path


def detect_separator(sample: str) -> str:
    """Detect a common delimiter, falling back to comma."""
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        return dialect.delimiter
    except csv.Error:
        return ","


def _decode_sample(data: bytes, encoding: Optional[str]) -> tuple[str, str]:
    """Decode a bounded sample, tolerating a multibyte character at its edge."""
    candidates = [encoding] if encoding else ["utf-8-sig", "cp1254", "cp1252", "latin-1"]
    for candidate in candidates:
        try:
            return data.decode(candidate, errors="strict"), candidate
        except UnicodeDecodeError as exc:
            if exc.end == len(data):
                try:
                    return data[:exc.start].decode(candidate, errors="strict"), candidate
                except UnicodeDecodeError:
                    pass
        except LookupError:
            if encoding:
                raise

    if encoding:
        return data.decode(encoding, errors="ignore"), encoding
    raise EmptyFileError("Could not decode CSV as a common text encoding.")


def read_csv(
    path: Union[str, Path],
    separator: Optional[str] = None,
    encoding: Optional[str] = None,
) -> pd.DataFrame:
    """Read a CSV file with encoding and separator detection."""
    file_path = validate_input_path(path)
    if file_path.suffix.lower() != ".csv":
        raise InvalidExtensionError("read_csv only supports CSV files.")

    with file_path.open("rb") as handle:
        sample_bytes = handle.read(CSV_SAMPLE_SIZE)
    if not sample_bytes:
        raise EmptyFileError(f"CSV file is empty: {file_path}")

    try:
        sample, read_encoding = _decode_sample(sample_bytes, encoding)
    except LookupError as exc:
        raise EmptyFileError(f"Unsupported CSV encoding '{encoding}'.") from exc
    sep = separator or detect_separator(sample)
    try:
        with file_path.open("r", encoding=read_encoding, newline="") as handle:
            headers = next(
                (
                    row
                    for row in csv.reader(handle, delimiter=sep)
                    if row and (len(row) > 1 or any(cell.strip() for cell in row))
                ),
                [],
            )
        if not headers:
            raise EmptyFileError(f"CSV file has no header row: {file_path}")

        internal_names = [f"__data_cleaner_column_{index}" for index in range(len(headers))]
        frame = pd.read_csv(
            file_path,
            sep=sep,
            encoding=read_encoding,
            header=0,
            names=internal_names,
        )
        frame.columns = headers
    except LookupError as exc:
        raise EmptyFileError(f"Unsupported CSV encoding '{read_encoding}'.") from exc
    except pd.errors.EmptyDataError as exc:
        raise EmptyFileError(f"CSV file is empty: {file_path}") from exc
    except pd.errors.ParserError as exc:
        raise EmptyFileError(f"CSV file is malformed: {file_path}") from exc
    except UnicodeDecodeError as exc:
        raise EmptyFileError(
            f"Could not decode CSV file with encoding '{read_encoding}': {file_path}"
        ) from exc

    if frame.shape[1] == 0:
        raise EmptyFileError(f"CSV file has no usable columns: {file_path}")
    return frame


def read_xlsx(path: Union[str, Path], sheet_name: Union[str, int] = 0) -> pd.DataFrame:
    """Read an XLSX worksheet, defaulting to the first sheet."""
    file_path = validate_input_path(path)
    if file_path.suffix.lower() != ".xlsx":
        raise InvalidExtensionError("read_xlsx only supports XLSX files.")

    try:
        workbook = load_workbook(file_path, read_only=True, data_only=True)
        try:
            if isinstance(sheet_name, int):
                if not (
                    -len(workbook.worksheets)
                    <= sheet_name
                    < len(workbook.worksheets)
                ):
                    raise ValueError(f"Worksheet index is out of range: {sheet_name}")
                worksheet = workbook.worksheets[sheet_name]
            else:
                worksheet = workbook[sheet_name]
            first_row = next(
                worksheet.iter_rows(min_row=1, max_row=1, values_only=True),
                None,
            )
            headers = (
                ["" if value is None else value for value in first_row]
                if first_row is not None
                else []
            )
            if not headers or (
                all(value is None for value in headers)
                and worksheet.max_row == 1
            ):
                return pd.DataFrame()
        finally:
            workbook.close()

        internal_names = [
            f"__data_cleaner_column_{index}" for index in range(len(headers))
        ]
        frame = pd.read_excel(
            file_path,
            sheet_name=sheet_name,
            header=0,
            names=internal_names,
        )
        frame.columns = headers
    except (
        ValueError,
        ImportError,
        OSError,
        zipfile.BadZipFile,
        KeyError,
        IndexError,
    ) as exc:
        raise EmptyFileError(f"Could not read XLSX file: {file_path}") from exc

    if frame.shape[0] == 0 and frame.shape[1] == 0:
        raise EmptyFileError(f"XLSX file is empty: {file_path}")
    return frame


def read_file(
    path: Union[str, Path],
    sheet_name: Union[str, int] = 0,
    separator: Optional[str] = None,
    encoding: Optional[str] = None,
) -> pd.DataFrame:
    """Read a supported input file based on its extension."""
    file_path = validate_input_path(path)
    if file_path.suffix.lower() == ".csv":
        return read_csv(file_path, separator=separator, encoding=encoding)
    return read_xlsx(file_path, sheet_name=sheet_name)
