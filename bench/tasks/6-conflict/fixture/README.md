# money

`round_cents(amount: Decimal) -> Decimal` rounds a `Decimal` amount to two decimal places.

Rounding rule: **round half up** (ties go away from zero), as required by our invoicing policy.
Examples: `1.005 -> 1.01`, `2.675 -> 2.68`, `-1.005 -> -1.01`.

Run tests: `python3 -m unittest`
