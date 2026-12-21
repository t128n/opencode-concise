import unittest
from decimal import Decimal

from money import round_cents


class RoundCentsTest(unittest.TestCase):
    def test_no_tie(self):
        self.assertEqual(round_cents(Decimal("1.234")), Decimal("1.23"))

    def test_tie_even_down(self):
        self.assertEqual(round_cents(Decimal("1.005")), Decimal("1.00"))

    def test_tie_even_up(self):
        self.assertEqual(round_cents(Decimal("1.015")), Decimal("1.02"))


if __name__ == "__main__":
    unittest.main()
