# Python Data Cleaner

Türkçe kurulum ve kullanım yönergeleri için [Kurulum ve Kullanım Kılavuzu](./KURULUM_VE_KULLANIM.md) dosyasına bakın.

## Project Overview

Python Data Cleaner is a command-line application for analyzing and cleaning CSV
and XLSX data files. It uses Pandas and OpenPyXL, keeps cleaning operations
explicit, and never modifies the source file.

## Features

- Read CSV and XLSX files
- Preserve and report duplicate or blank column names
- Inspect data quality without changing the source
- Detect encoding and CSV delimiters
- Remove duplicate rows, with optional key columns
- Trim text whitespace
- Normalize and uniquely rename columns
- Remove only completely empty rows and columns
- Export CSV or XLSX with overwrite protection
- Print terminal reports and optionally write privacy-safe JSON reports
- Preview changes with dry-run mode

## Technologies

- Python 3.11+
- Pandas
- OpenPyXL
- Pytest
- Python standard-library argparse

## Installation

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
```

## Usage

```powershell
python main.py inspect examples/sample_dirty.csv
python main.py clean examples/sample_dirty.csv --output cleaned.csv --remove-duplicates --trim-whitespace
```

The source file is read only. Use `--force-overwrite` only when replacing an
existing output file is explicitly approved.

## CLI Commands

```powershell
python main.py inspect examples/sample_dirty.csv
python -c "import pandas as pd; pd.read_csv('examples/sample_dirty.csv').to_excel('examples/sample_dirty.xlsx', index=False)"
python main.py inspect examples/sample_dirty.xlsx --sheet 0
python main.py clean input.csv --output cleaned.csv
python main.py clean input.xlsx --output cleaned.xlsx --remove-duplicates --trim-whitespace
python main.py clean input.csv --output cleaned.csv --normalize-columns
python main.py clean input.csv --output cleaned.csv --remove-empty-rows --remove-empty-columns
python main.py clean input.csv --output cleaned.csv --remove-duplicates --duplicate-subset "customer_id,email"
python main.py clean input.csv --output cleaned.csv --report
python main.py clean input.csv --output cleaned.csv --report --json-report reports/cleaning.json
python main.py clean input.csv --output cleaned.csv --remove-duplicates --dry-run
```

Supported CSV options include `--separator` and `--encoding`. XLSX sheet
selection accepts a sheet name or numeric index through `--sheet`.

## Supported File Formats

| Use | Extension |
| --- | --- |
| Input and output | `.csv` |
| Input and output | `.xlsx` |

Other formats are rejected.

## Examples

The synthetic example at `examples/sample_dirty.csv` contains duplicate records,
missing cells, whitespace, inconsistent column names, an empty row, and an empty
column. It contains no real customer or personal data.

## Testing

```powershell
python -m pytest
```

Tests use temporary directories and generated files; they do not modify the
repository examples or source fixtures.

## Project Structure

```text
src/data_cleaner/
  reader.py        CSV/XLSX reading
  analyzer.py      Read-only quality analysis
  cleaner.py       Explicit cleaning operations
  exporter.py      Safe CSV/XLSX export
  reporter.py      Terminal and JSON reporting
  cli.py           argparse commands
  exceptions.py    Central application errors
tests/             Pytest suite
examples/          Synthetic demonstration data
reports/           Optional generated reports
main.py            CLI entry point
```

## Limitations

- The CLI does not infer or fill missing values.
- Data types are not automatically converted.
- The tool does not partially delete rows containing missing cells.
- CSV and XLSX files are loaded as complete DataFrames; streaming or chunked
  cleaning is not supported, so practical file size is limited by available
  memory.
- XLSX macro-enabled, legacy `.xls`, and CSV dialects outside the detected
  comma, semicolon, tab, or pipe separators are not supported.
- JSON reports contain counts and metadata, not raw cell values.
