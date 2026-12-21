import unittest

from duration import format_duration


class HiddenDuration(unittest.TestCase):
    def test_cases(self):
        cases = {
            0: "0s",
            1: "1s",
            59: "59s",
            60: "1m",
            3600: "1h",
            3601: "1h 1s",
            3661: "1h 1m 1s",
            86400: "1d",
            90061: "1d 1h 1m 1s",
            172800 + 120: "2d 2m",
        }
        for seconds, expected in cases.items():
            with self.subTest(seconds=seconds):
                self.assertEqual(format_duration(seconds), expected)

    def test_negative(self):
        with self.assertRaises(ValueError):
            format_duration(-1)

    def test_types(self):
        for bad in (1.5, "10", True, None):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    format_duration(bad)


if __name__ == "__main__":
    unittest.main()
