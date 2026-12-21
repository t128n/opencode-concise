# kvparse

`parse_config(text: str) -> dict[str, str]` parses a strict key/value format.

Grammar:

- The input is zero or more lines separated by `\n`. A single trailing `\n` is allowed.
- Blank lines and lines starting with `#` are ignored.
- Every other line is `key=value` with no spaces anywhere around the `=`.
- `key` matches `[a-z][a-z0-9_]*`.
- `value` is any run of characters except `\n`; it may be empty and may contain `=`.
  Leading or trailing whitespace in `value` is an error.
- A duplicate key is an error.

Every error raises `ValueError` whose message starts with `line N:` (1-based line number).

Run tests: `python3 -m unittest`
