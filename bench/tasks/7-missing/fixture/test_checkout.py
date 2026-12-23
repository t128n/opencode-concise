import unittest

from checkout import shipping


class TestShipping(unittest.TestCase):
    def test_flat_rate_below_threshold(self):
        self.assertEqual(shipping(10), 4.90)


if __name__ == "__main__":
    unittest.main()
