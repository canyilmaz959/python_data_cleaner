# Synthetic Examples

The files in this directory contain fictional data only.

- `sample_dirty.csv` demonstrates duplicate rows, missing values, text whitespace,
  inconsistent column names, a completely empty row, and an empty column.

An example XLSX file can be created from the CSV with:

```powershell
python -c "import pandas as pd; pd.read_csv('examples/sample_dirty.csv').to_excel('examples/sample_dirty.xlsx', index=False)"
```
