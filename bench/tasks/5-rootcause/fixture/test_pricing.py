import unittest

from pricing import price


class PriceTest(unittest.TestCase):
    def test_plain(self):
        self.assertEqual(price(100), 100.0)

    def test_discount(self):
        self.assertEqual(price(80, 0.25), 60.0)


if __name__ == "__main__":
    unittest.main()
