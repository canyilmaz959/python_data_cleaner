# Synthetic Order-Cleanup Demo

This folder contains a fictional order-management scenario for portfolio
demonstrations. Every business name, order ID, product, and value is synthetic;
there is no real customer or personal data.

## Files

- `dirty_orders.csv` — synthetic source with a repeated order, whitespace,
  missing cells, inconsistent headings, one completely empty row, and one
  completely empty column.
- `dirty_orders.xlsx` — the same synthetic source in XLSX form, generated from
  the CSV with the command below.
- `cleaned_orders.csv` and `cleaned_orders.xlsx` — real outputs produced by the
  Python Data Cleaner CLI.
- `cleaning_report.json` — the CLI-generated, privacy-safe CSV cleaning report.
- `inspect_before.txt` and `inspect_after.txt` — captured CLI analysis output.
- `csv_cleaning_output.txt` and `xlsx_cleaning_output.txt` — captured CLI
  cleaning summaries for both input formats.

## Reproduce the Demo

Run these commands from the repository root. The XLSX source-generation command
uses the synthetic CSV and is only a way to prepare the second input format.
All analysis, cleaning, and exports are performed by the application.

```powershell
python -c "import pandas as pd; pd.read_csv('examples/demo/dirty_orders.csv').to_excel('examples/demo/dirty_orders.xlsx', index=False)"
python main.py inspect examples/demo/dirty_orders.csv
python main.py clean examples/demo/dirty_orders.csv --output examples/demo/cleaned_orders.csv --remove-duplicates --trim-whitespace --normalize-columns --remove-empty-rows --remove-empty-columns --report --json-report examples/demo/cleaning_report.json --force-overwrite
python main.py inspect examples/demo/cleaned_orders.csv
python main.py clean examples/demo/dirty_orders.xlsx --output examples/demo/cleaned_orders.xlsx --remove-duplicates --trim-whitespace --normalize-columns --remove-empty-rows --remove-empty-columns --report --force-overwrite
```

The generated inspection and terminal transcript files are captured from these
real CLI commands; they are not mockups. Both clean outputs can be opened as
normal CSV/XLSX files.

## Before and After

The CSV source analysis and application report show the actual row, column,
duplicate, and missing-value counts. The selected operations remove only fully
empty rows/columns, trim text, normalize headings, and remove duplicate rows.
Missing values are not filled, partial rows are retained, and data types are
not explicitly converted.

The JSON report includes file and quality metadata only; it does not contain
raw cell values. The source files are treated as read-only by the application.

| Metric | Before | After |
| --- | ---: | ---: |
| Rows | 7 | 5 |
| Columns | 8 | 7 |
| Duplicate rows | 1 | 0 |
| Completely empty rows | 1 | 0 |
| Completely empty columns | 1 | 0 |
| Missing cells | 18 | 4 |
