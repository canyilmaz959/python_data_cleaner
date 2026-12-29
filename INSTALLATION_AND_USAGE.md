# Python Data Cleaner — Installation and Usage Guide

This guide covers setup and command-line use. The application is a CLI tool;
it does not include a GUI or web interface.

## 1. Requirements

- Python 3.11 or newer
- Pandas for CSV data
- OpenPyXL for XLSX data

## 2. Installation

Open PowerShell in the project directory:

```powershell
cd C:\path\to\python_data_cleaner
```

Create or reuse the virtual environment and install the application and test
dependencies:

```powershell
.\setup.ps1
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Windows, the setup script first tries the `py -3` launcher and falls back
to `python`. It requires Python 3.11 or newer, creates `.venv` if needed, and
installs the project and test dependencies declared in `pyproject.toml`. A
working `.venv` is reused. An existing incomplete `.venv` is not deleted or
replaced automatically.

If PowerShell blocks the setup script, allow it only in a child PowerShell
process without changing the system-wide execution policy:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1
```

If activation is blocked, run the virtual environment's Python directly:

```powershell
.\.venv\Scripts\python.exe main.py --help
.\.venv\Scripts\python.exe main.py inspect examples/sample_dirty.csv
```

Verify the installation:

```powershell
python main.py --help
python main.py inspect examples/sample_dirty.csv
```

## 3. Basic Usage

Command format:

```powershell
python main.py <command> <input-file> [options]
```

The available commands are `inspect` and `clean`. For command help:

```powershell
python main.py --help
python main.py inspect --help
python main.py clean --help
```

### Inspect a file

`inspect` does not modify the source. It reports row and column counts,
duplicates, empty rows and columns, missing values, and column types.

```powershell
python main.py inspect examples/sample_dirty.csv
python main.py inspect input.xlsx
python main.py inspect input.xlsx --sheet "Orders"
python main.py inspect input.xlsx --sheet 1
```

For XLSX files, the first worksheet is used by default. `--sheet` accepts a
worksheet name or a zero-based index.

### Create a cleaned file

The `clean` command requires `--output`. If no cleanup options are provided,
the data is exported without applying a cleanup operation:

```powershell
python main.py clean input.csv --output cleaned.csv
```

Cleanup operations are optional; only selected operations are applied:

```powershell
# Remove duplicate rows and trim text whitespace
python main.py clean input.xlsx --output cleaned.xlsx --remove-duplicates --trim-whitespace

# Normalize column names to lowercase snake_case
python main.py clean input.csv --output cleaned.csv --normalize-columns

# Remove only completely empty rows and columns
python main.py clean input.csv --output cleaned.csv --remove-empty-rows --remove-empty-columns
```

The application does not fill missing values, remove partially empty rows, or
automatically convert data types.

### Remove duplicates using selected columns

`--duplicate-subset` accepts comma-separated input column names. Use the names
as they appear in the source file:

```powershell
python main.py clean input.csv --output cleaned.csv `
  --normalize-columns --remove-duplicates `
  --duplicate-subset "Customer Name,Region"
```

When column normalization is enabled, the selected source columns are mapped to
their normalized names. Missing column names or ambiguous duplicate source
headings produce an error.

## 4. CSV and XLSX Options

- Input and output extensions must be `.csv` or `.xlsx`.
- CSV delimiter detection supports comma, semicolon, tab, and pipe. A delimiter
  can also be specified with `--separator ";"`.
- CSV encoding is detected from common encodings, including UTF-8/UTF-8-SIG,
  CP1254, CP1252, and Latin-1. Set it explicitly with `--encoding cp1254` when
  needed.
- CSV output is written as UTF-8.
- XLSX input uses the first worksheet unless another name or index is passed
  with `--sheet`.
- Legacy `.xls` and macro-enabled `.xlsm` files are not supported.

Examples:

```powershell
python main.py inspect input.csv --separator ";" --encoding cp1254
python main.py clean input.csv --output cleaned.csv --separator ";"
```

## 5. Dry Run and Reports

Dry-run previews the selected operations without creating an output file or
changing the source:

```powershell
python main.py clean input.csv --output cleaned.csv --remove-duplicates --dry-run
```

Print a terminal cleaning report:

```powershell
python main.py clean input.csv --output cleaned.csv --remove-duplicates --report
```

Write a JSON report:

```powershell
python main.py clean input.csv --output cleaned.csv `
  --remove-duplicates --report --json-report reports/cleaning.json
```

JSON reports contain metadata and counts, not raw cell values. An existing
report file at the chosen report path is replaced, so check that path before
running the command.

## 6. File Safety

- Cleaning reads the source and writes a separate output file.
- Existing CSV/XLSX output files are preserved by default; the command fails
  instead of replacing them.
- To explicitly approve replacing an existing output, add `--force-overwrite`:

```powershell
python main.py clean input.csv --output cleaned.csv --trim-whitespace --force-overwrite
```

- Source and output paths cannot refer to the same file. The JSON report path
  cannot refer to the source or output file.
- `--force-overwrite` does not disable source protection.
- Dry-run does not write a JSON report and does not change files.

## 7. Demo

The synthetic CSV/XLSX scenario, real CLI outputs, captured terminal output,
and before/after statistics are documented here:

```powershell
Get-Content .\examples\demo\README.md
```

The demo contains no real customer or personal data.

## 8. Testing

After installing the test dependencies:

```powershell
python -m pytest
```

Tests use temporary directories and do not modify demo sources or real
customer files.

## 9. Limitations and Troubleshooting

- CSV and XLSX files are loaded as complete Pandas DataFrames. Streaming or
  chunked cleaning is not supported, so practical file size depends on
  available memory.
- Unsupported extensions, missing files, malformed or empty inputs, and
  invalid XLSX worksheet selections return errors and a non-zero CLI exit code.
- If an output already exists, choose another path or use
  `--force-overwrite` only when replacing it is intended.
- For a `Duplicate subset column ... was not found` error, check the source
  heading spelling and spacing.
- CSV types are inferred from text. The same numeric values may be inferred as
  `float64` from CSV and `int64` from XLSX; this alone does not mean numeric
  values were lost.
