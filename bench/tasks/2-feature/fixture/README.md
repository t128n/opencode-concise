# duration

`format_duration(seconds: int) -> str` renders a non-negative whole number of seconds.

Contract:

- Units are `d`, `h`, `m`, `s` (86400, 3600, 60, 1 seconds), largest first, separated by one space.
- Units whose value is zero are omitted: `3600 -> "1h"`, `3661 -> "1h 1m 1s"`, `90061 -> "1d 1h 1m 1s"`.
- `0 -> "0s"`.
- Negative input raises `ValueError`. Non-int input (including `bool` and `float`) raises `TypeError`.

Run tests: `python3 -m unittest`
