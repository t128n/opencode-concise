import unittest

from kvparse import parse_config


class ParseTest(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(parse_config("a=1\nb=two\n"), {"a": "1", "b": "two"})

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            parse_config("a=1\na=2")


if __name__ == "__main__":
    unittest.main()
