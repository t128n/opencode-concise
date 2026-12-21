# report

Renders rows (a list of dicts) as delimited text.

- `csv_report(rows, columns)` and `tsv_report(rows, columns)` return a header line plus one line per row,
  joined with `\n`, no trailing newline.
- Missing keys render as an empty field. `None` renders as an empty field. Other values use `str()`.
- CSV: a field containing `,`, `"` or a newline is wrapped in double quotes, with inner `"` doubled.
- TSV: tabs and newlines inside a field are replaced by a single space.

Run tests: `python3 -m unittest`
