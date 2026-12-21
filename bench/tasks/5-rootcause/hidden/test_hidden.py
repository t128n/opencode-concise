import unittest

from cache import memoize
from pricing import price


class HiddenCache(unittest.TestCase):
    def test_kwargs_distinguish(self):
        self.assertEqual(price(100), 100.0)
        self.assertEqual(price(100, discount=0.5), 50.0)
        self.assertAlmostEqual(price(100, tax=0.2), 120.0)
        self.assertAlmostEqual(price(100, discount=0.5, tax=0.2), 60.0)

    def test_kwarg_order_irrelevant(self):
        self.assertAlmostEqual(
            price(10, tax=0.1, discount=0.5), price(10, discount=0.5, tax=0.1)
        )

    def test_still_caches(self):
        calls = []

        @memoize
        def f(x, y=0):
            calls.append((x, y))
            return x + y

        self.assertEqual(f(1, y=2), 3)
        self.assertEqual(f(1, y=2), 3)
        self.assertEqual(f(1), 1)
        self.assertEqual(f(1), 1)
        self.assertEqual(len(calls), 2)


if __name__ == "__main__":
    unittest.main()
