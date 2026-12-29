# Python Data Cleaner

**A focused command-line tool for inspecting and cleaning CSV and XLSX files.**

## Overview

Python Data Cleaner helps analysts, small businesses, and data-service
professionals handle common spreadsheet cleanup tasks without editing the
original file. Inspect data quality, apply only the cleanup operations you
select, and export a cleaned copy.

## Features

- Read and export CSV and XLSX files
- Inspect row, column, duplicate, empty-row/column, missing-value, and type
  statistics
- Remove duplicate rows, optionally using selected columns
- Trim leading and trailing whitespace in text fields
- Normalize column names to unique `snake_case` names
- Remove completely empty rows and columns when requested
- Print terminal reports or create privacy-conscious JSON reports
- Preview the selected cleanup with `--dry-run`
- Protect source files and existing outputs from accidental overwrite
- Preserve and report duplicate or blank input column names

## Demo

The portfolio demo uses **entirely synthetic order data**. No real customer or
personal information is included. CSV and XLSX inputs were both processed by
the application, and their cleaned output values were compared.

| Metric | Before | After |
| --- | ---: | ---: |
| Rows | 7 | 5 |
| Columns | 8 | 7 |
| Duplicate rows | 1 | 0 |
| Completely empty rows | 1 | 0 |
| Completely empty columns | 1 | 0 |
| Missing cells | 18 | 4 |

View the [demo instructions](examples/demo/README.md), [dirty CSV](examples/demo/dirty_orders.csv),
[dirty XLSX](examples/demo/dirty_orders.xlsx), [cleaned CSV](examples/demo/cleaned_orders.csv),
[cleaned XLSX](examples/demo/cleaned_orders.xlsx), and [CLI-generated JSON report](examples/demo/cleaning_report.json).

## Installation

Requirements: Python 3.11 or newer. Runtime dependencies are declared in
`pyproject.toml` (Pandas and OpenPyXL); pytest is available through the `test`
optional dependency group.

On Windows, the setup script creates or reuses `.venv` and installs the project
and test dependencies:

```powershell
.\setup.ps1
.\.venv\Scripts\Activate.ps1
```

Manual installation:

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
```

macOS/Linux:

```shell
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
```

## Quick Start

Inspect a file without modifying it:

```powershell
python main.py inspect examples/demo/dirty_orders.csv
```

Clean the synthetic CSV and write an output copy:

```powershell
python main.py clean examples/demo/dirty_orders.csv `
  --output cleaned_orders.csv --remove-duplicates --trim-whitespace `
  --normalize-columns --remove-empty-rows --remove-empty-columns
```

Preview selected operations without writing an output:

```powershell
python main.py clean examples/demo/dirty_orders.csv `
  --output preview.csv --remove-duplicates --dry-run
```

Print a report and write a JSON report:

```powershell
python main.py clean examples/demo/dirty_orders.csv `
  --output cleaned_orders.csv --remove-duplicates --report `
  --json-report reports/cleaning.json
```

Existing output files are not replaced unless `--force-overwrite` is specified.
The output and JSON report paths cannot refer to the source file or to each
other. For all command options and detailed examples, see the
[installation and usage guide](INSTALLATION_AND_USAGE.md).

## Project Structure

```text
.
├── src/data_cleaner/
│   ├── __init__.py
│   ├── analyzer.py
│   ├── cleaner.py
│   ├── cli.py
│   ├── exceptions.py
│   ├── exporter.py
│   ├── reader.py
│   └── reporter.py
├── tests/
│   ├── README.md
│   ├── test_analyzer.py
│   ├── test_cleaner.py
│   ├── test_cli.py
│   ├── test_exporter.py
│   └── test_reader.py
├── examples/
│   ├── demo/
│   ├── README.md
│   └── sample_dirty.csv
├── .gitignore
├── INSTALLATION_AND_USAGE.md
├── main.py
├── pyproject.toml
├── README.md
└── setup.ps1
```

## Testing

Run the test suite from the activated environment:

```powershell
python -m pytest -q
```

Verified in the current Windows environment: **41 passed, 1 skipped**. The
skipped test requires symbolic-link privileges unavailable in that environment.

## Limitations

- Legacy `.xls` and macro-enabled `.xlsm` files are not supported.
- Missing values are not automatically filled; partially empty rows are not
  automatically removed.
- Data types are not explicitly converted. CSV readers infer types from text,
  so the inferred dtype can differ from XLSX even when numeric values match.
- CSV and XLSX inputs are loaded as complete DataFrames. Streaming or chunked
  cleaning is not supported, and practical file size depends on available memory.
- CSV delimiter detection covers comma, semicolon, tab, and pipe separators.

## License

No license file is currently included. The project’s reuse and redistribution
terms have not been specified.
