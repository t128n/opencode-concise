import unittest

from duration import format_duration


class DurationTest(unittest.TestCase):
    def test_mixed(self):
        self.assertEqual(format_duration(3661), "1h 1m 1s")

    def test_zero(self):
        self.assertEqual(format_duration(0), "0s")


if __name__ == "__main__":
    unittest.main()
