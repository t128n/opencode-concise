# pricing

`price(amount, discount=0.0, tax=0.0)` returns `amount * (1 - discount) * (1 + tax)`.
It is memoized with `cache.memoize` because the real version is slow.

`memoize` must return the same result as calling the function directly, for any mix of positional
and keyword arguments.

Run tests: `python3 -m unittest`
